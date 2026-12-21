"""Illustrate non-identifiability and the paired response on the original scales."""

from common import *
import matplotlib.pyplot as plt

ink = "#19334a"
green = "#00736c"
ochre = "#c55b26"
lav = "#795598"
gray = "#718399"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": ink,
        "text.color": ink,
        "axes.titlecolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.edgecolor": "#acbac6",
        "axes.titleweight": "bold",
    }
)
z = pd.read_csv(OUT / "predictions.csv")
fig, (left, right) = plt.subplots(1, 2, figsize=(11.4, 4.9), sharey=True)
fig.subplots_adjust(top=0.73, bottom=0.26, left=0.08, right=0.97, wspace=0.15)
fig.text(
    0.045, 0.90, "Two explanations can produce the same cuts", weight="bold", size=18
)
fig.text(
    0.045,
    0.822,
    "Assumed response curves relative to relaxed collagen. All ratios are model predictions.",
    size=11,
)
for ax, title, col in [
    (left, "At equal external supply", "raw_ratio"),
    (right, "Per unit of active local enzyme", "normalized_early_ratio"),
]:
    for m, color, line in [
        ("flat", gray, "-"),
        ("acceleration", ochre, "-"),
        ("minimum", lav, ":"),
        ("protection", green, "-"),
        ("access", ink, "--"),
    ]:
        x = z[z.model == m]
        ax.plot(
            x.strain_fraction * 100,
            x[col],
            line,
            color=color,
            linewidth=3.4 if m in ("flat", "protection") else 1.8,
            label=m,
        )
    ax.set_title(title, loc="left", pad=10)
    ax.set_xticks([0, 2, 4, 6, 8])
    ax.set_xlabel("Local tensile strain (%)")
    ax.set_ylim(0.1, 2.62)
    ax.grid(axis="y", alpha=0.22)
left.set_ylabel("Early cleavage ratio")
left.annotate(
    "Access and protection coincide",
    xy=(4, 0.50),
    xytext=(1.7, 1.88),
    arrowprops={"arrowstyle": "->", "color": ink},
    fontsize=9,
)
right.annotate(
    "Access and flat coincide",
    xy=(5, 1),
    xytext=(1.6, 1.95),
    arrowprops={"arrowstyle": "->", "color": ink},
    fontsize=9,
)
fig.legend(
    left.lines,
    ["Flat", "Acceleration", "Interior minimum", "Protection", "Access only"],
    loc="lower center",
    ncol=5,
    frameon=False,
    bbox_to_anchor=(0.5, 0.035),
)
fig.savefig(OUT / "mechanisms.png", dpi=180)
plt.close(fig)

fig, (left, right) = plt.subplots(1, 2, figsize=(11.4, 5.2))
fig.subplots_adjust(top=0.72, bottom=0.24, left=0.09, right=0.97, wspace=0.30)
fig.text(
    0.04,
    0.905,
    "Greater cleavage did not guarantee a lower peak",
    weight="bold",
    size=18,
)
fig.text(
    0.04,
    0.82,
    "Simulated 16 h comparison under protection  /  combined motion minus passive waiting  /  one incisor geometry",
    size=10,
)
for j, ax in enumerate([left, right]):
    ax.axhline(0, color=ink, lw=1)
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)
    ax.set_title(
        ["Support after the soak", "Response during the later pull"][j],
        loc="left",
        pad=10,
    )
    if j:
        ax.axvline(0, color=gray, lw=1, ls="--")
    for batch, clr, mark in [("main", green, "o"), ("check", ochre, "s")]:
        p = read("motion", "pairs_" + batch + ".csv").query(
            "case=='ref' and test=='base' and policy=='joint'"
        )
        x, y = (p.cut_pp, p.area_pp) if j == 0 else (p.area_pp, p.delta_N)
        ax.scatter(x, y, c=clr, marker=mark, s=30, alpha=0.8, linewidth=0, label=batch)
        if batch == "check":
            k = p.seed == 96217
            ax.annotate(
                "96217",
                xy=(x[k].iloc[0], y[k].iloc[0]),
                xytext=(-41, -6),
                textcoords="offset points",
                weight="bold",
                size=9,
            )
    ax.set_xlabel(
        [
            "Change in cleaved fraction (percentage points)",
            "Change in connected area (percentage points)",
        ][j]
    )
    ax.set_ylabel(["Change in area (percentage points)", "Change in peak force (N)"][j])
fig.legend(
    *left.get_legend_handles_labels(),
    loc="lower center",
    ncol=2,
    frameon=False,
    bbox_to_anchor=(0.5, 0.065)
)
fig.text(
    0.045,
    0.036,
    "Each point is one matched simulation. Positive values on the right vertical axis mean a harder pull. The two batches contain 32 draws each.",
    size=9,
)
fig.savefig(OUT / "support.png", dpi=180)
