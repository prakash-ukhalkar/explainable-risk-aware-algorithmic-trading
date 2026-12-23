"""build_nb03_part2.py - apply FE, audit, visuals, save, conclusion + assemble notebook"""
import json
from pathlib import Path

ROOT   = Path(__file__).parent.parent
TOOLS  = Path(__file__).parent
NB_PATH = ROOT / "notebooks" / "03_feature_engineering.ipynb"

KERNELSPEC = {"display_name":"algo-trading","language":"python","name":"python3"}
LANG_INFO  = {"codemirror_mode":{"name":"ipython","version":3},"file_extension":".py",
              "mimetype":"text/x-python","name":"python","nbconvert_exporter":"python",
              "pygments_lexer":"ipython3","version":"3.10.11"}

def md(src, cid=""):
    return {"cell_type":"markdown","id":cid,"metadata":{},"source":src}
def code(src, cid=""):
    return {"cell_type":"code","execution_count":None,"id":cid,"metadata":{},"outputs":[],"source":src}

# Load part-1 cells
p1 = json.loads((TOOLS / "_nb03_cells_part1.json").read_text(encoding="utf-8"))
cells = p1["cells"]

# ── Part 2 cells ─────────────────────────────────────────────────────────────

cells += [

md("## 6. Apply Feature Engineering to Each Instrument\n\n"
   "Features are applied instrument-by-instrument. NaN rows introduced by rolling windows "
   "and lag features are trimmed after full feature assembly.", "md-apply"),

code("""\
feature_data    = {}
fe_summary_recs = []

for inst, df in aligned_data.items():
    print(f"  Engineering  {inst}")
    try:
        df_feat = engineer_features(df)
        rows_input  = len(df)
        rows_before = len(df_feat)

        # Identify engineered numeric columns (exclude metadata cols)
        meta_cols  = ["Date","Instrument_Name","Ticker","Asset_Type","Market",
                      "Data_Source","Download_Timestamp","Feature_Engineering_Timestamp",
                      "Volume_Features_Available"]
        feat_cols  = [c for c in df_feat.columns if c not in meta_cols]
        numeric_fc = [c for c in feat_cols if pd.api.types.is_numeric_dtype(df_feat[c])]

        # Controlled NaN drop: only on engineered numeric columns
        df_feat = df_feat.dropna(subset=numeric_fc).reset_index(drop=True)
        rows_final = len(df_feat)

        vol_avail = bool(df_feat["Volume_Features_Available"].iloc[0]) \
                    if "Volume_Features_Available" in df_feat.columns else False

        feature_data[inst] = df_feat
        fe_summary_recs.append({
            "instrument":                   inst,
            "rows_input":                   rows_input,
            "rows_after_feature_creation":  rows_before,
            "rows_final_after_nan_drop":    rows_final,
            "rows_removed_due_to_features": rows_before - rows_final,
            "pct_retained_after_features":  round(rows_final / rows_input * 100, 2) if rows_input else 0,
            "start_date_features":          str(df_feat["Date"].min().date()),
            "end_date_features":            str(df_feat["Date"].max().date()),
            "feature_count":               len(numeric_fc),
            "volume_features_available":    vol_avail,
        })
        print(f"    {rows_input} \u2192 {rows_final} rows  |  {len(numeric_fc)} features")
    except Exception as exc:
        print(f"  [ERROR] {inst}: {exc}")

fe_summary_df = pd.DataFrame(fe_summary_recs)
fe_summary_df.to_csv(REPORTS_TABLES / "feature_engineering_summary.csv", index=False)
print(f"\\nInstruments featured : {len(feature_data)}")
fe_summary_df
""", "code-apply"),

md("## 7. Feature Quality Audit\n\n"
   "Checks each feature-engineered dataset for residual missing values, "
   "infinite values, and structural anomalies.", "md-audit"),

code("""\
fq_records = []
for inst, df in feature_data.items():
    numeric_cols     = df.select_dtypes(include=[np.number]).columns
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols and c != "Date"]
    fq_records.append({
        "instrument":           inst,
        "rows":                 len(df),
        "columns":              len(df.columns),
        "missing_values_total": int(df[numeric_cols].isna().sum().sum()),
        "infinite_values_total":int(np.isinf(df[numeric_cols].values).sum()),
        "numeric_feature_count":len(numeric_cols),
        "non_numeric_column_count": len(non_numeric_cols),
        "duplicate_dates":      int(df["Date"].duplicated().sum()),
        "start_date":           str(df["Date"].min().date()),
        "end_date":             str(df["Date"].max().date()),
    })

fq_df = pd.DataFrame(fq_records)
fq_df.to_csv(REPORTS_TABLES / "feature_quality_audit.csv", index=False)
print("Feature quality audit saved.")
fq_df
""", "code-audit"),

md("## 8. Visual Audit of Engineered Features\n\n"
   "Six publication-quality charts provide first-level inspection of the feature engineering "
   "results. All figures saved to `reports/figures/feature_engineering/`.", "md-visuals"),

# Chart A
code("""\
# ── Chart A: Feature Count by Instrument ──────────────────────────────────
_df = fe_summary_df.copy()
fig, ax = plt.subplots(figsize=(12, 4))
ax.bar(_df["instrument"], _df["feature_count"], color="steelblue", edgecolor="white")
ax.set_title("Feature Count by Instrument", fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("Number of Features")
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "feature_count_by_instrument.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: feature_count_by_instrument.png")
""", "code-chart-a"),

# Chart B
code("""\
# ── Chart B: Rows Before and After Feature Engineering ────────────────────
_df = fe_summary_df.copy()
x, w = np.arange(len(_df)), 0.3
fig, ax = plt.subplots(figsize=(13, 5))
ax.bar(x - w/2, _df["rows_input"],               width=w, label="Input Rows",  color="darkorange")
ax.bar(x + w/2, _df["rows_final_after_nan_drop"], width=w, label="Final Rows",  color="steelblue")
ax.set_xticks(x); ax.set_xticklabels(_df["instrument"], rotation=45, ha="right")
ax.set_title("Rows Before and After Feature Engineering", fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("Number of Rows"); ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "rows_before_after_feature_engineering.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: rows_before_after_feature_engineering.png")
""", "code-chart-b"),

# Chart C
code("""\
# ── Chart C: Feature Retention Percentage ─────────────────────────────────
_df = fe_summary_df.copy()
fig, ax = plt.subplots(figsize=(12, 4))
colors = ["tomato" if v < 80 else "mediumseagreen" for v in _df["pct_retained_after_features"]]
ax.bar(_df["instrument"], _df["pct_retained_after_features"], color=colors, edgecolor="white")
ax.axhline(100, color="black", linewidth=0.8, linestyle="--", alpha=0.4)
ax.set_title("Feature Retention Percentage (Input Rows Retained After NaN Drop)",
             fontsize=13, fontweight="bold", pad=10)
ax.set_ylabel("% Retained"); ax.set_ylim(0, 105)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "feature_retention_percentage.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: feature_retention_percentage.png")
""", "code-chart-c"),

# Chart D
code("""\
# ── Chart D: Sample Trend Features ────────────────────────────────────────
_sample_inst = "NIFTY_50" if "NIFTY_50" in feature_data else next(iter(feature_data))
_sdf = feature_data[_sample_inst].copy()

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(_sdf["Date"], _sdf["Close"],   label="Close",   linewidth=1.2, alpha=0.9)
for col, lw, ls in [("SMA_20",0.9,"--"),("SMA_50",0.9,"-"),("SMA_200",1.0,"-")]:
    if col in _sdf.columns:
        ax.plot(_sdf["Date"], _sdf[col], label=col, linewidth=lw, linestyle=ls, alpha=0.8)
ax.set_title(f"Close Price and Moving Averages \u2014 {_sample_inst}", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Date"); ax.set_ylabel("Price")
ax.legend(fontsize=9); ax.grid(linestyle="--", alpha=0.4)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "sample_trend_features.png", dpi=150, bbox_inches="tight")
plt.show()
print(f"Saved: sample_trend_features.png  ({_sample_inst})")
""", "code-chart-d"),

# Chart E
code("""\
# ── Chart E: Sample Volatility and RSI ────────────────────────────────────
_sample_inst = "NIFTY_50" if "NIFTY_50" in feature_data else next(iter(feature_data))
_sdf = feature_data[_sample_inst].copy()

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7), sharex=True)

if "Rolling_Volatility_20D" in _sdf.columns:
    ax1.plot(_sdf["Date"], _sdf["Rolling_Volatility_20D"], color="darkorange", linewidth=1)
ax1.set_title(f"20D Rolling Volatility \u2014 {_sample_inst}", fontsize=12, fontweight="bold")
ax1.set_ylabel("Volatility (log-return std)")
ax1.grid(linestyle="--", alpha=0.4)

if "RSI_14" in _sdf.columns:
    ax2.plot(_sdf["Date"], _sdf["RSI_14"], color="steelblue", linewidth=1)
    ax2.axhline(70, color="red",   linewidth=0.8, linestyle="--", alpha=0.7)
    ax2.axhline(30, color="green", linewidth=0.8, linestyle="--", alpha=0.7)
ax2.set_title(f"RSI-14 \u2014 {_sample_inst}", fontsize=12, fontweight="bold")
ax2.set_ylabel("RSI"); ax2.set_xlabel("Date")
ax2.grid(linestyle="--", alpha=0.4)

fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "sample_volatility_rsi_features.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: sample_volatility_rsi_features.png")
""", "code-chart-e"),

# Chart F
code("""\
# ── Chart F: Feature Correlation Heatmap ──────────────────────────────────
_sample_inst = "NIFTY_50" if "NIFTY_50" in feature_data else next(iter(feature_data))
_sdf = feature_data[_sample_inst].copy()

_corr_cols = [c for c in ["Return_1D","Return_5D","Log_Return_1D","RSI_14","MACD",
                            "MACD_Hist","Rolling_Volatility_20D","ATR_14",
                            "BB_Width_20","High_Low_Range","Open_Close_Range"]
              if c in _sdf.columns]

_corr = _sdf[_corr_cols].corr()

fig, ax = plt.subplots(figsize=(10, 8))
im = ax.imshow(_corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
ax.set_xticks(range(len(_corr_cols))); ax.set_xticklabels(_corr_cols, rotation=90, fontsize=8)
ax.set_yticks(range(len(_corr_cols))); ax.set_yticklabels(_corr_cols, fontsize=8)
for i in range(len(_corr_cols)):
    for j in range(len(_corr_cols)):
        ax.text(j, i, f"{_corr.values[i,j]:.2f}", ha="center", va="center", fontsize=6)
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
ax.set_title(f"Selected Feature Correlation Heatmap \u2014 {_sample_inst}",
             fontsize=12, fontweight="bold", pad=10)
fig.tight_layout()
fig.savefig(REPORTS_FIGURES / "selected_feature_correlation_heatmap.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: selected_feature_correlation_heatmap.png")
""", "code-chart-f"),

md("## 9. Save Feature-Engineered Datasets", "md-save"),

code("""\
panel_frames = []
meta_priority = ["Date","Instrument_Name","Ticker","Asset_Type","Market"]

for inst, df in feature_data.items():
    out_path = DATA_FEATURES / f"{inst.lower()}_features.csv"
    df.to_csv(out_path, index=False)
    print(f"  Saved  {inst:<14}  {len(df):>5} rows  ->  {out_path.name}")
    panel_frames.append(df)

if panel_frames:
    combined_feat = pd.concat(panel_frames, ignore_index=True)
    combined_feat = combined_feat.sort_values(["Date","Instrument_Name"]).reset_index(drop=True)
    panel_path = DATA_FEATURES / "combined_features_panel.csv"
    combined_feat.to_csv(panel_path, index=False)
    print(f"\\nCombined features panel: {len(combined_feat):,} rows  ->  {panel_path}")
else:
    combined_feat = pd.DataFrame()
    print("[WARNING] No feature data to combine.")
""", "code-save"),

md("## 10. Save Feature Engineering Reports", "md-reports"),

code("""\
_pct = fe_summary_df["pct_retained_after_features"]
_fc  = fe_summary_df["feature_count"]

final_fe_audit = pd.DataFrame([{
    "total_instruments_loaded":         len(aligned_data),
    "successfully_featured_instruments":len(feature_data),
    "feature_output_path":              str(DATA_FEATURES),
    "combined_feature_panel_path":      str(DATA_FEATURES / "combined_features_panel.csv"),
    "feature_summary_report_path":      str(REPORTS_TABLES / "feature_engineering_summary.csv"),
    "feature_quality_report_path":      str(REPORTS_TABLES / "feature_quality_audit.csv"),
    "figures_output_path":              str(REPORTS_FIGURES),
    "minimum_feature_count":            int(_fc.min()),
    "maximum_feature_count":            int(_fc.max()),
    "mean_feature_count":               round(_fc.mean(), 2),
    "minimum_retention_percentage":     round(_pct.min(), 2),
    "maximum_retention_percentage":     round(_pct.max(), 2),
    "mean_retention_percentage":        round(_pct.mean(), 2),
}])

final_fe_audit.to_csv(REPORTS_TABLES / "final_feature_engineering_audit.csv", index=False)
print("Final feature engineering audit saved.")
display(final_fe_audit.T.rename(columns={0:"Value"}))
""", "code-reports"),

md("""\
## 11. Key Findings and Next Steps

### Summary of Accomplishments

| Item | Detail |
|---|---|
| **Input** | Aligned OHLCV datasets from Notebook 02 |
| **Features created** | Returns, Trend MAs, Momentum (MACD/RSI), Volatility, Bollinger, Candle/Range, Lags |
| **Volume features** | Applied where volume is non-zero/non-missing (stocks only; index series flagged) |
| **NaN trimming** | Rows removed due to rolling-window and lag feature warm-up periods |
| **Per-instrument files** | Saved to `data/processed/features/` |
| **Combined panel** | `combined_features_panel.csv` for bulk cross-instrument loading |
| **Reports** | Feature engineering summary, quality audit, final audit |
| **Figures** | 6 charts in `reports/figures/feature_engineering/` |

### Why Rolling-Window Trimming is Expected
Moving averages (SMA_200 requires 200 rows), ATR-14, and lag features with max lag 10
will each introduce NaN in early rows. Dropping these ensures no missing values propagate
into modelling datasets. This is **not** data loss — it is correct temporal feature alignment.

---

### Next Notebook
**`04_target_creation.ipynb`** — Will define prediction targets: next-day direction
(binary Up/Down), three-class Buy/Hold/Sell labels with a return threshold, and
continuous return targets for regression models. Walk-forward train-test splitting
will also be implemented at that stage.\
""", "md-conclusion"),
]

# ── Assign IDs ────────────────────────────────────────────────────────────────
for i, c in enumerate(cells):
    if not c.get("id"):
        c["id"] = f"cell-03-{i:03d}"

notebook = {
    "cells": cells,
    "metadata": {"kernelspec": KERNELSPEC, "language_info": LANG_INFO},
    "nbformat": 4,
    "nbformat_minor": 5,
}

NB_PATH.write_text(json.dumps(notebook, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Written: {NB_PATH.name}  ({NB_PATH.stat().st_size:,} bytes)  |  {len(cells)} cells")
