"""build_nb03_part1.py - feature functions and cell definitions (part 1)"""
import json
from pathlib import Path

def md(src, cid=""):
    return {"cell_type":"markdown","id":cid,"metadata":{},"source":src}
def code(src, cid=""):
    return {"cell_type":"code","execution_count":None,"id":cid,"metadata":{},"outputs":[],"source":src}

BADGES = (
    "![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square) "
    "![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=flat-square) "
    "![pandas](https://img.shields.io/badge/Library-pandas-150458?style=flat-square) "
    "![NumPy](https://img.shields.io/badge/Library-NumPy-013243?style=flat-square) "
    "![matplotlib](https://img.shields.io/badge/Library-matplotlib-11557c?style=flat-square) "
    "![Stage](https://img.shields.io/badge/Stage-Feature%20Engineering-green?style=flat-square) "
    "![Research](https://img.shields.io/badge/Research-Reproducible-brightgreen?style=flat-square) "
    "![Trading](https://img.shields.io/badge/Domain-Algorithmic%20Trading-blueviolet?style=flat-square) "
    "![Author](https://img.shields.io/badge/Author-Prakash%20Ukhalkar-informational?style=flat-square)"
)

PIPELINE = """### Research Pipeline
1. `01_data_collection.ipynb`
2. `02_data_cleaning_alignment.ipynb`
3. `03_feature_engineering.ipynb` \u2190 *You are here*
4. `04_target_creation.ipynb`
5. `05_eda_market_regime.ipynb`
6. `06_baseline_models.ipynb`
7. `07_machine_learning_models.ipynb`
8. `08_deep_learning_models.ipynb`
9. `09_trading_strategy_backtest.ipynb`
10. `10_xai_and_final_results.ipynb`

---
**PhD Research Project** | **Researcher:** Prakash Ukhalkar
**Supervisors:** Dr. Ravikant Zirmite, Dr. Manasi Bhate
**Study Period:** 2016-04-01 to 2026-03-31
**Version:** 1.0 | **Status:** Research Pipeline Stage"""

