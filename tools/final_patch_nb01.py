"""
final_patch_nb01.py  —  Applies final targeted corrections to NB01.
Run from project root: python tools/final_patch_nb01.py
"""
import json, re
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "01_data_collection.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

LOOK_AHEAD_CORRECT = (
    "A fixed temporal window improves reproducibility and ensures consistent comparison "
    "across experiments. Look-ahead bias will be controlled later through time-aware "
    "target creation, chronological train-test splitting, walk-forward validation, and "
    "transaction-cost-aware backtesting."
)

FIXED_RANGE_CORRECT = (
    "Fixed date range improves reproducibility and ensures that all future experiments "
    "use the same historical market window."
)

# Each entry: (regex_pattern, replacement_string)
PATCHES = [
    # ── 1. Title colon → em-dash (in case colon variant exists) ──────────────
    (
        r"# Notebook 01: Market Data Collection: OHLCV Data for Algorithmic Trading",
        "# Notebook 01: Market Data Collection \u2014 OHLCV Data for Algorithmic Trading",
    ),

    # ── 2a. "mandatory for backtesting integrity, look-ahead bias prevention" ─
    (
        r"A fixed temporal window is mandatory for backtesting integrity,?\s*look-ahead bias prevention,?\s*and cross-experiment comparability[^.]*\.",
        LOOK_AHEAD_CORRECT,
    ),

    # ── 2b. "look-ahead bias prevention" standalone ───────────────────────────
    (
        r"look-ahead bias prevention[^\.\n]*",
        "consistent cross-experiment comparability",
    ),

    # ── 2c. "Fixed date range eliminates look-ahead bias" (any variant) ───────
    (
        r"Fixed date range eliminates look-ahead bias[^.]*\.",
        FIXED_RANGE_CORRECT,
    ),

    # ── 2d. "eliminates look-ahead bias" anywhere ─────────────────────────────
    (
        r"eliminates look-ahead bias[^.]*",
        "improves reproducibility and ensures consistent comparison across experiments",
    ),

    # ── 2e. Full look-ahead bias sentence from NB01 Section 3 ─────────────────
    (
        r"Defining a fixed temporal window is critical for backtesting integrity,?\s*look-ahead bias prevention[^.]*\.",
        LOOK_AHEAD_CORRECT,
    ),

    # ── 2f. "prevents the common pitfalls of .look-ahead bias." ───────────────
    (
        r'prevents the common pitfalls of ["\u201c]look-ahead bias["\u201d][^\n]*',
        "improves reproducibility. Look-ahead bias will be controlled through "
        "chronological train-test splitting and walk-forward validation in later notebooks",
    ),

    # ── 3. Final summary table row ────────────────────────────────────────────
    (
        r"\*\*Fixed date range\*\* eliminates look-ahead bias across notebook reruns\.",
        "**Fixed date range** improves reproducibility and ensures that all future "
        "experiments use the same historical market window.",
    ),

    # ── 5. NLP/GDELT/sentiment scrub ─────────────────────────────────────────
    (r"GDELT[^\n]*\n?", ""),
    (r"FinBERT[^\n]*\n?", ""),
    (r"[Ss]entiment\s+analysis[^\n]*\n?", ""),
    (r"\bTwitter\b[^\n]*\n?", ""),
    (r"social\s+media[^\n]*\n?", ""),
    (r"\bNLP\b[^\n]*\n?", ""),
]


def apply_patches(src):
    if isinstance(src, list):
        return [apply_patches(s) for s in src]
    for pattern, replacement in PATCHES:
        src = re.sub(pattern, replacement, src, flags=re.DOTALL | re.IGNORECASE)
    return src


cells_changed = 0
for cell in nb["cells"]:
    original = cell["source"]
    patched  = apply_patches(original)
    if patched != original:
        cell["source"] = patched
        cells_changed += 1

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NB01 final patch done. {cells_changed} cell(s) modified. ({NB.stat().st_size:,} bytes)")

# ── Verification ──────────────────────────────────────────────────────────────
all_text = " ".join(
    c["source"] if isinstance(c["source"], str) else " ".join(c["source"])
    for c in nb["cells"]
)
checks = {
    "no GDELT"           : "GDELT"    not in all_text,
    "no FinBERT"         : "FinBERT"  not in all_text,
    "no NLP"             : " NLP "    not in all_text,
    "no look-ahead claim": "eliminates look-ahead" not in all_text,
    "correct START_DATE" : "2016-04-01" in all_text,
    "correct END_DATE"   : "2026-04-01" in all_text,
}
print("\nVerification:")
for check, result in checks.items():
    status = "PASS" if result else "FAIL"
    print(f"  [{status}] {check}")
