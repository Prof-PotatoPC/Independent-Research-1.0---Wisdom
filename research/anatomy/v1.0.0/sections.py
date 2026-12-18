"""Plot planar intersections of the released tetrahedra and source surfaces."""

from itertools import combinations
from pathlib import Path
import sys

import meshio
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Patch, Rectangle
import numpy as np
import trimesh as tm

from build import source

COLORS = ["#e9d4ad", "#506882", "#008676", "#d4651b", "#8151a4"]
INK = "#172f45"


def section(ax, mesh, dim, pos, edges=False):
    cells = mesh.cells[0].data
    depth = mesh.points[:, dim][cells] - pos
    use = (depth.min(1) < 0) & (depth.max(1) > 0)
    depth = depth[use]
    nodes = np.delete(mesh.points, dim, axis=1)[cells[use]]
    tissue = mesh.cell_data["domain"][0][use]
    third = mesh.cell_data["third"][0][use]
    color = np.asarray(COLORS)[np.where(tissue == 2, third + 1, tissue == 3)]
    polygons = [[] for _ in nodes]
    for a, b in combinations(range(4), 2):
        idx = np.flatnonzero(depth[:, a] * depth[:, b] < 0)
        f = depth[idx, a] / (depth[idx, a] - depth[idx, b])
        hit = nodes[idx, a] + f[:, None] * (nodes[idx, b] - nodes[idx, a])
        for i, p in zip(idx, hit):
            polygons[i].append(p)
    for i, points in enumerate(polygons):
        delta = points - np.mean(points, axis=0)
        polygons[i] = np.array(points)[np.argsort(np.arctan2(delta[:, 1], delta[:, 0]))]
    ax.add_collection(
        PolyCollection(
            polygons,
            facecolors=color,
            edgecolors=INK if edges else "face",
            linewidths=0.26 if edges else 0.18,
            antialiaseds=edges,
        )
    )


def plot(archive, folder):
    models, _ = source(archive)
    mesh = meshio.read(folder / "refined.vtu")
    fig = plt.figure(figsize=(12, 7.5), facecolor="white")
    fig.text(
        0.05,
        0.926,
        "FDI 31   /   Mandibular left central incisor",
        size=21,
        weight="bold",
        color=INK,
    )
    fig.text(
        0.05,
        0.88,
        "Refined volume mesh    •    Human reference    •    All axes in millimetres",
        size=12,
        color=INK,
    )
    left, mid, right = [
        fig.add_axes(rect)
        for rect in [[0.05, 0.16, 0.27, 0.61], [0.365, 0.16, 0.255, 0.61], [0.69, 0.16, 0.27, 0.61]]
    ]
    section(left, mesh, 0, 0)
    section(mid, mesh, 2, -5)
    section(right, mesh, 0, 0, True)
    for ax, title, xr, yr, xlabel, ylabel in [
        (left, "Along the root  ·  x = 0", (-5, 5), (-11.8, 9), "y", "z"),
        (mid, "Across the root  ·  z = −5", (-3.5, 3.5), (-4, 4), "x", "y"),
        (right, "Four PDL layers  ·  detail", (1.7, 3.3), (-5.95, -3.55), "y", "z"),
    ]:
        ax.set(xlim=xr, ylim=yr, xlabel=xlabel, ylabel=ylabel, aspect="equal")
        ax.set_title(title, loc="left", pad=13, color=INK, weight="bold", size=12)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#acb7be")
        ax.tick_params(colors=INK, labelsize=9)
    left.axhline(-5, color=INK, lw=0.9, ls="--")
    left.add_patch(Rectangle((1.7, -5.95), 1.6, 2.4, fill=False, ec=INK, lw=1.3))
    for m in models[:2]:
        lines = tm.intersections.mesh_plane(m, [0, 0, 1], [0, 0, -5])
        mid.add_collection(LineCollection(lines[:, :, :2], color=INK, linewidths=0.6))
    mid.text(
        0.5,
        -0.23,
        "Fine outlines show the original\ntooth and ligament surfaces.",
        transform=mid.transAxes,
        ha="center",
        color=INK,
        fontsize=10,
    )
    fig.legend(
        [Patch(facecolor=c) for c in COLORS],
        ["Tooth", "Local bone", "Cervical PDL", "Middle PDL", "Apical PDL"],
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=5,
        frameon=False,
        fontsize=11,
    )
    fig.savefig(folder.parent / "sections.png", dpi=170)


if __name__ == "__main__":
    plot(sys.argv[1], Path(sys.argv[2]))
