"""
patch_nb02.py  —  Applies final targeted improvements to NB02.
Run from project root: python tools/patch_nb02.py
"""
import json, re
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "02_data_cleaning_alignment.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

# ── helper: get cell source as single string ─────────────────────────────────
def get_src(cell):
    s = cell["source"]
    return "".join(s) if isinstance(s, list) else s

def set_src(cell, text):
    cell["source"] = text


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 1 — clean_ohlcv: add required-column validation at top of function
# ════════════════════════════════════════════════════════════════════════════
CLEAN_FUNC_OLD = '''\
def clean_ohlcv(df):
    \"\"\"
    Apply standardised OHLCV cleaning.
    Steps:
      1. Parse Date column as datetime.
      2. Drop duplicate Date rows (keep first occurrence).
      3. Sort chronologically by Date.
      4. Remove rows with missing Open, High, Low, or Close.
      5. Remove rows where Open, High, Low, or Close are zero or negative.
      6. Remove rows with invalid OHLC relationships:
           High < max(Open, Close)  or  Low > min(Open, Close)
      7. Reset index.
    Returns the cleaned DataFrame.
    \"\"\"
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")'''

CLEAN_FUNC_NEW = '''\
def clean_ohlcv(df):
    """
    Apply standardised OHLCV cleaning.
    Steps:
      0. Validate required columns (Date, Open, High, Low, Close).
      1. Parse Date column as datetime.
      2. Drop duplicate Date rows (keep first occurrence).
      3. Sort chronologically by Date.
      4. Remove rows with missing Open, High, Low, or Close.
      5. Remove rows where Open, High, Low, or Close are zero or negative.
      6. Remove rows with invalid OHLC relationships:
           High < max(Open, Close)  or  Low > min(Open, Close)
      7. Reset index.
    Returns the cleaned DataFrame.
    """
    # ── Step 0: Required-column validation ───────────────────────────────
    required_cols = ["Date", "Open", "High", "Low", "Close"]
    missing_cols  = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")'''


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 2+3 — alignment summary: three pct columns + chart B fix
# ════════════════════════════════════════════════════════════════════════════
ALIGN_SUMMARY_OLD = '''\
    rows_raw   = raw_rows_map.get(name, 0)
    rows_clean = clean_rows_map.get(name, 0)
    rows_align = len(adf)
    align_summary_records.append({
        "instrument":                  name,
        "rows_raw":                    rows_raw,
        "rows_after_cleaning":         rows_clean,
        "rows_after_alignment":        rows_align,
        "rows_removed_cleaning":       rows_raw   - rows_clean,
        "rows_removed_alignment":      rows_clean - rows_align,
        "pct_retained_after_cleaning": round(rows_clean / rows_raw * 100, 2) if rows_raw else 0,
        "pct_retained_after_alignment":round(rows_align / rows_raw * 100, 2) if rows_raw else 0,
        "first_date_after_alignment":  str(adf["Date"].min().date()),
        "last_date_after_alignment":   str(adf["Date"].max().date()),
    })'''

ALIGN_SUMMARY_NEW = '''\
    rows_raw   = raw_rows_map.get(name, 0)
    rows_clean = clean_rows_map.get(name, 0)
    rows_align = len(adf)
    align_summary_records.append({
        "instrument":                            name,
        "rows_raw":                              rows_raw,
        "rows_after_cleaning":                   rows_clean,
        "rows_after_alignment":                  rows_align,
        "rows_removed_cleaning":                 rows_raw   - rows_clean,
        "rows_removed_alignment":                rows_clean - rows_align,
        # ── Three clear retention percentages ──────────────────────────
        "pct_retained_after_cleaning":           round(rows_clean / rows_raw   * 100, 2) if rows_raw   else 0,
        "pct_retained_after_alignment_from_cleaned": round(rows_align / rows_clean * 100, 2) if rows_clean else 0,
        "pct_retained_overall_from_raw":         round(rows_align / rows_raw   * 100, 2) if rows_raw   else 0,
        "first_date_after_alignment":            str(adf["Date"].min().date()),
        "last_date_after_alignment":             str(adf["Date"].max().date()),
    })'''


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 3 — Chart B: use pct_retained_overall_from_raw + new title
# ════════════════════════════════════════════════════════════════════════════
CHART_B_OLD = '''\
# ── Chart B: Percentage Retained After Alignment ─────────────────────────
fig, ax = plt.subplots(figsize=(12, 4))
colors = ["tomato" if v < 95 else "mediumseagreen"
          for v in _df["pct_retained_after_alignment"]]
ax.bar(_df["instrument"], _df["pct_retained_after_alignment"],
       color=colors, edgecolor="white")
ax.axhline(100, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
ax.set_title("Percentage of Raw Rows Retained After Full Cleaning + Alignment",
             fontsize=13, fontweight="bold", pad=10)'''

