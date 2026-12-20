"""Reduce Task 5 root triangles and certify axial non-contact for a guided pull."""

from pathlib import Path
import meshio
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "results"
INTACT = ROOT / "intact/v1.0.0/results"


def outside(a, b, tol):
    # Lower bound between enclosing boxes for any positive translation of a.
    low = a.min(1) - b.max(1)
    high = b.min(1) - a.max(1)
    high[:, 2] = 0.0
    return (np.maximum(np.maximum(low, high), 0) ** 2).sum(1) > tol**2


def split(a):
    # Bisect longest edge, retaining full coverage.
    i = ((a - np.roll(a, -1, axis=1)) ** 2).sum(2).argmax(1)
    v, w, p = [a[np.arange(len(i)), (i + j) % 3] for j in range(3)]
    mid = 0.5 * (v + w)
    return np.concatenate([np.stack([v, mid, p], 1), np.stack([mid, w, p], 1)])


def certify(root, wall, tol):
    def bound(a):
        center = a.mean(1)[:, :2]
        return center, np.linalg.norm(a[:, :, :2] - center[:, None], axis=2).max()

    x, r = bound(root)
    y, s = bound(wall)
    tree = cKDTree(y)
    depth = 0
    for k in range(0, len(x), 100):
        d = cKDTree(x[k : k + 100]).sparse_distance_matrix(
            tree, r + s + tol, output_type="coo_matrix"
        )
        a, b = root[k + d.row], wall[d.col]
        for i in range(32):
            keep = ~outside(a, b, tol)
            if not keep.any():
                break
            a, b = a[keep], b[keep]
            if i % 2:
                b, a = split(b), np.concatenate([a, a])
            else:
                a, b = split(a), np.concatenate([b, b])
        else:
            raise ValueError("contact cannot be excluded")
        depth = max(depth, i)
    return depth


def make(level):
    mesh = meshio.read(ROOT / f"anatomy/v1.0.0/meshes/{level}.vtu")
    tag = mesh.cell_data["domain"][1]
    root, wall = [mesh.points[mesh.cells_dict["triangle"][tag == j]] for j in (12, 23)]
    area = 0.5 * np.linalg.norm(np.cross(root[:, 1] - root[:, 0], root[:, 2] - root[:, 0]), axis=1)
    center = root.mean(1)
    third, axis, L = [mesh.cell_data[k][1][tag == 12] for k in ["third", "axis", "chord_mm"]]
    # Fixed physical patch boundaries, independent of surface triangulation.
    angle = np.arctan2(center[:, 1], center[:, 0])
    sector = np.minimum(7, ((angle + np.pi) * 4 / np.pi).astype(int))
    zbin = (center[:, 2] > np.choose(third.astype(int) - 1, [-1.42, -4.90, -8.38])).astype(int)
    ids = (third - 1) * 16 + zbin * 8 + sector
    rows = []
    for j in range(48):
        use = ids == j
        assert use.any()
        rows.append(
            dict(
                patch=j,
                third=j // 16 + 1,
                area_mm2=area[use].sum(),
                chord_mm=np.average(L[use], weights=area[use]),
                axis_z=np.average(axis[use, 2], weights=area[use]),
                triangles=use.sum(),
            )
        )
    pd.DataFrame(rows).to_csv(OUT / f"{level}.csv", index=False)
    depth = certify(root, wall, 0.04)
    clear = wall[:, :, 2].max() - root[:, :, 2].min()
    assert clear < 10.5
    print(level, depth, clear, flush=True)
    return dict(
        mesh=level,
        area_mm2=area.sum(),
        clearance_travel_mm=clear,
        certified_gap_lower_mm=0.04,
        max_subdivisions=depth,
    )


if __name__ == "__main__":
    pd.DataFrame([make(level) for level in ["intermediate", "coarse", "refined"]]).to_csv(
        OUT / "clearance.csv", index=False
    )
