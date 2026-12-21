"""Task 9E summary and unwrapped attachment maps."""

from analysis import out
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

import numpy as np
import pandas as pd

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": "#233447",
        "text.color": "#142d45",
        "axes.titlecolor": "#142d45",
        "xtick.color": "#486171",
        "ytick.color": "#243c50",
        "axes.edgecolor": "#c5d0da",
        "axes.titleweight": "bold",
    }
)
teal = "#006b69"
orange = "#b74b1f"
navy = "#244966"
cmap = LinearSegmentedColormap.from_list(
    "div", [teal, "#9bcfcd", "#f2f2ed", "#efba88", orange]
)


def summary():
    a = pd.read_csv(out / "effects.csv")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.1))
    fig.subplots_adjust(left=0.18, right=0.96, wspace=0.24, top=0.74, bottom=0.23)
    fig.text(
        0.04, 0.91, "How much did motion change the later pull?", size=19, weight="bold"
    )
    fig.text(
        0.04,
        0.835,
        "FDI 31   /   2% starting strain   /   16 h exposure   /   assumed stretch protection",
        size=11,
    )
    policies = [
        "joint",
        "encoder",
        "noisy",
        "reverse",
        "shift",
        "spin",
        "pivot",
        "axial",
    ]
    labels = [
        "Combined, full state",
        "Fixed encoder",
        "Encoder, 10× noise",
        "Reversed order",
        "Translation",
        "Rotation at origin",
        "Rotation at −5 mm",
        "Axial recentering",
    ]
    for j, (ax, col, title) in enumerate(
        zip(
            axes,
            ["relief", "delta_N"],
            ["Tension relief  (%)", "Change in later peak  (N)"],
        )
    ):
        ax.set_title(title, loc="left", pad=15)
        ax.axvline(0, color=navy, lw=1)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.5, color="#d9dfe2")
        ax.set_yticks(range(8), labels if not j else [""] * 8)
        ax.tick_params(axis="y", length=0, pad=9)
        ax.set_ylim(7.6, -0.6)
        for batch, off, color in [("main", -0.13, teal), ("check", 0.13, orange)]:
            z = (
                a[(a.case == "ref") & (a.batch == batch)]
                .set_index("policy")
                .loc[policies]
            )
            mid = z[col]
            ax.errorbar(
                mid,
                np.arange(8) + off,
                xerr=[mid - z[col + "_lo"], z[col + "_hi"] - mid],
                fmt="o" if batch == "main" else "s",
                ms=4.5,
                capsize=2,
                color=color,
                lw=1.5,
                label="Main" if batch == "main" else "Reserved",
            )
        ax.set_xlabel(
            (
                "Higher means less integrated tension"
                if j == 0
                else "Negative means lower force"
            ),
            labelpad=8,
        )
    axes[0].legend(loc="lower right", frameon=False)
    fig.text(
        0.04,
        0.045,
        "Dots and squares show paired means for 32 simulations each. Bars show 95% bootstrap intervals within one anatomy. Numerical margins are separate.",
        size=9,
    )
    fig.savefig(out / "comparison.png", dpi=180)
    plt.close(fig)


def maps():
    df = pd.read_csv(out / "sites.csv.gz")
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 6.2), sharey=True)
    fig.subplots_adjust(left=0.08, right=0.97, wspace=0.12, top=0.76, bottom=0.28)
    fig.text(
        0.04,
        0.91,
        "Where did the surviving attachments tighten?",
        size=19,
        weight="bold",
    )
    fig.text(
        0.04,
        0.84,
        "FDI 31   /   main seed 96100   /   16 h reference   /   each point is a root triangle centroid",
        size=11,
    )
    angle = np.rad2deg(np.arctan2(df.y, df.x))
    for ax, kind, title in zip(
        axes,
        ["shift", "joint", "encoder"],
        ["Translation", "Combined, full state", "Fixed encoder"],
    ):
        ax.set_title(title, loc="left", pad=10)
        delta = 1000 * (df[kind + "_fixed_Nh"] - df[kind + "_passive_Nh"]) / df.area
        m = ax.scatter(
            angle, df.z, c=delta, s=5, linewidths=0, cmap=cmap, vmin=-22, vmax=22
        )
        for y in [-6.640111, -3.158198]:
            ax.axhline(y, color=navy, lw=0.7, ls="--")
        ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_xlabel("Azimuth (degrees)")
        ax.set_xlim(-185, 185)
        ax.set_ylim(-10.4, 0.6)
    axes[0].set_ylabel("Height on root (mm)")
    cax = fig.add_axes([0.27, 0.13, 0.49, 0.025])
    cb = fig.colorbar(m, cax=cax, orientation="horizontal", extend="both")
    cb.set_label("Motion minus waiting, integrated tension per area (mN h/mm²)")
    fig.text(0.04, 0.14, "Less tension", color=teal, weight="bold")
    fig.text(0.96, 0.14, "More tension", color=orange, weight="bold", ha="right")
    fig.text(
        0.04,
        0.024,
        "Passive chemical weights on common survivors. Dashed lines separate thirds. Adapted from Díaz, Ferro Sanchez & Campo (2024), CC BY 4.0.",
        size=9,
    )
    fig.savefig(out / "regions.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    summary()
    maps()
