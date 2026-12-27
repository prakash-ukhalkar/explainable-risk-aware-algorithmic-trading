"""Build the second-market (US) inputs with the same feature, target and baseline logic as
notebooks 03, 04 and 06, so the walk-forward scripts run unchanged with WF_UNIVERSE=us.

Writes data/processed/regime_us/<name>_regime.csv  (features + targets)
       data/processed/baselines_us/<name>_baseline_signals.csv  (Date, Target_Return_1D, Signal_*)
Prices are split- and dividend-adjusted (auto_adjust). Window matches the India study.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
UNIVERSE = {"sp500": ("^GSPC", "Index"), "nasdaq": ("^IXIC", "Index"), "dow": ("^DJI", "Index"),
            "aapl": ("AAPL", "Stock"), "msft": ("MSFT", "Stock"), "jpm": ("JPM", "Stock"),
            "xom": ("XOM", "Stock"), "jnj": ("JNJ", "Stock"), "wmt": ("WMT", "Stock"),
            "bac": ("BAC", "Stock"), "pg": ("PG", "Stock")}
START, END = "2016-04-01", "2026-04-01"


def features(df: pd.DataFrame, asset: str) -> pd.DataFrame:  # notebook 03, verbatim logic
    df = df.sort_values("Date").reset_index(drop=True).copy()
    c = df["Close"]
    for n in [1, 2, 3, 5, 10, 20]: df[f"Return_{n}D"] = c.pct_change(n)
    df["Log_Return_1D"] = np.log(c / c.shift(1))
    for w in [5, 10, 20, 50, 100, 200]: df[f"SMA_{w}"] = c.rolling(w).mean()
    for w in [12, 26, 50]: df[f"EMA_{w}"] = c.ewm(span=w, adjust=False).mean()
    for ma in ["SMA_20", "SMA_50", "SMA_200"]: df[f"Close_to_{ma}"] = np.where(df[ma] != 0, c / df[ma], np.nan)
    df["SMA_20_to_SMA_50"] = np.where(df["SMA_50"] != 0, df["SMA_20"] / df["SMA_50"], np.nan)
    df["SMA_50_to_SMA_200"] = np.where(df["SMA_200"] != 0, df["SMA_50"] / df["SMA_200"], np.nan)
    df["MACD"] = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]
    d = c.diff(); g = d.clip(lower=0).rolling(14).mean(); l = (-d.clip(upper=0)).rolling(14).mean()
    df["RSI_14"] = np.where((l == 0) & (g > 0), 100.0, np.where((g == 0) & (l > 0), 0.0,
                   np.where(l != 0, 100 - 100 / (1 + g / l), np.nan)))
    p10 = c.shift(10)
    df["ROC_10"] = np.where(p10 != 0, (c - p10) / p10 * 100, np.nan); df["Momentum_10"] = c - p10
    lr = np.log(c / c.shift(1))
    for w in [5, 10, 20, 50]: df[f"Rolling_Volatility_{w}D"] = lr.rolling(w).std()
    pc = c.shift(1)
    df["True_Range"] = pd.concat([df["High"] - df["Low"], (df["High"] - pc).abs(), (df["Low"] - pc).abs()], axis=1).max(axis=1)
    df["ATR_14"] = df["True_Range"].rolling(14).mean()
    mid, sd = c.rolling(20).mean(), c.rolling(20).std(); up, lo = mid + 2 * sd, mid - 2 * sd
    df["BB_Middle_20"], df["BB_Upper_20"], df["BB_Lower_20"] = mid, up, lo
    df["BB_Width_20"] = np.where(mid != 0, (up - lo) / mid, np.nan)
    df["BB_Position_20"] = np.where((up - lo) != 0, (c - lo) / (up - lo), np.nan)
    hl = df["High"] - df["Low"]
    df["High_Low_Range"] = np.where(c != 0, hl / c, np.nan)
    df["Open_Close_Range"] = np.where(df["Open"] != 0, (c - df["Open"]) / df["Open"], np.nan)
    df["Candle_Body"] = (c - df["Open"]).abs()
    df["Upper_Shadow"] = df["High"] - df[["Open", "Close"]].max(axis=1)
    df["Lower_Shadow"] = df[["Open", "Close"]].min(axis=1) - df["Low"]
    df["Body_to_Range"] = np.where(hl != 0, df["Candle_Body"] / hl, np.nan)
    df["Gap_Open"] = np.where(pc != 0, (df["Open"] - pc) / pc, np.nan)
    vol = pd.to_numeric(df["Volume"], errors="coerce")
    ok = asset == "Stock" and vol.notna().sum() > 0 and (vol > 0).mean() >= 0.80
    if ok:
        df["Volume_Change_1D"] = vol.pct_change(); df["Volume_SMA_20"] = vol.rolling(20).mean()
        df["Volume_Ratio_20"] = np.where(df["Volume_SMA_20"] != 0, vol / df["Volume_SMA_20"], np.nan)
    else:
        df["Volume"] = 0.0  # indices: no volume features, as in the India study
    for col in ["Return_1D", "Log_Return_1D", "Rolling_Volatility_20D", "RSI_14", "MACD", "BB_Width_20"]:
        for lag in [1, 2, 3, 5, 10]: df[f"{col}_Lag_{lag}"] = df[col].shift(lag)
    df = df.replace([np.inf, -np.inf], np.nan)
    eng = [x for x in df.columns if x not in {"Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"}
           and pd.api.types.is_numeric_dtype(df[x])]
    return df.dropna(subset=eng).reset_index(drop=True)


def targets(df: pd.DataFrame) -> pd.DataFrame:  # notebook 04
    df = df.copy()
    df["Next_Close_H1"] = df["Close"].shift(-1)
    df["Target_Return_1D"] = df["Next_Close_H1"] / df["Close"] - 1
    df["Target_Direction_1D"] = np.where(df["Target_Return_1D"] > 0, 1, 0)
    df["Target_Signal_Fixed"] = np.select([df["Target_Return_1D"] > 0.0025, df["Target_Return_1D"] < -0.0025], [1, -1], 0)
    df["Volatility_Threshold"] = df["Rolling_Volatility_20D"] * 0.25
    df["Target_Signal_VolAdj"] = np.select([df["Target_Return_1D"] > df["Volatility_Threshold"],
                                            df["Target_Return_1D"] < -df["Volatility_Threshold"]], [1, -1], 0)
    return df.dropna(subset=["Target_Return_1D"]).reset_index(drop=True)


def baselines(df: pd.DataFrame) -> pd.DataFrame:  # notebook 06
    o = df[["Date", "Target_Return_1D"]].copy()
    o["Signal_BuyHold"] = 1
    o["Signal_SMA"] = np.where(df["SMA_20"] > df["SMA_50"], 1, 0)
    o["Signal_EMA"] = np.where(df["EMA_12"] > df["EMA_26"], 1, 0)
    o["Signal_RSI"] = np.select([df["RSI_14"] < 30, df["RSI_14"] > 70], [1, -1], 0)
    o["Signal_MACD"] = np.where(df["MACD"] > df["MACD_Signal"], 1, 0)
    o["Signal_Bollinger"] = np.select([df["Close"] < df["BB_Lower_20"], df["Close"] > df["BB_Upper_20"]], [1, -1], 0)
    o["Signal_Voting_Raw"] = o[["Signal_SMA", "Signal_EMA", "Signal_RSI", "Signal_MACD", "Signal_Bollinger"]].sum(axis=1)
    o["Signal_Voting"] = np.sign(o["Signal_Voting_Raw"]).astype(int)
    return o


def main():
    (ROOT / "data/processed/regime_us").mkdir(parents=True, exist_ok=True)
    (ROOT / "data/processed/baselines_us").mkdir(parents=True, exist_ok=True)
    for name, (tick, asset) in UNIVERSE.items():
        raw = yf.download(tick, start=START, end=END, auto_adjust=True, progress=False)
        raw.columns = [c[0] if isinstance(c, tuple) else c for c in raw.columns]
        raw = raw.reset_index().rename(columns={"index": "Date"})
        raw["Date"] = pd.to_datetime(raw["Date"]).dt.tz_localize(None)
        raw = raw.dropna(subset=["Close"]).drop_duplicates("Date")
        df = targets(features(raw[["Date", "Open", "High", "Low", "Close", "Volume"]], asset))
        df.insert(1, "Instrument_Name", name.upper())
        df.to_csv(ROOT / f"data/processed/regime_us/{name}_regime.csv", index=False)
        baselines(df).to_csv(ROOT / f"data/processed/baselines_us/{name}_baseline_signals.csv", index=False)
        print(f"{name:<7} {tick:<6} {asset:<5} rows={len(df)}  {df.Date.min().date()} to {df.Date.max().date()}")


if __name__ == "__main__":
    main()
