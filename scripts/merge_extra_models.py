"""Merge the extra candidates (tuned LightGBM, PatchTST, Transformer) into panels tagged *_plus.
Run with WF_UNIVERSE=india or us. Columns are appended by Date with an alignment assertion."""
import sys, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import wf_common as C
W = C.WF_DIR
dl_base = "dl_stationary_all" if C.UNIVERSE == "india" else "dl_stationary"
jobs = [("ml_stationary_plus", "ml_stationary", ["ml_stationary_tuned"], "ML_LightGBM_Tuned", "ml"),
        ("dl_stationary_plus", dl_base, ["dl_stationary_pt"], "DL_PatchTST", "dl")]
for out, base, extras, pref, fam in jobs:
    (W / out).mkdir(exist_ok=True)
    for inst in C.INSTRUMENTS:
        a = pd.read_csv(W / base / f"{inst}_{fam}_wf_predictions.csv", parse_dates=["Date"])
        for e in extras:
            b = pd.read_csv(W / e / f"{inst}_{fam}_wf_predictions.csv", parse_dates=["Date"])
            assert len(a) == len(b) and (a.Date.values == b.Date.values).all(), (inst, e)
            a = pd.concat([a, b[[c for c in b.columns if c.startswith(pref)]]], axis=1)
        a.to_csv(W / out / f"{inst}_{fam}_wf_predictions.csv", index=False)
    print(C.UNIVERSE, out, "merged", len(C.INSTRUMENTS))
