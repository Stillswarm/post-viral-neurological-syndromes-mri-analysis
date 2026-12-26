#!/usr/bin/env python3
"""Create report/presentation figures from the aggregate results in reports/*.md."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path("presentation/figures"); OUT.mkdir(parents=True, exist_ok=True)
NAVY = "#1F3864"; TEAL = "#2E86AB"; GREY = "#9AA5B1"

# 1. Pipeline diagram
fig, ax = plt.subplots(figsize=(11, 2.6)); ax.axis("off")
steps = ["Dryad / Zenodo\nworkbook\n(173 records)", "Select PCC\nwith MoCA label\n(n = 88)", "6 whole-brain\nDMI features",
         "StandardScaler\n(z-score)", "L2 Logistic\nRegression", "Risk of\nMoCA < 26"]
for i, s in enumerate(steps):
    x = i * 1.8
    ax.add_patch(FancyBboxPatch((x, 0.2), 1.5, 1.2, boxstyle="round,pad=0.05", fc=TEAL if i in (3, 4) else NAVY, ec="none"))
    ax.text(x + 0.75, 0.8, s, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
    if i < len(steps) - 1:
        ax.annotate("", xy=(x + 1.78, 0.8), xytext=(x + 1.55, 0.8), arrowprops=dict(arrowstyle="->", lw=2, color="black"))
ax.set_xlim(-0.2, 10.6); ax.set_ylim(0, 1.6)
fig.savefig(OUT / "pipeline.png", dpi=200, bbox_inches="tight", transparent=False, facecolor="white"); plt.close(fig)

# 2. Model comparison (ROC-AUC, mean +/- fold SD) from reports/screening-baseline.md
names = ["Majority\nbaseline", "Age/sex\nonly", "DMI + age/sex", "Six DMI\nfeatures"]
mean = [0.500, 0.420, 0.495, 0.554]; sd = [0, 0.106, 0.110, 0.120]
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(names, mean, yerr=sd, capsize=5, color=[GREY, GREY, GREY, TEAL])
ax.axhline(0.5, ls="--", color="red", lw=1); ax.text(3.45, 0.51, "chance", color="red", ha="right", fontsize=8)
ax.set_ylabel("ROC-AUC (5-fold CV x 10 repeats)"); ax.set_ylim(0, 0.8); ax.set_title("Model comparison")
fig.tight_layout(); fig.savefig(OUT / "model_comparison.png", dpi=200); plt.close(fig)

# 3. Fixed vs tuned threshold from reports/screening-baseline.md and threshold-calibration.md
fig, ax = plt.subplots(figsize=(6, 4))
w = 0.35; labels = ["Fixed threshold 0.5", "Tuned for\n0.80 sensitivity"]
sens = [0.323, 0.816]; spec = [0.781, 0.137]
ax.bar([0 - w/2, 1 - w/2], sens, w, label="Sensitivity", color=NAVY)
ax.bar([0 + w/2, 1 + w/2], spec, w, label="Specificity", color=TEAL)
for x, v in zip([-w/2, 1 - w/2, w/2, 1 + w/2], sens[:1] + sens[1:] + spec[:1] + spec[1:]):
    pass
for x, v in [(-w/2, sens[0]), (1 - w/2, sens[1]), (w/2, spec[0]), (1 + w/2, spec[1])]:
    ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
ax.set_xticks([0, 1]); ax.set_xticklabels(labels); ax.set_ylim(0, 1); ax.legend(); ax.set_title("Sensitivity-specificity trade-off")
fig.tight_layout(); fig.savefig(OUT / "threshold_tradeoff.png", dpi=200); plt.close(fig)
