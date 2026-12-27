"""Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014) and Probability of Backtest
Overfitting (CSCV, Bailey et al. 2017) on the walk-forward candidate matrices.
Series are daily net excess returns over buy-and-hold, so SR>0 means beating the market."""
from __future__ import annotations
import sys, itertools
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent))
import wf_backtest as WB

ROOT = Path(__file__).resolve().parents[1]
EG = 0.5772156649

def dedup(D):
    keep, seen = [], set()
    for c in D.columns:
        v = D[c].values
        if v.std() < 1e-6: continue
        h = hash(np.round(v, 10).tobytes())
        if h in seen: continue
        seen.add(h); keep.append(c)
    return D[keep]

def sharpe(x):  # per-day, along axis 0
    return x.mean(0) / np.maximum(x.std(0, ddof=1), 1e-12)

def dsr(D):
    X = D.values; T, N = X.shape
    sr = sharpe(X); b = int(np.argmax(sr))
    v = np.var(sr, ddof=1)
    sr0 = np.sqrt(v) * ((1 - EG) * stats.norm.ppf(1 - 1 / N) + EG * stats.norm.ppf(1 - 1 / (N * np.e)))
    sk, ku = stats.skew(X[:, b]), stats.kurtosis(X[:, b], fisher=False)
    den = np.sqrt(max(1 - sk * sr[b] + (ku - 1) / 4 * sr[b] ** 2, 1e-12))
    z = (sr[b] - sr0) * np.sqrt(T - 1) / den
    return D.columns[b], sr[b] * np.sqrt(252), sr0 * np.sqrt(252), float(stats.norm.cdf(z)), N

def pbo(D, S=12, max_comb=1500, seed=0):
    X = D.values; T, N = X.shape
    blocks = np.array_split(np.arange(T), S)
    combos = list(itertools.combinations(range(S), S // 2))
    rng = np.random.default_rng(seed)
    if len(combos) > max_comb:
        combos = [combos[i] for i in rng.choice(len(combos), max_comb, replace=False)]
    logits = []
    for c in combos:
        tr = np.concatenate([blocks[i] for i in c]); te = np.concatenate([blocks[i] for i in range(S) if i not in c])
        b = int(np.argmax(sharpe(X[tr])))
        rk = stats.rankdata(sharpe(X[te]))[b] / (N + 1)
        logits.append(np.log(rk / (1 - rk)))
    logits = np.array(logits)
    return float((logits <= 0).mean()), float(logits.mean())

def main():
    mats = WB.build_wf_matrices("stationary", sys.argv[1] if len(sys.argv) > 1 else "stationary", verbose=False)
    rows = []
    for inst, M in mats.items():
        D = dedup(M)
        best, sr, sr0, p, N = dsr(D)
        pb, lg = pbo(D)
        rows.append(dict(instrument=inst, T=len(D), N=N, best=best, sharpe_ann=sr, sr0_ann=sr0, DSR=p, PBO=pb, mean_logit=lg))
    out = pd.DataFrame(rows)
    out.to_csv(WB.P.TABLES / "wf_dsr_pbo.csv", index=False)
    pd.set_option("display.width", 200)
    print(out.round(3).to_string(index=False))
    print("\nmedian DSR %.3f | max DSR %.3f | median PBO %.3f" % (out.DSR.median(), out.DSR.max(), out.PBO.median()))

if __name__ == "__main__":
    main()
