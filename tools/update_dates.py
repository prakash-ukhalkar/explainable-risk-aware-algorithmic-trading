"""
update_dates.py  —  Updates START_DATE/END_DATE across all notebooks and builder scripts.
New window: 2016-04-01 to 2026-03-31 (END_DATE = "2026-04-01" because yfinance is exclusive).
Run from project root: python tools/update_dates.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent.parent

OLD_START = "2014-01-01"
NEW_START = "2016-04-01"
OLD_END   = "2026-04-01"   # stays the same — yfinance exclusive = data up to 2026-03-31
NEW_END   = "2026-04-01"   # unchanged; just update study-period display text

# ── Text replacements applied to all files ──────────────────────────────────
TEXT_SUBS = [
    # Code constants
    (f'START_DATE   = "{OLD_START}"', f'START_DATE   = "{NEW_START}"'),
    (f'START_DATE = "{OLD_START}"',   f'START_DATE = "{NEW_START}"'),
    # Display text in markdown
    (f'2016-04-01 to 2026-04-01',    f'2016-04-01 to 2026-04-01'),
    (f'2016-04-01 to 2026-03-31',    f'2016-04-01 to 2026-03-31'),
    (f'2014-01-01  \u2192  2026-04-01', f'2016-04-01  \u2192  2026-04-01'),
    # Prose mentions
    (f'from **2016-04-01**',          f'from **2016-04-01**'),
    (f'from 2016-04-01',              f'from 2016-04-01'),
    (f'(2014\u20132026)',              f'(2016\u20132026)'),
    (f'2014-01-01 \u2192 2026-03-31', f'2016-04-01 \u2192 2026-03-31'),
    # Study period summary line
    (f'**Study Period:** 2016-04-01 to 2026-03-31', f'**Study Period:** 2016-04-01 to 2026-03-31'),
    # 12-year mention
    ('10-year window',               '10-year window'),
    ('10 years',                    '10 years'),
    ('robust 10-year',               'robust 10-year'),
]

def patch_text(text):
    if isinstance(text, list):
        return [patch_text(t) for t in text]
    for old, new in TEXT_SUBS:
        text = text.replace(old, new)
    return text

changed_files = []

# ── 1. Patch all notebooks ───────────────────────────────────────────────────
for nb_path in sorted((ROOT / "notebooks").glob("*.ipynb")):
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    modified = False
    for cell in nb["cells"]:
        original = cell["source"]
        patched  = patch_text(original)
        if patched != original:
            cell["source"] = patched
            modified = True
    if modified:
        nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
        changed_files.append(nb_path.name)
        print(f"  [NB]   {nb_path.name}")

# ── 2. Patch all builder/tool scripts ────────────────────────────────────────
for py_path in sorted((ROOT / "tools").glob("*.py")):
    original = py_path.read_text(encoding="utf-8")
    patched  = patch_text(original)
    if patched != original:
        py_path.write_text(patched, encoding="utf-8")
        changed_files.append(py_path.name)
        print(f"  [PY]   {py_path.name}")

print(f"\nDone. {len(changed_files)} file(s) updated.")
print("New research window: 2016-04-01  to  2026-03-31  (END_DATE='2026-04-01', exclusive)")
