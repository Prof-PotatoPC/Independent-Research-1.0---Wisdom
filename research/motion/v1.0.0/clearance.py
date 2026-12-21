"""Continuous triangle-set clearance, extending the Task 8 test to the solid boundaries."""

from pathlib import Path
import sys
import numpy as np
import meshio
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "motor/v1.0.0"))
from geometry import certify


def skin(m, tag):
    t = m.cells_dict["tetra"][m.cell_data["domain"][0] == tag]
    f = t[:, [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]].reshape(-1, 3)
    ids, c = np.unique(np.sort(f, axis=1), axis=0, return_counts=True)
    assert c.max() == 2
    return m.points[ids[c == 1]]


if __name__ == "__main__":
    rows = []
    for level in ["intermediate", "refined"]:
        m = meshio.read(ROOT / f"anatomy/v1.0.0/meshes/{level}.vtu")
        a, b = skin(m, 1), skin(m, 3)
        radius = np.linalg.norm(a, axis=-1).max()
        print(level, len(a), len(b), radius, flush=True)
        depth = certify(a, b, 0.040)
        print(depth, flush=True)
        rows.append(
            dict(
                mesh=level,
                tooth=len(a),
                bone=len(b),
                radius_mm=radius,
                depth=depth,
                gap_mm=0.040,
            )
        )
    pd.DataFrame(rows).to_csv("results/clearance.csv", index=False)
