"""Plot seed uncertainty and numerical margins on distinct scales."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

out = Path(__file__).resolve().parent / "results"
r = pd.read_csv(out / "resolution.csv")
r = r[r.metric.isin(["CB_mN", "confirmed_mN", "replay_mN"])].set_index(["case", "metric"])
navy = "#16334a"
teal = "#006c68"
plt.rcParams.update({"text.color": navy, "ytick.color": navy, "xtick.color": navy, "font.size": 11})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})
fig.subplots_adjust(left=0.17, right=0.97, top=0.73, bottom=0.27, wspace=0.55)
fig.text(0.035, 0.90, "Does motor action lower the later peak force?", size=20, weight="bold")
fig.text(
    0.035,
    0.822,
    "Task 9C    /    Simulated paired differences in mN    •    Negative values favor the motor    •    Different scales",
)
for a, title, xlim, items in [
    (
        ax,
        "10 s advance with imposed loss",
        2.55,
        [
            ("90", "confirmed_mN", "Protection"),
            ("91", "confirmed_mN", "Flat rate"),
            ("92", "confirmed_mN", "Acceleration"),
            ("90", "replay_mN", "Protection vs replay"),
        ],
    ),
    (
        bx,
        "16 h passive soak",
        15,
        [
            ("soak", "CB_mN", "Reference"),
            ("higher", "CB_mN", "4% prestrain"),
            ("fragile", "CB_mN", "Fragile"),
            ("mixed", "CB_mN", "Early releases"),
        ],
    ),
]:
    a.set_title(title, loc="left", weight="bold", pad=12)
    a.axvline(0, color="#8094a0", lw=1)
    for j, (k, m, l) in enumerate(items):
        q = r.loc[(k, m)]
        a.barh(j, q.band * 2, left=-q.band, height=0.55, color="#deebf2", zorder=-1)
        a.plot([q["p2.5"], q["p97.5"]], [j, j], color=teal, lw=3, solid_capstyle="round")
        a.scatter(q["mean"], j, s=53, color=teal, edgecolor="white", zorder=4)
    a.set(yticks=range(4), yticklabels=[x[-1] for x in items], ylim=(3.6, -0.6), xlim=(-xlim, xlim))
    a.spines[:].set_visible(False)
    a.tick_params(length=0, pad=6)
fig.legend(
    handles=[
        Line2D(
            [],
            [],
            color=teal,
            lw=2,
            marker="o",
            label="Mean and 95% interval across simulated draws",
        ),
        Patch(color="#deebf2", label="Resolution band including a 1 mN reporting floor"),
    ],
    loc="lower center",
    bbox_to_anchor=(0.5, 0.092),
    frameon=False,
    ncol=2,
)
fig.text(
    0.035,
    0.047,
    "128 matched seeds per design. Replay uses 92 pairs with different timing. Early releases leave 105 paired pulls. Donor variation unknown.",
    size=10,
)
fig.savefig(out / "checks.png", dpi=145)
