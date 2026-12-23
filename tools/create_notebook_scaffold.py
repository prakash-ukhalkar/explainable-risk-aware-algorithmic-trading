from pathlib import Path
import json
from datetime import datetime

PROJECT_ROOT = Path.cwd()
NOTEBOOK_DIR = PROJECT_ROOT / "notebooks"
NOTEBOOK_DIR.mkdir(exist_ok=True)

OVERWRITE = False  # Change to True only when you want to recreate notebooks

AUTHOR = "Algorithmic Trading Research Project"
CREATED_ON = datetime.now().strftime("%Y-%m-%d")


def md(text: str):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.strip() + "\n",
    }


def code(text: str):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.rstrip() + "\n",
    }


def make_notebook(title: str, objective: str, cells: list):
    base_cells = [
        md(f"# {title}\n\n**Project:** Explainable Risk-Aware Algorithmic Trading and Stock Price Prediction\n\n**Created on:** {CREATED_ON}\n\n**Notebook Objective:** {objective}"),
        md("## 1. Standard Setup\n\nThis section loads common libraries, defines project paths, and sets basic configuration."),
        code(
            """
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

pd.set_option("display.max_columns", 100)
pd.set_option("display.width", 120)

PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
DATA_EXTERNAL = PROJECT_ROOT / "data" / "external"
REPORTS_FIGURES = PROJECT_ROOT / "reports" / "figures"
REPORTS_TABLES = PROJECT_ROOT / "reports" / "tables"

for path in [DATA_RAW, DATA_PROCESSED, DATA_EXTERNAL, REPORTS_FIGURES, REPORTS_TABLES]:
    path.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
START_DATE = "2016-04-01"
END_DATE = None

print("Project root:", PROJECT_ROOT)
print("Raw data path:", DATA_RAW)
print("Processed data path:", DATA_PROCESSED)
"""
        ),
    ]
    notebook = {
        "cells": base_cells + cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3.10 - Algo Trading",
                "language": "python",
                "name": "algo-trading-venv",
            },
            "language_info": {
                "name": "python",
                "version": "3.10",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return notebook


notebooks = {
    "01_data_collection.ipynb": make_notebook(
        "01 - Data Collection",
        "Download OHLCV data for Nifty 50, Bank Nifty, Sensex, and selected stocks.",
        [
            md("## 2. Define Instruments\n\nThis study uses Indian stock market indices and selected banking stocks as experimental assets."),
            code(
                """
symbols = {
    "NIFTY_50": "^NSEI",
    "BANK_NIFTY": "^NSEBANK",
    "SENSEX": "^BSESN",
    "HDFC_BANK": "HDFCBANK.NS",
    "ICICI_BANK": "ICICIBANK.NS",
    "SBI": "SBIN.NS",
    "AXIS_BANK": "AXISBANK.NS",
    "KOTAK_BANK": "KOTAKBANK.NS"
}

symbols
"""
            ),
            md("## 3. Download Market Data"),
            code(
                """
import yfinance as yf

all_data = {}

for name, ticker in symbols.items():
    print(f"Downloading {name}: {ticker}")
    df = yf.download(ticker, start=START_DATE, end=END_DATE, auto_adjust=False, progress=False)
    df.reset_index(inplace=True)
    df["Symbol_Name"] = name
    df["Ticker"] = ticker
    all_data[name] = df

print("Downloaded instruments:", list(all_data.keys()))
"""
            ),
            md("## 4. Save Raw Data"),
            code(
                """
for name, df in all_data.items():
    output_path = DATA_RAW / f"{name.lower()}_ohlcv.csv"
    df.to_csv(output_path, index=False)
    print("Saved:", output_path)
"""
            ),
            md("## 5. Data Collection Summary"),
            code(
                """
summary = []

for name, df in all_data.items():
    summary.append({
        "instrument": name,
        "rows": len(df),
        "start_date": df["Date"].min(),
        "end_date": df["Date"].max(),
        "missing_values": int(df.isna().sum().sum())
    })

summary_df = pd.DataFrame(summary)
summary_df
"""
            ),
        ],
    ),

    "02_data_cleaning_alignment.ipynb": make_notebook(
        "02 - Data Cleaning and Alignment",
        "Handle missing dates, market holidays, corporate actions, and time alignment.",
        [
            md("## 2. Load Raw Data"),
            code(
                """
raw_files = sorted(DATA_RAW.glob("*_ohlcv.csv"))
raw_files
"""
            ),
            code(
                """
data = {}

for file in raw_files:
    name = file.stem.replace("_ohlcv", "").upper()
    df = pd.read_csv(file, parse_dates=["Date"])
    data[name] = df

list(data.keys())
"""
            ),
            md("## 3. Inspect Missing Values and Duplicates"),
            code(
                """
quality_report = []

for name, df in data.items():
    quality_report.append({
        "instrument": name,
        "rows": len(df),
        "duplicates": df.duplicated(subset=["Date"]).sum(),
        "missing_values": int(df.isna().sum().sum()),
        "start_date": df["Date"].min(),
        "end_date": df["Date"].max()
    })

pd.DataFrame(quality_report)
"""
            ),
            md("## 4. Clean Individual Datasets"),
            code(
                """
cleaned = {}

for name, df in data.items():
    df = df.copy()
    df = df.drop_duplicates(subset=["Date"])
    df = df.sort_values("Date")
    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    df = df.reset_index(drop=True)
    cleaned[name] = df

print("Cleaned datasets:", list(cleaned.keys()))
"""
            ),
            md("## 5. Align Common Trading Dates"),
            code(
                """
common_dates = None

for name, df in cleaned.items():
    dates = set(df["Date"])
    common_dates = dates if common_dates is None else common_dates.intersection(dates)

common_dates = sorted(common_dates)
print("Common trading dates:", len(common_dates))
"""
            ),
            code(
                """
aligned = {}

for name, df in cleaned.items():
    df_aligned = df[df["Date"].isin(common_dates)].copy()
    df_aligned = df_aligned.sort_values("Date").reset_index(drop=True)
    aligned[name] = df_aligned

aligned["NIFTY_50"].head()
"""
            ),
            md("## 6. Save Cleaned and Aligned Data"),
            code(
                """
for name, df in aligned.items():
    output_path = DATA_PROCESSED / f"{name.lower()}_cleaned.csv"
    df.to_csv(output_path, index=False)
    print("Saved:", output_path)
"""
            ),
        ],
    ),

    "03_feature_engineering.ipynb": make_notebook(
        "03 - Feature Engineering",
        "Create technical indicators, lag features, rolling returns, and volatility features.",
        [
            md("## 2. Load Cleaned Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_cleaned.csv"))
data = {file.stem.replace("_cleaned", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Feature Engineering Functions"),
            code(
                """
def add_price_features(df):
    df = df.copy()
    
    df["Return_1D"] = df["Close"].pct_change()
    df["Return_5D"] = df["Close"].pct_change(5)
    df["Return_10D"] = df["Close"].pct_change(10)
    
    df["Log_Return"] = np.log(df["Close"] / df["Close"].shift(1))
    
    df["SMA_5"] = df["Close"].rolling(5).mean()
    df["SMA_10"] = df["Close"].rolling(10).mean()
    df["SMA_20"] = df["Close"].rolling(20).mean()
    df["EMA_12"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA_26"] = df["Close"].ewm(span=26, adjust=False).mean()
    
    df["MACD"] = df["EMA_12"] - df["EMA_26"]
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    
    df["Volatility_10D"] = df["Return_1D"].rolling(10).std()
    df["Volatility_20D"] = df["Return_1D"].rolling(20).std()
    
    df["High_Low_Range"] = (df["High"] - df["Low"]) / df["Close"]
    df["Open_Close_Range"] = (df["Close"] - df["Open"]) / df["Open"]
    
    return df


def add_rsi(df, window=14):
    df = df.copy()
    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    
    avg_gain = gain.rolling(window).mean()
    avg_loss = loss.rolling(window).mean()
    
    rs = avg_gain / avg_loss
    df[f"RSI_{window}"] = 100 - (100 / (1 + rs))
    return df


def add_bollinger_bands(df, window=20):
    df = df.copy()
    rolling_mean = df["Close"].rolling(window).mean()
    rolling_std = df["Close"].rolling(window).std()
    
    df["BB_Middle"] = rolling_mean
    df["BB_Upper"] = rolling_mean + 2 * rolling_std
    df["BB_Lower"] = rolling_mean - 2 * rolling_std
    df["BB_Width"] = (df["BB_Upper"] - df["BB_Lower"]) / df["BB_Middle"]
    
    return df


def add_lag_features(df, columns=["Return_1D", "Log_Return", "Volatility_10D"], lags=[1, 2, 3, 5]):
    df = df.copy()
    
    for col in columns:
        for lag in lags:
            df[f"{col}_Lag_{lag}"] = df[col].shift(lag)
            
    return df
"""
            ),
            md("## 4. Apply Feature Engineering"),
            code(
                """
featured_data = {}

for name, df in data.items():
    temp = add_price_features(df)
    temp = add_rsi(temp)
    temp = add_bollinger_bands(temp)
    temp = add_lag_features(temp)
    temp = temp.dropna().reset_index(drop=True)
    featured_data[name] = temp

featured_data["NIFTY_50"].head()
"""
            ),
            md("## 5. Save Feature-Engineered Data"),
            code(
                """
for name, df in featured_data.items():
    output_path = DATA_PROCESSED / f"{name.lower()}_features.csv"
    df.to_csv(output_path, index=False)
    print("Saved:", output_path)
"""
            ),
        ],
    ),

    "04_target_creation.ipynb": make_notebook(
        "04 - Target Creation",
        "Create next-day direction, three-class Buy/Hold/Sell, and return prediction targets.",
        [
            md("## 2. Load Feature Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_features.csv"))
data = {file.stem.replace("_features", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Create Prediction Targets"),
            code(
                """
def create_targets(df, threshold=0.0025):
    df = df.copy()
    
    df["Next_Close"] = df["Close"].shift(-1)
    df["Next_Return"] = df["Next_Close"] / df["Close"] - 1
    
    df["Target_Direction"] = np.where(df["Next_Return"] > 0, 1, 0)
    
    conditions = [
        df["Next_Return"] > threshold,
        df["Next_Return"] < -threshold
    ]
    choices = [1, -1]  # 1 = Buy, -1 = Sell, 0 = Hold
    df["Target_Signal"] = np.select(conditions, choices, default=0)
    
    df = df.dropna().reset_index(drop=True)
    return df
"""
            ),
            md("## 4. Apply Targets"),
            code(
                """
target_data = {}

for name, df in data.items():
    target_data[name] = create_targets(df)

target_data["NIFTY_50"][["Date", "Close", "Next_Close", "Next_Return", "Target_Direction", "Target_Signal"]].head()
"""
            ),
            md("## 5. Check Target Distribution"),
            code(
                """
for name, df in target_data.items():
    print("\\n", name)
    print("Direction target:")
    print(df["Target_Direction"].value_counts(normalize=True))
    print("Signal target:")
    print(df["Target_Signal"].value_counts(normalize=True))
"""
            ),
            md("## 6. Save Modeling Datasets"),
            code(
                """
for name, df in target_data.items():
    output_path = DATA_PROCESSED / f"{name.lower()}_modeling.csv"
    df.to_csv(output_path, index=False)
    print("Saved:", output_path)
"""
            ),
        ],
    ),

    "05_eda_market_regime.ipynb": make_notebook(
        "05 - EDA and Market Regime Analysis",
        "Analyze trends, volatility, drawdowns, correlations, and market regimes.",
        [
            md("## 2. Load Modeling Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_modeling.csv"))
data = {file.stem.replace("_modeling", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Price Trend Visualization"),
            code(
                """
asset = "NIFTY_50"
df = data[asset]

plt.figure(figsize=(12, 5))
plt.plot(df["Date"], df["Close"])
plt.title(f"{asset} Closing Price")
plt.xlabel("Date")
plt.ylabel("Close Price")
plt.grid(True)
plt.show()
"""
            ),
            md("## 4. Drawdown Analysis"),
            code(
                """
def calculate_drawdown(df):
    df = df.copy()
    df["Cumulative_Return"] = (1 + df["Return_1D"]).cumprod()
    df["Running_Max"] = df["Cumulative_Return"].cummax()
    df["Drawdown"] = df["Cumulative_Return"] / df["Running_Max"] - 1
    return df

df_dd = calculate_drawdown(df)

plt.figure(figsize=(12, 4))
plt.plot(df_dd["Date"], df_dd["Drawdown"])
plt.title(f"{asset} Drawdown")
plt.xlabel("Date")
plt.ylabel("Drawdown")
plt.grid(True)
plt.show()
"""
            ),
            md("## 5. Market Regime Classification"),
            code(
                """
def assign_market_regime(df):
    df = df.copy()
    df["SMA_50"] = df["Close"].rolling(50).mean()
    df["SMA_200"] = df["Close"].rolling(200).mean()
    
    df["Regime"] = "Sideways"
    df.loc[df["SMA_50"] > df["SMA_200"], "Regime"] = "Bull"
    df.loc[df["SMA_50"] < df["SMA_200"], "Regime"] = "Bear"
    
    vol_threshold = df["Volatility_20D"].quantile(0.75)
    df["Volatility_Regime"] = np.where(df["Volatility_20D"] > vol_threshold, "High Volatility", "Normal Volatility")
    
    return df

regime_data = {name: assign_market_regime(df) for name, df in data.items()}

regime_data["NIFTY_50"][["Date", "Close", "Regime", "Volatility_Regime"]].tail()
"""
            ),
            md("## 6. Correlation Analysis"),
            code(
                """
feature_cols = ["Return_1D", "Return_5D", "RSI_14", "MACD", "Volatility_10D", "Volatility_20D", "BB_Width", "Target_Direction"]
corr = df[feature_cols].corr()

plt.figure(figsize=(8, 6))
plt.imshow(corr, aspect="auto")
plt.xticks(range(len(feature_cols)), feature_cols, rotation=90)
plt.yticks(range(len(feature_cols)), feature_cols)
plt.colorbar()
plt.title("Feature Correlation Matrix")
plt.show()
"""
            ),
            md("## 7. Save Regime Data"),
            code(
                """
for name, df in regime_data.items():
    output_path = DATA_PROCESSED / f"{name.lower()}_regime.csv"
    df.to_csv(output_path, index=False)
    print("Saved:", output_path)
"""
            ),
        ],
    ),

    "06_baseline_models.ipynb": make_notebook(
        "06 - Baseline Rule-Based Strategies",
        "Implement moving average crossover, RSI, MACD, and buy-and-hold baselines.",
        [
            md("## 2. Load Regime Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_regime.csv"))
data = {file.stem.replace("_regime", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Rule-Based Signal Functions"),
            code(
                """
def sma_crossover_strategy(df):
    df = df.copy()
    df["Signal_SMA"] = np.where(df["SMA_10"] > df["SMA_20"], 1, 0)
    return df


def rsi_strategy(df):
    df = df.copy()
    df["Signal_RSI"] = 0
    df.loc[df["RSI_14"] < 30, "Signal_RSI"] = 1
    df.loc[df["RSI_14"] > 70, "Signal_RSI"] = -1
    return df


def macd_strategy(df):
    df = df.copy()
    df["Signal_MACD"] = np.where(df["MACD"] > df["MACD_Signal"], 1, 0)
    return df
"""
            ),
            md("## 4. Backtesting Helper"),
            code(
                """
def simple_backtest(df, signal_col, cost=0.0005):
    df = df.copy()
    df["Position"] = df[signal_col].shift(1).fillna(0)
    df["Strategy_Return"] = df["Position"] * df["Return_1D"]
    
    trades = df["Position"].diff().abs().fillna(0)
    df["Strategy_Return_Net"] = df["Strategy_Return"] - trades * cost
    
    df["Cumulative_Strategy"] = (1 + df["Strategy_Return_Net"]).cumprod()
    df["Cumulative_BuyHold"] = (1 + df["Return_1D"]).cumprod()
    
    return df


def performance_summary(df, return_col="Strategy_Return_Net"):
    total_return = (1 + df[return_col]).prod() - 1
    annual_return = (1 + total_return) ** (252 / len(df)) - 1
    annual_vol = df[return_col].std() * np.sqrt(252)
    sharpe = annual_return / annual_vol if annual_vol != 0 else np.nan
    max_dd = (df["Cumulative_Strategy"] / df["Cumulative_Strategy"].cummax() - 1).min()
    
    return {
        "Total Return": total_return,
        "Annual Return": annual_return,
        "Annual Volatility": annual_vol,
        "Sharpe Ratio": sharpe,
        "Max Drawdown": max_dd
    }
"""
            ),
            md("## 5. Evaluate Baseline Strategies"),
            code(
                """
asset = "NIFTY_50"
df = data[asset].copy()

df = sma_crossover_strategy(df)
df = rsi_strategy(df)
df = macd_strategy(df)

results = {}

for signal in ["Signal_SMA", "Signal_RSI", "Signal_MACD"]:
    bt = simple_backtest(df, signal)
    results[signal] = performance_summary(bt)

pd.DataFrame(results).T
"""
            ),
        ],
    ),

    "07_machine_learning_models.ipynb": make_notebook(
        "07 - Machine Learning Models",
        "Train Logistic Regression, Random Forest, XGBoost, SVM, and LightGBM models.",
        [
            md("## 2. Load Modeling Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_regime.csv"))
data = {file.stem.replace("_regime", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Prepare Features and Time-Series Split"),
            code(
                """
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC

try:
    from xgboost import XGBClassifier
except ImportError:
    XGBClassifier = None

try:
    from lightgbm import LGBMClassifier
except ImportError:
    LGBMClassifier = None


asset = "NIFTY_50"
df = data[asset].copy()

feature_cols = [
    "Return_1D", "Return_5D", "Return_10D", "Log_Return",
    "SMA_5", "SMA_10", "SMA_20",
    "MACD", "MACD_Signal", "RSI_14",
    "Volatility_10D", "Volatility_20D",
    "High_Low_Range", "Open_Close_Range",
    "BB_Width",
    "Return_1D_Lag_1", "Return_1D_Lag_2", "Return_1D_Lag_3", "Return_1D_Lag_5"
]

target_col = "Target_Direction"

df_model = df.dropna(subset=feature_cols + [target_col]).copy()

split_idx = int(len(df_model) * 0.8)
train_df = df_model.iloc[:split_idx]
test_df = df_model.iloc[split_idx:]

X_train = train_df[feature_cols]
y_train = train_df[target_col]

X_test = test_df[feature_cols]
y_test = test_df[target_col]

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(X_train.shape, X_test.shape)
"""
            ),
            md("## 4. Train ML Models"),
            code(
                """
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
    "Random Forest": RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE),
    "SVM": SVC(probability=True, random_state=RANDOM_STATE)
}

if XGBClassifier is not None:
    models["XGBoost"] = XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=4,
        random_state=RANDOM_STATE,
        eval_metric="logloss"
    )

if LGBMClassifier is not None:
    models["LightGBM"] = LGBMClassifier(
        n_estimators=300,
        learning_rate=0.05,
        random_state=RANDOM_STATE
    )

ml_results = []

for name, model in models.items():
    if name in ["Logistic Regression", "SVM"]:
        model.fit(X_train_scaled, y_train)
        preds = model.predict(X_test_scaled)
        probs = model.predict_proba(X_test_scaled)[:, 1]
    else:
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        probs = model.predict_proba(X_test)[:, 1]
    
    ml_results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, preds),
        "Precision": precision_score(y_test, preds),
        "Recall": recall_score(y_test, preds),
        "F1": f1_score(y_test, preds),
        "ROC_AUC": roc_auc_score(y_test, probs)
    })

pd.DataFrame(ml_results).sort_values("F1", ascending=False)
"""
            ),
            md("## 5. Save Predictions for Backtesting"),
            code(
                """
best_model_name = pd.DataFrame(ml_results).sort_values("F1", ascending=False).iloc[0]["Model"]
best_model = models[best_model_name]

if best_model_name in ["Logistic Regression", "SVM"]:
    test_predictions = best_model.predict(X_test_scaled)
else:
    test_predictions = best_model.predict(X_test)

pred_df = test_df[["Date", "Open", "High", "Low", "Close", "Return_1D", "Next_Return"]].copy()
pred_df["ML_Prediction"] = test_predictions
pred_df["ML_Signal"] = np.where(pred_df["ML_Prediction"] == 1, 1, 0)

output_path = DATA_PROCESSED / f"{asset.lower()}_ml_predictions.csv"
pred_df.to_csv(output_path, index=False)

print("Best model:", best_model_name)
print("Saved:", output_path)
"""
            ),
        ],
    ),

    "08_deep_learning_models.ipynb": make_notebook(
        "08 - Deep Learning Models",
        "Train LSTM, GRU, BiLSTM, CNN-LSTM, and Attention-LSTM models.",
        [
            md("## 2. Load Data"),
            code(
                """
files = sorted(DATA_PROCESSED.glob("*_regime.csv"))
data = {file.stem.replace("_regime", "").upper(): pd.read_csv(file, parse_dates=["Date"]) for file in files}
list(data.keys())
"""
            ),
            md("## 3. Prepare Sequence Dataset"),
            code(
                """
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

import tensorflow as tf
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import Input, Dense, LSTM, GRU, Bidirectional, Dropout, Conv1D, MaxPooling1D, Flatten
from tensorflow.keras.callbacks import EarlyStopping

tf.random.set_seed(RANDOM_STATE)

asset = "NIFTY_50"
df = data[asset].copy()

feature_cols = [
    "Return_1D", "Return_5D", "Return_10D", "Log_Return",
    "MACD", "MACD_Signal", "RSI_14",
    "Volatility_10D", "Volatility_20D",
    "High_Low_Range", "Open_Close_Range",
    "BB_Width"
]

target_col = "Target_Direction"
df_model = df.dropna(subset=feature_cols + [target_col]).copy()

scaler = StandardScaler()
scaled_features = scaler.fit_transform(df_model[feature_cols])

def create_sequences(X, y, window=20):
    X_seq, y_seq = [], []
    for i in range(window, len(X)):
        X_seq.append(X[i-window:i])
        y_seq.append(y[i])
    return np.array(X_seq), np.array(y_seq)

WINDOW = 20
X_seq, y_seq = create_sequences(scaled_features, df_model[target_col].values, WINDOW)

split_idx = int(len(X_seq) * 0.8)

X_train, X_test = X_seq[:split_idx], X_seq[split_idx:]
y_train, y_test = y_seq[:split_idx], y_seq[split_idx:]

print(X_train.shape, X_test.shape)
"""
            ),
            md("## 4. Define DL Models"),
            code(
                """
def build_lstm(input_shape):
    model = Sequential([
        LSTM(64, input_shape=input_shape),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def build_gru(input_shape):
    model = Sequential([
        GRU(64, input_shape=input_shape),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def build_bilstm(input_shape):
    model = Sequential([
        Bidirectional(LSTM(64), input_shape=input_shape),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def build_cnn_lstm(input_shape):
    model = Sequential([
        Conv1D(filters=64, kernel_size=3, activation="relu", input_shape=input_shape),
        MaxPooling1D(pool_size=2),
        LSTM(64),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model
"""
            ),
            md("## 5. Train and Evaluate DL Models"),
            code(
                """
dl_builders = {
    "LSTM": build_lstm,
    "GRU": build_gru,
    "BiLSTM": build_bilstm,
    "CNN_LSTM": build_cnn_lstm
}

dl_results = []
trained_dl_models = {}

early_stop = EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True)

for name, builder in dl_builders.items():
    print("\\nTraining:", name)
    model = builder((X_train.shape[1], X_train.shape[2]))
    
    history = model.fit(
        X_train, y_train,
        validation_split=0.2,
        epochs=50,
        batch_size=32,
        callbacks=[early_stop],
        verbose=0
    )
    
    probs = model.predict(X_test).ravel()
    preds = (probs >= 0.5).astype(int)
    
    dl_results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, preds),
        "Precision": precision_score(y_test, preds),
        "Recall": recall_score(y_test, preds),
        "F1": f1_score(y_test, preds)
    })
    
    trained_dl_models[name] = model

pd.DataFrame(dl_results).sort_values("F1", ascending=False)
"""
            ),
            md("## 6. Save DL Predictions"),
            code(
                """
results_df = pd.DataFrame(dl_results).sort_values("F1", ascending=False)
best_dl_name = results_df.iloc[0]["Model"]
best_dl_model = trained_dl_models[best_dl_name]

probs = best_dl_model.predict(X_test).ravel()
preds = (probs >= 0.5).astype(int)

test_dates = df_model.iloc[WINDOW:].iloc[split_idx:]["Date"].values
test_close = df_model.iloc[WINDOW:].iloc[split_idx:]["Close"].values
test_returns = df_model.iloc[WINDOW:].iloc[split_idx:]["Return_1D"].values
test_next_returns = df_model.iloc[WINDOW:].iloc[split_idx:]["Next_Return"].values

pred_df = pd.DataFrame({
    "Date": test_dates,
    "Close": test_close,
    "Return_1D": test_returns,
    "Next_Return": test_next_returns,
    "DL_Probability": probs,
    "DL_Prediction": preds,
    "DL_Signal": np.where(preds == 1, 1, 0)
})

output_path = DATA_PROCESSED / f"{asset.lower()}_dl_predictions.csv"
pred_df.to_csv(output_path, index=False)

print("Best DL model:", best_dl_name)
print("Saved:", output_path)
"""
            ),
        ],
    ),

    "09_trading_strategy_backtest.ipynb": make_notebook(
        "09 - Trading Strategy Backtesting",
        "Convert model predictions into buy/sell/hold signals and evaluate trading performance.",
        [
            md("## 2. Load Model Predictions"),
            code(
                """
prediction_files = sorted(DATA_PROCESSED.glob("*_predictions.csv"))
prediction_files
"""
            ),
            md("## 3. Backtesting Functions"),
            code(
                """
def backtest_prediction_strategy(df, signal_col, return_col="Next_Return", cost=0.0005):
    df = df.copy()
    df["Position"] = df[signal_col]
    df["Gross_Strategy_Return"] = df["Position"] * df[return_col]
    
    df["Trade"] = df["Position"].diff().abs().fillna(0)
    df["Cost"] = df["Trade"] * cost
    df["Net_Strategy_Return"] = df["Gross_Strategy_Return"] - df["Cost"]
    
    df["Cumulative_Strategy"] = (1 + df["Net_Strategy_Return"]).cumprod()
    df["Cumulative_BuyHold"] = (1 + df[return_col]).cumprod()
    
    return df


def evaluate_trading_performance(df, return_col="Net_Strategy_Return"):
    total_return = (1 + df[return_col]).prod() - 1
    annual_return = (1 + total_return) ** (252 / len(df)) - 1
    annual_volatility = df[return_col].std() * np.sqrt(252)
    sharpe_ratio = annual_return / annual_volatility if annual_volatility != 0 else np.nan
    
    downside_returns = df.loc[df[return_col] < 0, return_col]
    downside_volatility = downside_returns.std() * np.sqrt(252)
    sortino_ratio = annual_return / downside_volatility if downside_volatility != 0 else np.nan
    
    cumulative = (1 + df[return_col]).cumprod()
    max_drawdown = (cumulative / cumulative.cummax() - 1).min()
    
    win_rate = (df[return_col] > 0).mean()
    trades = df["Trade"].sum() if "Trade" in df.columns else np.nan
    
    return {
        "Total Return": total_return,
        "Annual Return": annual_return,
        "Annual Volatility": annual_volatility,
        "Sharpe Ratio": sharpe_ratio,
        "Sortino Ratio": sortino_ratio,
        "Max Drawdown": max_drawdown,
        "Win Rate": win_rate,
        "Number of Trades": trades
    }
"""
            ),
            md("## 4. Evaluate Available Prediction Files"),
            code(
                """
backtest_results = []

for file in prediction_files:
    df = pd.read_csv(file, parse_dates=["Date"])
    strategy_name = file.stem
    
    signal_cols = [col for col in df.columns if col.endswith("_Signal")]
    
    for signal_col in signal_cols:
        bt = backtest_prediction_strategy(df, signal_col)
        perf = evaluate_trading_performance(bt)
        perf["Strategy"] = strategy_name
        perf["Signal Column"] = signal_col
        backtest_results.append(perf)

backtest_df = pd.DataFrame(backtest_results)
backtest_df.sort_values("Sharpe Ratio", ascending=False)
"""
            ),
            md("## 5. Plot Best Strategy"),
            code(
                """
best_row = backtest_df.sort_values("Sharpe Ratio", ascending=False).iloc[0]
best_file = DATA_PROCESSED / f"{best_row['Strategy']}.csv"
best_signal = best_row["Signal Column"]

df_best = pd.read_csv(best_file, parse_dates=["Date"])
bt_best = backtest_prediction_strategy(df_best, best_signal)

plt.figure(figsize=(12, 5))
plt.plot(bt_best["Date"], bt_best["Cumulative_Strategy"], label="Strategy")
plt.plot(bt_best["Date"], bt_best["Cumulative_BuyHold"], label="Buy and Hold")
plt.title("Best Strategy vs Buy-and-Hold")
plt.xlabel("Date")
plt.ylabel("Cumulative Return")
plt.legend()
plt.grid(True)
plt.show()
"""
            ),
            md("## 6. Save Backtesting Results"),
            code(
                """
output_path = REPORTS_TABLES / "backtesting_results.csv"
backtest_df.to_csv(output_path, index=False)
print("Saved:", output_path)
"""
            ),
        ],
    ),

    "10_xai_and_final_results.ipynb": make_notebook(
        "10 - XAI and Final Results",
        "Apply SHAP, feature importance, error analysis, and regime-wise performance evaluation.",
        [
            md("## 2. Load Final Results and Data"),
            code(
                """
backtest_path = REPORTS_TABLES / "backtesting_results.csv"

if backtest_path.exists():
    backtest_df = pd.read_csv(backtest_path)
    display(backtest_df.sort_values("Sharpe Ratio", ascending=False))
else:
    print("Backtesting results not found. Run Notebook 09 first.")
"""
            ),
            md("## 3. SHAP Explainability for Tree-Based ML Model"),
            code(
                """
# This section will be executed after finalizing the best ML model in Notebook 07.
# Suggested approach:
# 1. Reload the best trained model or retrain it here.
# 2. Use shap.TreeExplainer for Random Forest, XGBoost, or LightGBM.
# 3. Generate summary plot and feature importance plot.

import shap

print("SHAP package loaded successfully.")
"""
            ),
            md("## 4. Regime-Wise Performance Analysis"),
            code(
                """
# Placeholder structure for regime-wise analysis.
# Merge prediction/backtest results with regime labels from the original dataset.

def regime_wise_summary(df, regime_col="Regime", return_col="Net_Strategy_Return"):
    summary = df.groupby(regime_col)[return_col].agg(["count", "mean", "std"])
    summary["Annualized_Return_Approx"] = summary["mean"] * 252
    summary["Annualized_Volatility_Approx"] = summary["std"] * np.sqrt(252)
    summary["Sharpe_Approx"] = summary["Annualized_Return_Approx"] / summary["Annualized_Volatility_Approx"]
    return summary

print("Function created. Use after merging regime labels.")
"""
            ),
            md("## 5. Error Analysis"),
            code(
                """
# Suggested error analysis:
# - False positive trading days
# - False negative trading days
# - Performance during high-volatility periods
# - Performance during bull/bear/sideways regimes
# - Feature behavior before wrong predictions

print("Prepare error analysis after final model selection.")
"""
            ),
            md("## 6. Final Tables for Research Paper"),
            code(
                """
# Recommended tables to export:
# 1. Dataset summary
# 2. Feature list
# 3. Model comparison
# 4. Trading performance comparison
# 5. Regime-wise performance
# 6. XAI feature ranking

print("Final result tables will be stored in:", REPORTS_TABLES)
"""
            ),
        ],
    ),
}


for filename, notebook in notebooks.items():
    output_path = NOTEBOOK_DIR / filename

    if output_path.exists() and not OVERWRITE:
        print(f"Skipped existing notebook: {output_path}")
        continue

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=2)

    print(f"Created notebook: {output_path}")

print("\nNotebook scaffolding completed.")