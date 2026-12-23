"""
build_notebook_02.py  —  Generates notebooks/02_data_cleaning_alignment.ipynb
Run from project root: python tools/build_notebook_02.py
"""
import json
from pathlib import Path

NB_PATH = Path(__file__).parent.parent / "notebooks" / "02_data_cleaning_alignment.ipynb"

KERNELSPEC = {
    "display_name": "algo-trading", "language": "python", "name": "python3",
}
LANG_INFO = {
    "codemirror_mode": {"name": "ipython", "version": 3},
    "file_extension": ".py", "mimetype": "text/x-python",
    "name": "python", "nbconvert_exporter": "python",
    "pygments_lexer": "ipython3", "version": "3.10.11",
}

def md(src, cid=""):
    return {"cell_type": "markdown", "id": cid, "metadata": {}, "source": src}

def code(src, cid=""):
    return {"cell_type": "code", "execution_count": None, "id": cid,
            "metadata": {}, "outputs": [], "source": src}

PIPELINE = """### Research Pipeline
1. `01_data_collection.ipynb`
2. `02_data_cleaning_alignment.ipynb` ← *You are here*
3. `03_feature_engineering.ipynb`
4. `04_target_creation.ipynb`
5. `05_eda_market_regime.ipynb`
6. `06_baseline_models.ipynb`
7. `07_machine_learning_models.ipynb`
8. `08_deep_learning_models.ipynb`
9. `09_trading_strategy_backtest.ipynb`
10. `10_xai_and_final_results.ipynb`

---

**PhD Research Project**
**Researcher:** Prakash Ukhalkar
**Supervisors:** Dr. Ravikant Zirmite, Dr. Manasi Bhate
**Study Period:** 2016-04-01 to 2026-03-31
**Version:** 1.0 | **Status:** Research Pipeline Stage"""

