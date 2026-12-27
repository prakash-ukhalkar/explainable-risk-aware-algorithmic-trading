# -*- coding: utf-8 -*-
"""Second-pass fix for the research pipeline figure: the v1 redraw's rotated
group labels on the left collided with each other for short groups. This
replaces them with horizontal group headers placed above each group's first
box, and makes arrow-drawing explicit per-group instead of a distance guess.
"""
import json
from pathlib import Path

NB_PATH = Path("notebooks/10_xai_and_final_results.ipynb")

ANCHOR = '# K. Research Pipeline Diagram (grouped, colour-coded flow)'

NEW_PIPELINE = r'''# K. Research Pipeline Diagram (grouped, colour-coded flow)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

_pipeline_groups = [
    ("DATA PREPARATION", "#2f6690", [
        "1. Data Collection", "2. Cleaning & Alignment", "3. Feature Engineering", "4. Target Creation",
    ]),
    ("MARKET ANALYSIS", "#3a9188", [
        "5. EDA & Regime Classification",
    ]),
    ("SIGNAL GENERATION", "#c07a2c", [
        "6. Rule-Based Baselines", "7. Machine Learning Models", "8. Deep Learning Models",
    ]),
    ("VALIDATION & INTERPRETATION", "#5b6b8c", [
        "9. Unified Cost-Aware Backtesting\n     + Overfitting Correction (RC / SPA)",
        "10. XAI & Final Results",
    ]),
]

_box_h = 1.0
_gap = 0.24
_header_h = 0.42
_group_gap = 0.18

# Precompute total figure height
_n_boxes = sum(len(g[2]) for g in _pipeline_groups)
_fig_h = (_n_boxes * (_box_h + _gap) + len(_pipeline_groups) * (_header_h + _group_gap)) * 0.60 + 0.6

fig_pipe, ax_pipe = plt.subplots(figsize=(9.2, _fig_h))
ax_pipe.set_xlim(0, 10)

y_cursor = 0.0  # builds bottom-up, stages list is drawn top-down by reversing later
_layout = []  # (group_index, y_bottom, stage_text, color)

for g_idx, (g_name, g_color, g_stages) in enumerate(reversed(_pipeline_groups)):
    for stage in reversed(g_stages):
        _layout.append((g_idx, y_cursor, stage, g_color, g_name))
        y_cursor += _box_h + _gap
    y_cursor += _header_h + _group_gap

y_top_total = y_cursor - _gap

# Draw boxes, group headers, and within-group arrows in one top-to-bottom pass
_prev_group_idx = None
_prev_y_bottom = None
for g_idx, y_bottom, stage, g_color, g_name in reversed(_layout):
    # group header, drawn once per group change
    if g_idx != _prev_group_idx:
        header_y = y_bottom + _box_h + 0.06
        ax_pipe.text(1.3, header_y, g_name, ha="left", va="bottom",
                     fontsize=9.5, fontweight="bold", color=g_color)
        ax_pipe.plot([1.3, 8.7], [y_bottom + _box_h + 0.02] * 2, color=g_color, linewidth=0.8, alpha=0.35)

    box = FancyBboxPatch(
        (1.3, y_bottom), 7.4, _box_h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        linewidth=1.4, edgecolor=g_color, facecolor=g_color, alpha=0.16,
    )
    ax_pipe.add_patch(box)
    ax_pipe.add_patch(FancyBboxPatch(
        (1.3, y_bottom), 0.14, _box_h,
        boxstyle="round,pad=0.0,rounding_size=0.05",
        linewidth=0, facecolor=g_color,
    ))
    n_lines = stage.count("\n") + 1
    fsize = 10.5 if n_lines == 1 else 9.3
    ax_pipe.text(5.0, y_bottom + _box_h / 2, stage, ha="center", va="center",
                 fontsize=fsize, fontweight="bold", color="#1c2530")

    if _prev_group_idx == g_idx and _prev_y_bottom is not None:
        ax_pipe.add_patch(FancyArrowPatch(
            (5.0, _prev_y_bottom - 0.02), (5.0, y_bottom + _box_h + 0.02),
            arrowstyle="-|>", mutation_scale=13, linewidth=1.3, color="#5a6472",
        ))

    _prev_group_idx = g_idx
    _prev_y_bottom = y_bottom

ax_pipe.set_ylim(-0.3, y_top_total + _header_h + 0.5)
ax_pipe.axis("off")
ax_pipe.set_title("Research Pipeline Architecture", fontsize=13, fontweight="bold", pad=14)
plt.tight_layout()
plt.savefig(REPORTS_FINAL_FIGURES / "results_fig_11_research_pipeline.png", dpi=300, bbox_inches="tight")
plt.show()'''


def main():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    patched = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if ANCHOR not in src:
            continue
        # Cut everything from the anchor to the end of that logical block
        # (the pipeline code is always the final block in this cell).
        idx = src.index(ANCHOR)
        new_src = src[:idx] + NEW_PIPELINE
        lines = new_src.split("\n")
        cell["source"] = [line + "\n" for line in lines[:-1]] + [lines[-1]]
        patched = True
        break
    if not patched:
        raise RuntimeError("Anchor not found; run patch_nb10_figures.py first.")
    NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Patched pipeline diagram v2.")


if __name__ == "__main__":
    main()
