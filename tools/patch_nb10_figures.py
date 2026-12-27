# -*- coding: utf-8 -*-
"""Patches notebook 10 to redraw two figures flagged for quality issues:
  1. The research pipeline diagram (Fig. 1): plain, monotone stacked boxes with
     small, cramped text -> redrawn as a grouped, colour-coded flow diagram.
  2. The cross-instrument SHAP heatmap (Fig. 10): absent-feature cells were
     filled with vmax+1 and coloured on the same red-green scale as real ranks,
     making "not in top-15" visually indistinguishable from "very bad rank" and
     swamping the plot in dark red -> redrawn with masked (grey) absent cells
     and a perceptually uniform colormap.
"""
import json
from pathlib import Path

NB_PATH = Path("notebooks/10_xai_and_final_results.ipynb")

OLD_PIPELINE = '''# K. Research Pipeline Diagram
plt.figure(figsize=(10, 8))
stages = ["Data Collection", "Cleaning & Alignment", "Feature Engineering", "Target Creation", "EDA & Regimes", "Rule-Based Baselines", "Machine Learning", "Deep Learning", "Unified Backtesting", "XAI & Final Results"]
y_pos = np.arange(len(stages))[::-1]
plt.barh(y_pos, [1]*len(stages), color="#ecf0f1", edgecolor="#2c3e50")
for i, stage in enumerate(stages): plt.text(0.5, y_pos[i], f"{i+1}. {stage}", ha="center", va="center", fontweight="bold")
plt.xlim(0, 1); plt.axis("off"); plt.title("Research Pipeline Architecture", fontweight="bold"); plt.tight_layout()
plt.savefig(REPORTS_FINAL_FIGURES / "results_fig_11_research_pipeline.png", dpi=300); plt.show()'''

NEW_PIPELINE = r'''# K. Research Pipeline Diagram (grouped, colour-coded flow)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

_pipeline_groups = [
    ("Data Preparation", "#2f6690", [
        "1. Data Collection", "2. Cleaning & Alignment", "3. Feature Engineering", "4. Target Creation",
    ]),
    ("Market Analysis", "#3a9188", [
        "5. EDA & Regime Classification",
    ]),
    ("Signal Generation", "#c07a2c", [
        "6. Rule-Based Baselines", "7. Machine Learning Models", "8. Deep Learning Models",
    ]),
    ("Validation & Interpretation", "#5b6b8c", [
        "9. Unified Cost-Aware Backtesting\n    + Overfitting Correction (RC / SPA)",
        "10. XAI & Final Results",
    ]),
]

_n_boxes = sum(len(g[2]) for g in _pipeline_groups)
_box_h = 1.0
_gap = 0.22
_group_gap = 0.42
_fig_h = _n_boxes * (_box_h + _gap) + len(_pipeline_groups) * _group_gap + 1.0

fig_pipe, ax_pipe = plt.subplots(figsize=(9.5, _fig_h * 0.62))
ax_pipe.set_xlim(0, 10)
y_cursor = 0.0
_box_records = []  # (y_center, height, color)

for g_name, g_color, g_stages in reversed(_pipeline_groups):
    group_top = y_cursor
    for stage in reversed(g_stages):
        box = FancyBboxPatch(
            (1.3, y_cursor), 7.4, _box_h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            linewidth=1.4, edgecolor=g_color, facecolor=g_color, alpha=0.16,
        )
        ax_pipe.add_patch(box)
        ax_pipe.add_patch(FancyBboxPatch(
            (1.3, y_cursor), 0.14, _box_h,
            boxstyle="round,pad=0.0,rounding_size=0.05",
            linewidth=0, facecolor=g_color,
        ))
        n_lines = stage.count("\n") + 1
        fsize = 10.5 if n_lines == 1 else 9.3
        ax_pipe.text(5.0, y_cursor + _box_h / 2, stage, ha="center", va="center",
                     fontsize=fsize, fontweight="bold", color="#1c2530")
        _box_records.append((y_cursor + _box_h / 2, _box_h, g_color))
        y_cursor += _box_h + _gap
    group_bottom = y_cursor - _gap
    ax_pipe.text(0.05, (group_top + group_bottom) / 2, g_name, ha="left", va="center",
                 fontsize=10, fontweight="bold", color=g_color, rotation=90,
                 rotation_mode="anchor")
    y_cursor += _group_gap

# down arrows between consecutive boxes (skip the extra group-gap spacers)
_centers = [r[0] for r in _box_records][::-1]
_heights = [r[1] for r in _box_records][::-1]
for i in range(len(_centers) - 1):
    y_top = _centers[i] - _heights[i] / 2
    y_bot = _centers[i + 1] + _heights[i + 1] / 2
    if y_top - y_bot < 0.55:  # only draw within-group connectors; group gaps read fine as whitespace
        ax_pipe.add_patch(FancyArrowPatch((5.0, y_top - 0.02), (5.0, y_bot + 0.02),
                                           arrowstyle="-|>", mutation_scale=12,
                                           linewidth=1.2, color="#5a6472"))

ax_pipe.set_ylim(-0.3, y_cursor + 0.2)
ax_pipe.axis("off")
ax_pipe.set_title("Research Pipeline Architecture", fontsize=13, fontweight="bold", pad=14)
plt.tight_layout()
plt.savefig(REPORTS_FINAL_FIGURES / "results_fig_11_research_pipeline.png", dpi=300, bbox_inches="tight")
plt.show()'''

