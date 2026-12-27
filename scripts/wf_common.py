"""Shared pieces for the walk-forward runners (classical and neural).

Protocol
--------
* Anchored expanding window: the model trained on rows [0, train_end - purge) predicts the
  next `step` rows, then the window rolls forward by `step`.
* `purge` rows between the last training row and the first test row guard against label
  overlap (the label of row t uses Close(t+1)).
* Scalers and any fitting step see the training window only.
* No quantity computed on a test block is ever used to choose anything.

Feature sets
------------
  stationary  returns, ratios, oscillators, volatility and price-unit columns divided by
              Close; raw price levels are removed (primary set).
  original    the feature list used in notebooks 07 and 08 (ablation).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
import os

UNIVERSE = os.environ.get("WF_UNIVERSE", "india")  # "india" (default) or "us"
_SFX = "" if UNIVERSE == "india" else f"_{UNIVERSE}"
REGIME_DIR = ROOT / "data" / "processed" / f"regime{_SFX}"
BASELINE_DIR = ROOT / "data" / "processed" / f"baselines{_SFX}"
WF_DIR = ROOT / "data" / "processed" / f"wf{_SFX}"
TABLES = ROOT / "reports" / "tables" / ("" if UNIVERSE == "india" else UNIVERSE)
TABLES.mkdir(parents=True, exist_ok=True)

INSTRUMENTS = {"india": ["axis_bank", "bank_nifty", "hdfc_bank", "icici_bank", "infosys",
                         "kotak_bank", "nifty_50", "reliance", "sbi", "sensex", "tcs"],
               "us": ["sp500", "nasdaq", "dow", "aapl", "msft", "jpm", "xom", "jnj", "wmt", "bac", "pg"]
               }[UNIVERSE]

TARGET_DIR, TARGET_RET = "Target_Direction_1D", "Target_Return_1D"
META_KEEP = ["Date", "Instrument_Name", TARGET_RET, TARGET_DIR,
             "Trend_Regime", "Volatility_Regime", "Combined_Regime"]

_EXCL_META = ["Date", "Instrument_Name", "Ticker", "Asset_Type", "Market", "Data_Source",
              "Download_Timestamp", "Feature_Engineering_Timestamp",
              "Target_Creation_Timestamp", "Baseline_Signal_Timestamp"]
_EXCL_TARGET = ["Next_Close_H1", TARGET_RET, TARGET_DIR, "Target_Signal_Fixed",
                "Target_Signal_VolAdj", "Volatility_Threshold"]
_EXCL_RESULT_KEYS = ["Signal_", "Strategy_", "Cumulative_", "Trades", "Position", "Cost",
                     "Net_Return", "ML_", "DL_"]
_EXCL_REGIME = ["Trend_Regime", "Volatility_Regime", "Combined_Regime"]

# Raw price levels: non-stationary, removed from the stationary set.
PRICE_LEVELS = ["Adj Close", "Close", "Open", "High", "Low", "Running_Max", "SMA_5", "SMA_10",
                "SMA_20", "SMA_50", "SMA_100", "SMA_200", "EMA_12", "EMA_26", "EMA_50",
                "BB_Middle_20", "BB_Upper_20", "BB_Lower_20"]
# Columns in price units: divided by Close in the stationary set.
PRICE_UNITS = ["ATR_14", "True_Range", "Upper_Shadow", "Lower_Shadow", "Candle_Body",
               "Momentum_10", "MACD", "MACD_Signal", "MACD_Hist",
               "MACD_Lag_1", "MACD_Lag_2", "MACD_Lag_3", "MACD_Lag_5", "MACD_Lag_10"]


def load_instrument(name: str) -> pd.DataFrame:
    df = pd.read_csv(REGIME_DIR / f"{name}_regime.csv", parse_dates=["Date"])
    return df.sort_values("Date").reset_index(drop=True)


def original_feature_columns(df: pd.DataFrame) -> list[str]:
    res = [c for c in df.columns if any(k in c for k in _EXCL_RESULT_KEYS)]
    excl = set(_EXCL_META + _EXCL_TARGET + res + _EXCL_REGIME)
    return [c for c in df.select_dtypes(include=[np.number]).columns if c not in excl]


def build_features(df: pd.DataFrame, feature_set: str) -> tuple[pd.DataFrame, list[str]]:
    """Return the frame with the chosen features, and their column names."""
    base = original_feature_columns(df)
    if feature_set == "original":
        return df, base
    out = df.copy()
    cols = [c for c in base if c not in PRICE_LEVELS and c not in PRICE_UNITS and c != "Volume"]
    for c in PRICE_UNITS:
        if c in out.columns:
            out[c + "_norm"] = out[c] / out["Close"]
            cols.append(c + "_norm")
    if "Volume" in out.columns and out["Volume"].gt(0).mean() > 0.5:
        # causal: today's volume against the previous 20 days' mean
        prev = out["Volume"].shift(1).rolling(20, min_periods=10).mean()
        out["Volume_ratio"] = np.log((out["Volume"] + 1.0) / (prev + 1.0))
        cols.append("Volume_ratio")
    return out, cols


def make_folds(n_rows: int, init: int, step: int, purge: int = 1):
    """Yield dicts with train/test index ranges (end exclusive)."""
    folds, start, k = [], init, 0
    while start < n_rows:
        end = min(start + step, n_rows)
        folds.append({"fold": k, "train_end": start - purge, "test_start": start, "test_end": end})
        start, k = end, k + 1
    return folds


def prepare(name: str, feature_set: str):
    """Load, build features, drop rows with missing features or target."""
    df = load_instrument(name)
    df, cols = build_features(df, feature_set)
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=cols + [TARGET_DIR, TARGET_RET]).reset_index(drop=True)
    return df, cols


def assert_no_overlap(df: pd.DataFrame, fold: dict):
    tr_last = df["Date"].iloc[fold["train_end"] - 1]
    te_first = df["Date"].iloc[fold["test_start"]]
    assert tr_last < te_first, f"train/test overlap in fold {fold['fold']}"
    assert fold["train_end"] <= fold["test_start"], "training window runs into the test block"


def output_frame(df: pd.DataFrame, fold: dict) -> pd.DataFrame:
    keep = [c for c in META_KEEP if c in df.columns]
    out = df.iloc[fold["test_start"]:fold["test_end"]][keep].copy().reset_index(drop=True)
    out["Fold"] = fold["fold"]
    return out


def add_model_columns(out: pd.DataFrame, prefix: str, name: str, prob: np.ndarray) -> None:
    """Same column names as notebooks 07/08 so downstream code runs unchanged."""
    pred = (prob >= 0.5).astype(int)
    out[f"{prefix}_{name}_Pred_Direction"] = pred
    out[f"{prefix}_{name}_Pred_Prob"] = prob
    out[f"{prefix}_{name}_Signal_LongOnly"] = np.where(pred == 1, 1, 0)
    out[f"{prefix}_{name}_Signal_LongShort"] = np.where(pred == 1, 1, -1)