cells = [

md("\n".join([
    "# Notebook 03: Feature Engineering \u2014 Technical Indicators, Returns, Volatility, and Lag Features",
    "",
    "**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction",
    "",
    BADGES,
    "",
    "---",
    "",
    "## 1. Introduction and Scope",
    "",
    "This notebook is the **third stage** of the research pipeline. It transforms the "
    "cleaned and aligned OHLCV datasets produced by Notebook 02 into a rich, "
    "multi-dimensional feature space suitable for target creation, EDA, ML/DL modelling, "
    "and backtesting.",
    "",
    "### Scope of This Notebook",
    "1. **Return Features** \u2014 Multi-horizon price returns and log returns.",
    "2. **Trend Features** \u2014 Simple and exponential moving averages, cross-ratios.",
    "3. **Momentum Features** \u2014 MACD, RSI, Rate-of-Change.",
    "4. **Volatility Features** \u2014 Rolling std, True Range, ATR.",
    "5. **Bollinger Band Features** \u2014 Width and position.",
    "6. **Candle/Range Features** \u2014 Body, shadows, gap.",
    "7. **Volume Features** \u2014 Only where volume is reliable (stocks; not index series).",
    "8. **Lag Features** \u2014 Temporal lags for selected key features.",
    "",
    "**Reads from:** `data/processed/aligned/*_aligned.csv`",
    "**Writes to:** `data/processed/features/`, `reports/tables/`, `reports/figures/feature_engineering/`",
    "",
    "> **Scope Boundary:** This notebook is limited to OHLCV-based feature engineering. "
    "Target creation, train-test splitting, modelling, backtesting, and explainability "
    "are handled in later notebooks.",
    "",
    "---",
    "",
    PIPELINE,
]), "header-03"),

md("## 2. Library Imports and Project Paths", "md-imports"),

code("""\
import os
from pathlib import Path
from datetime import datetime
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 140)

# ── Project Root Detection ────────────────────────────────────────────────
PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

# ── Paths ─────────────────────────────────────────────────────────────────
DATA_PROCESSED  = PROJECT_ROOT / "data"    / "processed"
DATA_ALIGNED    = DATA_PROCESSED / "aligned"
DATA_FEATURES   = DATA_PROCESSED / "features"
REPORTS_TABLES  = PROJECT_ROOT / "reports" / "tables"
REPORTS_FIGURES = PROJECT_ROOT / "reports" / "figures" / "feature_engineering"

for _p in [DATA_FEATURES, REPORTS_TABLES, REPORTS_FIGURES]:
    _p.mkdir(parents=True, exist_ok=True)

START_DATE   = "2016-04-01"
END_DATE     = "2026-04-01"
RANDOM_STATE = 42

print(f"Project Root    : {PROJECT_ROOT}")
print(f"Aligned Input   : {DATA_ALIGNED}")
print(f"Features Output : {DATA_FEATURES}")
print(f"Figures Output  : {REPORTS_FIGURES}")
print(f"Study Period    : {START_DATE}  \u2192  {END_DATE}  (end exclusive)")
""", "code-imports"),

md("## 3. Load Aligned OHLCV Data from Notebook 02\n\n"
   "Aligned files are loaded from `data/processed/aligned/`. The combined panel file "
   "is excluded — only per-instrument files are processed here.", "md-load"),

code("""\
aligned_files = sorted([
    f for f in DATA_ALIGNED.glob("*_aligned.csv")
    if "combined" not in f.name
])

if not aligned_files:
    raise FileNotFoundError(
        "No aligned OHLCV files found in data/processed/aligned/. "
        "Please run 02_data_cleaning_alignment.ipynb first."
    )

aligned_data = {}
load_records = []

for f in aligned_files:
    # nifty_50_aligned.csv  ->  NIFTY_50
    inst = f.stem.replace("_aligned", "").upper()
    try:
        df = pd.read_csv(f, parse_dates=["Date"])
        aligned_data[inst] = df
        load_records.append({
            "instrument": inst,
            "file":       f.name,
            "rows":       len(df),
            "start_date": str(df["Date"].min().date()),
            "end_date":   str(df["Date"].max().date()),
        })
        print(f"  Loaded  {inst:<14}  {len(df):>5} rows  ({f.name})")
    except Exception as exc:
        print(f"  [ERROR] {inst}: {exc}")

input_summary_df = pd.DataFrame(load_records)
input_summary_df.to_csv(REPORTS_TABLES / "feature_engineering_input_summary.csv", index=False)
print(f"\\nInstruments loaded : {len(aligned_data)}")
input_summary_df
""", "code-load"),

md("## 4. Feature Engineering Design\n\n"
   "The feature set is partitioned into seven conceptual groups:\n\n"
   "| Group | Features |\n"
   "|---|---|\n"
   "| **Returns** | 1D–20D price returns, log return |\n"
   "| **Trend** | SMA/EMA families, Close-to-MA ratios |\n"
   "| **Momentum** | MACD, RSI-14, ROC, Momentum |\n"
   "| **Volatility** | Rolling std (5/10/20/50D), True Range, ATR-14 |\n"
   "| **Bollinger Bands** | Middle, Upper, Lower, Width, Position |\n"
   "| **Candle/Range** | HL-Range, OC-Range, Body, Shadows, Gap |\n"
   "| **Lag** | Lags 1/2/3/5/10 of key features |\n\n"
   "> **Volume Note:** Volume data for index series (Nifty 50, Bank Nifty, Sensex) may be "
   "zero, missing, or inconsistent in Yahoo Finance. Volume-based features should be "
   "interpreted carefully and are primarily meaningful for individual stock instruments.",
   "md-design"),

md("## 5. Feature Engineering Functions\n\n"
   "Each feature group is implemented as a standalone function. "
   "NaN values are **not dropped inside individual functions** — "
   "a controlled trimming step is applied after all features are assembled.", "md-funcs"),

code('''\
# ── Step 0: Input Validation ──────────────────────────────────────────────
def validate_feature_input(df):
    required = ["Date", "Open", "High", "Low", "Close"]
    missing  = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

# ── Step 1: Return Features ───────────────────────────────────────────────
def add_return_features(df):
    df = df.copy()
    for n in [1, 2, 3, 5, 10, 20]:
        df[f"Return_{n}D"] = df["Close"].pct_change(n)
    df["Log_Return_1D"] = np.log(df["Close"] / df["Close"].shift(1))
    return df

# ── Step 2: Trend Features ────────────────────────────────────────────────
def add_trend_features(df):
    df = df.copy()
    for w in [5, 10, 20, 50, 100, 200]:
        df[f"SMA_{w}"] = df["Close"].rolling(w).mean()
    for w in [12, 26, 50]:
        df[f"EMA_{w}"] = df["Close"].ewm(span=w, adjust=False).mean()
    # Ratio features (safe division)
    for ma in ["SMA_20", "SMA_50", "SMA_200"]:
        df[f"Close_to_{ma}"] = np.where(df[ma] != 0, df["Close"] / df[ma], np.nan)
    df["SMA_20_to_SMA_50"]  = np.where(df["SMA_50"]  != 0, df["SMA_20"]  / df["SMA_50"],  np.nan)
    df["SMA_50_to_SMA_200"] = np.where(df["SMA_200"] != 0, df["SMA_50"]  / df["SMA_200"], np.nan)
    return df

# ── Step 3: Momentum Features ─────────────────────────────────────────────
def add_momentum_features(df):
    df = df.copy()
    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"]        = ema12 - ema26
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"]   = df["MACD"] - df["MACD_Signal"]
    # RSI-14
    delta     = df["Close"].diff()
    gain      = delta.clip(lower=0).rolling(14).mean()
    loss      = (-delta.clip(upper=0)).rolling(14).mean()
    rs        = np.where(loss != 0, gain / loss, 0)
    df["RSI_14"] = 100 - (100 / (1 + rs))
    # ROC and Momentum
    prev10 = df["Close"].shift(10)
    df["ROC_10"]      = np.where(prev10 != 0, (df["Close"] - prev10) / prev10 * 100, np.nan)
    df["Momentum_10"] = df["Close"] - prev10
    return df

# ── Step 4: Volatility Features ───────────────────────────────────────────
def add_volatility_features(df):
    df = df.copy()
    log_ret = np.log(df["Close"] / df["Close"].shift(1))
    for w in [5, 10, 20, 50]:
        df[f"Rolling_Volatility_{w}D"] = log_ret.rolling(w).std()
    # True Range
    prev_close = df["Close"].shift(1)
    df["True_Range"] = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - prev_close).abs(),
        (df["Low"]  - prev_close).abs(),
    ], axis=1).max(axis=1)
    df["ATR_14"] = df["True_Range"].rolling(14).mean()
    return df

# ── Step 5: Bollinger Band Features ──────────────────────────────────────
def add_bollinger_features(df):
    df   = df.copy()
    mid  = df["Close"].rolling(20).mean()
    std  = df["Close"].rolling(20).std()
    upper = mid + 2 * std
    lower = mid - 2 * std
    df["BB_Middle_20"]   = mid
    df["BB_Upper_20"]    = upper
    df["BB_Lower_20"]    = lower
    width = upper - lower
    df["BB_Width_20"]    = np.where(mid != 0, width / mid, np.nan)
    df["BB_Position_20"] = np.where(width != 0, (df["Close"] - lower) / width, np.nan)
    return df

# ── Step 6: Candle/Range Features ────────────────────────────────────────
def add_candle_range_features(df):
    df   = df.copy()
    hl   = df["High"] - df["Low"]
    df["High_Low_Range"]  = np.where(df["Close"] != 0, hl / df["Close"], np.nan)
    df["Open_Close_Range"]= np.where(df["Open"]  != 0, (df["Close"] - df["Open"]) / df["Open"], np.nan)
    df["Candle_Body"]     = (df["Close"] - df["Open"]).abs()
    df["Upper_Shadow"]    = df["High"] - df[["Open","Close"]].max(axis=1)
    df["Lower_Shadow"]    = df[["Open","Close"]].min(axis=1) - df["Low"]
    df["Body_to_Range"]   = np.where(hl != 0, df["Candle_Body"] / hl, np.nan)
    df["Gap_Open"]        = np.where(df["Close"].shift(1) != 0,
                                     (df["Open"] - df["Close"].shift(1)) / df["Close"].shift(1),
                                     np.nan)
    return df

# ── Step 7: Volume Features ───────────────────────────────────────────────
def add_volume_features(df):
    df = df.copy()
    if "Volume" not in df.columns:
        df["Volume_Features_Available"] = False
        return df
    vol = pd.to_numeric(df["Volume"], errors="coerce")
    usable = vol.notna().sum() > 0 and (vol > 0).sum() > 0
    if not usable:
        df["Volume_Features_Available"] = False
        return df
    df["Volume_Change_1D"]   = vol.pct_change()
    df["Volume_SMA_20"]      = vol.rolling(20).mean()
    df["Volume_Ratio_20"]    = np.where(df["Volume_SMA_20"] != 0,
                                         vol / df["Volume_SMA_20"], np.nan)
    df["Volume_Features_Available"] = True
    return df

# ── Step 8: Lag Features ──────────────────────────────────────────────────
LAG_COLS = ["Return_1D", "Log_Return_1D", "Rolling_Volatility_20D",
            "RSI_14", "MACD", "BB_Width_20"]
LAG_PERIODS = [1, 2, 3, 5, 10]

def add_lag_features(df, columns=None, lags=None):
    df = df.copy()
    cols = columns or [c for c in LAG_COLS if c in df.columns]
    for col in cols:
        for lag in (lags or LAG_PERIODS):
            df[f"{col}_Lag_{lag}"] = df[col].shift(lag)
    return df

# ── Master Orchestrator ───────────────────────────────────────────────────
def engineer_features(df):
    validate_feature_input(df)
    df = df.sort_values("Date").reset_index(drop=True)
    df = add_return_features(df)
    df = add_trend_features(df)
    df = add_momentum_features(df)
    df = add_volatility_features(df)
    df = add_bollinger_features(df)
    df = add_candle_range_features(df)
    df = add_volume_features(df)
    df = add_lag_features(df)
    # Replace inf/-inf with NaN
    df = df.replace([np.inf, -np.inf], np.nan)
    df["Feature_Engineering_Timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return df

print("Feature functions defined.")
''', "code-funcs"),
]

# save part 1
data = {"cells": cells, "_part": 1}
Path(__file__).parent.parent / "tools" / "_nb03_cells_part1.json"
out = Path(__file__).parent / "_nb03_cells_part1.json"
out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
print(f"Part 1 saved: {len(cells)} cells  ({out.stat().st_size:,} bytes)")
