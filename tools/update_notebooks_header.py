"""
update_notebooks_header.py
Injects consistent title, badges, pipeline context, and imports into NB02-NB10.
Run from project root: python tools/update_notebooks_header.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
NB_DIR = ROOT / "notebooks"

KERNELSPEC = {
    "display_name": "algo-trading",
    "language": "python",
    "name": "python3",
}
LANG_INFO = {
    "codemirror_mode": {"name": "ipython", "version": 3},
    "file_extension": ".py",
    "mimetype": "text/x-python",
    "name": "python",
    "nbconvert_exporter": "python",
    "pygments_lexer": "ipython3",
    "version": "3.10.11",
}

BADGES = (
    "![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square) "
    "![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=flat-square) "
    "![pandas](https://img.shields.io/badge/Library-pandas-150458?style=flat-square) "
    "![Stage](https://img.shields.io/badge/Stage-{stage}-green?style=flat-square) "
    "![Research](https://img.shields.io/badge/Research-Reproducible-brightgreen?style=flat-square) "
    "![Trading](https://img.shields.io/badge/Domain-Algorithmic%20Trading-blueviolet?style=flat-square) "
    "![Author](https://img.shields.io/badge/Author-Prakash%20Ukhalkar-informational?style=flat-square)"
)

PIPELINE = [
    ("01", "Market Data Collection"),
    ("02", "Data Cleaning & Alignment"),
    ("03", "Feature Engineering"),
    ("04", "Target Creation"),
    ("05", "EDA & Market Regime Analysis"),
    ("06", "Baseline Rule-Based Models"),
    ("07", "Machine Learning Models"),
    ("08", "Deep Learning Models"),
    ("09", "Trading Strategy Backtest"),
    ("10", "XAI & Final Results"),
]

STAGE_MAP = {
    "02": "Data%20Cleaning",
    "03": "Feature%20Engineering",
    "04": "Target%20Creation",
    "05": "EDA%20%26%20Regime",
    "06": "Baseline%20Models",
    "07": "ML%20Models",
    "08": "DL%20Models",
    "09": "Backtesting",
    "10": "XAI%20%26%20Results",
}

NOTEBOOK_META = {
    "02": {
        "title":    "Notebook 02: Data Cleaning & Alignment — OHLCV Validation and Time Alignment",
        "scope":    (
            "This notebook is the **second stage** of the research pipeline. "
            "It loads raw OHLCV CSVs saved by Notebook 01, performs missing-value "
            "handling, duplicate removal, and cross-instrument date alignment to produce "
            "a clean, unified dataset for feature engineering."
        ),
        "scope_items": [
            "**Load Raw OHLCV** — Read files from `data/raw/market/`.",
            "**Quality Checks** — Flag duplicates, nulls, and structural anomalies.",
            "**Date Alignment** — Intersect trading dates across all instruments.",
            "**Save Cleaned Data** — Write aligned CSVs to `data/processed/`.",
        ],
        "reads":  "`data/raw/market/*_ohlcv.csv`",
        "writes": "`data/processed/*_cleaned.csv`",
        "fig_dir": "data_cleaning",
    },
    "03": {
        "title":    "Notebook 03: Feature Engineering — Technical Indicators and Lag Features",
        "scope":    (
            "This notebook is the **third stage** of the research pipeline. "
            "It transforms cleaned OHLCV data into a rich feature space comprising "
            "momentum, trend, volatility, and lag-based predictors."
        ),
        "scope_items": [
            "**Price-Based Features** — Returns, SMAs, EMAs, MACD.",
            "**Volatility Features** — Rolling standard deviation, ATR-proxy.",
            "**Oscillators** — RSI(14), Bollinger Bands.",
            "**Lag Features** — Past returns and volatility at lags 1, 2, 3, 5.",
            "**Save** — Feature-enriched CSVs to `data/processed/`.",
        ],
        "reads":  "`data/processed/*_cleaned.csv`",
        "writes": "`data/processed/*_features.csv`",
        "fig_dir": "feature_engineering",
    },
    "04": {
        "title":    "Notebook 04: Target Creation — Prediction Labels for ML/DL Models",
        "scope":    (
            "This notebook is the **fourth stage** of the research pipeline. "
            "It defines and attaches the target variables (labels) that ML and DL "
            "models will learn to predict."
        ),
        "scope_items": [
            "**Binary Target** — Next-day direction (Up=1 / Down=0).",
            "**Ternary Target** — Buy / Hold / Sell signal with a threshold.",
            "**Target Distribution Check** — Class balance audit.",
            "**Save** — Modelling-ready CSVs to `data/processed/`.",
        ],
        "reads":  "`data/processed/*_features.csv`",
        "writes": "`data/processed/*_modeling.csv`",
        "fig_dir": "target_creation",
    },
    "05": {
        "title":    "Notebook 05: EDA & Market Regime Analysis — Exploratory Analysis",
        "scope":    (
            "This notebook is the **fifth stage** of the research pipeline. "
            "It performs comprehensive exploratory data analysis and identifies "
            "market regimes using moving-average crossovers and volatility clustering."
        ),
        "scope_items": [
            "**Price Trend Visualisation** — Long-run price series with regime shading.",
            "**Drawdown Analysis** — Maximum drawdown per instrument.",
            "**Market Regime Classification** — Bull / Bear / Sideways via SMA crossover.",
            "**Correlation Analysis** — Inter-feature and inter-instrument correlations.",
            "**Save** — Regime-labelled CSVs to `data/processed/`.",
        ],
        "reads":  "`data/processed/*_modeling.csv`",
        "writes": "`data/processed/*_regime.csv`",
        "fig_dir": "eda_regime",
    },
    "06": {
        "title":    "Notebook 06: Baseline Rule-Based Models — Benchmark Strategies",
        "scope":    (
            "This notebook is the **sixth stage** of the research pipeline. "
            "It implements classical technical-analysis trading rules as baselines "
            "against which ML/DL models will be compared."
        ),
        "scope_items": [
            "**SMA Crossover** — Short MA crosses long MA.",
            "**RSI Strategy** — Overbought / oversold thresholds.",
            "**MACD Crossover** — Signal-line crossover rule.",
            "**Buy-and-Hold Benchmark** — Passive long-only reference.",
            "**Performance Metrics** — Sharpe, total return, max drawdown.",
        ],
        "reads":  "`data/processed/*_regime.csv`",
        "writes": "`reports/tables/baseline_performance.csv`",
        "fig_dir": "baseline_models",
    },
    "07": {
        "title":    "Notebook 07: Machine Learning Models — Classification and Prediction",
        "scope":    (
            "This notebook is the **seventh stage** of the research pipeline. "
            "It trains and evaluates classical ML classifiers on the engineered feature set."
        ),
        "scope_items": [
            "**Models** — Logistic Regression, Random Forest, XGBoost, LightGBM, SVM.",
            "**Time-Series Split** — Walk-forward train/test to prevent look-ahead bias.",
            "**Evaluation** — Accuracy, Precision, Recall, F1, ROC-AUC.",
            "**Feature Importance** — Tree-based importance rankings.",
            "**Save** — Predictions and metrics to `data/processed/` and `reports/tables/`.",
        ],
        "reads":  "`data/processed/*_regime.csv`",
        "writes": "`data/processed/*_ml_predictions.csv`",
        "fig_dir": "ml_models",
    },
    "08": {
        "title":    "Notebook 08: Deep Learning Models — LSTM, GRU, and CNN-LSTM",
        "scope":    (
            "This notebook is the **eighth stage** of the research pipeline. "
            "It trains sequence-based deep learning architectures on the OHLCV feature set."
        ),
        "scope_items": [
            "**Models** — LSTM, GRU, BiLSTM, CNN-LSTM, Attention-LSTM.",
            "**Sequence Construction** — Sliding-window approach (window=20 days).",
            "**Callbacks** — EarlyStopping to prevent overfitting.",
            "**Evaluation** — Same metrics as ML stage for direct comparison.",
            "**Save** — Model predictions to `data/processed/`.",
        ],
        "reads":  "`data/processed/*_regime.csv`",
        "writes": "`data/processed/*_dl_predictions.csv`",
        "fig_dir": "dl_models",
    },
    "09": {
        "title":    "Notebook 09: Trading Strategy Backtest — Risk-Aware Performance Evaluation",
        "scope":    (
            "This notebook is the **ninth stage** of the research pipeline. "
            "It converts ML/DL model predictions into executable trading signals and "
            "evaluates their risk-adjusted performance."
        ),
        "scope_items": [
            "**Signal Generation** — Long/flat signals from model predictions.",
            "**Transaction Costs** — Round-trip cost of 0.05% per trade.",
            "**Risk Metrics** — Sharpe ratio, Calmar ratio, maximum drawdown, win rate.",
            "**Benchmark Comparison** — Strategy vs. Buy-and-Hold and rule-based baselines.",
            "**Save** — Backtest results to `reports/tables/`.",
        ],
        "reads":  "`data/processed/*_ml_predictions.csv`, `*_dl_predictions.csv`",
        "writes": "`reports/tables/backtest_results.csv`",
        "fig_dir": "backtest",
    },
    "10": {
        "title":    "Notebook 10: XAI & Final Results — Explainability and Research Conclusions",
        "scope":    (
            "This notebook is the **final stage** of the research pipeline. "
            "It applies explainability methods to the best-performing models and "
            "consolidates all experimental results into the research conclusions."
        ),
        "scope_items": [
            "**SHAP Analysis** — Global and local feature attribution for ML models.",
            "**LIME** — Local instance-level explanations.",
            "**Attention Weights** — Visualisation of temporal attention in DL models.",
            "**Result Consolidation** — Full comparison table across all models.",
            "**Research Conclusions** — Key findings, limitations, and future directions.",
        ],
        "reads":  "All `data/processed/` prediction files and `reports/tables/` metrics.",
        "writes": "`reports/tables/final_results_summary.csv`, `reports/paper_draft/`",
        "fig_dir": "xai_results",
    },
}

IMPORTS_SETUP = '''\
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

# ── Project Root Detection ────────────────────────────────────────────────
PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

# ── Directory Setup (mirrors Notebook 01) ────────────────────────────────
DATA_RAW_MARKET  = PROJECT_ROOT / "data"    / "raw"     / "market"
DATA_PROCESSED   = PROJECT_ROOT / "data"    / "processed"
REPORTS_TABLES   = PROJECT_ROOT / "reports" / "tables"
REPORTS_FIGURES  = PROJECT_ROOT / "reports" / "figures" / "{fig_dir}"

for _p in [DATA_RAW_MARKET, DATA_PROCESSED, REPORTS_TABLES, REPORTS_FIGURES]:
    _p.mkdir(parents=True, exist_ok=True)

# ── Research Constants (fixed for reproducibility) ────────────────────────
START_DATE   = "2016-04-01"
END_DATE     = "2026-04-01"   # yfinance end-date is exclusive
DATA_SOURCE  = "Yahoo Finance via yfinance"
RANDOM_STATE = 42

print(f"Project Root    : {{PROJECT_ROOT}}")
print(f"Processed Data  : {{DATA_PROCESSED}}")
print(f"Tables Output   : {{REPORTS_TABLES}}")
print(f"Figures Output  : {{REPORTS_FIGURES}}")
print(f"Study Period    : {{START_DATE}}  →  {{END_DATE}}  (end exclusive)")
'''

def make_header_cell(nb_num, meta):
    stage = STAGE_MAP.get(nb_num, "Processing")
    badges = BADGES.format(stage=stage)

    pipeline_lines = []
    for num, label in PIPELINE:
        fname = f"0{num}" if int(num) < 10 else num
        short = f"{fname}_{label.lower().replace(' ', '_').replace('&', 'and').replace('/', '_')}"
        marker = " ← *You are here*" if num == nb_num else ""
        pipeline_lines.append(f"{int(num)}. `{short}.ipynb`{marker}")
    pipeline_md = "\n".join(pipeline_lines)

    scope_items = "\n".join(f"{i+1}. {s}" for i, s in enumerate(meta["scope_items"]))

    source = f"""\
