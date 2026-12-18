"""Measure the saved VTUs independently of the meshing run. Run with assertions enabled."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import meshio
import numpy as np
from tempfile import TemporaryDirectory

from CGAL.CGAL_Polyhedron_3 import Polyhedron_3
from CGAL.CGAL_Polygon_mesh_processing import does_self_intersect
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import trimesh as tm

from build import LEVELS, source, distance


def describe(values):
    return dict(
        zip(["min", "p05", "median", "p95", "max"], np.percentile(values, [0, 5, 50, 95, 100]))
    )


def face_keys(faces, size):
    a, b, c = np.sort(faces.astype(np.int64), axis=1).T
    return (a * size + b) * size + c


def check_skin(points, faces):
    skin = tm.Trimesh(points, faces, process=False)
    skin.remove_unreferenced_vertices()
    assert skin.is_volume and skin.euler_number == 2 and skin.body_count == 1
    with TemporaryDirectory(dir=".") as directory:
        path = Path(directory) / "surface.off"
        with path.open("w") as file:
            file.write(f"OFF\n{len(skin.vertices)} {len(faces)} 0\n")
            np.savetxt(file, skin.vertices, fmt="%.17g")
            np.savetxt(file, skin.faces, fmt="3 %d %d %d")
        polyhedron = Polyhedron_3(str(path))
        assert polyhedron.size_of_facets() == len(faces) and polyhedron.is_closed()
        assert not does_self_intersect(polyhedron)
    return skin


def verify_mesh(path, models, params):
    mesh = meshio.read(path)
    points = mesh.points
    cells, triangles = (block.data for block in mesh.cells)
    domain, code = mesh.cell_data["domain"]
    assert set(domain) == {1, 2, 3} and set(code) == {12, 23}
    assert np.isfinite(points).all() and np.array_equal(np.unique(cells), np.arange(len(points)))
    xyz = points[cells]
    det = np.linalg.det(xyz[:, 1:] - xyz[:, :1])
    assert np.all(det > 0)
    lengths2 = sum(((xyz[:, i] - xyz[:, j]) ** 2).sum(1) for i, j in combinations(range(4), 2))
    quality = 12 * (det / 2) ** (2 / 3) / lengths2
    result = dict(nodes=len(points), elements=len(cells))
    for tag, name in enumerate(["tooth", "pdl", "bone"], 1):
        use = domain == tag
        result[name] = dict(
            count=int(use.sum()),
            mm3=det[use].sum() / 6,
            jacobian_mm3=describe(det[use]),
            mean_ratio=describe(quality[use]),
        )

    # Pair all tetra faces by integer node IDs. Detect missing or duplicate interface faces.
    faces = cells[:, [[1, 2, 3], [0, 3, 2], [0, 1, 3], [0, 2, 1]]].reshape(-1, 3)
    keys = face_keys(faces, len(points))
    order = np.argsort(keys)
    repeated = np.diff(keys[order]) == 0
    assert not (repeated[:-1] & repeated[1:]).any()
    left, right = order[:-1][repeated], order[1:][repeated]
    a, b = left // 4, right // 4
    other = domain[a] != domain[b]
    graph = coo_matrix((np.ones(sum(~other)), (a[~other], b[~other])), shape=(len(cells),) * 2)
    assert connected_components(graph, directed=False, return_labels=False) == 3
    single = np.ones(len(keys), bool)
    single[left] = single[right] = False
    check_skin(points, faces[single])
    for tag in (1, 2, 3):
        exposed = single & (np.repeat(domain, 4) == tag)
        exposed[left[other]] = domain[a[other]] == tag
        exposed[right[other]] = domain[b[other]] == tag
        skin = check_skin(points, faces[exposed])
        if tag == 1:
            result["tooth"]["mm2"] = skin.area
            result["tooth"]["z_span_mm"] = skin.extents[2]
            result["tooth"]["abs_surface_error_mm"] = describe(
                abs(distance(skin.vertices, models[0]))
            )
        if tag == 2:
            result["pdl"]["mm2"] = skin.area
            result["pdl"]["abs_surface_error_mm"] = describe(
                abs(distance(skin.vertices, models[1]))
            )
            result["pdl"]["reverse_error_mm"] = describe(abs(distance(models[1].vertices, skin)))
    codes = 10 * np.minimum(domain[a], domain[b]) + np.maximum(domain[a], domain[b])
    assert set(codes[other]) == {12, 23}
    for label in [12, 23]:
        interface = triangles[code == label]
        incident = left[codes == label]
        assert np.array_equal(np.sort(keys[incident]), np.sort(face_keys(interface, len(points))))
        disk = tm.Trimesh(points, interface)
        assert disk.body_count == 1 and disk.euler_number == 1 and len(disk.outline().entities) == 1
        assert disk.is_winding_consistent
        result[str(label)] = dict(triangles=len(interface), mm2=disk.area)
    bone_points = xyz[domain == 3].mean(axis=1)
    signed = np.minimum(distance(bone_points, models[2]), distance(bone_points, models[3]))
    result["bone"]["centroids_outside_pct"] = 100 * np.mean(signed > 0)
    result["bone"]["outside_mm"] = describe(np.maximum(signed, 0))
    inner, outer = triangles[code == 12], triangles[code == 23]
    ends = points[outer].mean(axis=1)
    result["23"]["bone_surface_error_mm"] = describe(
        np.minimum(abs(distance(ends, models[2])), abs(distance(ends, models[3])))
    )
    level = mesh.point_data["level"]
    column = mesh.point_data["column"]
    n = params[1]
    assert np.all(level[inner] == 0) and np.all(level[outer] == n)
    assert np.array_equal(column[inner], column[outer])
    nodes = np.flatnonzero(column > 0)
    grid = nodes[np.lexsort((column[nodes], level[nodes]))].reshape(n + params[2] + 1, -1)
    assert np.array_equal(np.unique(inner), np.sort(grid[0]))
    assert np.all(column[grid] == np.arange(1, grid.shape[1] + 1))
    assert np.all(level[grid] == np.arange(len(grid))[:, None])
    step = np.linalg.norm(np.diff(points[grid[: n + 1]], axis=0), axis=2)
    result["pdl"]["column_mm"] = describe(step.sum(axis=0))
    result["pdl"]["step_mm"] = describe(step)
    result["pdl"]["layers"] = n
    assert step.min() > 0
    use = domain == 2
    levels = level[cells[use]]
    assert np.all(np.ptp(levels, axis=1) == 1)
    seeds = mesh.cell_data["seed"][0][use] - 1
    assert np.all(np.bincount(seeds * n + levels.min(1), minlength=n * len(inner)) == 3)

    def values(field):
        volume, surface = mesh.cell_data[field]
        data = surface[code == 12]
        assert np.array_equal(data[seeds], volume[use])
        return data

    axes, chords = values("axis"), values("chord_mm")
    origins = points[inner].mean(axis=1)
    assert np.max(abs(np.linalg.norm(axes, axis=1) - 1)) < 1e-12 and chords.min() > 0
    assert ((ends - origins) * axes).sum(1).min() > 0
    targets = values("bone_face") - 1
    assert targets.min() >= 0 and targets.max() < len(outer)
    hits = origins + chords[:, None] * axes
    nearest = tm.triangles.closest_point(points[outer[targets]], hits)
    result["endpoint_max_error_mm"] = np.linalg.norm(nearest - hits, axis=1).max()
    assert result["endpoint_max_error_mm"] < 1e-6
    thirds = values("third")
    radial = ends - origins
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    projected = np.sum(radial * axes, axis=1)
    np.testing.assert_allclose(projected, np.where(thirds == 2, np.sqrt(0.5), 1), atol=1e-12, rtol=0)
    assert np.all(axes[thirds == 2, 2] > 0)
    assert np.array_equal(
        thirds, 3 - np.digitize(origins[:, 2], np.linspace(*models[1].bounds[:, 2], 4)[1:3])
    )
    for i, name in enumerate(["cervical", "middle", "apical"], 1):
        select = thirds == i
        result[name] = dict(
            seeds=int(select.sum()),
            chord_mm=describe(chords[select]),
            mm3=det[use][select[seeds]].sum() / 6,
            root_mm2=tm.triangles.area(points[inner[select]]).sum(),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions")
    models, frame = source(args.archive)
    released = Path(__file__).parent / "meshes" / "frame.json"
    assert frame["sha256"] == json.loads(released.read_text())["sha256"]
    saved = json.loads((args.folder / "frame.json").read_text())
    assert frame["sha256"] == saved["sha256"]
    for key in ["rotation", "origin_mm"]:
        np.testing.assert_allclose(frame[key], saved[key], atol=1e-10, rtol=0)
    assert np.allclose(saved["region_planes_mm"], np.linspace(*models[1].bounds[:, 2], 4))
    for height in (-8.0, -5.0, -2.0):
        cut = models[0].section(plane_normal=[0, 0, 1], plane_origin=[0, 0, height])
        assert len(cut.discrete) == 1 and cut.is_closed
    results = {
        "source": {
            name: dict(mm3=m.volume, mm2=m.area, z_span_mm=m.extents[2])
            for name, m in zip(["tooth", "pdl"], models)
        }
    }
    for name, params in LEVELS.items():
        results[name] = verify_mesh(args.folder / (name + ".vtu"), models, params)
        print(name, "passed", flush=True)
    (args.folder / "metrics.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
