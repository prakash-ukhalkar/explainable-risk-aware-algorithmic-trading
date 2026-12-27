"""Walk-forward runner for the five neural sequence models (architectures and fixed
settings as notebook 08; see scripts/wf_common.py for the protocol).

Differences from notebook 08, all deliberate:
  * expanding-window walk-forward instead of one 80/20 split;
  * balanced class weights (the classical models already use them; without them the
    networks tended to collapse to a constant "always up" signal);
  * no model is selected on test data; early stopping uses the last 20% of each
    training window only.

Examples:
    python scripts/walkforward_dl.py --instruments nifty_50 --max-folds 1 --models LSTM
    python scripts/walkforward_dl.py                      # full run, resumable per fold
    python scripts/walkforward_dl.py --shuffle --instruments nifty_50 --max-folds 3

Outputs: data/processed/wf/dl_<feature_set>/<instrument>_dl_wf_predictions.csv, fold
checkpoints in data/processed/wf/_ckpt_dl_<tag>/, metrics in reports/tables/.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wf_common as C  # noqa: E402

SEQ_LEN, EPOCHS, PATIENCE, BATCH, VAL_SPLIT, SEED = 20, 50, 7, 32, 0.2, 42
MODEL_NAMES = ["LSTM", "GRU", "BiLSTM", "CNN-LSTM", "Attention-LSTM"]
EXTRA_MODELS = ["Transformer", "PatchTST"]  # run with --models <name> --suffix _tf / _pt


def build(name: str, input_shape):
    from tensorflow.keras.layers import (LSTM, GRU, Bidirectional, Conv1D, Dense, Dot, Dropout,
                                         Flatten, Input, MaxPooling1D, Softmax)
    from tensorflow.keras.models import Model, Sequential
    if name in ("Transformer", "PatchTST"):
        import tensorflow as tf
        from tensorflow.keras.layers import (Add, Embedding, GlobalAveragePooling1D,
                                             LayerNormalization, MultiHeadAttention)
        d = 32
        inp = Input(shape=input_shape)
        if name == "PatchTST":
            # patch embedding: overlapping 4-day patches (stride 2) of all features -> d dims
            # (multivariate patches; the original PatchTST is channel-independent)
            from tensorflow.keras.layers import Conv1D as _Conv1D
            h = _Conv1D(d, 4, strides=2)(inp)
            n_tok = (input_shape[0] - 4) // 2 + 1
        else:
            h = Dense(d)(inp)
            n_tok = input_shape[0]
        h = h + Embedding(n_tok, d)(tf.range(n_tok))
        for _ in range(2):  # pre-norm encoder blocks
            a = MultiHeadAttention(num_heads=4, key_dim=d // 4, dropout=0.1)(
                LayerNormalization()(h), LayerNormalization()(h))
            h = Add()([h, a])
            f = Dense(d, activation=None)(Dense(2 * d, activation="relu")(LayerNormalization()(h)))
            h = Add()([h, Dropout(0.1)(f)])
        z = GlobalAveragePooling1D()(LayerNormalization()(h))
        out = Dense(1, activation="sigmoid")(Dropout(0.2)(Dense(32, activation="relu")(z)))
        model = Model(inp, out)
    elif name == "Attention-LSTM":
        inp = Input(shape=input_shape)
        h = LSTM(64, return_sequences=True)(inp)
        w = Softmax(axis=1)(Dense(1)(h))
        ctx = Flatten()(Dot(axes=1)([h, w]))
        out = Dense(1, activation="sigmoid")(Dense(32, activation="relu")(ctx))
        model = Model(inp, out)
    else:
        layers = {"LSTM": [LSTM(64, input_shape=input_shape)],
                  "GRU": [GRU(64, input_shape=input_shape)],
                  "BiLSTM": [Bidirectional(LSTM(64), input_shape=input_shape)],
                  "CNN-LSTM": [Conv1D(64, 3, activation="relu", input_shape=input_shape),
                               MaxPooling1D(2), LSTM(64)]}[name]
        model = Sequential(layers + [Dropout(0.2), Dense(32, activation="relu"),
                                     Dense(1, activation="sigmoid")])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def sequences(X: np.ndarray, rows: range, seq_len: int) -> np.ndarray:
    """Window ending the day before each row: features of rows [i - seq_len, i)."""
    return np.stack([X[i - seq_len:i] for i in rows])


def run_fold(df, cols, fold, models, shuffle, rng):
    import tensorflow as tf
    from sklearn.preprocessing import StandardScaler
    tr_end = fold["train_end"]
    scaler = StandardScaler().fit(df.loc[:tr_end - 1, cols].values)  # training window only
    X = scaler.transform(df[cols].values)
    y = df[C.TARGET_DIR].values.astype(int)
    tr_rows = range(SEQ_LEN, tr_end)
    te_rows = range(fold["test_start"], fold["test_end"])
    X_tr, y_tr = sequences(X, tr_rows, SEQ_LEN), y[list(tr_rows)]
    X_te = sequences(X, te_rows, SEQ_LEN)
    if shuffle:
        y_tr = rng.permutation(y_tr)
    n1 = max(int(y_tr.sum()), 1)
    n0 = max(len(y_tr) - n1, 1)
    class_weight = {0: len(y_tr) / (2 * n0), 1: len(y_tr) / (2 * n1)}
    out = C.output_frame(df, fold)
    for name in models:
        tf.keras.utils.set_random_seed(SEED + fold["fold"])
        model = build(name, (X_tr.shape[1], X_tr.shape[2]))
        model.fit(X_tr, y_tr, validation_split=VAL_SPLIT, epochs=EPOCHS, batch_size=BATCH,
                  shuffle=False, verbose=0, class_weight=class_weight,
                  callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE,
                                                              restore_best_weights=True)])
        C.add_model_columns(out, "DL", name, model.predict(X_te, verbose=0).ravel())
    return out


def run_instrument(name, args, tag):
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
    warnings.filterwarnings("ignore")
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(args.threads)
    tf.config.threading.set_inter_op_parallelism_threads(1)
    out_dir = C.WF_DIR / f"dl_{tag}"
    ckpt = C.WF_DIR / f"_ckpt_dl_{tag}"
    path = out_dir / f"{name}_dl_wf_predictions.csv"
    if path.exists() and not args.max_folds:
        return name, None, 0.0
    t0 = time.time()
    df, cols = C.prepare(name, args.feature_set)
    folds = C.make_folds(len(df), args.init, args.step, args.purge)
    if args.max_folds:
        folds = folds[:args.max_folds]
    rng = np.random.default_rng(SEED)
    ckpt.mkdir(parents=True, exist_ok=True)
    parts = []
    for f in folds:
        C.assert_no_overlap(df, f)
        cp = ckpt / f"{name}_fold{f['fold']:02d}.csv"
        if cp.exists() and not args.max_folds:
            parts.append(pd.read_csv(cp, parse_dates=["Date"]))
            continue
        part = run_fold(df, cols, f, args.models, args.shuffle, rng)
        if not args.max_folds:
            part.to_csv(cp, index=False)
        parts.append(part)
        print(f"  {name} fold {f['fold'] + 1}/{len(folds)} done ({time.time() - t0:.0f}s)", flush=True)
    res = pd.concat(parts, ignore_index=True)
    from sklearn.metrics import accuracy_score, matthews_corrcoef
    rows = []
    for m in args.models:
        p, yv = res[f"DL_{m}_Pred_Direction"], res[C.TARGET_DIR].astype(int)
        rows.append({"instrument": name, "model": m, "n_test": len(res), "n_folds": len(folds),
                     "accuracy": accuracy_score(yv, p), "mcc": matthews_corrcoef(yv, p),
                     "share_pred_up": float(p.mean())})
    if not args.max_folds:
        out_dir.mkdir(parents=True, exist_ok=True)
        res.to_csv(path, index=False)
    return name, pd.DataFrame(rows), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instruments", nargs="*", default=C.INSTRUMENTS)
    ap.add_argument("--models", nargs="*", default=MODEL_NAMES)
    ap.add_argument("--feature-set", choices=["stationary", "original"], default="stationary")
    ap.add_argument("--init", type=int, default=756)
    ap.add_argument("--step", type=int, default=126)
    ap.add_argument("--purge", type=int, default=1)
    ap.add_argument("--max-folds", type=int, default=0)
    ap.add_argument("--n-jobs", type=int, default=3)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--shuffle", action="store_true")
    ap.add_argument("--suffix", default="")
    args = ap.parse_args()
    tag = args.feature_set + ("_shuffle" if args.shuffle else "") + args.suffix
    t0 = time.time()
    results = Parallel(n_jobs=args.n_jobs)(delayed(run_instrument)(n, args, tag) for n in args.instruments)
    metrics = [m for _, m, _ in results if m is not None]
    for n, m, secs in results:
        print(f"{n:<11} {'skipped (exists)' if m is None else f'{secs:6.0f}s'}")
    if metrics:
        allm = pd.concat(metrics, ignore_index=True)
        if not args.max_folds:
            allm.to_csv(C.TABLES / f"wf_dl_metrics_{tag}.csv", index=False)
        print("\nMean over instruments:")
        print(allm.groupby("model")[["accuracy", "mcc", "share_pred_up"]].mean().round(3).to_string())
    print(f"\nDone in {time.time() - t0:.0f}s ({tag}).")


if __name__ == "__main__":
    main()
