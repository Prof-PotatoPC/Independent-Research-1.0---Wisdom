"""Plot numerical results and the actual x=0 tetrahedral section in reference coordinates."""

from itertools import combinations
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
import meshio
import numpy as np
import pandas as pd
from kinetics import OUT

INK = "#19344a"
COLORS = {
    "accelerate": "#c24c1d",
    "flat": "#43546d",
    "minimum": "#9462a7",
    "saturate": "#217bb9",
    "protect": "#008373",
}


def section(mesh):
    cells = mesh.cells_dict["tetra"]
    x = mesh.points[cells, 0]
    use = (x.min(1) < 0) & (x.max(1) > 0)
    x = x[use]
    yz = mesh.points[cells[use], 1:]
    polys = [[] for _ in x]
    for a, b in combinations(range(4), 2):
        idx = np.flatnonzero(x[:, a] * x[:, b] < 0)
        f = x[idx, a] / (x[idx, a] - x[idx, b])
        for i, p in zip(idx, yz[idx, a] + f[:, None] * (yz[idx, b] - yz[idx, a])):
            polys[i].append(p)
    for i, p in enumerate(polys):
        d = p - np.mean(p, axis=0)
        polys[i] = np.array(p)[np.argsort(np.arctan2(d[:, 1], d[:, 0]))]
    return polys, use


def main():
    data = pd.read_csv(OUT / "endpoints.csv")
    mesh = meshio.read(OUT / "protect.vtu")
    polys, use = section(mesh)
    plt.rcParams.update(
        {
            "font.size": 11,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
        }
    )
    fig = plt.figure(figsize=(13, 6.4))
    fig.text(
        0.055,
        0.915,
        "How stretch changes cleavage depends on the assumed law",
        size=20,
        weight="bold",
    )
    fig.text(
        0.055,
        0.862,
        "Task 7   /   Virtual predictions with equal local exposure   •   10 seconds   •   Assumed relaxed rate 0.001 s⁻¹",
        size=12,
    )
    fig.text(0.055, 0.76, "A    Fixed strain in a uniform sample", weight="bold", size=13)
    fig.text(0.57, 0.76, "B    Ligament around FDI 31 under protection", weight="bold", size=13)
    ax = fig.add_axes([0.089, 0.245, 0.415, 0.45])
    ax.grid(axis="y", color="#dbe3ea")
    ax.set_axisbelow(True)
    ends = {
        "accelerate": (2.45, "Faster"),
        "flat": (1.04, "Unchanged"),
        "minimum": (0.78, "Minimum"),
        "saturate": (0.5, "Plateau"),
        "protect": (0.22, "Slower"),
    }
    for law, (y, label) in ends.items():
        d = data[data.law == law]
        ax.plot(100 * d.strain, 100 * d.cleaved_10s, "o-", lw=2.2, color=COLORS[law], ms=5)
        ax.text(8.32, y, label, va="center", color=COLORS[law], size=10, weight="bold")
    ax.set(
        xlim=(-0.15, 11.5),
        ylim=(0, 2.6),
        xticks=[0, 2, 4, 8],
        xlabel="Imposed stretch (%)",
        ylabel="Initially accessible pool cleaved (%)",
    )
    ax.spines[["top", "right"]].set_visible(False)
    for j, (label, key, cmap, limits) in enumerate(
        [
            ("Fiber strain at onset", "strain_0s", "RdBu_r", (-10, 10)),
            ("Cleaved at 10 s", "cleaved_10s", "viridis", (0, 1)),
        ]
    ):
        left = 0.569 + 0.21 * j
        ax = fig.add_axes([left, 0.235, 0.172, 0.415])
        values = 100 * mesh.cell_data[key][0][use]
        norm = Normalize(*limits)
        colors = plt.get_cmap(cmap)(norm(values))
        ax.add_collection(
            PolyCollection(polys, facecolors=colors, edgecolors="face", lw=0.18, antialiaseds=False)
        )
        ax.set(xlim=(-3.1, 3.1), ylim=(-10.4, 0.65), aspect="equal")
        ax.axis("off")
        ax.set_title(label, pad=10, size=11)
        cb = fig.colorbar(
            plt.cm.ScalarMappable(norm=norm, cmap=cmap),
            cax=fig.add_axes([left + 0.015, 0.197, 0.142, 0.015]),
            orientation="horizontal",
            ticks=np.linspace(*limits, 3),
            format="%g%%",
            extend="max" if not j else "neither",
        )
        cb.outline.set_visible(False)
        cb.ax.tick_params(length=0, labelsize=9)
    fig.text(
        0.055,
        0.078,
        "The tip stretches most in this slice. In the protective scenario, it also has the least predicted cleavage.",
        size=12,
        weight="bold",
    )
    fig.text(
        0.055,
        0.032,
        "A strain-dependent change in access alone reproduced the same pattern. Geometry adapted from Díaz et al. (2024), CC BY 4.0.",
        size=10,
    )
    fig.savefig(OUT / "coupling.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
