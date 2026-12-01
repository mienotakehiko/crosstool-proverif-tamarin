#!/usr/bin/env python3
"""Draw Figure S1 of the Supplementary Materials from the twelve recorded points of the heap ladder.

    python3 plot_ladder.py [ladder_points.csv] [ladder_audit.pdf]

The table ladder_points.csv holds the recorded seconds to heap exhaustion of
three Tamarin searches at heap limits of 8, 16, 32 and 56 GiB. The nine points
of series L come from runs/L/ladder/records.jsonl of the repository, and the
three points at 56 GiB come from runs/P2/records.jsonl. The check
scripts/recompute_paper_numbers.py of the repository compares the table with
these records. The script needs matplotlib and starts no prover.
"""
import csv
import os
import sys

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

here = os.path.dirname(os.path.abspath(__file__))
source = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ladder_points.csv")
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "ladder_audit.pdf")

INK, MUTED = "#1f2328", "#57606a"
STYLES = {
    ("LMOTS_E1u", "standard"): ("#0072B2", "o"),
    ("LMOTS_E1u", "cyclic"): ("#D55E00", "s"),
    ("C1_E1g", "cyclic"): ("#009E73", "^"),
}

groups = {}
with open(source, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle):
        key = (row["theory"], row["build"])
        groups.setdefault(key, []).append((int(row["heap_limit_gib"]), float(row["seconds"]) / 60.0, row["series"]))

plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
                     "font.size": 9, "pdf.fonttype": 42, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "text.color": INK})
figure, axes = plt.subplots(figsize=(5.6, 3.3), layout="constrained")
handles = []
for key, (color, marker) in STYLES.items():
    points = sorted(groups[key])
    limits, minutes = [p[0] for p in points], [p[1] for p in points]
    axes.plot(limits, minutes, color=color, linewidth=1.5, zorder=2)
    for limit, value, series in points:
        # The white faces lie below every outline, so two open markers that overlap both stay visible.
        axes.plot([limit], [value], marker=marker, markersize=6.5, markeredgewidth=0, linestyle="none",
                  markerfacecolor=color if series == "L" else "white", zorder=3)
        axes.plot([limit], [value], marker=marker, markersize=6.5, markeredgewidth=1.5, markeredgecolor=color,
                  markerfacecolor="none", linestyle="none", zorder=4)
    handles.append(Line2D([], [], color=color, marker=marker, markersize=6.5, linewidth=1.5,
                          label=f"{key[0]}, {key[1]} build"))
handles.append(Line2D([], [], color=MUTED, marker="o", markersize=6.5, linestyle="none", label="ladder run (series L)"))
handles.append(Line2D([], [], color=MUTED, marker="o", markersize=6.5, markeredgewidth=1.5, markerfacecolor="white",
                      linestyle="none", label="earlier run (series P2)"))
axes.set_xlabel("GHC heap limit (GiB)")
axes.set_ylabel("Recorded time to heap exhaustion (minutes)")
axes.set_xticks([8, 16, 32, 56])
axes.set_xlim(4, 60)
axes.set_ylim(0, 62)
axes.grid(axis="y", color="#d0d7de", linewidth=0.6)
axes.set_axisbelow(True)
for side in ("top", "right"):
    axes.spines[side].set_visible(False)
axes.legend(handles=handles, loc="upper left", frameon=False, fontsize=8.5)
figure.savefig(target, metadata={"CreationDate": None})
print("wrote", target)
