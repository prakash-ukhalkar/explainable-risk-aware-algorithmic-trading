"""Insert the White's Reality Check / Hansen's SPA overfitting-control section
into Notebook 09, immediately after the existing Wilcoxon/bootstrap section.

Run once: python tools/insert_reality_check_section.py
"""
import json
import uuid
from pathlib import Path

NB_PATH = Path("notebooks/09_trading_strategy_backtest.ipynb")

MD_SOURCE = """## 11a. Backtest Overfitting Control: White's Reality Check and Hansen's SPA Test

**Q1-Journal Requirement.** This study evaluates 792 strategy-mode combinations (roughly 72 per instrument across baseline, ML, and DL families). Selecting the single best-performing strategy out of that many candidates without correction inflates the apparent outperformance through pure data-snooping / multiple-testing bias (Bailey et al., 2014, cited in this paper's own reference list). This section directly addresses that gap by applying:

1. **White's Reality Check (RC)** (White, 2000, *Econometrica*) — tests whether the best strategy's mean daily excess return over buy-and-hold is significantly positive once the search over *all* candidate strategies for that instrument is accounted for.
2. **Hansen's Superior Predictive Ability (SPA) test** (Hansen, 2005, *J. Business & Economic Statistics*) — a studentized, power-corrected refinement of White's RC that down-weights strategies with clearly negative mean performance so that a few poor benchmarks do not artificially inflate the test's null distribution.

Both tests are implemented via a **stationary bootstrap** (Politis & Romano, 1994) with mean block length 10 trading days, applied to the per-instrument matrix of daily excess returns (net strategy return − buy-and-hold return) computed over the **common evaluation period**. For each instrument, the null hypothesis is: *no strategy in the candidate set genuinely outperforms buy-and-hold; the best observed strategy's outperformance is attributable to search bias.* Rejecting the null (p < 0.05) indicates the best strategy's outperformance survives correction for testing many candidates simultaneously.

Outputs are saved to `reports/tables/reality_check_spa_test.csv` (per instrument) and `reports/tables/reality_check_spa_summary.csv` (aggregate), and are forwarded to Notebook 10 for inclusion in the final paper tables. This directly resolves the limitation noted in earlier drafts that no formal backtest-overfitting test was applied despite the large number of strategy-mode combinations evaluated."""

