"""Export computed states on the intermediate 3D reference for inspection in ParaView."""

import json
from study import OUT
import meshio
import numpy as np
import pandas as pd
from solver import MESH, Socket


def main():
    mesh = meshio.read(MESH / "intermediate.vtu")
    tags = mesh.cell_data["domain"][0]
    cells = mesh.cells_dict["tetra"]
    pdl = tags == 2
    ids = np.unique(cells[pdl])
    params = json.loads((OUT / "material.json").read_text())
    model = Socket("intermediate", params)
    assert np.array_equal(model.points, mesh.points[ids])
    history = pd.read_csv(OUT / "history.csv")
    data = {"domain": [tags], "third": [mesh.cell_data["third"][0]]}
    vectors = {}
    for r in history[history.case == "intermediate_fine"].itertuples():
        step = model.advance(r.z_mm, r.dt_s)
        np.testing.assert_allclose(step["force_N"], r.force_N, atol=1e-8, rtol=0)
        if r.time_s in (6, 66):
            name = f"{int(r.time_s)}s"
            u = model.map @ model.x + r.z_mm * model.drive
            displacement = np.zeros_like(mesh.points)
            displacement[np.unique(cells[tags == 1]), 2] = r.z_mm
            displacement[ids] = u.reshape(-1, 3)
            vectors["u_mm_" + name] = displacement
            strain = np.zeros(len(tags))
            strain[pdl] = model.fiber @ u
            data["fiber_strain_" + name] = [strain]
    assert len(vectors) == 2
    filename = OUT / "intact.vtu"
    meshio.write_points_cells(
        filename, mesh.points, [("tetra", cells)], point_data=vectors, cell_data=data
    )
    saved = meshio.read(filename)
    np.testing.assert_array_equal(saved.cells_dict["tetra"], cells)
    for key, values in vectors.items():
        np.testing.assert_array_equal(saved.point_data[key], values)
    for key, values in data.items():
        np.testing.assert_array_equal(saved.cell_data[key][0], values[0])


if __name__ == "__main__":
    main()
