"""Make the paper figure from the archived primary means and replication curves."""

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
from pathlib import Path

out = Path(__file__).resolve().parent / "results"
d = pd.read_csv(out / "curves.csv")
ink = "#183349"
muted = "#496778"
teal = "#007568"
orange = "#b84914"
neutral = "#546883"
plt.rcParams.update(
    {
        "font.size": 10.5,
        "text.color": ink,
        "axes.labelcolor": muted,
        "ytick.color": muted,
        "xtick.color": muted,
    }
)
fig, axes = plt.subplots(2, 3, figsize=(13.5, 8.3))
fig.subplots_adjust(left=0.065, right=0.974, bottom=0.16, top=0.755, hspace=0.6, wspace=0.25)
fig.text(0.045, 0.934, "Temporary relief before a separate pull", size=23, weight="bold")
fig.text(
    0.045,
    0.887,
    "Simulated lower incisor    /    2% initial peak strain    /    Resting strain restored after enzyme shutoff",
    size=13,
)
modes = [
    ("protect", "Stretch slows cleavage", teal),
    ("flat", "No dependence", neutral),
    ("accelerate", "Stretch speeds cleavage", orange),
]
fig.legend(
    handles=[Line2D([], [], color=c, marker="o", label=lab, lw=2.2) for _, lab, c in modes]
    + [Line2D([], [], color=teal, ls=":", lw=2, label="Access alone overlaps slower cleavage")],
    loc="upper left",
    bbox_to_anchor=(0.037, 0.862),
    frameon=False,
    ncol=4,
    fontsize=10.5,
)
for i, ax in enumerate(axes.flat):
    top = i < 3
    h = 16 if top else [1, 4, 16][i - 3]
    title = (
        ["Cleaved at 16 h (%)", "Connected area at 16 h (%)", "Later peak after 16 h (N)"][i]
        if top
        else f"{h} h soak  /  peak reduction (%)"
    )
    metric = ["cut_pct", "area_pct", "C_N"][i] if top else "gain_pct"
    ax.set_title(title, loc="left", size=13, weight="bold", pad=10, color=ink)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#dce4e8")
    ax.set_axisbelow(True)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.tick_params(length=0, pad=6)
    if not top:
        ax.axhline(0, color="#81939f", lw=1)
        ax.axhline(5, color="#9b7939", ls="--", lw=1.1)
    for mode, _, color in modes:
        z = d[d.case == f"{mode}-20-{h}"]
        main = z[z.batch == "main"]
        x = main.r * 100
        if not top:
            ax.fill_between(x, main.lo95, main.hi95, color=color, alpha=0.16)
        ax.plot(x, main[metric], lw=2.3, marker="o", ms=5, color=color)
        ax.scatter(x, z[z.batch == "check"][metric], color="white", edgecolor=color, s=20, zorder=4)
    ax.yaxis.set_major_locator(MaxNLocator(5))
    if i == 3:
        ax.set_ylim(min(ax.get_ylim()[0], -1), max(ax.get_ylim()[1], 6))
fig.text(
    0.51,
    0.097,
    "Imposed reduction in resting strain during the soak (%)",
    ha="center",
    weight="bold",
    fontsize=12,
)
fig.text(
    0.045,
    0.045,
    "Lines show 64 matched draws. Open circles show 64 fresh checks. Shading gives pointwise 95% intervals for the main mean reduction.",
    color=muted,
)
fig.text(
    0.045,
    0.018,
    "Dashed lines mark the assumed 5% target. Decisions also include numerical error and simultaneous uncertainty. Human effects remain unknown.",
    color=muted,
)
fig.savefig(out / "relief.png", dpi=150)
