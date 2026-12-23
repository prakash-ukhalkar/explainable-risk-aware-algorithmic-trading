"""
patch_nb03.py  —  Final targeted corrections to NB03.
Run from project root: python tools/patch_nb03.py
"""
import json
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "03_feature_engineering.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

def get(cell): return cell["source"] if isinstance(cell["source"], str) else ""
def put(cell, s): cell["source"] = s

# ══════════════════════════════════════════════════════════════════════════════
# PATCH 1 — RSI calculation (safe version)
# ══════════════════════════════════════════════════════════════════════════════
RSI_OLD = """\
    # RSI-14
    delta     = df["Close"].diff()
    gain      = delta.clip(lower=0).rolling(14).mean()
    loss      = (-delta.clip(upper=0)).rolling(14).mean()
    rs        = np.where(loss != 0, gain / loss, 0)
    df["RSI_14"] = 100 - (100 / (1 + rs))"""

RSI_NEW = """\
    # RSI-14  (safe: handles zero avg_loss and zero avg_gain)
    delta    = df["Close"].diff()
    avg_gain = delta.clip(lower=0).rolling(14).mean()
    avg_loss = (-delta.clip(upper=0)).rolling(14).mean()
    rsi_vals = np.where(
        (avg_loss == 0) & (avg_gain > 0), 100.0,
        np.where(
            (avg_gain == 0) & (avg_loss > 0), 0.0,
            np.where(avg_loss != 0, 100 - (100 / (1 + avg_gain / avg_loss)), np.nan)
        )
    )
    df["RSI_14"] = rsi_vals"""

# ══════════════════════════════════════════════════════════════════════════════
# PATCH 2 — volume feature logic (80 % threshold)
# ══════════════════════════════════════════════════════════════════════════════
VOL_OLD = """\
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
    return df"""

VOL_NEW = """\
# ── Step 7: Volume Features ───────────────────────────────────────────────
def add_volume_features(df):
    df = df.copy()
    if "Volume" not in df.columns:
        df["Volume_Features_Available"] = False
        return df
    vol = pd.to_numeric(df["Volume"], errors="coerce")
    total_rows    = len(vol)
    non_missing   = vol.notna().sum()
    positive_rows = (vol > 0).sum()
    # Require at least 80 % of rows to have positive volume
    pct_positive  = positive_rows / total_rows if total_rows > 0 else 0.0
    usable = non_missing > 0 and pct_positive >= 0.80
    if not usable:
        df["Volume_Features_Available"] = False
        return df
    df["Volume_Change_1D"]          = vol.pct_change()
    df["Volume_SMA_20"]             = vol.rolling(20).mean()
    df["Volume_Ratio_20"]           = np.where(
        df["Volume_SMA_20"] != 0, vol / df["Volume_SMA_20"], np.nan
    )
    df["Volume_Features_Available"] = True
    return df"""

# ══════════════════════════════════════════════════════════════════════════════
# PATCH 3+4+5 — improved apply loop
# ══════════════════════════════════════════════════════════════════════════════
APPLY_OLD = """\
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

        vol_avail = bool(df_feat["Volume_Features_Available"].iloc[0]) \\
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
        print(f"    {rows_input} \\u2192 {rows_final} rows  |  {len(numeric_fc)} features")
    except Exception as exc:
        print(f"  [ERROR] {inst}: {exc}")

fe_summary_df = pd.DataFrame(fe_summary_recs)
fe_summary_df.to_csv(REPORTS_TABLES / "feature_engineering_summary.csv", index=False)
print(f"\\nInstruments featured : {len(feature_data)}")
fe_summary_df"""

APPLY_NEW = """\
feature_data             = {}
fe_summary_recs          = []
skipped_fe_recs          = []

# Columns that are NOT engineered features
RAW_COLS = {
    "Date", "Open", "High", "Low", "Close", "Adj Close", "Volume",
    "Instrument_Name", "Ticker", "Asset_Type", "Market",
    "Data_Source", "Download_Timestamp",
    "Feature_Engineering_Timestamp", "Volume_Features_Available",
}

for inst, df in aligned_data.items():
    print(f"  Engineering  {inst}")
    try:
        df_feat     = engineer_features(df)
        rows_input  = len(df)
        rows_before = len(df_feat)

        # Engineered numeric columns only (excludes raw OHLCV + metadata)
        eng_cols         = [c for c in df_feat.columns if c not in RAW_COLS]
        numeric_eng_cols = [c for c in eng_cols
                            if pd.api.types.is_numeric_dtype(df_feat[c])]

        # Controlled NaN drop on engineered features only
        df_feat = df_feat.dropna(subset=numeric_eng_cols).reset_index(drop=True)
        rows_final = len(df_feat)

        # ── Empty-dataframe guard ─────────────────────────────────────
        if df_feat.empty:
            print(f"  [SKIP] {inst}: empty after NaN drop (all rows removed by rolling windows).")
            skipped_fe_recs.append({
                "instrument":              inst,
                "reason":                  "Empty after NaN drop",
                "rows_input":              rows_input,
                "rows_after_feature_creation": rows_before,
            })
            continue

        # Metadata guard — ensure required columns are present
        if "Instrument_Name" not in df_feat.columns: df_feat["Instrument_Name"] = inst
        if "Ticker"          not in df_feat.columns: df_feat["Ticker"]          = "Unknown"
        if "Asset_Type"      not in df_feat.columns: df_feat["Asset_Type"]      = "Unknown"
        if "Market"          not in df_feat.columns: df_feat["Market"]          = "India"

        vol_avail = (
            bool(df_feat["Volume_Features_Available"].iloc[0])
            if "Volume_Features_Available" in df_feat.columns else False
        )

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
            "feature_count":                len(numeric_eng_cols),
            "volume_features_available":    vol_avail,
        })
        print(f"    {rows_input} \u2192 {rows_final} rows  |  {len(numeric_eng_cols)} engineered features")
    except Exception as exc:
        print(f"  [ERROR] {inst}: {exc}")
        skipped_fe_recs.append({
            "instrument": inst, "reason": str(exc),
            "rows_input": len(df), "rows_after_feature_creation": 0,
        })

fe_summary_df = pd.DataFrame(fe_summary_recs)
fe_summary_df.to_csv(REPORTS_TABLES / "feature_engineering_summary.csv", index=False)

skipped_df = pd.DataFrame(skipped_fe_recs) if skipped_fe_recs else pd.DataFrame(
    columns=["instrument","reason","rows_input","rows_after_feature_creation"])
skipped_df.to_csv(REPORTS_TABLES / "skipped_feature_engineering_report.csv", index=False)

print(f"\\nInstruments featured : {len(feature_data)}")
print(f"Instruments skipped  : {len(skipped_df)}")
fe_summary_df"""