# {meta['title']}

**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction

{badges}

---

## 1. Introduction and Scope

{meta['scope']}

### Scope of This Notebook
{scope_items}

**Reads from:** {meta['reads']}

**Writes to:** {meta['writes']}

> **Scope Boundary:** This notebook does not perform data collection, modelling outside its \
designated stage, sentiment analysis, or NLP processing.

---

### Research Pipeline

{pipeline_md}

---

**PhD Research Project**
**Researcher:** Prakash Ukhalkar
**Supervisors:** Dr. Ravikant Zirmite, Dr. Manasi Bhate
**Study Period:** 2016-04-01 to 2026-03-31
**Version:** 3.0 (Definitive Upgrade) | **Status:** Execution Ready\
"""
    return {"cell_type": "markdown", "id": f"header-{nb_num}", "metadata": {}, "source": source}


def make_imports_cell(nb_num, meta):
    src = IMPORTS_SETUP.format(fig_dir=meta["fig_dir"])
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": f"imports-{nb_num}",
        "metadata": {},
        "outputs": [],
        "source": src,
    }


def rebuild_notebook(nb_num, meta, existing_nb):
    """Replace header + imports cells; preserve all remaining domain cells."""
    old_cells = existing_nb.get("cells", [])

    # Drop old header/pipeline/imports cells (first markdown and first code block)
    # Strategy: skip leading markdown cells and the first code cell
    content_cells = []
    skipped_md = 0
    skipped_code = 0
    for cell in old_cells:
        ct = cell["cell_type"]
        if ct == "markdown" and skipped_md < 3:
            skipped_md += 1
            continue
        if ct == "code" and skipped_code < 1:
            skipped_code += 1
            continue
        content_cells.append(cell)

    new_cells = [
        make_header_cell(nb_num, meta),
        make_imports_cell(nb_num, meta),
    ] + content_cells

    # Re-assign clean IDs
    for i, c in enumerate(new_cells):
        c["id"] = c.get("id") or f"cell-{nb_num}-{i:03d}"

    return {
        "cells": new_cells,
        "metadata": {"kernelspec": KERNELSPEC, "language_info": LANG_INFO},
        "nbformat": 4,
        "nbformat_minor": 5,
    }


if __name__ == "__main__":
    for nb_num, meta in NOTEBOOK_META.items():
        # Always zero-pad to two digits: 02, 03 … 10
        prefix = nb_num.zfill(2)
        matches = list(NB_DIR.glob(f"{prefix}_*.ipynb"))
        if not matches:
            print(f"  [SKIP] No file found for notebook {nb_num}")
            continue
        nb_file = matches[0]
        existing = json.loads(nb_file.read_text(encoding="utf-8"))
        updated  = rebuild_notebook(nb_num, meta, existing)
        nb_file.write_text(json.dumps(updated, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  [OK]  {nb_file.name}  ({nb_file.stat().st_size:,} bytes)")

    # Also patch NB01 to add the Author badge if missing
    nb01 = NB_DIR / "01_data_collection.ipynb"
    nb01_data = json.loads(nb01.read_text(encoding="utf-8"))
    hdr = nb01_data["cells"][0]["source"]
    if "Author" not in hdr:
        nb01_data["cells"][0]["source"] = hdr.rstrip() + \
            "\n![Author](https://img.shields.io/badge/Author-Prakash%20Ukhalkar-informational?style=flat-square)\n"
        nb01.write_text(json.dumps(nb01_data, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  [PATCH] Author badge added to 01_data_collection.ipynb")
    else:
        print(f"  [OK]  01_data_collection.ipynb — Author badge already present")

    print("\nAll notebooks updated.")
