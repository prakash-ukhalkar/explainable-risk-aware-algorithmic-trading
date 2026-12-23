# -*- coding: utf-8 -*-
"""Builds the p-value bar chart for White's Reality Check and Hansen's SPA test,
the one result in the reframed manuscript with no existing figure."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUT = Path("reports/figures/final_results")
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv("reports/tables/reality_check_spa_test.csv")
df = df.sort_values("p_value_white_rc")

instruments = [i.replace("_", " ").title() for i in df["instrument"]]
x = np.arange(len(instruments))
width = 0.38

fig, ax = plt.subplots(figsize=(10, 5.5))
b1 = ax.bar(x - width / 2, df["p_value_white_rc"], width, label="White's Reality Check", color="#3b6fa0")
b2 = ax.bar(x + width / 2, df["p_value_hansen_spa"], width, label="Hansen's SPA test", color="#e08214")

ax.axhline(0.05, color="crimson", linestyle="--", linewidth=1.3, label="5% significance threshold")

ax.set_xticks(x)
ax.set_xticklabels(instruments, rotation=35, ha="right", fontsize=9)
ax.set_ylabel("p-value")
ax.set_ylim(0, 1.02)
ax.set_title("Backtest Overfitting Correction: p-values by Instrument\n"
             "(792 candidate strategies, common period, stationary bootstrap, n = 2,000)", fontsize=11)
ax.legend(loc="upper left", fontsize=9)
ax.grid(axis="y", linestyle=":", alpha=0.5)

for rect in list(b1) + list(b2):
    h = rect.get_height()
    ax.annotate(f"{h:.2f}", xy=(rect.get_x() + rect.get_width() / 2, h),
                xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7)

plt.tight_layout()
out_path = OUT / "paper_fig_12_reality_check_spa_pvalues.png"
plt.savefig(out_path, dpi=200)
print("Saved", out_path)