CODE_SOURCE = '''# -- White's Reality Check (White, 2000) and Hansen's SPA Test (Hansen, 2005) --
# Stationary bootstrap (Politis & Romano, 1994) applied to per-instrument daily
# excess returns (Strategy_Return_Net - Target_Return_1D) over the common period.

def stationary_bootstrap_indices(n, n_boot, mean_block_len=10, seed=42):
    """Vectorized stationary bootstrap index generator.
    Returns an (n_boot, n) array of resampled time indices into a length-n series.
    """
    rng = np.random.default_rng(seed)
    p = 1.0 / mean_block_len
    restart_points = rng.integers(0, n, size=(n_boot, n))
    continue_block = rng.random((n_boot, n)) >= p  # True -> extend current block by +1

    idx = np.empty((n_boot, n), dtype=np.int64)
    idx[:, 0] = restart_points[:, 0]
    for i in range(1, n):
        idx[:, i] = np.where(continue_block[:, i], (idx[:, i - 1] + 1) % n, restart_points[:, i])
    return idx


def reality_check_and_spa(D, n_boot=2000, mean_block_len=10, seed=42):
    """White's RC and Hansen's SPA consistent p-values for a T x K matrix of
    daily excess returns (columns = candidate strategies vs. a common benchmark).
    """
    T, K = D.shape
    dbar = D.mean(axis=0)

    boot_idx = stationary_bootstrap_indices(T, n_boot, mean_block_len, seed)
    boot_means = D[boot_idx].mean(axis=1)  # (n_boot, K)

    var_k = np.maximum(boot_means.var(axis=0, ddof=1) * T, 1e-12)
    std_k = np.sqrt(var_k)

    # -- White's Reality Check (raw, non-studentized max statistic) --
    T_RC = np.sqrt(T) * dbar.max()
    RC_boot = np.sqrt(T) * (boot_means - dbar[None, :])
    p_white_rc = float(np.mean(RC_boot.max(axis=1) >= T_RC))

    # -- Hansen's SPA (studentized, consistent recentering; Hansen 2005) --
    # A candidate keeps its own (negative) mean under the null ONLY when it is
    # substantially negative: sqrt(T)*dbar/std < -sqrt(2*log(log(T))). Every other
    # candidate is centred at zero. (An earlier version applied this rule the wrong
    # way round, which inflated SPA p-values.) Statistic and bootstrap max are floored at 0.
    Z_k = np.sqrt(T) * dbar / std_k
    cutoff = np.sqrt(2.0 * np.log(np.log(max(T, 3))))
    g_c = dbar * (Z_k <= -cutoff)
    T_SPA = max(float(Z_k.max()), 0.0)
    SPA_boot = np.sqrt(T) * (boot_means - dbar[None, :] + g_c[None, :]) / std_k[None, :]
    p_hansen_spa = float(np.mean(np.maximum(SPA_boot.max(axis=1), 0.0) >= T_SPA))

    best_k = int(np.argmax(dbar))
    return {
        "n_days": int(T),
        "n_strategies_tested": int(K),
        "best_strategy_idx": best_k,
        "best_mean_daily_excess_return": float(dbar[best_k]),
        "T_RC_stat": float(T_RC),
        "p_value_white_rc": p_white_rc,
        "T_SPA_stat": float(T_SPA),
        "p_value_hansen_spa": p_hansen_spa,
    }


MIN_COMMON_DAYS_FOR_TEST = 60
N_BOOTSTRAP_REPS = 2000
MEAN_BLOCK_LENGTH = 10

overfitting_records = []
common_keys = [k for k in detailed_backtests if k[0] == "common_period"]
instruments_ovf = sorted(set(k[1] for k in common_keys))

for inst in instruments_ovf:
    series_list = []
    for key in common_keys:
        if key[1] != inst:
            continue
        _comp_type, _inst, stype, col, mode = key
        bt = detailed_backtests[key][["Date", "Strategy_Return_Net", "Target_Return_1D"]].dropna(subset=["Date"])
        bt = bt.set_index("Date")
        excess = (bt["Strategy_Return_Net"] - bt["Target_Return_1D"]).rename(
            f"{clean_strategy_name(stype, col)}_{mode}"
        )
        series_list.append(excess)

    if len(series_list) < 2:
        continue

    excess_matrix = pd.concat(series_list, axis=1, join="inner").dropna()
    if excess_matrix.shape[0] < MIN_COMMON_DAYS_FOR_TEST or excess_matrix.shape[1] < 2:
        continue

    result = reality_check_and_spa(
        excess_matrix.values, n_boot=N_BOOTSTRAP_REPS, mean_block_len=MEAN_BLOCK_LENGTH, seed=42
    )
    best_strategy_name = excess_matrix.columns[result.pop("best_strategy_idx")]
    result.update({"instrument": inst, "best_strategy_name": best_strategy_name})
    overfitting_records.append(result)

overfitting_df = pd.DataFrame(overfitting_records)
if not overfitting_df.empty:
    overfitting_df = overfitting_df[[
        "instrument", "n_days", "n_strategies_tested", "best_strategy_name",
        "best_mean_daily_excess_return", "T_RC_stat", "p_value_white_rc",
        "T_SPA_stat", "p_value_hansen_spa",
    ]]
    overfitting_df["significant_at_p05_white_rc"] = overfitting_df["p_value_white_rc"] < 0.05
    overfitting_df["significant_at_p05_hansen_spa"] = overfitting_df["p_value_hansen_spa"] < 0.05
    overfitting_df.to_csv(REPORTS_TABLES / "reality_check_spa_test.csv", index=False)

    overfitting_summary = pd.DataFrame([{
        "n_instruments_tested": int(len(overfitting_df)),
        "n_significant_white_rc_p05": int(overfitting_df["significant_at_p05_white_rc"].sum()),
        "n_significant_hansen_spa_p05": int(overfitting_df["significant_at_p05_hansen_spa"].sum()),
        "pct_significant_white_rc": float(overfitting_df["significant_at_p05_white_rc"].mean() * 100),
        "pct_significant_hansen_spa": float(overfitting_df["significant_at_p05_hansen_spa"].mean() * 100),
        "median_p_value_white_rc": float(overfitting_df["p_value_white_rc"].median()),
        "median_p_value_hansen_spa": float(overfitting_df["p_value_hansen_spa"].median()),
        "n_bootstrap_reps": N_BOOTSTRAP_REPS,
        "mean_block_length": MEAN_BLOCK_LENGTH,
    }])
    overfitting_summary.to_csv(REPORTS_TABLES / "reality_check_spa_summary.csv", index=False)

    print("=== White's Reality Check / Hansen's SPA Test (per instrument, common period) ===")
    display(overfitting_df)
    print("\\n=== Aggregate Summary ===")
    display(overfitting_summary)
else:
    print("No instrument had sufficient common-period strategies for the RC/SPA test.")
    overfitting_summary = pd.DataFrame()
'''


def make_cell(cell_type, source):
    lines = source.split("\n")
    src_list = [line + "\n" for line in lines[:-1]] + [lines[-1]]
    cell = {
        "cell_type": cell_type,
        "id": uuid.uuid4().hex[:8],
        "metadata": {},
        "source": src_list,
    }
    if cell_type == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def main():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    cells = nb["cells"]

    # Locate the existing Wilcoxon/bootstrap code cell (Section 11) by its save call,
    # and insert the new section right after it.
    insert_at = None
    for i, c in enumerate(cells):
        if c["cell_type"] == "code" and any("sharpe_bootstrap_ci.csv" in line for line in c["source"]):
            insert_at = i + 1
            break

    if insert_at is None:
        raise RuntimeError("Could not locate the Section 11 bootstrap CI cell to anchor the insertion.")

    already_present = any(
        c["cell_type"] == "markdown" and any("White's Reality Check" in line for line in c["source"])
        for c in cells
    )
    if already_present:
        print("Reality Check / SPA section already present. No changes made.")
        return

    new_cells = [make_cell("markdown", MD_SOURCE), make_cell("code", CODE_SOURCE)]
    nb["cells"] = cells[:insert_at] + new_cells + cells[insert_at:]

    NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Inserted 2 new cells at position {insert_at}. New cell count: {len(nb['cells'])}")


if __name__ == "__main__":
    main()
