"""
build_notebook_01.py
Generates the improved notebooks/01_data_collection.ipynb
Run from project root: python tools/build_notebook_01.py
"""
import json
from pathlib import Path

NB_PATH = Path(__file__).parent.parent / "notebooks" / "01_data_collection.ipynb"

def md(source):
    return {"cell_type": "markdown", "id": "", "metadata": {}, "source": source}

def code(source, cell_id=""):
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": cell_id,
        "metadata": {},
        "outputs": [],
        "source": source,
    }

cells = [

# ── CELL 1 ── Header + Section 1 ───────────────────────────────────────────
md("""\
# Notebook 01: Market Data Collection — OHLCV Data for Algorithmic Trading

**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction

![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=flat-square)
![yfinance](https://img.shields.io/badge/Data-yfinance-informational?style=flat-square)
![pandas](https://img.shields.io/badge/Library-pandas-150458?style=flat-square)
![Stage](https://img.shields.io/badge/Stage-Data%20Collection-green?style=flat-square)
![Research](https://img.shields.io/badge/Research-Reproducible-brightgreen?style=flat-square)
![Trading](https://img.shields.io/badge/Domain-Algorithmic%20Trading-blueviolet?style=flat-square)

---

## 1. Introduction and Scope

This notebook is the **foundation stage** of the research pipeline for the project \
*"Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction"*. \
It focuses exclusively on the systematic acquisition and first-level audit of raw \
historical OHLCV (Open, High, Low, Close, Volume) market data.

### Scope of This Notebook
1. **Market Data Only** — Price and volume data for Indian indices and stocks.
2. **Fixed Research Window** — 2016-04-01 to 2026-04-01 for full reproducibility.
3. **Instrument Diversity** — Indices, banking stocks, and liquid non-banking stocks.
4. **Robust Validation** — Six-point integrity checks on every downloaded dataset.
5. **Visual Audit** — Four publication-quality charts for first-level data inspection.
6. **Audit Trail** — Download timestamps and data-source metadata recorded per instrument.

> **Scope Boundary:** News, sentiment, NLP (GDELT/FinBERT), feature engineering, \
target creation, and modelling are explicitly excluded from this notebook.\
"""),

# ── CELL 2 ── Section 2 markdown ───────────────────────────────────────────
md("""\
## 2. Library Imports and Project Paths

Standard scientific Python stack plus `yfinance` for market data access \
and `matplotlib` for visual audit charts.\
"""),

# ── CELL 3 ── Imports + paths ───────────────────────────────────────────────
code("""\
import os
from pathlib import Path
from datetime import datetime
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

warnings.filterwarnings("ignore")

# ── Project Root Detection ────────────────────────────────────────────────
PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

# ── Directory Setup ───────────────────────────────────────────────────────
DATA_RAW_MARKET  = PROJECT_ROOT / "data"    / "raw"     / "market"
DATA_PROCESSED   = PROJECT_ROOT / "data"    / "processed"
REPORTS_TABLES   = PROJECT_ROOT / "reports" / "tables"
REPORTS_FIGURES  = PROJECT_ROOT / "reports" / "figures" / "data_collection"

for _p in [DATA_RAW_MARKET, DATA_PROCESSED, REPORTS_TABLES, REPORTS_FIGURES]:
    _p.mkdir(parents=True, exist_ok=True)

print(f"Project Root     : {PROJECT_ROOT}")
print(f"Market Data      : {DATA_RAW_MARKET}")
print(f"Figures Output   : {REPORTS_FIGURES}")
""", "imports-code"),

# ── CELL 4 ── Section 3 markdown ───────────────────────────────────────────
md("""\
## 3. Research Configuration

A fixed temporal window is mandatory for backtesting integrity, \
look-ahead bias prevention, and cross-experiment comparability. \
`END_DATE` is **exclusive** in yfinance — data up to 2026-03-31 is retrieved.\
"""),

# ── CELL 5 ── Config ────────────────────────────────────────────────────────
code("""\
START_DATE   = "2016-04-01"
END_DATE     = "2026-04-01"   # yfinance end date is exclusive; last bar = 2026-03-31
DATA_SOURCE  = "Yahoo Finance via yfinance"
RANDOM_STATE = 42

print(f"Study Window : {START_DATE}  →  {END_DATE}  (end exclusive)")
print(f"Data Source  : {DATA_SOURCE}")
""", "config-code"),

# ── CELL 6 ── Section 4 markdown ───────────────────────────────────────────
md("""\
## 4. Instrument Universe

The universe covers three asset groups within the Indian equity market:
- **Indices** — for broad market regime detection and benchmark comparison.
- **Banking Stocks** — the primary analytical focus of the project.
- **Liquid Non-Banking Stocks** — for cross-sector comparative modelling.\
"""),

# ── CELL 7 ── Instruments ───────────────────────────────────────────────────
code("""\
instruments = [
    # ── Indices ──────────────────────────────────────────────────────────
    {"name": "NIFTY_50",    "ticker": "^NSEI",       "asset_type": "Index", "market": "NSE"},
    {"name": "BANK_NIFTY",  "ticker": "^NSEBANK",    "asset_type": "Index", "market": "NSE"},
    {"name": "SENSEX",      "ticker": "^BSESN",      "asset_type": "Index", "market": "BSE"},
    # ── Banking Stocks ────────────────────────────────────────────────────
    {"name": "HDFC_BANK",   "ticker": "HDFCBANK.NS", "asset_type": "Stock", "market": "NSE"},
    {"name": "ICICI_BANK",  "ticker": "ICICIBANK.NS","asset_type": "Stock", "market": "NSE"},
    {"name": "SBI",         "ticker": "SBIN.NS",     "asset_type": "Stock", "market": "NSE"},
    {"name": "AXIS_BANK",   "ticker": "AXISBANK.NS", "asset_type": "Stock", "market": "NSE"},
    {"name": "KOTAK_BANK",  "ticker": "KOTAKBANK.NS","asset_type": "Stock", "market": "NSE"},
    # ── Liquid Non-Banking Stocks ─────────────────────────────────────────
    {"name": "RELIANCE",    "ticker": "RELIANCE.NS", "asset_type": "Stock", "market": "NSE"},
    {"name": "TCS",         "ticker": "TCS.NS",      "asset_type": "Stock", "market": "NSE"},
    {"name": "INFOSYS",     "ticker": "INFY.NS",     "asset_type": "Stock", "market": "NSE"},
]

instrument_df = pd.DataFrame(instruments)
instrument_df
""", "universe-code"),

# ── CELL 8 ── Section 5 markdown ───────────────────────────────────────────
md("""\
## 5. Robust OHLCV Download Function

The wrapper handles:
- MultiIndex column flattening (common in recent yfinance releases).
- Silent failures — returns an empty DataFrame instead of raising exceptions.\
"""),

# ── CELL 9 ── Download function ─────────────────────────────────────────────
code("""\
def download_ohlcv(ticker, start_date, end_date):
    \"\"\"Download OHLCV data. Returns empty DataFrame on failure.\"\"\"
    try:
        df = yf.download(
            ticker, start=start_date, end=end_date,
            auto_adjust=False, progress=False
        )
        if df.empty:
            return pd.DataFrame()
        # Flatten MultiIndex columns produced by recent yfinance versions
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        return df
    except Exception as exc:
        print(f"  [ERROR] {ticker}: {exc}")
        return pd.DataFrame()
""", "download-func"),

# ── CELL 10 ── Section 6 markdown ──────────────────────────────────────────
md("""\
## 6. OHLCV Data Validation Function

Six checks are applied to every downloaded dataset:
1. Empty DataFrame guard.
2. Required columns (Date, Open, High, Low, Close).
3. Duplicate date rows.
4. Null / NaN values in OHLC columns.
5. Zero or negative price values.
6. Invalid OHLC relationships (High < max(O,C) or Low > min(O,C)).\
"""),

# ── CELL 11 ── Validation function ─────────────────────────────────────────
code("""\
def validate_ohlcv(df):
    \"\"\"Return a list of data-quality issues found in df.\"\"\"
    if df.empty:
        return ["Empty DataFrame"]

    issues = []
    required = ["Date", "Open", "High", "Low", "Close"]

    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        return [f"Missing columns: {missing_cols}"]

    if df["Date"].duplicated().any():
        issues.append("Duplicate dates detected")

    null_counts = df[required[1:]].isna().sum()
    if null_counts.any():
        issues.append(f"Null values: {null_counts[null_counts > 0].to_dict()}")

    for col in required[1:]:
        if (df[col] <= 0).any():
            issues.append(f"Zero/negative values in {col}")

    bad_high = (df["High"] < df[["Open", "Close"]].max(axis=1)).sum()
    if bad_high:
        issues.append(f"Invalid High in {bad_high} rows")

    bad_low = (df["Low"] > df[["Open", "Close"]].min(axis=1)).sum()
    if bad_low:
        issues.append(f"Invalid Low in {bad_low} rows")

    return issues
""", "validation-func"),

# ── CELL 12 ── Section 7 markdown ──────────────────────────────────────────
md("""\
## 7. Download and Save Raw Market Data

Each instrument is downloaded, validated, enriched with audit metadata, \
and saved to `data/raw/market/`. Failed downloads are recorded without \
interrupting the pipeline.\
"""),

# ── CELL 13 ── Download loop ────────────────────────────────────────────────
code("""\
summary_records   = []
downloaded_dfs    = {}          # keep in-memory for visual audit
DOWNLOAD_TIMESTAMP = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

for inst in instruments:
    name   = inst["name"]
    ticker = inst["ticker"]
    print(f"  Downloading  {name:<14} ({ticker})")

    df          = download_ohlcv(ticker, START_DATE, END_DATE)
    val_issues  = validate_ohlcv(df)
    val_status  = ", ".join(val_issues) if val_issues else "No major issues"

    file_path = "FAILED"
    rows = s_date = e_date = 0
    missing = 0

    if not df.empty:
        # Attach audit metadata columns
        df["Instrument_Name"]    = name
        df["Ticker"]             = ticker
        df["Asset_Type"]         = inst["asset_type"]
        df["Market"]             = inst["market"]
        df["Data_Source"]        = DATA_SOURCE
        df["Download_Timestamp"] = DOWNLOAD_TIMESTAMP

        out_path  = DATA_RAW_MARKET / f"{name.lower()}_ohlcv.csv"
        df.to_csv(out_path, index=False)

        file_path = str(out_path.relative_to(PROJECT_ROOT))
        rows      = len(df)
        s_date    = df["Date"].min().strftime("%Y-%m-%d")
        e_date    = df["Date"].max().strftime("%Y-%m-%d")
        missing   = int(df.isna().sum().sum())
        downloaded_dfs[name] = df          # store for plotting

    summary_records.append({
        "instrument":        name,
        "ticker":            ticker,
        "asset_type":        inst["asset_type"],
        "rows":              rows,
        "start_date":        s_date,
        "end_date":          e_date,
        "missing_values":    missing,
        "validation_issues": val_status,
        "file_path":         file_path,
        "download_timestamp":DOWNLOAD_TIMESTAMP,
    })

print(f"\\nDone. {len(downloaded_dfs)}/{len(instruments)} instruments downloaded.")
""", "download-loop"),

# ── CELL 14 ── Section 8 markdown ──────────────────────────────────────────
md("""\
## 8. Data Collection Summary

Tabular overview of every instrument — row counts, date coverage, \
missing values, and validation status.\
"""),

# ── CELL 15 ── Summary table ────────────────────────────────────────────────
code("""\
summary_df = pd.DataFrame(summary_records)
summary_df
""", "summary-table"),

# ── CELL 16 ── Section 9 markdown ──────────────────────────────────────────
md("""\
## 9. Visual Audit of Downloaded Market Data

Four charts provide a first-level graphical inspection of the collected data. \
Only instruments that were **successfully downloaded** are included in the plots. \
All figures are saved to `reports/figures/data_collection/`.

> **Volume note for Indices:** Yahoo Finance does **not** provide reliable trading \
volume for synthetic indices such as Nifty 50, Bank Nifty, and Sensex. \
Volume fields for these instruments are typically zero or absent. \
Volume-based indicators (OBV, VWAP, Chaikin MFI, etc.) should therefore be \
applied **only to individual stock data** in later notebooks, unless index-level \
volume is independently verified from an authoritative exchange feed.\
"""),

# ── CELL 17 ── Chart A ──────────────────────────────────────────────────────
code("""\
# ── Chart A: Data Coverage Bar Chart ─────────────────────────────────────
_plot_df = summary_df[summary_df["rows"] > 0].copy()

fig, ax = plt.subplots(figsize=(12, 5))
ax.bar(_plot_df["instrument"], _plot_df["rows"], color="steelblue", edgecolor="white")
ax.set_title("Data Coverage by Instrument", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Instrument", fontsize=11)
ax.set_ylabel("Number of Trading Days", fontsize=11)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()

_save_path = REPORTS_FIGURES / "data_coverage_by_instrument.png"
fig.savefig(_save_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: {_save_path}")
""", "chart-a"),

# ── CELL 18 ── Chart B ──────────────────────────────────────────────────────
code("""\
# ── Chart B: Normalized Closing Price Trends ──────────────────────────────
fig, ax = plt.subplots(figsize=(14, 6))

for inst_name, df in downloaded_dfs.items():
    _close = pd.to_numeric(df["Close"], errors="coerce").dropna()
    if len(_close) == 0:
        continue
    _norm = _close / _close.iloc[0] * 100
    _dates = pd.to_datetime(df["Date"].iloc[_close.index])
    ax.plot(_dates, _norm, linewidth=1.2, label=inst_name, alpha=0.85)

ax.axhline(100, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
ax.set_title("Normalized Closing Price Trends  (Base = 100 at 2014-01-01)",
             fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Date", fontsize=11)
ax.set_ylabel("Normalized Close Price", fontsize=11)
ax.legend(fontsize=8, ncol=3, loc="upper left")
ax.grid(linestyle="--", alpha=0.4)
fig.tight_layout()

_save_path = REPORTS_FIGURES / "normalized_close_trends.png"
fig.savefig(_save_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: {_save_path}")
""", "chart-b"),

# ── CELL 19 ── Chart C ──────────────────────────────────────────────────────
code("""\
# ── Chart C: Missing Values Audit ────────────────────────────────────────
_mv = summary_df[summary_df["rows"] > 0][["instrument", "missing_values"]].copy()

fig, ax = plt.subplots(figsize=(12, 4))
_colors = ["tomato" if v > 0 else "mediumseagreen" for v in _mv["missing_values"]]
ax.bar(_mv["instrument"], _mv["missing_values"], color=_colors, edgecolor="white")
ax.set_title("Missing Values Audit by Instrument", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Instrument", fontsize=11)
ax.set_ylabel("Total Missing Values", fontsize=11)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()

_save_path = REPORTS_FIGURES / "missing_values_audit.png"
fig.savefig(_save_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: {_save_path}")
""", "chart-c"),

# ── CELL 20 ── Chart D ──────────────────────────────────────────────────────
code("""\
# ── Chart D: Volume Availability Audit ───────────────────────────────────
_vol_records = []
for inst_name, df in downloaded_dfs.items():
    total      = len(df)
    if "Volume" not in df.columns:
        missing_vol = total
        zero_vol    = 0
    else:
        missing_vol = int(df["Volume"].isna().sum())
        zero_vol    = int((df["Volume"] == 0).sum())
    pct_bad = round((missing_vol + zero_vol) / total * 100, 2) if total > 0 else 0.0
    _vol_records.append({
        "instrument":               inst_name,
        "total_rows":               total,
        "missing_volume":           missing_vol,
        "zero_volume":              zero_vol,
        "pct_zero_or_missing_vol":  pct_bad,
    })

volume_audit_df = pd.DataFrame(_vol_records)
display(volume_audit_df)

volume_audit_df.to_csv(REPORTS_TABLES / "volume_audit_summary.csv", index=False)
print("Saved: reports/tables/volume_audit_summary.csv")

fig, ax = plt.subplots(figsize=(12, 4))
_bar_colors = ["tomato" if v > 0 else "mediumseagreen"
               for v in volume_audit_df["pct_zero_or_missing_vol"]]
ax.bar(volume_audit_df["instrument"], volume_audit_df["pct_zero_or_missing_vol"],
       color=_bar_colors, edgecolor="white")
ax.set_title("Volume Availability Audit — % Zero or Missing Volume",
             fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Instrument", fontsize=11)
ax.set_ylabel("% Zero or Missing Volume", fontsize=11)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()

_save_path = REPORTS_FIGURES / "volume_availability_audit.png"
fig.savefig(_save_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: {_save_path}")
""", "chart-d"),

# ── CELL 21 ── Section 10 markdown ─────────────────────────────────────────
md("""\
## 10. Save Metadata, Data Quality Reports, and Figures

Persist all summary tables so downstream notebooks and the research report \
can reference the exact provenance of every dataset.\
"""),

# ── CELL 22 ── Save reports ─────────────────────────────────────────────────
code("""\
summary_df.to_csv(REPORTS_TABLES / "data_collection_summary.csv",  index=False)
instrument_df.to_csv(REPORTS_TABLES / "instrument_universe.csv",   index=False)

print("Reports saved:")
print(f"  {REPORTS_TABLES / 'data_collection_summary.csv'}")
print(f"  {REPORTS_TABLES / 'instrument_universe.csv'}")
print(f"  {REPORTS_TABLES / 'volume_audit_summary.csv'}")
print(f"\\nFigures saved in: {REPORTS_FIGURES}")
""", "save-reports"),

# ── CELL 23 ── Section 11 markdown ─────────────────────────────────────────
md("""\
## 11. Key Findings and Next Steps

### 11.1 Dynamic Audit Summary

The cell below calculates download outcomes dynamically from `summary_df` — \
no counts are hard-coded.\
"""),

# ── CELL 24 ── Final audit summary ─────────────────────────────────────────
code("""\
total_instruments     = len(instrument_df)
successful_downloads  = int((summary_df["rows"] > 0).sum())
failed_downloads      = int((summary_df["rows"] == 0).sum())
major_issue_count     = int((summary_df["validation_issues"] != "No major issues").sum())

final_audit_summary = pd.DataFrame([{
    "total_instruments_attempted":  total_instruments,
    "successful_downloads":         successful_downloads,
    "failed_downloads":             failed_downloads,
    "research_period":              f"{START_DATE} to {END_DATE} (end exclusive)",
    "instruments_with_val_issues":  major_issue_count,
    "raw_data_path":                str(DATA_RAW_MARKET),
    "tables_report_path":           str(REPORTS_TABLES),
    "figures_report_path":          str(REPORTS_FIGURES),
}])

final_audit_summary.to_csv(
    REPORTS_TABLES / "final_data_collection_audit.csv", index=False
)

display(final_audit_summary.T.rename(columns={0: "Value"}))
print("\\nSaved: reports/tables/final_data_collection_audit.csv")
""", "final-audit"),

# ── CELL 25 ── Closing markdown ─────────────────────────────────────────────
md("""\
### 11.2 Summary of Accomplishments

This notebook established the **raw market dataset foundation** for the \
algorithmic trading research pipeline.

| Item | Detail |
|---|---|
| **Instruments collected** | Indian indices, banking stocks, liquid non-banking stocks |
| **Research period** | 2016-04-01 → 2026-03-31 (10 years) |
| **Raw data location** | `data/raw/market/` |
| **Metadata reports** | `reports/tables/` |
| **Visual audit figures** | `reports/figures/data_collection/` |

#### Why This Matters for Reproducible Research
- **Fixed date range** eliminates look-ahead bias across notebook reruns.
- **Validation checks** surface price anomalies before they corrupt features.
- **Metadata columns** create a full data-lineage trail to the source download.
- **Visual audits** provide a first-level sanity check that any co-author \
or reviewer can inspect instantly.

---

### Next Notebook
**`02_data_cleaning_alignment.ipynb`** — Handles market holiday gaps, \
cross-instrument date alignment, duplicate removal, and final preparation \
of cleaned datasets ready for feature engineering.\
"""),

]  # end cells list

# ── Assign sequential IDs ────────────────────────────────────────────────────
for i, cell in enumerate(cells):
    if not cell.get("id"):
        cell["id"] = f"cell-{i:03d}"

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "algo-trading",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.10.11",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

NB_PATH.write_text(json.dumps(notebook, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Written: {NB_PATH}  ({NB_PATH.stat().st_size:,} bytes)")
