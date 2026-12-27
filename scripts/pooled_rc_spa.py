"""Pooled White Reality Check / Hansen SPA tests across the eleven instruments.

Builds on scripts/power_analysis_rc_spa.py (imports its matrix builder, bootstrap and
corrected SPA). Nothing here changes notebooks or existing tables.

Tests (all on the canonical strategy set; Buy-and-Hold, Best_* columns, redundant
"long-only signal run in long-short mode" columns and exact duplicates are removed):

  A  Universal strategy   Equal-weight basket of the 11 instruments' daily excess return
                          (strategy minus buy and hold) for each strategy. Does any
                          strategy beat buy and hold across the market?
  B1 Neural vs classical  Neural candidates measured against the average of the classical
                          ML strategies on the same instrument, then basketed.
  B2 Classical vs neural  The reverse direction.
  C  Fully pooled search  All instrument x strategy columns in one candidate set
                          (conservative bound; large search penalty).

Power: a known edge `delta` (bp/day) is injected into one random strategy under two
alternatives and rejection rates are recorded at the native length and longer lengths:
  market    the same edge on all instruments (pooling should help)
  single    the edge on one instrument only (pooling dilutes it to delta / n_instruments)
The null panel is block-resampled from the demeaned real panel, so cross-instrument
correlation and autocorrelation are preserved.

Usage (project root, a Python with numpy and pandas):
    python scripts/pooled_rc_spa.py            # full run
    python scripts/pooled_rc_spa.py --quick    # smoke test
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import power_analysis_rc_spa as P  # noqa: E402

TABLES, FIGURES, TRADING_DAYS = P.TABLES, P.FIGURES, P.TRADING_DAYS


# --------------------------------------------------------------------------- #
# Canonical panel
# --------------------------------------------------------------------------- #
def is_canonical(name: str) -> bool:
    src, col, mode = name.split(":")
    if "Best_" in col or "BuyHold" in col:
        return False
    if src in ("ml", "dl"):  # keep each model only in its native exposure mode
        return ((col.endswith("_Signal_LongOnly") and mode == "long_only")
                or (col.endswith("_Signal_LongShort") and mode == "long_short"))
    return True


def build_panel(matrices: dict[str, pd.DataFrame]):
    """Return (panel T x I x K, instruments, keys, dates, degenerate mask I x K).

    A degenerate cell is an (instrument, strategy) pair whose daily excess return is
    almost constant: the model emitted a constant signal and is a buy-and-hold clone
    there. Such cells stay in the baskets (they honestly contribute about zero) and are
    excluded only from the instrument-level test C, where a studentised constant
    column is meaningless.
    """
    insts = sorted(matrices)
    keysets = [{c for c in matrices[i].columns if is_canonical(c)} for i in insts]
    keys = sorted(set.intersection(*keysets))
    dates = sorted(set.intersection(*[set(matrices[i].index) for i in insts]))
    arr = np.stack([matrices[i].loc[dates, keys].values for i in insts], axis=1)  # T,I,K
    # drop near-constant keys and exact duplicates (judged on the equal-weight basket)
    basket = arr.mean(axis=1)
    keep, seen = [], set()
    for k in range(len(keys)):
        if basket[:, k].std() < 1e-3:  # strategy is a buy-and-hold clone everywhere
            continue
        sig = np.round(basket[:, k], 12).tobytes()
        if sig in seen:
            continue
        seen.add(sig)
        keep.append(k)
    arr = arr[:, :, keep]
    degenerate = arr.std(axis=0) < 1e-3  # (I, K)
    return arr, insts, [keys[k] for k in keep], pd.DatetimeIndex(dates), degenerate


def family(key: str) -> str:
    return key.split(":")[0]


# --------------------------------------------------------------------------- #
# Test definitions: panel (T, I, K) -> test matrix (T, Kt), plus injection vectors
# --------------------------------------------------------------------------- #
def make_tests(keys: list[str], n_inst: int, degenerate: np.ndarray):
    fam = np.array([family(k) for k in keys])
    ml, dl = np.where(fam == "ml")[0], np.where(fam == "dl")[0]
    K = len(keys)

    def test_A(Dp):
        return Dp.mean(axis=1)

    mode = np.array([k.rsplit(":", 1)[-1] for k in keys])

    def _matched(Dp, cand, bench_pool):
        """Candidate minus the mean of the OTHER family restricted to the same mode."""
        cols = []
        for k in cand:
            pool = [j for j in bench_pool if mode[j] == mode[k]]
            cols.append(Dp[:, :, k] - Dp[:, :, pool].mean(axis=2))
        return np.stack(cols, axis=2).mean(axis=1)

    def test_B1(Dp):  # neural minus mode-matched classical benchmark, basketed over instruments
        return _matched(Dp, dl, ml)

    def test_B2(Dp):
        return _matched(Dp, ml, dl)

    valid = np.where(~degenerate.reshape(-1))[0]          # flat (inst*K + k) positions kept
    pos_of = {int(f): j for j, f in enumerate(valid)}      # flat position -> column in test C
    cols_of = [[pos_of[i * K + k] for i in range(n_inst) if (i * K + k) in pos_of]
               for k in range(K)]

    def test_C(Dp):
        return Dp.reshape(Dp.shape[0], -1)[:, valid]

    # (maker, candidate indices into K that can be skilled, width of the test matrix)
    tests = {"A_universal": (test_A, np.arange(K), K),
             "B1_neural_vs_classical": (test_B1, dl, len(dl)),
             "B2_classical_vs_neural": (test_B2, ml, len(ml)),
             "C_fully_pooled": (test_C, np.arange(K), len(valid))}

    def unit(name: str, alt: str, k_pos: int, i0: int) -> np.ndarray:
        """Additive vector (per unit delta) for skilled candidate number k_pos."""
        _, cand, width = tests[name]
        v = np.zeros(width)
        if name == "C_fully_pooled":
            cols = cols_of[int(cand[k_pos])]
            if alt == "market":
                v[cols] = 1.0
            else:
                v[cols[i0 % len(cols)]] = 1.0
        else:
            v[k_pos] = 1.0 if alt == "market" else 1.0 / n_inst
        return v

    return tests, unit


# --------------------------------------------------------------------------- #
# Real-data tests
# --------------------------------------------------------------------------- #
def real_tests(arr, keys, insts, valid_flat, tests, n_boot, block, seed):
    rows = []
    T = arr.shape[0]
    W = P.bootstrap_weights(T, n_boot, block, np.random.default_rng(seed))
    for name, (maker, cand, _) in tests.items():
        X = maker(arr)
        dbar = X.mean(axis=0)
        p_rc, p_spa = P.rc_spa_p(dbar, W @ X, T)
        b = int(np.argmax(dbar))
        if name == "C_fully_pooled":
            flat = int(valid_flat[b])
            label = f"{insts[flat // len(keys)]}:{keys[flat % len(keys)]}"
        else:
            label = keys[int(cand[b])]
        rows.append({"test": name, "T": T, "n_candidates": X.shape[1],
                     "best_candidate": label, "best_mean_bp_per_day": float(dbar[b] * 1e4),
                     "p_rc": p_rc, "p_spa": p_spa})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Power simulation
# --------------------------------------------------------------------------- #
def power_sim(arr, keys, tests, unit, lengths, deltas, reps, n_boot, block, alpha, rng):
    T0, I, K = arr.shape
    D0 = arr.reshape(T0, I * K)
    D0 = D0 - D0.mean(axis=0, keepdims=True)  # impose the null, keep dependence
    out = []
    for L in lengths:
        T = T0 if L is None else int(L)
        W = P.bootstrap_weights(T, n_boot, block, rng)
        hits = {(n, a): np.zeros((len(deltas), 2)) for n in tests for a in ("market", "single")}
        for _ in range(reps):
            Dp = P.block_resample(D0, T, block, rng).reshape(T, I, K)
            i0 = int(rng.integers(0, I))
            kpos = {n: int(rng.integers(0, len(tests[n][1]))) for n in tests}
            for n, (maker, _, _) in tests.items():
                X = maker(Dp)
                base_d, base_b = X.mean(axis=0), W @ X
                for a in ("market", "single"):
                    u = unit(n, a, kpos[n], i0)
                    for j, bp in enumerate(deltas):
                        d = bp / 1e4
                        p_rc, p_spa = P.rc_spa_p(base_d + d * u, base_b + d * u[None, :], T)
                        hits[(n, a)][j, 0] += p_rc < alpha
                        hits[(n, a)][j, 1] += p_spa < alpha
        for n, (maker, _, _) in tests.items():
            sd = float(np.median(maker(Dp).std(axis=0, ddof=1)))
            for a in ("market", "single"):
                for j, bp in enumerate(deltas):
                    out.append({"test": n, "alternative": a, "T": T,
                                "n_candidates": tests[n][2], "delta_bp_per_day": bp,
                                "power_rc": hits[(n, a)][j, 0] / reps,
                                "power_spa": hits[(n, a)][j, 1] / reps,
                                "median_daily_sd": sd})
    return pd.DataFrame(out)


def summarise(res: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (n, a, T), g in res.groupby(["test", "alternative", "T"]):
        sd = g["median_daily_sd"].iloc[0]
        z = g[g.delta_bp_per_day == 0]
        row = {"test": n, "alternative": a, "T": T, "n_candidates": int(g["n_candidates"].iloc[0]),
               "size_rc": float(z["power_rc"].iloc[0]) if len(z) else np.nan,
               "size_spa": float(z["power_spa"].iloc[0]) if len(z) else np.nan}
        for lab, col in [("rc", "power_rc"), ("spa", "power_spa")]:
            mde = P.minimum_detectable_effect(g, col)
            row[f"mde80_{lab}_bp"] = mde
            row[f"mde80_{lab}_annual_pct"] = mde / 1e4 * TRADING_DAYS * 100
            row[f"mde80_{lab}_info_ratio"] = mde / 1e4 / sd * np.sqrt(TRADING_DAYS)
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=150)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--block", type=int, default=10)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--lengths", type=int, nargs="*", default=[1000, 2000])
    ap.add_argument("--deltas", type=float, nargs="*",
                    default=[0, 1, 2, 3, 5, 7.5, 10, 15, 20])
    ap.add_argument("--wf-tag", default=None,
                    help="use the walk-forward panel (e.g. stationary) instead of the 452-day test split")
    ap.add_argument("--wf-dl-tag", default=None)
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    if args.quick:
        args.reps, args.n_boot, args.lengths, args.deltas = 15, 300, [], [0, 5, 10, 20]

    t0 = time.time()
    TABLES.mkdir(parents=True, exist_ok=True)
    print("Building the canonical panel ...")
    sfx = f"_wf_{args.wf_tag}" if args.wf_tag else ""
    if args.wf_tag:
        import wf_backtest as WB
        mats = WB.build_wf_matrices(args.wf_tag, args.wf_dl_tag)
    else:
        mats = P.build_matrices()
    arr, insts, keys, dates, degenerate = build_panel(mats)
    T, I, K = arr.shape
    valid_flat = np.where(~degenerate.reshape(-1))[0]
    dg = [(insts[i], keys[k]) for i, k in zip(*np.where(degenerate))]
    pd.DataFrame(dg, columns=["instrument", "strategy"]).to_csv(
        TABLES / f"pooled_degenerate_cells{sfx}.csv", index=False)
    print(f"  {len(dg)} of {I * K} instrument-strategy cells are constant-signal "
          f"(buy-and-hold clones); by family: "
          f"{pd.Series([family(k) for _, k in dg]).value_counts().to_dict()}")
    fam = pd.Series([family(k) for k in keys]).value_counts().to_dict()
    print(f"  {I} instruments, {K} canonical strategies {fam}, {T} common days "
          f"({dates.min().date()} to {dates.max().date()})")
    pd.DataFrame({"key": keys, "family": [family(k) for k in keys]}).to_csv(
        TABLES / f"pooled_candidate_keys{sfx}.csv", index=False)

    tests, unit = make_tests(keys, I, degenerate)
    print("\nReal-data results (corrected SPA, 2000 bootstrap draws)")
    real = real_tests(arr, keys, insts, valid_flat, tests, 2000, args.block, args.seed)
    real.to_csv(TABLES / f"pooled_rc_spa_results{sfx}.csv", index=False)
    print(real.round(4).to_string(index=False))

    rng = np.random.default_rng(args.seed)
    lengths = [None] + list(args.lengths)
    print(f"\nPower simulation: {args.reps} reps x {len(args.deltas)} deltas x "
          f"{len(lengths)} lengths x 4 tests x 2 alternatives")
    res = power_sim(arr, keys, tests, unit, lengths, args.deltas, args.reps,
                    args.n_boot, args.block, args.alpha, rng)
    res.to_csv(TABLES / f"pooled_power_analysis{sfx}.csv", index=False)
    summ = summarise(res)
    summ.to_csv(TABLES / f"pooled_power_summary{sfx}.csv", index=False)

    print("\n=== Minimum detectable effect at 80% power, 5% level (bp/day; 1 bp/day = 2.52%/yr) ===")
    show = summ[["test", "alternative", "T", "n_candidates", "size_rc", "size_spa",
                 "mde80_rc_bp", "mde80_spa_bp", "mde80_spa_info_ratio"]]
    print(show.round(3).to_string(index=False))
    ref = TABLES / "power_analysis_summary.csv"
    if ref.exists():
        r = pd.read_csv(ref)
        r = r[r.candidate_set == "deduplicated"][["T", "mde80_rc_bp_per_day", "mde80_spa_bp_per_day"]]
        print("\nReference: per-instrument tests (deduplicated set)")
        print(r.round(2).to_string(index=False))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
        T_native = res["T"].min()
        for ax, alt in zip(axes, ["market", "single"]):
            for n, g in res[(res.alternative == alt) & (res["T"] == T_native)].groupby("test"):
                ax.plot(g.delta_bp_per_day, g.power_spa, marker="o", label=n)
            ax.axhline(0.8, ls="--", c="grey", lw=1)
            ax.axhline(args.alpha, ls=":", c="grey", lw=1)
            ax.set_title(f"{alt}-wide edge" if alt == "market" else "single-instrument edge")
            ax.set_xlabel("True edge (bp/day)")
        axes[0].set_ylabel(f"SPA power (T = {T_native} days)")
        axes[0].legend(fontsize=7)
        fig.tight_layout()
        FIGURES.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURES / f"pooled_power{sfx}.png", dpi=150)
        print("\nFigure saved to reports/figures/pooled_power.png")
    except Exception as e:
        print(f"(figure skipped: {e})")
    print(f"\nDone in {time.time() - t0:.0f}s.")


if __name__ == "__main__":
    main()