cells = [

# ── 1. HEADER ────────────────────────────────────────────────────────────────
md("""\
# Notebook 02: Data Cleaning and Time Alignment — OHLCV Market Data Preparation

**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction

![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square) \
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=flat-square) \
![pandas](https://img.shields.io/badge/Library-pandas-150458?style=flat-square) \
![Stage](https://img.shields.io/badge/Stage-Data%20Cleaning-green?style=flat-square) \
![Research](https://img.shields.io/badge/Research-Reproducible-brightgreen?style=flat-square) \
![Trading](https://img.shields.io/badge/Domain-Algorithmic%20Trading-blueviolet?style=flat-square) \
![Author](https://img.shields.io/badge/Author-Prakash%20Ukhalkar-informational?style=flat-square)

---

## 1. Introduction and Scope

This notebook is the **second stage** of the research pipeline for the project \
*"Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction"*. \
It loads the raw OHLCV CSV files produced by Notebook 01, performs rigorous \
cleaning and validation, aligns all instruments to a common set of trading dates, \
and exports standardised datasets for use in feature engineering.

### Scope of This Notebook
1. **Load Raw OHLCV** — Read all `*_ohlcv.csv` files from `data/raw/market/`.
2. **Raw Quality Audit** — Report duplicates, missing OHLC, invalid prices per instrument.
3. **Data Cleaning** — Remove duplicates, nulls, zero/negative prices, invalid OHLC rows.
4. **Individual Cleaned Files** — Save per-instrument cleaned CSVs for traceability.
5. **Cross-Instrument Date Alignment** — Intersect trading dates to a common calendar.
6. **Aligned Outputs** — Save per-instrument aligned CSVs and a combined vertical panel.
7. **Visual Audit** — Four charts inspecting cleaning and alignment outcomes.

**Reads from:** `data/raw/market/*_ohlcv.csv`

**Writes to:** `data/processed/individual/`, `data/processed/aligned/`, \
`reports/tables/`, `reports/figures/data_cleaning/`

> **Scope Boundary:** This notebook is limited to OHLCV cleaning, validation, and \
trading-date alignment. Feature engineering, target creation, modeling, backtesting, \
and explainability are handled in later notebooks.

---
""" + PIPELINE, "header-02"),

# ── 2. IMPORTS ───────────────────────────────────────────────────────────────
md("## 2. Library Imports and Project Paths", "md-imports"),

code("""\
import os
from pathlib import Path
from datetime import datetime
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", 100)
pd.set_option("display.width", 120)

# ── Project Root Detection (mirrors Notebook 01) ──────────────────────────
PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

# ── Input Paths ───────────────────────────────────────────────────────────
DATA_RAW_MARKET = PROJECT_ROOT / "data" / "raw" / "market"

# ── Output Paths ──────────────────────────────────────────────────────────
DATA_PROCESSED          = PROJECT_ROOT / "data" / "processed"
DATA_IND_CLEANED        = DATA_PROCESSED / "individual"
DATA_ALIGNED            = DATA_PROCESSED / "aligned"
REPORTS_TABLES          = PROJECT_ROOT / "reports" / "tables"
REPORTS_FIGURES         = PROJECT_ROOT / "reports" / "figures" / "data_cleaning"

for _p in [DATA_IND_CLEANED, DATA_ALIGNED, REPORTS_TABLES, REPORTS_FIGURES]:
    _p.mkdir(parents=True, exist_ok=True)

# ── Research Constants ─────────────────────────────────────────────────────
START_DATE   = "2016-04-01"
END_DATE     = "2026-04-01"   # end date is exclusive in yfinance
RANDOM_STATE = 42

print(f"Project Root       : {PROJECT_ROOT}")
print(f"Raw Market Data    : {DATA_RAW_MARKET}")
print(f"Individual Cleaned : {DATA_IND_CLEANED}")
print(f"Aligned Output     : {DATA_ALIGNED}")
print(f"Tables             : {REPORTS_TABLES}")
print(f"Figures            : {REPORTS_FIGURES}")
""", "code-imports"),

# ── 3. LOAD RAW DATA ─────────────────────────────────────────────────────────
md("""\
## 3. Load Raw Market Data from Notebook 01

Raw OHLCV CSVs saved by `01_data_collection.ipynb` are loaded from \
`data/raw/market/`. If no files are found, a clear error is raised to \
guide the user to run Notebook 01 first.\
""", "md-load"),

code("""\
raw_files = sorted(DATA_RAW_MARKET.glob("*_ohlcv.csv"))

if not raw_files:
    raise FileNotFoundError(
        "No raw OHLCV files found in data/raw/market/. "
        "Please run 01_data_collection.ipynb first."
    )

raw_data = {}
for f in raw_files:
    # Derive instrument name from filename: hdfc_bank_ohlcv.csv → HDFC_BANK
    inst_name = f.stem.replace("_ohlcv", "").upper()
    try:
        df = pd.read_csv(f, parse_dates=["Date"])
        raw_data[inst_name] = df
        print(f"  Loaded  {inst_name:<14} — {len(df):>5} rows  ({f.name})")
    except Exception as exc:
        print(f"  [ERROR] {inst_name}: {exc}")

print(f"\\nTotal files found   : {len(raw_files)}")
print(f"Successfully loaded : {len(raw_data)}")
""", "code-load"),

# ── 4. RAW QUALITY AUDIT ─────────────────────────────────────────────────────
md("""\
## 4. Raw Data Quality Audit

Before cleaning, we record a baseline quality report for every instrument. \
This allows downstream comparison of how much data was removed during cleaning.\
""", "md-raw-audit"),

code("""\
def raw_quality_report(name, df):
    \"\"\"Compute raw quality metrics for a single instrument DataFrame.\"\"\"
    if df.empty:
        return {"instrument": name, "rows_raw": 0}
    ohlc_cols = ["Open", "High", "Low", "Close"]
    vol_col   = "Volume" if "Volume" in df.columns else None

    missing_ohlc   = int(df[ohlc_cols].isna().sum().sum()) if all(c in df.columns for c in ohlc_cols) else -1
    missing_volume = int(df[vol_col].isna().sum())  if vol_col else -1
    zero_volume    = int((df[vol_col] == 0).sum())   if vol_col else -1

    # Invalid OHLC (only where all four columns exist)
    if all(c in df.columns for c in ohlc_cols):
        invalid_high = int((df["High"] < df[["Open", "Close"]].max(axis=1)).sum())
        invalid_low  = int((df["Low"]  > df[["Open", "Close"]].min(axis=1)).sum())
    else:
        invalid_high = invalid_low = -1

    return {
        "instrument":        name,
        "rows_raw":          len(df),
        "start_date_raw":    str(df["Date"].min().date()) if "Date" in df.columns else "N/A",
        "end_date_raw":      str(df["Date"].max().date()) if "Date" in df.columns else "N/A",
        "duplicate_dates_raw": int(df["Date"].duplicated().sum()) if "Date" in df.columns else -1,
        "missing_ohlc_raw":  missing_ohlc,
        "missing_volume_raw":missing_volume,
        "zero_volume_raw":   zero_volume,
        "invalid_high_rows": invalid_high,
        "invalid_low_rows":  invalid_low,
    }

raw_quality_records = [raw_quality_report(n, df) for n, df in raw_data.items()]
raw_quality_df = pd.DataFrame(raw_quality_records)

raw_quality_df.to_csv(REPORTS_TABLES / "raw_data_quality_report.csv", index=False)
print("Raw quality report saved.")
raw_quality_df
""", "code-raw-audit"),

# ── 5. CLEANING FUNCTIONS ────────────────────────────────────────────────────
md("""\
## 5. Data Cleaning Functions

The `clean_ohlcv` function applies six sequential cleaning steps. \
Each step is logged so the number of rows removed at each stage can be traced.\
""", "md-clean-fn"),

code("""\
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
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    n0 = len(df)
    df = df.drop_duplicates(subset=["Date"]).sort_values("Date")
    n1 = len(df)

    ohlc = ["Open", "High", "Low", "Close"]
    df = df.dropna(subset=[c for c in ohlc if c in df.columns])
    n2 = len(df)

    for col in [c for c in ohlc if c in df.columns]:
        df = df[df[col] > 0]
    n3 = len(df)

    if all(c in df.columns for c in ohlc):
        mask_high = df["High"] >= df[["Open", "Close"]].max(axis=1)
        mask_low  = df["Low"]  <= df[["Open", "Close"]].min(axis=1)
        df = df[mask_high & mask_low]
    n4 = len(df)

    df = df.reset_index(drop=True)

    print(f"    raw={n0}  →  dedup={n1}  →  drop_null={n2}  "
          f"→  drop_nonpos={n3}  →  drop_bad_ohlc={n4}")
    return df
""", "code-clean-fn"),

# ── 6. APPLY CLEANING ────────────────────────────────────────────────────────
md("""\
## 6. Individual Instrument Cleaning

Each instrument is cleaned independently and saved to \
`data/processed/individual/` for full traceability before cross-instrument alignment.\
""", "md-clean-apply"),

code("""\
cleaned_data = {}
clean_summary_rows = []

print("Cleaning instruments...")
for name, df in raw_data.items():
    print(f"  {name}")
    cdf = clean_ohlcv(df)

    if cdf.empty:
        print(f"    [WARNING] {name} is empty after cleaning — skipped.")
        continue

    cleaned_data[name] = cdf

    # Save individual cleaned file
    out_path = DATA_IND_CLEANED / f"{name.lower()}_cleaned_individual.csv"
    cdf.to_csv(out_path, index=False)

    rows_raw = len(df)
    rows_clean = len(cdf)
    clean_summary_rows.append({
        "instrument":              name,
        "rows_raw":                rows_raw,
        "rows_after_cleaning":     rows_clean,
        "rows_removed_cleaning":   rows_raw - rows_clean,
        "pct_retained_after_cleaning": round(rows_clean / rows_raw * 100, 2) if rows_raw else 0,
    })

print(f"\\nIndividual cleaned files saved to: {DATA_IND_CLEANED}")
print(f"Instruments retained after cleaning: {len(cleaned_data)}")
""", "code-clean-apply"),

# ── 7. DATE ALIGNMENT ────────────────────────────────────────────────────────
md("""\
## 7. Cross-Instrument Trading Date Alignment

To enable multi-instrument analysis and model training on a consistent feature \
matrix, we compute the **intersection of trading dates** across all cleaned \
instruments and filter every dataset to that common calendar.\
""", "md-align"),

code("""\
# Compute common date intersection
common_dates = None
for name, df in cleaned_data.items():
    dates = set(df["Date"])
    common_dates = dates if common_dates is None else common_dates & dates

if not common_dates:
    raise ValueError("No common trading dates found across instruments.")

common_dates_sorted = sorted(common_dates)
align_start = str(common_dates_sorted[0].date())
align_end   = str(common_dates_sorted[-1].date())
print(f"Common trading dates : {len(common_dates_sorted)}")
print(f"Alignment window     : {align_start}  →  {align_end}")

# Apply alignment and save per-instrument aligned files
aligned_data = {}
panel_frames = []

for name, df in cleaned_data.items():
    adf = df[df["Date"].isin(common_dates)].sort_values("Date").reset_index(drop=True)
    aligned_data[name] = adf

    out_path = DATA_ALIGNED / f"{name.lower()}_aligned.csv"
    adf.to_csv(out_path, index=False)

    # Build panel row
    panel_frames.append(adf)

print(f"\\nAligned files saved to: {DATA_ALIGNED}")
""", "code-align"),

# ── COMBINED PANEL ────────────────────────────────────────────────────────────
md("""\
### 7.1 Combined Aligned Panel Dataset

All aligned instruments are stacked vertically into a single panel dataset. \
This long-format table is convenient for cross-instrument modelling and analysis.\
""", "md-panel"),

code("""\
panel_cols = ["Date", "Instrument_Name", "Ticker", "Asset_Type", "Market",
              "Open", "High", "Low", "Close"]
optional   = ["Adj Close", "Volume"]

combined_rows = []
for name, adf in aligned_data.items():
    row_df = adf.copy()
    # Ensure metadata columns exist (may have been set in NB01)
    if "Instrument_Name" not in row_df.columns:
        row_df["Instrument_Name"] = name
    # Add optional columns with NaN if absent
    for oc in optional:
        if oc not in row_df.columns:
            row_df[oc] = np.nan
    keep = [c for c in panel_cols + optional if c in row_df.columns]
    combined_rows.append(row_df[keep])

combined_panel = pd.concat(combined_rows, ignore_index=True)
combined_panel = combined_panel.sort_values(["Date", "Instrument_Name"]).reset_index(drop=True)

panel_path = DATA_ALIGNED / "combined_aligned_panel.csv"
combined_panel.to_csv(panel_path, index=False)

print(f"Combined panel rows  : {len(combined_panel):,}")
print(f"Instruments in panel : {combined_panel['Instrument_Name'].nunique()}")
print(f"Saved: {panel_path}")
combined_panel.head(10)
""", "code-panel"),

# ── 8. ALIGNMENT SUMMARY ─────────────────────────────────────────────────────
md("""\
## 8. Alignment Quality Audit

A consolidated summary comparing raw → cleaned → aligned row counts for \
every instrument.\
""", "md-align-audit"),

code("""\
align_summary_records = []
raw_rows_map = {r["instrument"]: r["rows_raw"] for r in clean_summary_rows}
clean_rows_map = {r["instrument"]: r["rows_after_cleaning"] for r in clean_summary_rows}

for name, adf in aligned_data.items():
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
    })

align_summary_df = pd.DataFrame(align_summary_records)
align_summary_df.to_csv(REPORTS_TABLES / "data_cleaning_alignment_summary.csv", index=False)
print("Alignment summary saved.")
align_summary_df
""", "code-align-audit"),

# ── 9. VISUAL AUDIT ──────────────────────────────────────────────────────────
md("""\
## 9. Visual Audit of Cleaning and Alignment

Four charts provide a graphical first-level inspection of the cleaning and \
alignment pipeline outcomes. All figures are saved to \
`reports/figures/data_cleaning/`.\
""", "md-visuals"),

# Chart A
code("""\
# ── Chart A: Raw vs Cleaned vs Aligned Rows ──────────────────────────────
_df = align_summary_df.copy()
x   = np.arange(len(_df))
w   = 0.25

fig, ax = plt.subplots(figsize=(13, 5))
ax.bar(x - w, _df["rows_raw"],              width=w, label="Raw",     color="steelblue")
ax.bar(x,     _df["rows_after_cleaning"],   width=w, label="Cleaned", color="darkorange")
ax.bar(x + w, _df["rows_after_alignment"],  width=w, label="Aligned", color="mediumseagreen")
ax.set_xticks(x)
ax.set_xticklabels(_df["instrument"], rotation=45, ha="right")
ax.set_title("Raw vs Cleaned vs Aligned Rows by Instrument",
             fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("Number of Rows")
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "raw_cleaned_aligned_rows.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: raw_cleaned_aligned_rows.png")
""", "code-chart-a"),

# Chart B
code("""\
# ── Chart B: Percentage Retained After Alignment ─────────────────────────
fig, ax = plt.subplots(figsize=(12, 4))
colors = ["tomato" if v < 95 else "mediumseagreen"
          for v in _df["pct_retained_after_alignment"]]
ax.bar(_df["instrument"], _df["pct_retained_after_alignment"],
       color=colors, edgecolor="white")
ax.axhline(100, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
ax.set_title("Percentage of Raw Rows Retained After Full Cleaning + Alignment",
             fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("% Retained")
ax.set_ylim(0, 105)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "pct_retained_after_alignment.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: pct_retained_after_alignment.png")
""", "code-chart-b"),

# Chart C
code("""\
# ── Chart C: Common Trading Date Coverage ────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 4))
ax.bar(_df["instrument"], _df["rows_after_cleaning"],  label="After Cleaning", color="darkorange", alpha=0.8)
ax.bar(_df["instrument"], _df["rows_after_alignment"], label="After Alignment", color="steelblue", alpha=0.85)
ax.set_title("Common Trading Date Coverage — Before and After Alignment",
             fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("Number of Trading Days")
ax.tick_params(axis="x", rotation=45)
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "common_date_alignment_audit.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: common_date_alignment_audit.png")
""", "code-chart-c"),

# Chart D
code("""\
# ── Chart D: Missing Values After Cleaning ───────────────────────────────
_mv = []
for name, df in cleaned_data.items():
    _mv.append({"instrument": name,
                "missing_after_cleaning": int(df[["Open","High","Low","Close"]].isna().sum().sum())})
_mv_df = pd.DataFrame(_mv)

fig, ax = plt.subplots(figsize=(12, 4))
bar_colors = ["tomato" if v > 0 else "mediumseagreen" for v in _mv_df["missing_after_cleaning"]]
ax.bar(_mv_df["instrument"], _mv_df["missing_after_cleaning"],
       color=bar_colors, edgecolor="white")
ax.set_title("Missing Values in OHLC After Cleaning",
             fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("Missing Value Count")
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "missing_values_after_cleaning.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: missing_values_after_cleaning.png")
""", "code-chart-d"),

# ── 10. SAVE OUTPUTS ──────────────────────────────────────────────────────────
md("""\
## 10. Save Cleaned and Aligned Datasets

All outputs have been saved incrementally throughout this notebook. \
This cell confirms final output paths and saves the top-level audit report.\
""", "md-save"),

code("""\
total_raw_files           = len(raw_files)
successfully_loaded       = len(raw_data)
successfully_cleaned      = len(cleaned_data)
common_trading_days       = len(common_dates_sorted)
combined_panel_total_rows = len(combined_panel)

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
}])

final_audit.to_csv(REPORTS_TABLES / "final_data_cleaning_alignment_audit.csv", index=False)
print("Final audit saved.")
display(final_audit.T.rename(columns={0: "Value"}))
""", "code-final-audit"),

# ── 11. KEY FINDINGS ─────────────────────────────────────────────────────────
md("""\
## 11. Key Findings and Next Steps

### Summary of Accomplishments

| Item | Detail |
|---|---|
| **Raw OHLCV files loaded** | From `data/raw/market/` (produced by Notebook 01) |
| **Cleaning applied** | Duplicate dates, missing OHLC, zero/negative prices, invalid High/Low relationships |
| **Individual cleaned files** | Saved to `data/processed/individual/` |
| **Common-date aligned files** | Saved to `data/processed/aligned/` |
| **Combined panel dataset** | Stacked vertical panel for all instruments |
| **Reports saved** | Raw quality report, alignment summary, final audit |
| **Figures saved** | `reports/figures/data_cleaning/` |

### Why These Steps Matter for Reproducible Research
- Saving **individual cleaned files** maintains full provenance before alignment shrinks the date range.
- The **common trading-date intersection** ensures that no instrument contributes more data \
than any other, preventing implicit biases in cross-instrument feature matrices.
- The **combined panel** simplifies bulk loading in later notebooks without re-joining files.
- Fixed research period (**2016-04-01 to 2026-03-31**) ensures consistent comparison \
across all experimental stages.

---

### Next Notebook
**`03_feature_engineering.ipynb`** — Will create technical indicators \
(SMA, EMA, MACD, RSI, Bollinger Bands), rolling return and volatility features, \
and temporal lag features using the aligned cleaned datasets produced here.\
""", "md-conclusion"),
]

# Assign IDs where missing
for i, c in enumerate(cells):
    if not c.get("id"):
        c["id"] = f"cell-02-{i:03d}"

notebook = {
    "cells": cells,
    "metadata": {"kernelspec": KERNELSPEC, "language_info": LANG_INFO},
    "nbformat": 4,
    "nbformat_minor": 5,
}

NB_PATH.write_text(json.dumps(notebook, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Written: {NB_PATH}  ({NB_PATH.stat().st_size:,} bytes)")
