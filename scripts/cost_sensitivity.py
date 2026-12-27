"""Transaction-cost sensitivity of the walk-forward evaluation.

Re-computes every candidate's daily excess return over buy-and-hold for several cost levels
(cost per unit position change; the study default is 10 bp = 0.05% fee + 0.05% slippage) and
re-runs per-instrument RC/SPA and the pooled universal-basket test A. Cost 0 is the gross
(frictionless) case. Universe via WF_UNIVERSE (india|us); neural tag 'stationary_all' for India.
"""
from __future__ import annotations
import sys, argparse
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import power_analysis_rc_spa as P
import wf_common as C
import wf_backtest as WB
import pooled_rc_spa as PR

COSTS_BP = [0, 2.5, 5, 10, 20]


def family(k): return k.split(":")[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="stationary_plus")
    ap.add_argument("--dl-tag", default="stationary_plus")
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    rows, inst_rows = [], []
    for cbp in COSTS_BP:
        P.TOTAL_TRADE_COST = cbp / 1e4
        mats = WB.build_wf_matrices(a.tag, a.dl_tag)
        fam = {"baseline": [], "ml": [], "dl": []}
        ps = []
        for inst, m in mats.items():
            d = P.deduplicate(m); D = d.values; T = len(D)
            W = P.bootstrap_weights(T, a.n_boot, 10, np.random.default_rng(42))
            dbar = D.mean(0)
            p_rc, p_spa = P.rc_spa_p(dbar, W @ D, T)
            b = int(np.argmax(dbar))
            inst_rows.append(dict(cost_bp=cbp, instrument=inst, T=T, K=D.shape[1], best=d.columns[b],
                                  best_bp=dbar[b] * 1e4, p_rc=p_rc, p_spa=p_spa))
            ps.append((p_rc, p_spa))
            for k, v in m.mean().items():
                fam[family(k)].append(v * 1e4)
        arr, insts, keys, dates, deg = PR.build_panel(mats)
        T = arr.shape[0]; XA = arr.mean(axis=1)
        Wp = P.bootstrap_weights(T, a.n_boot, 10, np.random.default_rng(3))
        pa_rc, pa_spa = P.rc_spa_p(XA.mean(0), Wp @ XA, T)
        ir = pd.DataFrame([r for r in inst_rows if r["cost_bp"] == cbp])
        rows.append(dict(cost_bp=cbp, baseline_bp=np.mean(fam["baseline"]), ml_bp=np.mean(fam["ml"]),
                         dl_bp=np.mean(fam["dl"]), best_bp_mean=ir.best_bp.mean(),
                         n_sig5_rc=int((ir.p_rc < .05).sum()), n_sig5_spa=int((ir.p_spa < .05).sum()),
                         min_p_spa=ir.p_spa.min(), median_p_spa=ir.p_spa.median(),
                         poolA_p_rc=pa_rc, poolA_p_spa=pa_spa, poolA_best_bp=XA.mean(0).max() * 1e4))
        print(f"cost {cbp:>4} bp done", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(P.TABLES / "cost_sensitivity_summary.csv", index=False)
    pd.DataFrame(inst_rows).to_csv(P.TABLES / "cost_sensitivity_per_instrument.csv", index=False)
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
    print(f"\nUniverse: {C.UNIVERSE}")
    print(out.round(3).to_string(index=False))
    print("\nGross (cost 0) best candidate per instrument")
    g = pd.DataFrame(inst_rows); g = g[g.cost_bp == 0][["instrument", "best", "best_bp", "p_rc", "p_spa"]]
    print(g.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
