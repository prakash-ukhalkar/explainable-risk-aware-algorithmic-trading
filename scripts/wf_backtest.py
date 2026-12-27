"""Backtest the walk-forward predictions and run per-instrument RC / SPA.

Builds, for each instrument, the same kind of daily excess-return matrix as notebook 09
(strategy net of the 0.1% cost minus buy and hold), but from the walk-forward
predictions, with the rule-based baselines restricted to the identical out-of-sample
dates. Everything then sits on one common, genuinely out-of-sample window.

    python scripts/wf_backtest.py --tag stationary
    python scripts/wf_backtest.py --tag original --dl-tag none        # classical ablation

Writes reports/tables/wf_<tag>_per_instrument_rc_spa.csv and
reports/tables/wf_<tag>_family_summary.csv. pooled_rc_spa.py --wf-tag <tag> reuses
build_wf_matrices() for the pooled tests.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import power_analysis_rc_spa as P  # noqa: E402
import wf_common as C  # noqa: E402

BASELINE_DIR = C.BASELINE_DIR


def build_wf_matrices(tag: str = "stationary", dl_tag: str | None = None,
                      verbose: bool = False) -> dict[str, pd.DataFrame]:
    dl_tag = tag if dl_tag is None else dl_tag
    matrices = {}
    for inst in C.INSTRUMENTS:
        ml_path = C.WF_DIR / f"ml_{tag}" / f"{inst}_ml_wf_predictions.csv"
        dl_path = C.WF_DIR / f"dl_{dl_tag}" / f"{inst}_dl_wf_predictions.csv"
        bl_path = BASELINE_DIR / f"{inst}_baseline_signals.csv"
        frames = {}
        if ml_path.exists():
            frames["ml"] = pd.read_csv(ml_path, parse_dates=["Date"])
        if dl_tag != "none" and dl_path.exists():
            frames["dl"] = pd.read_csv(dl_path, parse_dates=["Date"])
        if not frames or not bl_path.exists():
            if verbose:
                print(f"  {inst}: missing inputs, skipped")
            continue
        # common out-of-sample dates = intersection of the walk-forward families
        dates = set.intersection(*[set(f["Date"]) for f in frames.values()])
        bl = pd.read_csv(bl_path, parse_dates=["Date"])
        bl = bl[bl["Date"].isin(dates)]
        frames["baseline"] = bl
        cols = {}
        for src, df in frames.items():
            df = df[df["Date"].isin(dates)].sort_values("Date").reset_index(drop=True)
            for col in P.signal_columns(df, src):
                for mode in ["long_only", "long_short"]:
                    cols[f"{src}:{col}:{mode}"] = P.net_excess(df, col, mode)
        m = pd.concat(cols, axis=1, join="inner").dropna()
        matrices[inst.upper()] = m
        if verbose:
            print(f"  {inst:<11} T={m.shape[0]:>4}  K={m.shape[1]:>3}  "
                  f"{m.index.min().date()} to {m.index.max().date()}")
    return matrices


def sharpe(x: np.ndarray) -> float:
    return float(x.mean() / x.std(ddof=1) * np.sqrt(P.TRADING_DAYS)) if x.std() > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="stationary")
    ap.add_argument("--dl-tag", default=None, help="neural tag; 'none' for classical only")
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--block", type=int, default=10)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    print(f"Building walk-forward candidate matrices (tag={args.tag}) ...")
    mats = build_wf_matrices(args.tag, args.dl_tag, verbose=True)
    if not mats:
        sys.exit("No walk-forward outputs found yet.")

    rows, fam_rows = [], []
    for inst, m in mats.items():
        md = P.deduplicate(m)
        md = md.loc[:, [c for c in md.columns if "BuyHold" not in c and "Best_" not in c]]
        D = md.values
        T, K = D.shape
        W = P.bootstrap_weights(T, args.n_boot, args.block, np.random.default_rng(args.seed))
        p_rc, p_spa = P.rc_spa_p(D.mean(axis=0), W @ D, T)
        b = int(np.argmax(D.mean(axis=0)))
        rows.append({"instrument": inst, "T": T, "K_distinct": K, "best": md.columns[b],
                     "best_mean_bp_per_day": float(D[:, b].mean() * 1e4),
                     "p_rc": p_rc, "p_spa": p_spa})
        for fam in ["baseline", "ml", "dl"]:
            cs = [c for c in md.columns if c.startswith(fam + ":")]
            if cs:
                fam_rows.append({"instrument": inst, "family": fam, "n": len(cs),
                                 "mean_excess_bp": float(md[cs].values.mean() * 1e4),
                                 "mean_ir": float(np.mean([sharpe(md[c].values) for c in cs]))})
    res = pd.DataFrame(rows)
    fam = pd.DataFrame(fam_rows)
    res.to_csv(C.TABLES / f"wf_{args.tag}_per_instrument_rc_spa.csv", index=False)
    fam.to_csv(C.TABLES / f"wf_{args.tag}_family_summary.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_colwidth", 48):
        print("\nPer-instrument RC / corrected SPA (deduplicated candidates)")
        print(res.round(4).to_string(index=False))
        print("\nMean excess return over buy-and-hold by family (bp/day) and mean information ratio")
        print(fam.groupby("family")[["mean_excess_bp", "mean_ir"]].mean().round(3).to_string())
    print(f"\nInstruments significant at 5%: RC {int((res.p_rc < .05).sum())}, "
          f"SPA {int((res.p_spa < .05).sum())} of {len(res)}")


if __name__ == "__main__":
    main()
