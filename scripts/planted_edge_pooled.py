"""End-to-end planted-edge validation for the POOLED tests (A: universal basket, C: fully pooled).

One synthetic skilled strategy is applied to every instrument at once (market-wide edge): on each
instrument it predicts next-day direction correctly with probability q (independent draws), trades
long/short and pays the 0.1% cost per position change. It is added as an extra column to the real
walk-forward panel (35 canonical strategies x 11 instruments), and the same RC / corrected SPA
tests used on the real data are run. Outputs reports/tables/planted_edge_pooled_detection.csv.
"""
from __future__ import annotations
import sys, argparse
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent))
import power_analysis_rc_spa as P
import wf_backtest as WB
import pooled_rc_spa as PR
import dsr_pbo as DP
from planted_edge import planted_excess

Q_LEVELS = [0.569, 0.58, 0.60, 0.62, 0.64, 0.66, 0.68, 0.70]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--n-boot", type=int, default=500)
    ap.add_argument("--tag", default="stationary_plus")
    ap.add_argument("--dl-tag", default="stationary_plus")
    a = ap.parse_args()
    mats = WB.build_wf_matrices(a.tag, a.dl_tag)
    arr, insts, keys, dates, degenerate = PR.build_panel(mats)
    T, I, K = arr.shape
    R = np.column_stack([
        pd.read_csv(WB.BASELINE_DIR / f"{i.lower()}_baseline_signals.csv", parse_dates=["Date"])
        .set_index("Date")["Target_Return_1D"].reindex(dates).fillna(0).values for i in insts])
    valid = np.where(~degenerate.reshape(-1))[0]
    XA = arr.mean(axis=1)                       # test A matrix, T x K
    XC = arr.reshape(T, -1)[:, valid]           # test C matrix
    W = P.bootstrap_weights(T, a.n_boot, 10, np.random.default_rng(3))
    print(f"panel T={T}, I={I}, K={K}; test A width {K}, test C width {XC.shape[1]}", flush=True)
    rows = []
    for q in Q_LEVELS:
        rng = np.random.default_rng(int(q * 1000) + 11)
        for rep in range(a.reps):
            pl = np.column_stack([planted_excess(R[:, i], q, rng) for i in range(I)])  # T x I
            xa = np.column_stack([XA, pl.mean(axis=1)])
            xc = np.column_stack([XC, pl])
            res = {}
            for name, X in [("A", xa), ("C", xc)]:
                res[name] = P.rc_spa_p(X.mean(0), W @ X, T)
            sr = xa.mean(0) / np.maximum(xa.std(0, ddof=1), 1e-12)
            N = xa.shape[1]; b = int(np.argmax(sr))
            sr0 = np.sqrt(np.var(sr, ddof=1)) * ((1 - DP.EG) * stats.norm.ppf(1 - 1 / N) + DP.EG * stats.norm.ppf(1 - 1 / (N * np.e)))
            sk, ku = stats.skew(xa[:, b]), stats.kurtosis(xa[:, b], fisher=False)
            den = np.sqrt(max(1 - sk * sr[b] + (ku - 1) / 4 * sr[b] ** 2, 1e-12))
            dsr = float(stats.norm.cdf((sr[b] - sr0) * np.sqrt(T - 1) / den))
            rows.append(dict(q=q, rep=rep, net_edge_bp=pl.mean() * 1e4, rcA=res["A"][0], spaA=res["A"][1],
                             rcC=res["C"][0], spaC=res["C"][1], dsrA=dsr))
        print(f"  q={q} done", flush=True)
    d = pd.DataFrame(rows)
    g = d.groupby("q").agg(net_edge_bp=("net_edge_bp", "mean"),
                           A_rc=("rcA", lambda s: (s < .05).mean()), A_spa=("spaA", lambda s: (s < .05).mean()),
                           C_rc=("rcC", lambda s: (s < .05).mean()), C_spa=("spaC", lambda s: (s < .05).mean()),
                           A_dsr95=("dsrA", lambda s: (s > .95).mean())).reset_index()
    d.to_csv(P.TABLES / "planted_edge_pooled_replicates.csv", index=False)
    g.to_csv(P.TABLES / "planted_edge_pooled_detection.csv", index=False)
    pd.set_option("display.width", 160)
    print("\nPooled detection of a market-wide planted strategy (5% level)")
    print(g.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
