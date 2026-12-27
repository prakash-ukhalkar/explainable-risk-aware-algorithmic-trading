"""Walk-forward runner for the seven classical classifiers (same models and fixed
hyperparameters as notebook 07; see scripts/wf_common.py for the protocol).

Examples (from the project root):
    python scripts/walkforward_ml.py --instruments nifty_50 --max-folds 1     # timing probe
    python scripts/walkforward_ml.py                                           # full run
    python scripts/walkforward_ml.py --feature-set original                    # ablation
    python scripts/walkforward_ml.py --canary --instruments nifty_50           # leakage canary
    python scripts/walkforward_ml.py --shuffle --instruments nifty_50          # label-shuffle null

Outputs: data/processed/wf/ml_<feature_set>/<instrument>_ml_wf_predictions.csv and
reports/tables/wf_ml_metrics_<tag>.csv. Existing outputs are skipped, so reruns resume.
"""
from __future__ import annotations

import argparse
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, matthews_corrcoef
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wf_common as C  # noqa: E402

SEED = 42


def build_models() -> dict:
    from lightgbm import LGBMClassifier
    from xgboost import XGBClassifier
    return {
        "LogisticRegression": Pipeline([("scaler", StandardScaler()),
                                        ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=SEED))]),
        "RandomForest": RandomForestClassifier(n_estimators=300, max_depth=8, class_weight="balanced", random_state=SEED, n_jobs=1),
        "ExtraTrees": ExtraTreesClassifier(n_estimators=300, max_depth=8, class_weight="balanced", random_state=SEED, n_jobs=1),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=200, learning_rate=0.05, max_depth=4, random_state=SEED),
        "SVM_RBF": Pipeline([("scaler", StandardScaler()),
                             ("clf", SVC(kernel="rbf", probability=True, class_weight="balanced", random_state=SEED))]),
        "XGBoost": XGBClassifier(n_estimators=200, learning_rate=0.05, max_depth=4, eval_metric="logloss",
                                 random_state=SEED, n_jobs=1),
        "LightGBM": LGBMClassifier(n_estimators=200, learning_rate=0.05, random_state=SEED, verbose=-1, n_jobs=1),
    }


def run_instrument(name, args, out_dir: Path):
    warnings.filterwarnings("ignore")
    path = out_dir / f"{name}_ml_wf_predictions.csv"
    if path.exists() and not args.max_folds:
        return name, None, 0.0
    t0 = time.time()
    df, cols = C.prepare(name, args.feature_set)
    if args.canary:  # tomorrow's return as a feature: the pipeline must flag this as leakage
        df["Canary_next_ret"] = df[C.TARGET_RET]
        cols = cols + ["Canary_next_ret"]
    folds = C.make_folds(len(df), args.init, args.step, args.purge)
    if args.max_folds:
        folds = folds[:args.max_folds]
    rng = np.random.default_rng(SEED)
    parts = []
    for f in folds:
        C.assert_no_overlap(df, f)
        X_tr = df.loc[:f["train_end"] - 1, cols].values
        y_tr = df.loc[:f["train_end"] - 1, C.TARGET_DIR].values.astype(int)
        if args.shuffle:
            y_tr = rng.permutation(y_tr)
        X_te = df.loc[f["test_start"]:f["test_end"] - 1, cols].values
        out = C.output_frame(df, f)
        for mname, model in build_models().items():
            model.fit(X_tr, y_tr)
            C.add_model_columns(out, "ML", mname, model.predict_proba(X_te)[:, 1])
        parts.append(out)
    res = pd.concat(parts, ignore_index=True)
    rows = []
    for mname in build_models():
        p = res[f"ML_{mname}_Pred_Direction"]
        y = res[C.TARGET_DIR].astype(int)
        rows.append({"instrument": name, "model": mname, "n_test": len(res),
                     "n_folds": len(folds), "accuracy": accuracy_score(y, p),
                     "mcc": matthews_corrcoef(y, p), "share_pred_up": float(p.mean())})
    if not args.max_folds:
        out_dir.mkdir(parents=True, exist_ok=True)
        res.to_csv(path, index=False)
    return name, pd.DataFrame(rows), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instruments", nargs="*", default=C.INSTRUMENTS)
    ap.add_argument("--feature-set", choices=["stationary", "original"], default="stationary")
    ap.add_argument("--init", type=int, default=756)
    ap.add_argument("--step", type=int, default=126)
    ap.add_argument("--purge", type=int, default=1)
    ap.add_argument("--max-folds", type=int, default=0, help="probe: only the first N folds, nothing saved")
    ap.add_argument("--n-jobs", type=int, default=4)
    ap.add_argument("--canary", action="store_true")
    ap.add_argument("--shuffle", action="store_true")
    args = ap.parse_args()

    tag = args.feature_set + ("_canary" if args.canary else "") + ("_shuffle" if args.shuffle else "")
    out_dir = C.WF_DIR / f"ml_{tag}"
    t0 = time.time()
    results = Parallel(n_jobs=args.n_jobs)(delayed(run_instrument)(n, args, out_dir) for n in args.instruments)
    metrics = [m for _, m, _ in results if m is not None]
    for n, m, secs in results:
        print(f"{n:<11} {'skipped (exists)' if m is None else f'{secs:6.0f}s'}")
    if metrics:
        allm = pd.concat(metrics, ignore_index=True)
        if not args.max_folds:
            (C.TABLES).mkdir(parents=True, exist_ok=True)
            allm.to_csv(C.TABLES / f"wf_ml_metrics_{tag}.csv", index=False)
        print("\nMean over instruments:")
        print(allm.groupby("model")[["accuracy", "mcc", "share_pred_up"]].mean().round(3).to_string())
    print(f"\nDone in {time.time() - t0:.0f}s ({tag}).")


if __name__ == "__main__":
    main()