OLD_HEATMAP = '''# ── Heatmap: Feature × Instrument SHAP rank ──────────────────────────────
_hm_df = (consist_df[consist_df["appears_in_n_instruments"] >= 2]
          .set_index("feature")[list(_MI_WINNERS.keys())])
_hm_data = _hm_df.fillna(_MI_TOP_N + 1).values.astype(float)

fig_hm, ax_hm = plt.subplots(figsize=(9, max(6, len(_hm_df) * 0.42)))
_im = ax_hm.imshow(_hm_data, aspect="auto", cmap="RdYlGn_r", vmin=1, vmax=_MI_TOP_N + 1)
ax_hm.set_xticks(range(len(_MI_WINNERS)))
ax_hm.set_xticklabels([i.replace("_", " ") for i in _MI_WINNERS], fontsize=9, rotation=25, ha="right")
ax_hm.set_yticks(range(len(_hm_df)))
ax_hm.set_yticklabels(_hm_df.index, fontsize=8)
plt.colorbar(_im, ax=ax_hm, label=f"SHAP Rank (1=top, {_MI_TOP_N+1}=absent)")
for _i in range(len(_hm_df)):
    for _j in range(len(_MI_WINNERS)):
        _v = int(_hm_data[_i, _j])
        if _v <= _MI_TOP_N:
            ax_hm.text(_j, _i, str(_v), ha="center", va="center", fontsize=7, fontweight="bold", color="black")
ax_hm.set_title("Cross-Instrument SHAP Feature Rank Heatmap\\n"
                f"(5 ML-Winning Instruments, Top-{_MI_TOP_N} Features Each)",
                fontsize=10)
plt.tight_layout()
plt.savefig(REPORTS_XAI_FIGURES / "xai_cross_instrument_shap_heatmap.png", dpi=150, bbox_inches="tight")
plt.show()'''

NEW_HEATMAP = r'''# -- Heatmap: Feature x Instrument SHAP rank --
# Absent cells are masked (light grey) rather than filled with vmax+1, so "not
# in the top 15" is never confused with "a bad rank" on the colour scale.
_hm_df = (consist_df[consist_df["appears_in_n_instruments"] >= 2]
          .set_index("feature")[list(_MI_WINNERS.keys())])
_hm_data = np.ma.masked_invalid(_hm_df.values.astype(float))

_hm_cmap = plt.cm.get_cmap("YlGnBu_r").copy()
_hm_cmap.set_bad(color="#e9ecef")

fig_hm, ax_hm = plt.subplots(figsize=(8.5, max(6, len(_hm_df) * 0.42)))
_im = ax_hm.imshow(_hm_data, aspect="auto", cmap=_hm_cmap, vmin=1, vmax=_MI_TOP_N)
ax_hm.set_xticks(range(len(_MI_WINNERS)))
ax_hm.set_xticklabels([i.replace("_", " ").title() for i in _MI_WINNERS], fontsize=9.5, rotation=25, ha="right")
ax_hm.set_yticks(range(len(_hm_df)))
ax_hm.set_yticklabels(_hm_df.index, fontsize=8.5)
ax_hm.set_xticks(np.arange(len(_MI_WINNERS) + 1) - 0.5, minor=True)
ax_hm.set_yticks(np.arange(len(_hm_df) + 1) - 0.5, minor=True)
ax_hm.grid(which="minor", color="white", linewidth=1.5)
ax_hm.tick_params(which="minor", bottom=False, left=False)

cbar = plt.colorbar(_im, ax=ax_hm, label="SHAP rank (1 = top feature)", fraction=0.046, pad=0.03)

for _i in range(len(_hm_df)):
    for _j in range(len(_MI_WINNERS)):
        _v = _hm_data[_i, _j]
        if not np.ma.is_masked(_v):
            _text_color = "white" if _v <= _MI_TOP_N * 0.45 else "#1c2530"
            ax_hm.text(_j, _i, str(int(_v)), ha="center", va="center", fontsize=7.5,
                       fontweight="bold", color=_text_color)

_absent_patch = plt.Rectangle((0, 0), 1, 1, facecolor="#e9ecef", edgecolor="#c7ccd1", label="Not in top 15")
ax_hm.legend(handles=[_absent_patch], loc="upper center", bbox_to_anchor=(0.5, -0.14),
             frameon=False, fontsize=8.5, ncol=1)

ax_hm.set_title("Cross-Instrument SHAP Feature Rank Heatmap\\n"
                f"(5 ML-Winning Instruments, Top-{_MI_TOP_N} Features Each)",
                fontsize=10.5, fontweight="bold")
plt.tight_layout()
plt.savefig(REPORTS_XAI_FIGURES / "xai_cross_instrument_shap_heatmap.png", dpi=150, bbox_inches="tight")
plt.show()'''


def patch_cell(nb, old, new, label):
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if old in src:
            new_src = src.replace(old, new)
            lines = new_src.split("\n")
            cell["source"] = [line + "\n" for line in lines[:-1]] + [lines[-1]]
            print(f"Patched: {label}")
            return True
    print(f"NOT FOUND (already patched or text mismatch): {label}")
    return False


def main():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    patch_cell(nb, OLD_PIPELINE, NEW_PIPELINE, "pipeline diagram (Fig. 1)")
    patch_cell(nb, OLD_HEATMAP, NEW_HEATMAP, "cross-instrument SHAP heatmap (Fig. 10)")
    NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Saved notebook 10.")


if __name__ == "__main__":
    main()
