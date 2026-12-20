"""Figure from the archived trajectories, all forces in the graphic are millinewtons."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent / "results"
fig, axes = plt.subplots(2, 2, figsize=(13, 8.6))
navy = "#18354a"
teal = "#007b75"
red = "#be5227"
grey = "#62798c"
fig.subplots_adjust(left=0.09, right=0.965, top=0.818, bottom=0.15, hspace=0.65, wspace=0.27)
fig.text(
    0.046,
    0.937,
    "A small correction relieved some fibers and tightened others",
    fontsize=22,
    weight="bold",
    color=navy,
)
fig.text(
    0.047,
    0.89,
    "Simulated FDI 31    /    16 h passive soak    /    Assumed stretch protection    /    64 paired realizations",
    fontsize=13,
    color=grey,
)
for ax in axes.flat:
    ax.spines[["right", "top"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#b4c5cc")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e5ebee")
    ax.tick_params(colors=navy)


def title(ax, text):
    ax.set_title(text, loc="left", pad=10, color=navy, fontsize=13, weight="bold")


g = pd.read_csv(out / "example.csv")
seed = g.seed.iloc[0]
a, b, c, d = axes.flat
title(a, f"A    Root drift in example {seed}")
for arm, style, color, label in [
    ("B", "-", grey, "Passive ColG"),
    ("C", "--", teal, "ColG + motor"),
]:
    h = g[(g.arm == arm) & (g.stage <= 3)]
    a.plot(h.s / 3600, h.z_mm * 1000, style, color=color, label=label, lw=2.5)
a.set(
    xlabel="Soak time (h)",
    ylabel="Axial position (µm)",
    xticks=np.arange(0, 17, 2),
    ylim=(-0.118, 0.01),
)
a.legend(frameon=False, loc="lower left")
a.annotate(
    "Recenter at 10.5 h",
    xy=(10.5, -0.045),
    xytext=(11, -0.034),
    fontsize=10,
    arrowprops=dict(arrowstyle="->", color=navy),
    color=navy,
)
h = pd.read_csv(out / "survivors.csv").query("design=='primary' and seed==@seed")
title(b, "B    Change in tension at that correction")
delta = 1000 * (h.after_N - h.before_N)
b.bar(h.patch, delta, color=np.where(delta < 0, teal, red), width=0.85)
b.axhline(0, color=navy, lw=0.7)
b.set(
    xlabel="Position along the root",
    ylabel="After − before (mN)",
    xticks=[7.5, 23.5, 39.5],
    xticklabels=["Cervical", "Middle", "Apical"],
    xlim=(-1, 48),
)
h = pd.read_csv(out / "pairs.csv").query("design=='primary' and contrast=='C-B'")
title(c, "C    More cleavage did not ensure a lower peak")
c.axhline(0, color=grey, lw=1)
for sign, color, label in [(1, red, "2 higher"), (-1, teal, "11 lower"), (0, navy, "51 unchanged")]:
    x = h[np.sign(h.final_N) == sign]
    c.scatter(
        x.cleavage * 100,
        x.final_N * 1000,
        s=48,
        color=color,
        label=label,
        edgecolor="white",
        lw=0.6,
        zorder=4,
    )
c.set(
    xlabel="Extra cleavage (percentage points)",
    ylabel="Peak change (mN)",
    xticks=np.arange(5) * 0.001,
    ylim=(-1.22, 0.82),
)
c.legend(frameon=False, loc="lower right")
title(d, "D    Mean changes lie inside the resolution band")
p = pd.read_csv(out / "primary.csv").query("metric=='final_N'").set_index("contrast")
y = (
    pd.read_csv(out / "path_effects.csv")
    .query("design=='primary' and contrast=='interaction_N'")
    .iloc[0]
)
band = pd.read_csv(out / "resolution.csv").iloc[0].band * 1000
d.axvspan(-band, band, color="#e3edf4")
d.axvline(0, lw=0.9, color=grey)
for j, (v, l) in enumerate(
    [
        (p.loc["C-B"], "Motor during ColG"),
        (p.loc["matched_interaction"], "Subtract vehicle replay"),
        (y, "Match both paths"),
    ]
):
    low, high = 1000 * v["p2.5"], 1000 * v["p97.5"]
    avg = 1000 * (v["mean"] if j != 2 else v.mean_N)
    d.plot([low, high], [2 - j, 2 - j], color=navy, lw=2)
    d.scatter(avg, 2 - j, color=teal if avg < 0 else red, s=55, zorder=4)
    d.text(-0.99, 2.2 - j, l, color=navy, fontsize=10.5)
d.set(
    yticks=[],
    xlabel="Mean peak change (mN) with 95% paired intervals",
    xlim=(-1.16, 1.16),
    ylim=(-0.35, 2.58),
)
fig.text(
    0.05,
    0.05,
    "C and D compare motor with passive soaking. Shading shows the primary ±1.019 mN benchmark for scale.\nIntervals reflect synthetic sampling only. All 64 primary pairs retained the same attachment patches.",
    color=grey,
    fontsize=11,
)
fig.savefig(out / "conditioning.png", dpi=165)
