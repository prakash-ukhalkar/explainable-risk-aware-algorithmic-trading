"""
fix_nb01_header.py  —  Replaces NB01's header cell with a clean, correctly ordered version.
Run from project root: python tools/fix_nb01_header.py
"""
import json
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "01_data_collection.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

BADGES = (
    "![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square) "
    "![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?style=flat-square) "
    "![yfinance](https://img.shields.io/badge/Data-yfinance-informational?style=flat-square) "
    "![pandas](https://img.shields.io/badge/Library-pandas-150458?style=flat-square) "
    "![Stage](https://img.shields.io/badge/Stage-Data%20Collection-green?style=flat-square) "
    "![Research](https://img.shields.io/badge/Research-Reproducible-brightgreen?style=flat-square) "
    "![Trading](https://img.shields.io/badge/Domain-Algorithmic%20Trading-blueviolet?style=flat-square) "
    "![Author](https://img.shields.io/badge/Author-Prakash%20Ukhalkar-informational?style=flat-square)"
)

HEADER = "\n".join([
    "# Notebook 01: Market Data Collection \u2014 OHLCV Data for Algorithmic Trading",
    "",
    "**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction",
    "",
    BADGES,
    "",
    "---",
    "",
    "## 1. Introduction and Scope",
    "",
    "This notebook is the **foundation stage** of the research pipeline for the project "
    "*\"Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction\"*. "
    "It focuses exclusively on the systematic acquisition and first-level audit of raw "
    "historical OHLCV (Open, High, Low, Close, Volume) market data.",
    "",
    "### Scope of This Notebook",
    "1. **Market Data Only** \u2014 Price and volume data for Indian indices and stocks.",
    "2. **Fixed Research Window** \u2014 2016-04-01 to 2026-04-01 for full reproducibility.",
    "3. **Instrument Diversity** \u2014 Indices, banking stocks, and liquid non-banking stocks.",
    "4. **Robust Validation** \u2014 Six-point integrity checks on every downloaded dataset.",
    "5. **Visual Audit** \u2014 Four publication-quality charts for first-level data inspection.",
    "6. **Audit Trail** \u2014 Download timestamps and data-source metadata recorded per instrument.",
    "",
    "> **Scope Boundary:** This notebook is limited to OHLCV market data collection and "
    "first-level data audit. Feature engineering, target creation, modeling, backtesting, "
    "and explainability are handled in later notebooks.",
    "",
    "### Research Pipeline",
    "1. `01_data_collection.ipynb` \u2190 *You are here*",
    "2. `02_data_cleaning_alignment.ipynb`",
    "3. `03_feature_engineering.ipynb`",
    "4. `04_target_creation.ipynb`",
    "5. `05_eda_market_regime.ipynb`",
    "6. `06_baseline_models.ipynb`",
    "7. `07_machine_learning_models.ipynb`",
    "8. `08_deep_learning_models.ipynb`",
    "9. `09_trading_strategy_backtest.ipynb`",
    "10. `10_xai_and_final_results.ipynb`",
    "",
    "---",
    "",
    "**PhD Research Project**  ",
    "**Researcher:** Prakash Ukhalkar  ",
    "**Supervisors:** Dr. Ravikant Zirmite, Dr. Manasi Bhate  ",
    "**Study Period:** 2016-04-01 to 2026-03-31  ",
    "**Version:** 1.0 | **Status:** Research Pipeline Stage",
])

nb["cells"][0]["source"] = HEADER
nb["cells"][0]["id"]     = "header-01"

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NB01 header rebuilt. ({NB.stat().st_size:,} bytes)")

# Quick verification
h = nb["cells"][0]["source"]
badge_line = next((l for l in h.split("\n") if "shields.io" in l), "")
print(f"Author in badge line : {'Author' in badge_line}")
print(f"Badge line preview   : {badge_line[:120]}")