CHART_B_NEW = '''\
# ── Chart B: Overall Percentage Retained (raw → aligned) ─────────────────
_df = align_summary_df.copy()
fig, ax = plt.subplots(figsize=(12, 4))
colors = ["tomato" if v < 95 else "mediumseagreen"
          for v in _df["pct_retained_overall_from_raw"]]
ax.bar(_df["instrument"], _df["pct_retained_overall_from_raw"],
       color=colors, edgecolor="white")
ax.axhline(100, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
ax.set_title("Overall Percentage of Raw Rows Retained After Cleaning and Alignment",
             fontsize=13, fontweight="bold", pad=10)'''


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 4 — add _df = align_summary_df.copy() to Charts A, C
# ════════════════════════════════════════════════════════════════════════════
CHART_A_OLD = "# ── Chart A: Raw vs Cleaned vs Aligned Rows ──────────────────────────────\n_df   = align_summary_df.copy()"
CHART_A_NEW_PREFIX = "# ── Chart A: Raw vs Cleaned vs Aligned Rows ──────────────────────────────\n_df = align_summary_df.copy()"

CHART_A_OLD2 = "# ── Chart A: Raw vs Cleaned vs Aligned Rows ──────────────────────────────\n_df ="
# We'll use simple string replacement for charts A and C prefix insertions

CHART_C_OLD_LINE = "# ── Chart C: Common Trading Date Coverage ────────────────────────────────\n"
CHART_C_NEW_LINE = "# ── Chart C: Common Trading Date Coverage ────────────────────────────────\n_df = align_summary_df.copy()\n"

CHART_D_OLD_LINE = "# ── Chart D: Missing Values After Cleaning ───────────────────────────────\n"
CHART_D_NEW_LINE = "# ── Chart D: Missing Values After Cleaning ───────────────────────────────\n_df = align_summary_df.copy()\n"


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 5 — save _mv_df to CSV
# ════════════════════════════════════════════════════════════════════════════
MV_SAVE_OLD = '''\
fig.savefig(REPORTS_FIGURES / "missing_values_after_cleaning.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: missing_values_after_cleaning.png")'''

MV_SAVE_NEW = '''\
fig.savefig(REPORTS_FIGURES / "missing_values_after_cleaning.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: missing_values_after_cleaning.png")

_mv_df.to_csv(REPORTS_TABLES / "missing_values_after_cleaning_summary.csv", index=False)
print("Saved: missing_values_after_cleaning_summary.csv")'''


# ════════════════════════════════════════════════════════════════════════════
# CHANGE 6 — final audit: add three retention stats columns
# ════════════════════════════════════════════════════════════════════════════
FINAL_AUDIT_OLD = '''\
final_audit = pd.DataFrame([{
    "total_raw_files_found":        total_raw_files,
    "successfully_loaded_files":    successfully_loaded,
    "successfully_cleaned_instruments": successfully_cleaned,
    "common_trading_dates":         common_trading_days,
    "alignment_start_date":         align_start,
    "alignment_end_date":           align_end,
    "combined_panel_rows":          combined_panel_total_rows,
    "individual_cleaned_path":      str(DATA_IND_CLEANED),
    "aligned_output_path":          str(DATA_ALIGNED),
    "tables_output_path":           str(REPORTS_TABLES),
    "figures_output_path":          str(REPORTS_FIGURES),
}])'''

