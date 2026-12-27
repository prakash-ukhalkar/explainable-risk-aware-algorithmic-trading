"""Power analysis for White's Reality Check / Hansen's SPA on the project's candidate sets.

Question answered: given the real candidate matrix (about 72 strategies per instrument,
about 452 common-period days), how large a true daily excess return would the RC/SPA
tests have detected? A null result is only informative if the answer is "small".

Design
------
1. Rebuild each instrument's T x K daily excess-return matrix exactly as notebook 09
   does (same signals, modes, cost, common period) and check it against the saved
   reports/tables/reality_check_spa_test.csv.
2. Impose the null by demeaning every column. This keeps the real volatility,
   autocorrelation and cross-strategy correlation but removes all skill.
3. Inject a known skill `delta` (bp/day) into one randomly chosen candidate, run
   RC and SPA, and record the rejection rate at 5% over many replications.
   delta = 0 doubles as a size check (rejection rate should be near 5%).
4. Repeat at longer sample lengths (block-resampled from the demeaned data) to show
   how much a longer walk-forward test window would help.

Speed: the stationary bootstrap is applied as a weight matrix W (n_boot x T), so
boot_means = W @ D. Adding delta to one column shifts that column of boot_means by
delta, so every delta reuses one matrix product per replication.

Usage (from the project root):
    python scripts/power_analysis_rc_spa.py                 # full run
    python scripts/power_analysis_rc_spa.py --quick         # smoke test
Needs numpy and pandas only (matplotlib optional, for the figure).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
import os as _os
_U = _os.environ.get("WF_UNIVERSE", "india")
TABLES = ROOT / "reports" / "tables" / ("" if _U == "india" else _U)
FIGURES = ROOT / "reports" / "figures" / ("" if _U == "india" else _U)

TOTAL_TRADE_COST = 0.001  # matches notebook 09 (0.05% fee + 0.05% slippage)
TRADING_DAYS = 252
EXCLUDE_TERMS = ["Timestamp", "Prob", "Direction", "Target", "Return",
                 "Cumulative", "Cost", "Position", "Trades"]


# --------------------------------------------------------------------------- #
# Step 1: rebuild the candidate matrices (mirrors notebook 09)
# --------------------------------------------------------------------------- #
def instrument_name(filename: str) -> str:
    f = filename.upper()
    for key in ["NIFTY_50", "BANK_NIFTY", "AXIS_BANK", "HDFC_BANK", "ICICI_BANK",
                "KOTAK_BANK", "SENSEX", "RELIANCE", "TCS", "INFOSYS", "SBI"]:
        if key in f:
            return key
    return filename.split("_")[0].upper()


def load_source(folder: str, suffix: str) -> dict[str, pd.DataFrame]:
    out = {}
    for f in sorted((DATA / folder).glob(f"*_{suffix}.csv")):
        if "combined" in f.name:
            continue
        out[instrument_name(f.name)] = pd.read_csv(f, parse_dates=["Date"])
    return out


def signal_columns(df: pd.DataFrame, source: str) -> list[str]:
    cols = df.columns.tolist()
    if source == "baseline":
        sel = [c for c in cols if c.startswith("Signal_")]
    elif source == "ml":
        sel = [c for c in cols if c.endswith("_Signal_LongOnly")
               or c.endswith("_Signal_LongShort") or "Best_ML_Signal" in c]
    else:
        sel = [c for c in cols if c.endswith("_Signal_LongOnly")
               or c.endswith("_Signal_LongShort") or "Best_DL_Signal" in c]
    return sorted({c for c in sel if not any(t in c for t in EXCLUDE_TERMS)})


def standardize(series: pd.Series, mode: str) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce").fillna(0)
    if mode == "long_only":
        return (s > 0.5).astype(int)
    return s.map(lambda x: 1 if x > 0.5 else (-1 if x < -0.5 else 0)).clip(-1, 1)


def net_excess(df: pd.DataFrame, col: str, mode: str) -> pd.Series:
    """Strategy_Return_Net - Target_Return_1D, as in notebook 09 section 11a."""
    df = df.sort_values("Date").reset_index(drop=True)
    pos = standardize(df[col], mode)
    r = df["Target_Return_1D"].fillna(0)
    trades = pos.diff().abs().fillna(0)
    trades.iloc[0] = abs(pos.iloc[0])
    net = pos * r - trades * TOTAL_TRADE_COST
    return pd.Series((net - df["Target_Return_1D"]).values, index=df["Date"].values)


def build_matrices() -> dict[str, pd.DataFrame]:
    sources = {"baseline": load_source("baselines", "baseline_signals"),
               "ml": load_source("ml_predictions", "ml_predictions"),
               "dl": load_source("dl_predictions", "dl_predictions")}
    instruments = sorted(set().union(*[set(d) for d in sources.values()]))
    matrices = {}
    for inst in instruments:
        present = [s for s in sources if inst in sources[s]]
        if len(present) < 2:
            continue
        start = max(sources[s][inst]["Date"].min() for s in present)
        end = min(sources[s][inst]["Date"].max() for s in present)
        if start >= end:
            continue
        cols = {}
        for s in present:
            df = sources[s][inst]
            df = df[(df["Date"] >= start) & (df["Date"] <= end)].reset_index(drop=True)
            if len(df) < 5:
                continue
            for col in signal_columns(df, s):
                for mode in ["long_only", "long_short"]:
                    cols[f"{s}:{col}:{mode}"] = net_excess(df, col, mode)
        if len(cols) >= 2:
            m = pd.concat(cols, axis=1, join="inner").dropna()
            if m.shape[0] >= 60:
                matrices[inst] = m
    return matrices


def deduplicate(m: pd.DataFrame, min_sd: float = 1e-3) -> pd.DataFrame:
    """Drop near-constant columns (Buy-and-Hold excess is only the day-one cost) and
    exact duplicates (e.g. Voting vs Voting_Raw, repeated DL 'best' signals)."""
    m = m.loc[:, m.std() >= min_sd]
    keep, seen = [], set()
    for c in m.columns:
        key = np.round(m[c].values, 12).tobytes()
        if key not in seen:
            seen.add(key)
            keep.append(c)
    return m[keep]


# --------------------------------------------------------------------------- #
# Step 2: RC / SPA from bootstrap means
# --------------------------------------------------------------------------- #
def bootstrap_weights(T: int, n_boot: int, mean_block: int, rng) -> np.ndarray:
    """Stationary bootstrap as an (n_boot, T) weight matrix whose rows sum to 1."""
    p = 1.0 / mean_block
    restart = rng.integers(0, T, size=(n_boot, T))
    cont = rng.random((n_boot, T)) >= p
    idx = np.empty((n_boot, T), dtype=np.int64)
    idx[:, 0] = restart[:, 0]
    for i in range(1, T):
        idx[:, i] = np.where(cont[:, i], (idx[:, i - 1] + 1) % T, restart[:, i])
    W = np.zeros((n_boot, T))
    rows = np.repeat(np.arange(n_boot), T)
    np.add.at(W, (rows, idx.ravel()), 1.0)
    return W / T


def rc_spa_p(dbar: np.ndarray, boot_means: np.ndarray, T: int,
             notebook_variant: bool = False) -> tuple[float, float]:
    """White RC and Hansen SPA p-values from bootstrap means.

    notebook_variant=True reproduces notebook 09 exactly. Its recentering keeps a
    candidate's own mean when it is NOT substantially negative, which is the reverse
    of Hansen (2005). The correct (default) rule keeps the own mean only for candidates
    whose studentized mean is below -sqrt(2 log log T); every other candidate is
    centred at zero under the null. The statistic is also floored at zero, as in Hansen.
    """
    std_k = np.sqrt(np.maximum(boot_means.var(axis=0, ddof=1) * T, 1e-12))
    t_rc = np.sqrt(T) * dbar.max()
    rc_boot = np.sqrt(T) * (boot_means - dbar[None, :])
    p_rc = float(np.mean(rc_boot.max(axis=1) >= t_rc))

    z = np.sqrt(T) * dbar / std_k
    cut = np.sqrt(2.0 * np.log(np.log(max(T, 3))))
    if notebook_variant:
        recenter = dbar * (dbar >= -(std_k / np.sqrt(T)) * cut)
        t_spa = z.max()
        spa_boot = np.sqrt(T) * (boot_means - dbar[None, :] + recenter[None, :]) / std_k[None, :]
        p_spa = float(np.mean(spa_boot.max(axis=1) >= t_spa))
    else:
        g = dbar * (z <= -cut)
        t_spa = max(z.max(), 0.0)
        spa_boot = np.sqrt(T) * (boot_means - dbar[None, :] + g[None, :]) / std_k[None, :]
        p_spa = float(np.mean(np.maximum(spa_boot.max(axis=1), 0.0) >= t_spa))
    return p_rc, p_spa


# --------------------------------------------------------------------------- #
# Step 3: reproduction check against the saved results
# --------------------------------------------------------------------------- #
def reproduction_check(matrices, n_boot, block, seed) -> pd.DataFrame:
    saved_path = TABLES / "reality_check_spa_test.csv"
    saved = pd.read_csv(saved_path).set_index("instrument") if saved_path.exists() else None
    rows = []
    for inst, m in matrices.items():
        D = m.values
        T, K = D.shape
        rng = np.random.default_rng(seed)
        W = bootstrap_weights(T, n_boot, block, rng)
        bm = W @ D
        p_rc, p_spa_nb = rc_spa_p(D.mean(axis=0), bm, T, notebook_variant=True)
        _, p_spa_ok = rc_spa_p(D.mean(axis=0), bm, T)
        row = {"instrument": inst, "T": T, "K": K,
               "best_mean_daily_excess": float(D.mean(axis=0).max()),
               "p_rc_rebuilt": p_rc, "p_spa_rebuilt_notebook": p_spa_nb,
               "p_spa_corrected": p_spa_ok}
        if saved is not None and inst in saved.index:
            s = saved.loc[inst]
            row.update({"T_saved": int(s["n_days"]), "K_saved": int(s["n_strategies_tested"]),
                        "best_saved": float(s["best_mean_daily_excess_return"]),
                        "p_rc_saved": float(s["p_value_white_rc"]),
                        "p_spa_saved": float(s["p_value_hansen_spa"])})
        rows.append(row)
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Step 4: power simulation
# --------------------------------------------------------------------------- #
def block_resample(D: np.ndarray, T_new: int, mean_block: int, rng) -> np.ndarray:
    T = D.shape[0]
    p = 1.0 / mean_block
    idx = np.empty(T_new, dtype=np.int64)
    idx[0] = rng.integers(0, T)
    restart = rng.integers(0, T, size=T_new)
    cont = rng.random(T_new) >= p
    for i in range(1, T_new):
        idx[i] = (idx[i - 1] + 1) % T if cont[i] else restart[i]
    return D[idx]


def power_for_instrument(m: pd.DataFrame, lengths, deltas_bp, reps, n_boot, block, alpha, rng):
    D0 = m.values - m.values.mean(axis=0, keepdims=True)  # impose the null
    T0, K = D0.shape
    out = []
    for T in lengths:
        T = T0 if T is None else int(T)
        W = bootstrap_weights(T, n_boot, block, rng)
        hits_rc = np.zeros(len(deltas_bp))
        hits_spa = np.zeros(len(deltas_bp))
        for _ in range(reps):
            # Always resample: the population mean is exactly zero (null), but each
            # replication's sample means carry realistic sampling noise.
            D = block_resample(D0, T, block, rng)
            k = int(rng.integers(0, K))   # candidate that receives the true edge
            base_dbar = D.mean(axis=0)
            base_boot = W @ D
            for j, bp in enumerate(deltas_bp):
                delta = bp / 1e4
                dbar = base_dbar.copy()
                bm = base_boot.copy()
                dbar[k] += delta           # a true, constant daily edge for candidate k
                bm[:, k] += delta          # rows of W sum to 1, so the shift is exact
                p_rc, p_spa = rc_spa_p(dbar, bm, T)
                hits_rc[j] += p_rc < alpha
                hits_spa[j] += p_spa < alpha
        sd = float(np.median(D0.std(axis=0, ddof=1)))
        for j, bp in enumerate(deltas_bp):
            out.append({"T": T, "K": K, "delta_bp_per_day": bp,
                        "power_rc": hits_rc[j] / reps, "power_spa": hits_spa[j] / reps,
                        "median_daily_sd": sd,
                        # annualised excess return and information-ratio equivalent of delta
                        "delta_annual_pct": bp / 1e4 * TRADING_DAYS * 100,
                        "delta_info_ratio": (bp / 1e4) / sd * np.sqrt(TRADING_DAYS)})
    return pd.DataFrame(out)


def minimum_detectable_effect(df: pd.DataFrame, col: str, target=0.8) -> float:
    """Smallest delta (bp/day) with power >= target, linearly interpolated; NaN if none."""
    d = df.sort_values("delta_bp_per_day")
    x, y = d["delta_bp_per_day"].values, d[col].values
    if y.max() < target:
        return float("nan")
    i = int(np.argmax(y >= target))
    if i == 0:
        return float(x[0])
    return float(x[i - 1] + (target - y[i - 1]) * (x[i] - x[i - 1]) / (y[i] - y[i - 1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--block", type=int, default=10)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--lengths", type=int, nargs="*", default=[1000, 2000],
                    help="extra sample lengths in days (the native length is always run)")
    ap.add_argument("--deltas", type=float, nargs="*",
                    default=[0, 1, 2, 3, 5, 7.5, 10, 15, 20],
                    help="injected true edge in basis points per day")
    ap.add_argument("--quick", action="store_true", help="smoke test: few reps, 2 instruments")
    args = ap.parse_args()
    if args.quick:
        args.reps, args.n_boot, args.lengths = 20, 300, []

    TABLES.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print("Rebuilding candidate matrices from data/processed ...")
    matrices = build_matrices()
    if not matrices:
        sys.exit("No candidate matrices could be built; check data/processed.")
    if args.quick:
        matrices = dict(list(matrices.items())[:2])
    for inst, m in matrices.items():
        print(f"  {inst:<11} T={m.shape[0]:>4}  K={m.shape[1]:>3}")

    print("\nReproduction check vs saved reality_check_spa_test.csv")
    chk = reproduction_check(matrices, 2000, args.block, args.seed)
    chk.to_csv(TABLES / "power_analysis_reproduction_check.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(chk.round(4).to_string(index=False))
    print("p_rc_rebuilt and p_spa_rebuilt_notebook should match the saved p-values; "
          "p_spa_corrected uses Hansen's actual recentering rule.\n")

    rng = np.random.default_rng(args.seed)
    lengths = [None] + list(args.lengths)
    variants = {"published": matrices,
                "deduplicated": {i: deduplicate(m) for i, m in matrices.items()}}
    print("Effective candidates per instrument (published -> deduplicated): "
          + ", ".join(f"{i} {matrices[i].shape[1]}->{variants['deduplicated'][i].shape[1]}"
                      for i in matrices))
    frames = []
    for vname, mats in variants.items():
        for inst, m in mats.items():
            print(f"Power simulation [{vname}]: {inst} K={m.shape[1]} ({args.reps} reps x "
                  f"{len(args.deltas)} deltas x {len(lengths)} lengths)")
            r = power_for_instrument(m, lengths, args.deltas, args.reps, args.n_boot,
                                     args.block, args.alpha, rng)
            r.insert(0, "instrument", inst)
            r.insert(0, "candidate_set", vname)
            frames.append(r)
    res = pd.concat(frames, ignore_index=True)
    res.to_csv(TABLES / "power_analysis_rc_spa.csv", index=False)

    # Pooled summary across instruments, per candidate set and sample length
    summ = []
    for (vname, T), g in res.groupby(["candidate_set", "T"]):
        avg = g.groupby("delta_bp_per_day")[["power_rc", "power_spa"]].mean().reset_index()
        sd = g["median_daily_sd"].median()
        z = avg[avg.delta_bp_per_day == 0]
        row = {"candidate_set": vname, "T": T, "median_K": float(g["K"].median()),
               "size_rc_at_delta0": float(z["power_rc"].iloc[0]) if len(z) else np.nan,
               "size_spa_at_delta0": float(z["power_spa"].iloc[0]) if len(z) else np.nan}
        for lab, col in [("rc", "power_rc"), ("spa", "power_spa")]:
            mde = minimum_detectable_effect(avg, col)
            row[f"mde80_{lab}_bp_per_day"] = mde
            row[f"mde80_{lab}_annual_pct"] = mde / 1e4 * TRADING_DAYS * 100
            row[f"mde80_{lab}_info_ratio"] = mde / 1e4 / sd * np.sqrt(TRADING_DAYS)
        summ.append(row)
    summ = pd.DataFrame(summ)
    summ.to_csv(TABLES / "power_analysis_summary.csv", index=False)

    obs = chk["best_mean_daily_excess"].describe()
    print("\n=== Pooled power summary (80% power, 5% level) ===")
    print(summ.round(4).to_string(index=False))
    print(f"\nObserved best-candidate mean daily excess across instruments: "
          f"median {chk['best_mean_daily_excess'].median() * 1e4:.1f} bp, "
          f"max {chk['best_mean_daily_excess'].max() * 1e4:.1f} bp  (1 bp/day = 2.52% a year)")
    print("Reading it: if the MDE at the native length is larger than a plausible true edge "
          "(a few bp/day), the paper's null is a power failure, not evidence of no skill.")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        FIGURES.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(7, 4.5))
        for (vname, T), g in res.groupby(["candidate_set", "T"]):
            a = g.groupby("delta_bp_per_day")["power_spa"].mean()
            ax.plot(a.index, a.values, marker="o", ls="-" if vname == "deduplicated" else "--",
                    label=f"{vname}, T = {T}")
        ax.axhline(0.8, ls="--", c="grey", lw=1)
        ax.axhline(args.alpha, ls=":", c="grey", lw=1)
        ax.set_xlabel("Injected true edge (basis points per day)")
        ax.set_ylabel("Power of Hansen SPA test (5% level)")
        ax.set_title("Power of RC/SPA on the real candidate sets (mean over instruments)")
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(FIGURES / "power_analysis_rc_spa.png", dpi=150)
        print("Figure saved to reports/figures/power_analysis_rc_spa.png")
    except Exception as e:  # matplotlib is optional
        print(f"(figure skipped: {e})")

    print(f"\nDone in {time.time() - t0:.0f}s. Tables in reports/tables/power_analysis_*.csv")


if __name__ == "__main__":
    main()
