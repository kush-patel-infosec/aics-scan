"""
Generate PNG charts from AICS-Scan evaluation data for the final report.

Produces:
  - chart_metrics.png       precision/recall/F1 bar chart per control
  - chart_runtime.png       per-run runtime comparison
  - chart_time_savings.png  manual vs scanner audit time
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib

matplotlib.rcParams["font.family"] = "DejaVu Sans"

# ---------- Load data ----------

with open("metrics_summary.json", "r", encoding="utf-8") as f:
    metrics = json.load(f)

controls = list(metrics["per_control"].keys())
precisions = [metrics["per_control"][c]["precision"] for c in controls]
recalls = [metrics["per_control"][c]["recall"] for c in controls]
f1s = [metrics["per_control"][c]["f1"] for c in controls]
compliant_runs = metrics["runtime"]["compliant_seconds"]
misconfigured_runs = metrics["runtime"]["misconfigured_seconds"]

# Manual audit numbers from Block 3.4
MANUAL_COMPLIANT_SEC = 910      # 15:10
MANUAL_MISCONFIGURED_SEC = 660  # 11:00
SCANNER_MEAN_SEC = metrics["runtime"]["mean_seconds"]

# ---------- Chart 1: Precision / Recall / F1 ----------

fig, ax = plt.subplots(figsize=(9, 5))
x = range(len(controls))
width = 0.25

ax.bar([i - width for i in x], precisions, width, label="Precision",
       color="#3b82f6")
ax.bar(x, recalls, width, label="Recall", color="#22c55e")
ax.bar([i + width for i in x], f1s, width, label="F1", color="#a855f7")

ax.set_xticks(list(x))
ax.set_xticklabels(controls)
ax.set_ylabel("Score")
ax.set_ylim(0, 1.15)
ax.set_title("AICS-Scan Detection Accuracy by Control (n=10 runs)")
ax.legend(loc="lower right")
ax.grid(axis="y", linestyle=":", alpha=0.5)

for i, (p, r, f) in enumerate(zip(precisions, recalls, f1s)):
    ax.text(i - width, p + 0.02, f"{p:.2f}", ha="center", fontsize=8)
    ax.text(i, r + 0.02, f"{r:.2f}", ha="center", fontsize=8)
    ax.text(i + width, f + 0.02, f"{f:.2f}", ha="center", fontsize=8)

plt.tight_layout()
plt.savefig("chart_metrics.png", dpi=150)
plt.close()
print("Saved chart_metrics.png")

# ---------- Chart 2: Runtime per run ----------

fig, ax = plt.subplots(figsize=(9, 5))
runs = list(range(1, len(compliant_runs) + 1))

ax.plot(runs, compliant_runs, marker="o", linewidth=2,
        label="Compliant", color="#22c55e")
ax.plot(runs, misconfigured_runs, marker="s", linewidth=2,
        label="Misconfigured", color="#ef4444")
ax.axhline(SCANNER_MEAN_SEC, color="gray", linestyle="--", linewidth=1,
           label=f"Mean ({SCANNER_MEAN_SEC:.1f}s)")

ax.set_xlabel("Run #")
ax.set_ylabel("Scan duration (seconds)")
ax.set_title("AICS-Scan Runtime Across Repeated Runs")
ax.set_xticks(runs)
ax.legend()
ax.grid(linestyle=":", alpha=0.5)

plt.tight_layout()
plt.savefig("chart_runtime.png", dpi=150)
plt.close()
print("Saved chart_runtime.png")

# ---------- Chart 3: Manual vs scanner audit time ----------

fig, ax = plt.subplots(figsize=(9, 5))
deployments = ["Compliant", "Misconfigured", "Combined"]
manual = [MANUAL_COMPLIANT_SEC, MANUAL_MISCONFIGURED_SEC,
          MANUAL_COMPLIANT_SEC + MANUAL_MISCONFIGURED_SEC]
scanner = [SCANNER_MEAN_SEC, SCANNER_MEAN_SEC, SCANNER_MEAN_SEC * 2]

x = range(len(deployments))
width = 0.35

bars_m = ax.bar([i - width / 2 for i in x], manual, width,
                label="Manual audit", color="#f59e0b")
bars_s = ax.bar([i + width / 2 for i in x], scanner, width,
                label="AICS-Scan", color="#3b82f6")

ax.set_xticks(list(x))
ax.set_xticklabels(deployments)
ax.set_ylabel("Audit duration (seconds)")
ax.set_title("Audit Time: Manual vs AICS-Scan")
ax.legend()
ax.grid(axis="y", linestyle=":", alpha=0.5)

for bar in bars_m:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, h + 20,
            f"{int(h)}s", ha="center", fontsize=9)
for bar in bars_s:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, h + 20,
            f"{int(h)}s", ha="center", fontsize=9)

# Reduction labels
reductions = [
    (manual[0] - scanner[0]) / manual[0] * 100,
    (manual[1] - scanner[1]) / manual[1] * 100,
    (manual[2] - scanner[2]) / manual[2] * 100,
]
for i, red in enumerate(reductions):
    ax.text(i, max(manual[i], scanner[i]) + 80,
            f"-{red:.0f}%", ha="center", fontsize=10,
            fontweight="bold", color="#16a34a")

plt.tight_layout()
plt.savefig("chart_time_savings.png", dpi=150)
plt.close()
print("Saved chart_time_savings.png")

print("\nDone. 3 charts saved as PNG.")