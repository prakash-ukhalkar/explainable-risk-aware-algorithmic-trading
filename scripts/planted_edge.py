"""End-to-end planted-edge validation.

For each instrument we add ONE synthetic skilled strategy to the real walk-forward candidate
set and ask whether the full evaluation (White RC, corrected Hansen SPA, Deflated Sharpe)
finds it. The synthetic strategy predicts the next-day direction correctly with probability q
(otherwise wrongly) and trades long/short with the same 0.1% cost per position change as every
other candidate, so its edge is net of costs and its turnover is realistic. q = 0.50 is the
null control (size). Every other candidate is the real, honest walk-forward output.

Outputs: reports/tables/planted_edge_detection.csv, reports/figures/planted_edge_detection.png
"""
from __future__ import annotations
import sys, argparse
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent))
import power_analysis_rc_spa as P
import wf_backtest as WB
import dsr_pbo as DP

Q_LEVELS = [0.569, 0.52, 0.56, 0.58, 0.60, 0.62, 0.65, 0.68, 0.70, 0.75]  # 0.569 = about zero expected net edge (null control)


def planted_excess(r: np.ndarray, q: float, rng) -> np.ndarray:
    up = (r > 0).astype(int)
    hit = rng.random(len(r)) < q
    pred = np.where(hit, up, 1 - up)
    pos = np.where(pred == 1, 1.0, -1.0)
    trades = np.abs(np.diff(pos, prepend=0.0))
    return (pos * r - trades * P.TOTAL_TRADE_COST) - r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--n-boot", type=int, default=500)
    ap.add_argument("--dl-tag", default="stationary_all")
    ap.add_argument("--tag", default="stationary")
    a = ap.parse_args()

    mats = WB.build_wf_matrices(a.tag, a.dl_tag)
    rows = []
    for inst, m in mats.items():
        base = P.deduplicate(m)
        T = len(base)
        bl = pd.read_csv(WB.BASELINE_DIR / f"{inst.lower()}_baseline_signals.csv", parse_dates=["Date"]).set_index("Date")
        r = bl["Target_Return_1D"].reindex(base.index).fillna(0).values
        W = P.bootstrap_weights(T, a.n_boot, 10, np.random.default_rng(1))
        for q in Q_LEVELS:
            rng = np.random.default_rng(int(q * 1000) + 7)
            for rep in range(a.reps):
                x = planted_excess(r, q, rng)
                D = np.column_stack([base.values, x])
                dbar = D.mean(0)
                p_rc, p_spa = P.rc_spa_p(dbar, W @ D, T)
                sr = dbar / np.maximum(D.std(0, ddof=1), 1e-12)
                N = D.shape[1]; v = np.var(sr, ddof=1)
                sr0 = np.sqrt(v) * ((1 - DP.EG) * stats.norm.ppf(1 - 1 / N) + DP.EG * stats.norm.ppf(1 - 1 / (N * np.e)))
                b = int(np.argmax(sr))
                sk, ku = stats.skew(D[:, b]), stats.kurtosis(D[:, b], fisher=False)
                den = np.sqrt(max(1 - sk * sr[b] + (ku - 1) / 4 * sr[b] ** 2, 1e-12))
                dsr = float(stats.norm.cdf((sr[b] - sr0) * np.sqrt(T - 1) / den))
                rows.append(dict(instrument=inst, q=q, rep=rep, T=T, K=N,
                                 net_edge_bp=x.mean() * 1e4, p_rc=p_rc, p_spa=p_spa, dsr=dsr,
                                 plant_is_best=int(b == N - 1)))
        print(f"  {inst:<11} done", flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(P.TABLES / "planted_edge_replicates.csv", index=False)
    g = res.groupby("q").agg(net_edge_bp=("net_edge_bp", "mean"),
                             rc=("p_rc", lambda s: (s < 0.05).mean()),
                             spa=("p_spa", lambda s: (s < 0.05).mean()),
                             dsr95=("dsr", lambda s: (s > 0.95).mean()),
                             plant_best=("plant_is_best", "mean")).reset_index()
    g.to_csv(P.TABLES / "planted_edge_detection.csv", index=False)
    pd.set_option("display.width", 160)
    print("\nDetection rate of the planted strategy (all instruments pooled, 5% level)")
    print(g.round(3).to_string(index=False))
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4.2))
        ax.plot(g.net_edge_bp, g.rc, "o-", label="White RC")
        ax.plot(g.net_edge_bp, g.spa, "s-", label="Hansen SPA (corrected)")
        ax.plot(g.net_edge_bp, g.dsr95, "^-", label="Deflated Sharpe > 0.95")
        ax.axhline(0.8, ls="--", c="grey", lw=0.8); ax.axhline(0.05, ls=":", c="grey", lw=0.8)
        ax.set_xlabel("planted net edge over buy-and-hold (bp/day, after costs)")
        ax.set_ylabel("detection rate"); ax.legend(); ax.set_title("Planted-edge recovery, T about 1,490 days")
        P.FIGURES.mkdir(parents=True, exist_ok=True); fig.tight_layout()
        fig.savefig(P.FIGURES / "planted_edge_detection.png", dpi=150)
    except Exception as e:
        print("figure skipped:", e)


if __name__ == "__main__":
    main()
