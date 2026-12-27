"""Validation-tuned LightGBM for the walk-forward protocol.

In every fold the hyperparameters are chosen by a random search (12 configurations) scored by
log-loss on the LAST 20% of the TRAINING window only (time-ordered, one-row purge), then the
chosen configuration is refit on the whole training window and predicts the test block. No test
information is used for tuning. The tuned model is ONE extra candidate (columns
ML_LightGBM_Tuned_*), so the search does not enlarge the candidate set beyond that one model.

Output: data/processed/wf[_us]/ml_<feature_set>_tuned/<instrument>_ml_wf_predictions.csv
"""
from __future__ import annotations
import argparse, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.metrics import accuracy_score, log_loss, matthews_corrcoef
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wf_common as C

SEED, N_CONFIG, VAL_FRAC = 42, 12, 0.2
SPACE = dict(n_estimators=[100, 200, 400], learning_rate=[0.01, 0.03, 0.05, 0.1], num_leaves=[7, 15, 31],
             min_child_samples=[20, 50, 100], subsample=[0.7, 1.0], colsample_bytree=[0.7, 1.0],
             reg_lambda=[0.0, 1.0, 10.0])


def configs(rng):
    return [{k: v[rng.integers(len(v))] for k, v in SPACE.items()} for _ in range(N_CONFIG)]


def make(cfg):
    from lightgbm import LGBMClassifier
    return LGBMClassifier(class_weight="balanced", subsample_freq=1 if cfg["subsample"] < 1 else 0,
                          random_state=SEED, verbose=-1, n_jobs=1, **cfg)


def run_instrument(name, args, out_dir):
    warnings.filterwarnings("ignore")
    path = out_dir / f"{name}_ml_wf_predictions.csv"
    if path.exists():
        return name, None, 0.0
    t0 = time.time()
    df, cols = C.prepare(name, args.feature_set)
    folds = C.make_folds(len(df), args.init, args.step, args.purge)
    parts, chosen = [], []
    for f in folds:
        C.assert_no_overlap(df, f)
        X = df.loc[:f["train_end"] - 1, cols].values
        y = df.loc[:f["train_end"] - 1, C.TARGET_DIR].values.astype(int)
        cut = int(len(X) * (1 - VAL_FRAC))
        rng = np.random.default_rng(SEED + f["fold"])
        best, best_ll = None, np.inf
        for cfg in configs(rng):
            m = make(cfg).fit(X[:cut - 1], y[:cut - 1])  # one-row purge before the validation slice
            ll = log_loss(y[cut:], np.clip(m.predict_proba(X[cut:])[:, 1], 1e-6, 1 - 1e-6), labels=[0, 1])
            if ll < best_ll: best, best_ll = cfg, ll
        model = make(best).fit(X, y)
        out = C.output_frame(df, f)
        X_te = df.loc[f["test_start"]:f["test_end"] - 1, cols].values
        C.add_model_columns(out, "ML", "LightGBM_Tuned", model.predict_proba(X_te)[:, 1])
        parts.append(out); chosen.append({"instrument": name, "fold": f["fold"], "val_logloss": best_ll, **best})
    res = pd.concat(parts, ignore_index=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    res.to_csv(path, index=False)
    p, y = res["ML_LightGBM_Tuned_Pred_Direction"], res[C.TARGET_DIR].astype(int)
    row = {"instrument": name, "model": "LightGBM_Tuned", "n_test": len(res), "n_folds": len(folds),
           "accuracy": accuracy_score(y, p), "mcc": matthews_corrcoef(y, p), "share_pred_up": float(p.mean())}
    return name, (pd.DataFrame([row]), pd.DataFrame(chosen)), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instruments", nargs="*", default=C.INSTRUMENTS)
    ap.add_argument("--feature-set", default="stationary")
    ap.add_argument("--init", type=int, default=756); ap.add_argument("--step", type=int, default=126)
    ap.add_argument("--purge", type=int, default=1); ap.add_argument("--n-jobs", type=int, default=4)
    args = ap.parse_args()
    out_dir = C.WF_DIR / f"ml_{args.feature_set}_tuned"
    res = Parallel(n_jobs=args.n_jobs)(delayed(run_instrument)(n, args, out_dir) for n in args.instruments)
    got = [r for _, r, _ in res if r is not None]
    for n, r, s in res: print(f"{n:<11} {'skipped' if r is None else f'{s:5.0f}s'}")
    if got:
        m = pd.concat([g[0] for g in got]); c = pd.concat([g[1] for g in got])
        m.to_csv(C.TABLES / f"wf_ml_metrics_{args.feature_set}_tuned.csv", index=False)
        c.to_csv(C.TABLES / f"wf_tuned_gbm_chosen_configs_{args.feature_set}.csv", index=False)
        print(m[["accuracy", "mcc", "share_pred_up"]].mean().round(3).to_string())


if __name__ == "__main__":
    main()