# ══════════════════════════════════════════════════════════════════════════════
# PATCH 6 — combined panel metadata safeguard in save section
# ══════════════════════════════════════════════════════════════════════════════
SAVE_OLD = """\
for inst, df in feature_data.items():
    out_path = DATA_FEATURES / f"{inst.lower()}_features.csv"
    df.to_csv(out_path, index=False)
    print(f"  Saved  {inst:<14}  {len(df):>5} rows  ->  {out_path.name}")
    panel_frames.append(df)"""

SAVE_NEW = """\
for inst, df in feature_data.items():
    # Metadata safeguard before saving
    if "Instrument_Name" not in df.columns: df["Instrument_Name"] = inst
    if "Ticker"          not in df.columns: df["Ticker"]          = "Unknown"
    if "Asset_Type"      not in df.columns: df["Asset_Type"]      = "Unknown"
    if "Market"          not in df.columns: df["Market"]          = "India"
    out_path = DATA_FEATURES / f"{inst.lower()}_features.csv"
    df.to_csv(out_path, index=False)
    print(f"  Saved  {inst:<14}  {len(df):>5} rows  ->  {out_path.name}")
    panel_frames.append(df)"""

# ══════════════════════════════════════════════════════════════════════════════
# PATCH 7 — final audit: add skipped_instruments + skipped_report_path
# ══════════════════════════════════════════════════════════════════════════════
AUDIT_OLD = """\
    "figures_output_path":              str(REPORTS_FIGURES),
    "minimum_feature_count":            int(_fc.min()),"""

AUDIT_NEW = """\
    "figures_output_path":              str(REPORTS_FIGURES),
    "skipped_instruments":              len(skipped_df),
    "skipped_report_path":              str(REPORTS_TABLES / "skipped_feature_engineering_report.csv"),
    "minimum_feature_count":            int(_fc.min()),"""

PATCHES = [
    (RSI_OLD,   RSI_NEW),
    (VOL_OLD,   VOL_NEW),
    (APPLY_OLD, APPLY_NEW),
    (SAVE_OLD,  SAVE_NEW),
    (AUDIT_OLD, AUDIT_NEW),
]

cells_modified = 0
for cell in nb["cells"]:
    src = get(cell)
    orig = src
    for old, new in PATCHES:
        src = src.replace(old, new)
    if src != orig:
        put(cell, src)
        cells_modified += 1

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NB03 patched. {cells_modified} cell(s) modified. ({NB.stat().st_size:,} bytes)")

# Verification
all_text = " ".join(get(c) for c in nb["cells"])
checks = {
    "safe RSI (100 when loss=0)":           "(avg_loss == 0) & (avg_gain > 0), 100.0" in all_text,
    "safe RSI (0 when gain=0)":             "(avg_gain == 0) & (avg_loss > 0), 0.0"   in all_text,
    "volume 80% threshold":                 "pct_positive >= 0.80"                     in all_text,
    "RAW_COLS exclusion in feature count":  "RAW_COLS"                                 in all_text,
    "numeric_eng_cols NaN drop":            "numeric_eng_cols"                         in all_text,
    "empty df guard after NaN drop":        "df_feat.empty"                            in all_text,
    "skipped_fe_recs list":                 "skipped_fe_recs"                          in all_text,
    "skipped_feature_engineering_report":   "skipped_feature_engineering_report.csv"   in all_text,
    "metadata guard in save loop":          "Market\"          not in df.columns"      in all_text,
    "skipped_instruments in audit":         "skipped_instruments"                      in all_text,
    "no GDELT":                             "GDELT"   not in all_text,
    "no FinBERT":                           "FinBERT" not in all_text,
}
print("\nVerification:")
for k, v in checks.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")
