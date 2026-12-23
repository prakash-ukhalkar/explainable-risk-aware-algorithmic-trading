"""
patch_nb03_apply.py  —  Replaces the apply loop cell in NB03 by cell index.
Run from project root: python tools/patch_nb03_apply.py
"""
import json
from pathlib import Path

NB = Path(__file__).parent.parent / "notebooks" / "03_feature_engineering.ipynb"
nb = json.loads(NB.read_text(encoding="utf-8"))

NEW_APPLY_SOURCE = """\
feature_data    = {}
fe_summary_recs = []
skipped_fe_recs = []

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
            print(f"  [SKIP] {inst}: empty after NaN drop.")
            skipped_fe_recs.append({
                "instrument":                  inst,
                "reason":                      "Empty after NaN drop",
                "rows_input":                  rows_input,
                "rows_after_feature_creation": rows_before,
            })
            continue

        # Metadata guard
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
        print(f"    {rows_input} -> {rows_final} rows  |  {len(numeric_eng_cols)} engineered features")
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
fe_summary_df\
"""

# Find the code cell that contains the apply loop by searching for a unique marker
TARGET_MARKER = "feature_data    = {}"
replaced = False
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] == "code":
        src = cell["source"] if isinstance(cell["source"], str) else ""
        if TARGET_MARKER in src:
            cell["source"] = NEW_APPLY_SOURCE
            replaced = True
            print(f"  Replaced apply-loop at cell [{i}]")
            break

if not replaced:
    print("  [WARNING] Apply loop cell not found by marker — searching by content fragment...")
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] == "code":
            src = cell["source"] if isinstance(cell["source"], str) else ""
            if "engineer_features(df)" in src and "fe_summary_recs" in src and "rows_input" in src:
                cell["source"] = NEW_APPLY_SOURCE
                replaced = True
                print(f"  Replaced apply-loop at cell [{i}] (fallback match)")
                break

if not replaced:
    print("  [ERROR] Could not find apply-loop cell.")
    exit(1)

NB.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Saved. ({NB.stat().st_size:,} bytes)")

# Verify
all_text = " ".join(
    c["source"] if isinstance(c["source"], str) else "" for c in nb["cells"]
)
checks = {
    "RAW_COLS set defined":              "RAW_COLS" in all_text,
    "numeric_eng_cols used for NaN drop":"numeric_eng_cols" in all_text,
    "empty df guard":                    "df_feat.empty" in all_text,
    "skipped_fe_recs":                   "skipped_fe_recs" in all_text,
    "skipped CSV saved":                 "skipped_feature_engineering_report.csv" in all_text,
}
for k, v in checks.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")