FINAL_AUDIT_NEW = '''\
_overall_pct = align_summary_df["pct_retained_overall_from_raw"]

final_audit = pd.DataFrame([{
    "total_raw_files_found":            total_raw_files,
    "successfully_loaded_files":        successfully_loaded,
    "successfully_cleaned_instruments": successfully_cleaned,
    "common_trading_dates":             common_trading_days,
    "alignment_start_date":             align_start,
    "alignment_end_date":               align_end,
    "combined_panel_rows":              combined_panel_total_rows,
    "alignment_retention_min_overall":  round(_overall_pct.min(), 2),
    "alignment_retention_mean_overall": round(_overall_pct.mean(), 2),
    "alignment_retention_max_overall":  round(_overall_pct.max(), 2),
    "individual_cleaned_path":          str(DATA_IND_CLEANED),
    "aligned_output_path":              str(DATA_ALIGNED),
    "tables_output_path":               str(REPORTS_TABLES),
    "figures_output_path":              str(REPORTS_FIGURES),
}])'''


# ════════════════════════════════════════════════════════════════════════════
# APPLY ALL PATCHES
# ════════════════════════════════════════════════════════════════════════════
PATCH_PAIRS = [
    (CLEAN_FUNC_OLD,    CLEAN_FUNC_NEW),
    (ALIGN_SUMMARY_OLD, ALIGN_SUMMARY_NEW),
    (CHART_B_OLD,       CHART_B_NEW),
    (CHART_C_OLD_LINE,  CHART_C_NEW_LINE),
    (CHART_D_OLD_LINE,  CHART_D_NEW_LINE),
    (MV_SAVE_OLD,       MV_SAVE_NEW),
    (FINAL_AUDIT_OLD,   FINAL_AUDIT_NEW),
]

# NLP/GDELT scrub patterns
NLP_PATTERNS = [
    r"GDELT[^\n]*\n?",
    r"FinBERT[^\n]*\n?",
    r"[Ss]entiment[^\n]*\n?",
    r"\bTwitter\b[^\n]*\n?",
    r"social\s+media[^\n]*\n?",
]

cells_modified = 0
for cell in nb["cells"]:
    src = get_src(cell)
    orig = src

    # Apply string-replacement patches
    for old, new in PATCH_PAIRS:
        src = src.replace(old, new)

    # Scrub NLP references
    for pat in NLP_PATTERNS:
        src = re.sub(pat, "", src, flags=re.IGNORECASE)

    # Fix Chart A: ensure _df = align_summary_df.copy() is right after the comment
    src = re.sub(
        r"(# ── Chart A: Raw vs Cleaned vs Aligned Rows[^\n]*\n)(?!_df = align_summary_df\.copy\(\))",
        r"\1_df = align_summary_df.copy()\n",
        src,
    )

    if src != orig:
        set_src(cell, src)
        cells_modified += 1

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NB02 patched. {cells_modified} cell(s) modified. ({NB.stat().st_size:,} bytes)")

# ── Verification ──────────────────────────────────────────────────────────────
all_text = " ".join(
    get_src(c) for c in nb["cells"]
)
checks = {
    "required-col validation in clean_ohlcv" : "Missing required columns" in all_text,
    "pct_retained_overall_from_raw present"  : "pct_retained_overall_from_raw" in all_text,
    "pct_retained_after_alignment_from_cleaned present": "pct_retained_after_alignment_from_cleaned" in all_text,
    "Chart B uses overall pct"               : "Overall Percentage of Raw Rows" in all_text,
    "mv_df CSV save"                         : "missing_values_after_cleaning_summary.csv" in all_text,
    "final audit has retention stats"        : "alignment_retention_min_overall" in all_text,
    "no GDELT"                               : "GDELT" not in all_text,
    "no FinBERT"                             : "FinBERT" not in all_text,
}
print("\nVerification:")
for check, result in checks.items():
    print(f"  [{'PASS' if result else 'FAIL'}] {check}")
