#!/usr/bin/env python3
"""Create report/presentation figures from the validated 50-fold results in reports/*.md."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path("presentation/figures")
OUT.mkdir(parents=True, exist_ok=True)
NAVY = "#1F3864"
TEAL = "#2E86AB"
GOLD = "#D97706"
GREEN = "#1B7F5C"
GREY = "#9AA5B1"

# 1. Two-Stage Pipeline diagram
fig, ax = plt.subplots(figsize=(13.2, 2.7))
ax.axis("off")
steps = [
    ("Dryad / Zenodo\nWorkbook (N = 173)\n+ Audit & Age Fix", NAVY),
    ("Post-COVID Cohort\n89 PCC + 38 UPC\n(n = 127; 126 MoCA)", NAVY),
    ("30 MRI Features\n6 DMI + 24 Lit.\nLimbic/DMN ROIs", TEAL),
    ("Fold-Safe Impute\n+ Z-Score Scale\n+ Balanced L2 LR", TEAL),
    ("Stage 1: PCC\nSyndrome Diag.\nAUC 0.74–0.82", GREEN),
    ("Stage 2: MoCA < 26\nCognitive Screen\nAUC 0.55 → 0.72", GOLD),
]
bw, step_x = 1.74, 2.12
for i, (label, col) in enumerate(steps):
    x = i * step_x
    ax.add_patch(FancyBboxPatch((x, 0.2), bw, 1.3, boxstyle="round,pad=0.07", fc=col, ec="none"))
    ax.text(x + bw / 2, 0.85, label, ha="center", va="center", color="white", fontsize=8.8, weight="bold")
    if i < len(steps) - 1:
        ax.annotate("", xy=(x + step_x - 0.06, 0.85), xytext=(x + bw + 0.08, 0.85),
                    arrowprops=dict(arrowstyle="->", lw=2.2, color="#222222"))
ax.set_xlim(-0.15, 5 * step_x + bw + 0.15)
ax.set_ylim(0, 1.7)
fig.savefig(OUT / "pipeline.png", dpi=220, bbox_inches="tight", transparent=False, facecolor="white")
plt.close(fig)

# 2. Ablation & Two-Stage Model Comparison (ROC-AUC, 5-fold x 10 repeats = 50 folds)
names = [
    "Legacy DMI\n+Raw Age\n(n=88)",
    "Naive 6-DMI\nBaseline\n(PCC n=88)",
    "Full Cohort\n6-DMI\n(n=126)",
    "MRI-Only:\nDMI + 24 ROIs\n(n=126)",
    "Stage 2:\nMultimodal\n(n=126)",
    "Stage 1:\nPure MRI\n(n=127)",
    "Stage 1:\nMRI + Olf.\n(n=127)",
]
means = [0.495, 0.554, 0.615, 0.659, 0.722, 0.738, 0.818]
sds = [0.110, 0.120, 0.108, 0.091, 0.074, 0.086, 0.060]
colors = [GREY, GREY, "#5B8FA8", TEAL, GOLD, "#3B9C7A", GREEN]

fig, ax = plt.subplots(figsize=(7.8, 4.3))
bars = ax.bar(names, means, yerr=sds, capsize=4, color=colors, width=0.60, edgecolor="none",
              error_kw=dict(lw=1.3, capthick=1.3, ecolor="#222222"))
ax.axhline(0.5, ls="--", color="#C0392B", lw=1.2)
ax.text(6.48, 0.50, " chance = 0.50 ", color="#C0392B", ha="right", va="center", fontsize=8.3, weight="bold",
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#C0392B", lw=0.8, alpha=0.92))
for b, m, s in zip(bars, means, sds):
    ax.text(b.get_x() + b.get_width() / 2, m + s + 0.015, f"{m:.3f}", ha="center", va="bottom", fontsize=8.6, weight="bold")
ax.set_ylabel("ROC-AUC (5-fold CV × 10 repeats)", fontsize=10)
ax.set_ylim(0.30, 0.96)
ax.tick_params(axis="x", labelsize=8.3)
ax.set_title("Stage 2 Cognitive Screening Ablation & Stage 1 Syndrome Diagnosis", fontsize=10.5, weight="bold")
fig.tight_layout()
fig.savefig(OUT / "model_comparison.png", dpi=220)
plt.close(fig)

# 3. Operating-point comparison: Naive Baseline vs Upgraded Multimodal (Default 0.50 & Nested 0.80 Sens.)
fig, ax = plt.subplots(figsize=(6.4, 4.1))
w = 0.26
labels = [
    "Naive 6-DMI (n=88)\nNested ≥0.80 Sens.",
    "Upgraded Multimodal\nNested ≥0.80 Sens.",
    "Upgraded Multimodal\nDefault (t = 0.50)",
]
sens = [0.816, 0.821, 0.593]
spec = [0.137, 0.472, 0.703]
bacc = [0.477, 0.646, 0.648]
xs = [0, 1, 2]
ax.bar([x - w for x in xs], sens, w, label="Sensitivity", color=NAVY)
ax.bar(xs, spec, w, label="Specificity", color=TEAL)
ax.bar([x + w for x in xs], bacc, w, label="Balanced Acc.", color=GOLD)
for i in xs:
    ax.text(i - w, sens[i] + 0.02, f"{sens[i]:.2f}", ha="center", fontsize=8.5, weight="bold")
    ax.text(i, spec[i] + 0.02, f"{spec[i]:.2f}", ha="center", fontsize=8.5, weight="bold")
    ax.text(i + w, bacc[i] + 0.02, f"{bacc[i]:.2f}", ha="center", fontsize=8.5, weight="bold")
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.8)
ax.set_ylim(0, 1.0)
ax.legend(loc="upper right", fontsize=8.8)
ax.set_title("Stage 2 Screening Trade-Off (50 Outer Folds, Nested CV)", fontsize=10.2, weight="bold")
fig.tight_layout()
fig.savefig(OUT / "threshold_tradeoff.png", dpi=220)
plt.close(fig)
print("Generated figures in", OUT)
