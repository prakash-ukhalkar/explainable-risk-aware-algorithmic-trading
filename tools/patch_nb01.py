"""
patch_nb01.py  —  Applies targeted text corrections to NB01 without rebuilding it.
Run from project root: python tools/patch_nb01.py
"""
import json, re
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "01_data_collection.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

REPLACEMENTS = [
    # 1. Remove NLP/GDELT scope-boundary line, replace with correct one
    (
        r"> \*\*Scope Boundary:\*\* News, sentiment, NLP \(GDELT/FinBERT\).*?excluded from this notebook\.",
        "> **Scope Boundary:** This notebook is limited to OHLCV market data collection and "
        "first-level data audit. Feature engineering, target creation, modeling, backtesting, "
        "and explainability are handled in later notebooks.",
    ),
    # 2. Banking stocks description
    (
        r"Banking stocks \(as the primary analytical focus of the project\)",
        "Banking stocks — financial-sector instruments used as an important Indian-market case group.",
    ),
    (
        r"\*\*Banking Stocks\*\* — the primary analytical focus of the project\.",
        "**Banking Stocks** — financial-sector instruments used as an important Indian-market case group.",
    ),
    # 3. look-ahead bias / fixed date range claim
    (
        r"Fixed date range eliminates look-ahead bias[^.]*\.",
        "Fixed date range improves reproducibility and ensures consistent comparison across experiments. "
        "Look-ahead bias control will be handled later through time-aware target creation and train-test splitting.",
    ),
    # 4. "synthetic indices" → "index series"
    (r"synthetic indices", "index series"),
    # 5. Any remaining NLP/GDELT/FinBERT/sentiment/news references
    (r"GDELT[^\n]*\n?", ""),
    (r"FinBERT[^\n]*\n?", ""),
    (r"[Ss]entiment[^\n]*\n?", ""),
]

def patch_source(src):
    for pattern, replacement in REPLACEMENTS:
        src = re.sub(pattern, replacement, src, flags=re.DOTALL)
    return src

changed = 0
for cell in nb["cells"]:
    original = cell["source"]
    patched  = patch_source(original)
    if patched != original:
        cell["source"] = patched
        changed += 1

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NB01 patched — {changed} cell(s) modified. ({NB.stat().st_size:,} bytes)")
