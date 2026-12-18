"""Build a conforming local D31 socket from the Díaz et al. v1 archive."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import igl
import meshio
import numpy as np
import pymeshlab as ml
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import tetgen
import trimesh as tm
from trimesh.ray.ray_pyembree import RayMeshIntersector

LEVELS = {"coarse": (0.32, 2, 3), "intermediate": (0.21, 3, 4), "refined": (0.15, 4, 5)}
FILES = [
    "Teeth/STL/D31.stl",
    "PDL/STL/L31.stl",
    "Bones/Cortical/Cortical bone lower jaw with boolean.stl",
    "Bones/Cancellous/Alveolar bone lower jaw with boolean.stl",
]


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def source(archive):
    models = []
    hashes = {}
    with ZipFile(archive) as z:
        for suffix in FILES:
            (name,) = [n for n in z.namelist() if n.endswith("/" + suffix)]
            data = z.read(name)
            hashes[name] = hashlib.sha256(data).hexdigest()
            models.append(tm.load(io.BytesIO(data), file_type="stl"))
        for part in ["D31", "L31"]:
            (name,) = [n for n in z.namelist() if n.endswith("/" + part + ".igs")]
            data = z.read(name)
            assert b"2HMM" in data[:500]
            hashes[name] = hashlib.sha256(data).hexdigest()
    tooth = models[0]
    origin = tooth.center_mass.copy()
    axis = np.linalg.eigh(np.cov(tooth.vertices.T))[1][:, -1]
    axis *= np.sign(axis[2])
    lateral = unit(np.cross([0, 1, 0], axis))
    rotation = np.array([lateral, np.cross(axis, lateral), axis])
    assert np.linalg.det(rotation) > 0.999999
    for model in models:
        model.vertices = (model.vertices - origin) @ rotation.T
    return models, dict(sha256=hashes, origin_mm=origin.tolist(), rotation=rotation.tolist())


def distance(p, mesh):
    return igl.signed_distance(p, mesh.vertices, mesh.faces, igl.SIGNED_DISTANCE_TYPE_PSEUDONORMAL)[
        0
    ]


def resurface(tooth, h):
    ms = ml.MeshSet()
    ms.add_mesh(ml.Mesh(tooth.vertices, tooth.faces.astype(np.int32)))
    ms.meshing_isotropic_explicit_remeshing(
        iterations=12, featuredeg=100.0, targetlen=ml.PureValue(h)
    )
    result = ms.current_mesh()
    surface = tm.Trimesh(result.vertex_matrix(), result.face_matrix(), process=False)
    assert surface.is_volume and surface.euler_number == 2
    return surface


def largest(surface, mask):
    edges = surface.face_adjacency
    edges = edges[mask[edges].all(axis=1)]
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(mask), len(mask)))
    _, labels = connected_components(graph, directed=False)
    return labels == np.bincount(labels[mask]).argmax()


def support(models, surface):
    _, ligament, cortical, cancellous = models
    vertices = surface.vertices
    # Smooth normals on a fixed physical scale to avoid diverging columns on fine facets.
    graph = cKDTree(vertices).sparse_distance_matrix(
        cKDTree(vertices), 0.85, output_type="coo_matrix"
    )
    graph.data = np.exp(-0.5 * (graph.data / 0.35) ** 2)
    normal = unit(graph @ surface.vertex_normals)
    sample = vertices + 0.25 * normal
    gap = distance(sample, ligament)

    def bone_distance(p):
        return np.minimum(distance(p, cortical), distance(p, cancellous))

    bone_gap = bone_distance(sample)
    mid = (vertices + 0.12 * normal)[surface.faces].mean(axis=1)
    mask = distance(mid, ligament) < 0
    mask = ~largest(surface, ~largest(surface, mask))
    patch = surface.faces[mask]
    disk = tm.Trimesh(vertices, patch)
    assert disk.euler_number == 1 and len(disk.outline().entities) == 1
    # Fit the shared interface to both independently tessellated surfaces.
    width = np.clip(0.25 + 0.5 * (bone_gap - gap), 0.16, 0.34)
    ids = np.unique(patch)
    # Trace a local supporting collar to the first exit or truncation radius.
    steps = np.arange(0.05, 1.051, 0.05)
    outer = vertices + width[:, None] * normal
    probes = outer[ids, None] + normal[ids, None] * steps[None, :, None]
    depth = bone_distance(probes.reshape(-1, 3)).reshape(len(ids), -1)
    beyond = depth > 0.015
    beyond[:, :2] = False
    exit_index = np.argmax(np.c_[beyond, np.ones(len(ids), bool)], axis=1)
    thickness = np.zeros(len(vertices))
    thickness[ids] = np.clip(0.05 * exit_index, 0.15, 1.0)
    weights = graph.tocsr()[ids][:, ids]
    for field in [width, thickness]:
        field[ids] = 0.35 * field[ids] + 0.65 * (weights @ field[ids]) / weights.sum(axis=1).A1
    return patch, normal, width, thickness


def layers(surface, patch, normal, width, thickness, n_pdl, n_bone, start):
    """Triangulate each layer with one consistent diagonal per shared side."""
    ids, local = np.unique(patch, return_inverse=True)
    local = local.reshape(patch.shape)
    heights = [width * i / n_pdl for i in range(1, n_pdl + 1)]
    heights += [width + thickness * i / n_bone for i in range(1, n_bone + 1)]
    points = np.vstack([surface.vertices[ids] + h[ids, None] * normal[ids] for h in heights])
    columns = np.vstack((ids, start + np.arange(len(points)).reshape(len(heights), -1)))
    ordered = np.sort(local, axis=1)
    reverse = local[np.arange(len(local)), (local.argmin(axis=1) + 1) % 3] != ordered[:, 1]
    cells = []
    for low, high in zip(columns, columns[1:]):
        a, b, c = low[ordered].T
        A, B, C = high[ordered].T
        prism = np.stack([np.c_[a, b, c, C], np.c_[a, b, C, B], np.c_[a, A, B, C]], axis=1)
        prism[reverse] = prism[reverse][:, :, [1, 0, 2, 3]]
        cells.append(prism.reshape(-1, 4))
    return points, np.vstack(cells), columns


def generate(models, h, n_pdl, n_bone):
    surface = resurface(models[0], h)
    patch, normal, width, thickness = support(models, surface)
    grid = tetgen.TetGen(surface.vertices, surface.faces.astype(np.int32))
    core, tooth_cells, _, _ = grid.tetrahedralize(
        nobisect=True, minratio=1.4, fixedvolume=True, maxvolume=h**3 / 3, mindihedral=10
    )
    assert np.allclose(core[: len(surface.vertices)], surface.vertices)
    extra, shell_cells, columns = layers(
        surface, patch, normal, width, thickness, n_pdl, n_bone, len(core)
    )
    points = np.vstack([core, extra])
    cells = np.vstack([tooth_cells, shell_cells]).astype(np.int32)
    count = 3 * len(patch)
    tissue = np.repeat([1, 2, 3], [len(tooth_cells), count * n_pdl, count * n_bone])
    return points, cells, tissue, columns, patch


def attachments(points, patch, columns, n_pdl, zlim):
    inner = points[patch].mean(axis=1)
    outer = columns[n_pdl, np.searchsorted(columns[0], patch)]
    radial = unit(points[outer].mean(axis=1) - inner)
    region = 3 - np.digitize(inner[:, 2], np.linspace(*zlim, 4)[1:3])
    direction = radial.copy()
    middle = region == 2
    tangent = unit([0, 0, 1] - radial[middle, 2:3] * radial[middle])
    direction[middle] = unit(radial[middle] + tangent)
    # Test the first exit against the entire ligament boundary, including the free rim.
    edges = np.sort(patch[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    edges, counts = np.unique(edges, axis=0, return_counts=True)
    rim = np.searchsorted(columns[0], edges[counts == 1])
    boundary = [outer, patch[:, ::-1]]
    for low, high in zip(columns[:n_pdl], columns[1 : n_pdl + 1]):
        a, b = low[rim].T
        A, B = high[rim].T
        boundary.extend([np.c_[a, b, B], np.c_[a, B, A]])
    shell = tm.Trimesh(points, np.vstack(boundary), process=False)
    tracer = RayMeshIntersector(shell)
    target = tracer.intersects_first(inner + 1e-5 * direction, direction)
    assert np.all((target >= 0) & (target < len(outer)))
    planes = points[outer[target]]
    normals = np.cross(planes[:, 1] - planes[:, 0], planes[:, 2] - planes[:, 0])
    lengths = ((planes[:, 0] - inner) * normals).sum(1) / (direction * normals).sum(1)
    assert np.all(lengths > 0)
    return outer, region, direction, lengths, target


def write_mesh(path, models, params):
    points, cells, tissue, columns, patch = generate(models, *params)
    n_pdl = params[1]
    zlim = models[1].bounds[:, 2]
    outer, region, direction, lengths, target = attachments(points, patch, columns, n_pdl, zlim)
    # IDs are one-based on disk. Zero is reserved for inapplicable entries.
    node_column = np.zeros(len(points), np.int32)
    node_level = np.full(len(points), -1, np.int32)
    node_column[columns] = np.arange(columns.shape[1]) + 1
    node_level[columns] = np.arange(len(columns))[:, None]
    seed = np.arange(len(patch)) + 1
    pdl = tissue == 2
    index = np.tile(np.repeat(seed - 1, 3), n_pdl)

    def field(values):
        data = np.zeros((len(cells), *values.shape[1:]), dtype=values.dtype)
        data[pdl] = values[index]
        return [data, np.concatenate([values, values])]

    labels = np.repeat([12, 23], len(seed))
    data = {
        "domain": [tissue, labels],
        "third": field(region),
        "seed": field(seed),
        "axis": field(direction),
        "chord_mm": field(lengths),
        "bone_face": field(target + 1),
    }
    meshio.write_points_cells(
        path,
        points,
        [("tetra", cells), ("triangle", np.vstack([patch, outer]))],
        point_data={"column": node_column, "level": node_level},
        cell_data=data,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    models, metadata = source(args.archive)
    metadata["region_planes_mm"] = np.linspace(*models[1].bounds[:, 2], 4).tolist()
    (args.out / "frame.json").write_text(json.dumps(metadata, indent=2) + "\n")
    for level, params in LEVELS.items():
        print(level, flush=True)
        write_mesh(args.out / (level + ".vtu"), models, params)


if __name__ == "__main__":
    main()
