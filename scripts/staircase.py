"""Protocol-inflation staircase on the India data.

Starts from the evaluation as originally run (single 80/20 split, 72 candidates incl. the
test-selected Best_* columns, notebook SPA with reversed recentering) and removes one flaw
at a time, recording at each step what the evidence for "skill" looks like.

Universes: 'all' = baseline + classical + neural; 'cb' = baseline + classical only (the
original-feature walk-forward was not run for neural models, so 'cb' lets every step be
compared like-for-like).

Metrics per step (mean/median over the 11 instruments)
  best_bp          largest mean daily excess return over buy-and-hold among candidates (bp/day)
  best_sharpe      annualised Sharpe of that candidate's excess return
  p_rc, p_spa      median White RC and Hansen SPA p-values (SPA variant as stated in the step)
  n_sig10          instruments with SPA p < 0.10
  winner_h1_bp / winner_h2_bp
                   candidate chosen on the first half of the test window, its mean excess in
                   the first half vs the second half: the size of the selection effect
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import power_analysis_rc_spa as P
import wf_backtest as WB

ROOT = Path(__file__).resolve().parents[1]
N_BOOT, BLOCK, SEED = 1000, 10, 42


def per_instrument(m: pd.DataFrame, buggy: bool) -> dict:
    D = m.values; T, K = D.shape
    dbar = D.mean(0)
    W = P.bootstrap_weights(T, N_BOOT, BLOCK, np.random.default_rng(SEED))
    p_rc, p_spa = P.rc_spa_p(dbar, W @ D, T, notebook_variant=buggy)
    sd = D.std(0, ddof=1)
    b = int(np.argmax(dbar))
    sh = dbar[b] / sd[b] * np.sqrt(252) if sd[b] > 0 else 0.0
    h = T // 2
    w = int(np.argmax(D[:h].mean(0)))
    return dict(K=K, best_bp=dbar[b] * 1e4, best_sharpe=sh, p_rc=p_rc, p_spa=p_spa,
                winner_h1_bp=D[:h, w].mean() * 1e4, winner_h2_bp=D[h:, w].mean() * 1e4)


def select(mats: dict, universe: str, drop_best: bool, dedup: bool) -> dict:
    out = {}
    for inst, m in mats.items():
        cols = list(m.columns)
        if universe == "cb":
            cols = [c for c in cols if c.startswith(("baseline:", "ml:"))]
        if drop_best:
            cols = [c for c in cols if "Best_" not in c and "Best" not in c.split(":")[1]]
        m2 = m[cols]
        out[inst] = P.deduplicate(m2) if dedup else m2
    return out


def run_step(name, mats, universe, buggy, drop_best, dedup, rows):
    sel = select(mats, universe, drop_best, dedup)
    res = pd.DataFrame([per_instrument(m, buggy) for m in sel.values()])
    rows.append(dict(step=name, universe=universe, T=int(np.median([len(m) for m in sel.values()])),
                     K=res.K.mean(), best_bp=res.best_bp.mean(), best_sharpe=res.best_sharpe.mean(),
                     p_rc=res.p_rc.median(), p_spa=res.p_spa.median(), min_p_spa=res.p_spa.min(),
                     n_sig10=int((res.p_spa < 0.10).sum()),
                     winner_h1_bp=res.winner_h1_bp.mean(), winner_h2_bp=res.winner_h2_bp.mean()))
    print(f"  {name:<44}{universe:<4} T={rows[-1]['T']:>5} K={rows[-1]['K']:5.1f} best={rows[-1]['best_bp']:6.2f}bp "
          f"p_spa(med)={rows[-1]['p_spa']:.3f} winner h1->h2 {rows[-1]['winner_h1_bp']:6.2f}->{rows[-1]['winner_h2_bp']:6.2f}", flush=True)


def main():
    rows = []
    print("Original single-split matrices ...")
    orig = P.build_matrices()
    for u in ["all", "cb"]:
        run_step("0 original (reversed SPA, Best_*, 72 cand.)", orig, u, True, False, False, rows)
        run_step("1 + corrected SPA", orig, u, False, False, False, rows)
        run_step("2 + drop test-selected Best_*", orig, u, False, True, False, rows)
        run_step("3 + deduplicate candidates", orig, u, False, True, True, rows)
    print("Walk-forward matrices ...")
    wf_orig = WB.build_wf_matrices("original", "none")
    run_step("4 walk-forward, original (price-level) feats", wf_orig, "cb", False, True, True, rows)
    wf_st = WB.build_wf_matrices("stationary", "stationary_all")
    run_step("5 walk-forward, stationary features", wf_st, "cb", False, True, True, rows)
    run_step("5 walk-forward, stationary features", wf_st, "all", False, True, True, rows)
    # same walk-forward predictions, scored only on the original paper's 452-day test window
    start = min(m.index.min() for m in P.build_matrices().values())
    ow = {k: v.loc[v.index >= start] for k, v in wf_orig.items()}
    sw = {k: v.loc[v.index >= start] for k, v in wf_st.items()}
    run_step("4b walk-forward original feats, orig. window", ow, "cb", False, True, True, rows)
    run_step("5b walk-forward stationary, orig. window", sw, "cb", False, True, True, rows)
    run_step("5b walk-forward stationary, orig. window", sw, "all", False, True, True, rows)
    out = pd.DataFrame(rows)
    out.to_csv(P.TABLES / "staircase_protocol_inflation.csv", index=False)
    print("\nSaved", P.TABLES / "staircase_protocol_inflation.csv")

    # selection optimism in classification accuracy of the test-selected 'Best' model (original notebooks 07/08)
    rec = []
    for fam, folder, pre in [("ML", "ml_predictions", "ML"), ("DL", "dl_predictions", "DL")]:
        for f in sorted((P.DATA / folder).glob("*_predictions.csv")):
            d = pd.read_csv(f)
            tgt = d["Target_Direction_1D"].astype(int)
            pc = [c for c in d.columns if c.endswith("_Pred_Direction") and c.startswith(f"{pre}_") and "Best" not in c]
            bc = [c for c in d.columns if c.startswith(f"Best_{pre}") and c.endswith("Pred_Direction")] or \
                 [c for c in d.columns if "Best" in c and "Pred_Direction" in c]
            if not pc or not bc: continue
            acc = np.array([(d[c].astype(int) == tgt).mean() for c in pc])
            rec.append(dict(family=fam, instrument=f.stem, n_models=len(pc), best_acc=(d[bc[0]].astype(int) == tgt).mean(),
                            mean_individual_acc=acc.mean(), max_individual_acc=acc.max()))
    if rec:
        r = pd.DataFrame(rec); r.to_csv(P.TABLES / "staircase_best_selection_accuracy.csv", index=False)
        print("\nTest-selected 'Best' model accuracy vs the individual models (original split)")
        print(r.groupby("family")[["best_acc", "mean_individual_acc", "max_individual_acc"]].mean().round(4).to_string())


if __name__ == "__main__":
    main()
