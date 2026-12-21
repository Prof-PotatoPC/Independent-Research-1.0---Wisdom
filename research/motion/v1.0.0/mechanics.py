"""All Task 5 root sites, rigid pose in mm and radians, external holding wrench."""

from functools import lru_cache
from pathlib import Path
import sys
import meshio
import numpy as np
import pandas as pd
from scipy.optimize import linprog, minimize
from scipy.spatial.transform import Rotation
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "conditioning/v1.0.0"))
import engine as e

OUT = Path(__file__).resolve().parent / "results"
BOX = np.array([0.004] * 3 + [0.0006] * 3)
names = ["tx", "ty", "tz", "rx", "ry", "rz"]
norm = np.linalg.norm
E, H, J = e.E, e.H, e.TRANS


@lru_cache(None)
def sites(mesh):
    m = meshio.read(ROOT / f"anatomy/v1.0.0/meshes/{mesh}.vtu")
    use = m.cell_data["domain"][1] == 12
    t = m.points[m.cells_dict["triangle"][use]]
    r = t.mean(1)
    a = 0.5 * norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    n, L, h, bone = [
        m.cell_data[c][1][use] for c in ("axis", "chord_mm", "third", "bone_face")
    ]
    sector = np.minimum(
        7, ((np.arctan2(r[:, 1], r[:, 0]) + np.pi) * 4 / np.pi).astype(int)
    )
    z = (r[:, 2] > np.choose(h.astype(int) - 1, [-1.42, -4.9, -8.38])).astype(int)
    ids = ((h - 1) * 16 + z * 8 + sector).astype(np.int64)
    A, l, v = e.core.geometry(mesh)[0]
    assert np.max(abs(np.bincount(ids, a) - A)) < 1e-10
    assert np.max(abs(np.bincount(ids, a * n[:, 2]) / A - v)) < 1e-10
    assert np.max(abs(np.bincount(ids, a * L) / A - l)) < 1e-10
    wall = m.points[m.cells_dict["triangle"][~use][bone.astype(int) - 1]]
    x, y = wall[:, 1] - wall[:, 0], wall[:, 2] - wall[:, 0]
    R = np.stack([x, y, np.cross(x, y)], axis=-1)
    uvw = np.linalg.solve(R, (r + L[:, None] * n - wall[:, 0])[..., None])[:, :, 0]
    assert norm(n, axis=1).min() > 0.99999999 and np.allclose(norm(n, axis=1), 1)
    assert (
        abs(uvw[:, 2]).max() < 1e-7
        and uvw[:, :2].min() > -1e-8
        and uvw[:, :2].sum(1).max() < 1 + 1e-8
    )
    return r, n, L, a, ids


def skew(x):
    i, j, k = x
    return np.array([[0, -k, j], [k, 0, -i], [-j, i, 0]])


def rotate(w):
    angle = norm(w)
    W = skew(w)
    # Left Jacobian converts rotation-vector increments to spatial rotations.
    jac = (
        np.eye(3) + 0.5 * W + W @ W / 6
        if angle < 1e-5
        else np.eye(3)
        + (1 - np.cos(angle)) / angle**2 * W
        + (angle - np.sin(angle)) / angle**3 * W @ W
    )
    return Rotation.from_rotvec(w).as_matrix(), jac


def pose(u, kind):
    v = np.zeros(6)
    if kind == "shift":
        v[:3] = u
    elif kind in ("spin", "pivot"):
        v[3:] = u
    else:
        v[:] = u
    v *= BOX
    c = np.array([0.0, 0.0, -5.0 if kind == "pivot" else 0.0])
    R, jac = rotate(v[3:])
    v[:3] += c - R @ c
    return v, c, R, jac


@njit(cache=True)
def cost(s, p, wts, R, t, c, eps):
    r, n, L, A, ids = s
    f = 0.0
    grad = np.zeros(6)
    for i in range(len(A)):
        j = ids[i]
        w = A[i] * wts[j]
        if w == 0:
            continue
        x, y, z = r[i]
        u = R[0, 0] * x + R[0, 1] * y + R[0, 2] * z
        v = R[1, 0] * x + R[1, 1] * y + R[1, 2] * z
        b = R[2, 0] * x + R[2, 1] * y + R[2, 2] * z
        dx = u + t[0] - x - L[i] * n[i, 0]
        dy = v + t[1] - y - L[i] * n[i, 1]
        dz = b + t[2] - z - L[i] * n[i, 2]
        l = np.sqrt(dx * dx + dy * dy + dz * dz)
        h = l / L[i] - 1 + p[j]
        if h <= 0:
            continue
        stress = E * h
        tangent = E
        if h < eps:
            stress *= 0.5 * h / eps
            tangent *= h / eps
        if h > J:
            stress += H * (h - J)
            tangent += H
        f += w * stress
        d = w * tangent / (L[i] * l)
        u -= R[0, 2] * c[2]
        v -= R[1, 2] * c[2]
        b -= R[2, 2] * c[2]
        grad[0] += d * dx
        grad[1] += d * dy
        grad[2] += d * dz
        grad[3] += d * (v * dz - b * dy)
        grad[4] += d * (b * dx - u * dz)
        grad[5] += d * (u * dy - v * dx)
    return f, grad


def objective(u, kind, s, p, wts, eps):
    v, c, R, jac = pose(u, kind)
    f, g = cost(s, p, wts, R, v[:3], c, eps)
    g[3:] = jac.T @ g[3:]
    g *= BOX
    return f, g[:3] if kind == "shift" else g[3:] if kind != "joint" else g


def search(kind, s, p, wts, polish=False, certificate=False):
    d = 6 if kind == "joint" else 3
    starts = [np.zeros(d), np.linspace(-0.8, 0.8, d), np.linspace(0.8, -0.8, d)]
    log = []
    for i, u in enumerate(starts[:1] if certificate else starts):
        for eps in ([2e-5, 2e-7, 2e-9] if polish else [2e-5, 2e-7]):
            fit = minimize(
                objective,
                u,
                args=(kind, s, p, wts, eps),
                bounds=[(-1, 1)] * d,
                jac=True,
                method="L-BFGS-B",
                options={"gtol": 1e-10, "ftol": 1e-13, "maxiter": 180, "maxls": 40},
            )
            u = fit.x
            v = pose(u, kind)[0]
            exact = objective(u, kind, s, p, wts, 0.0)[0]
            log.append(
                dict(
                    start=i,
                    eps=eps,
                    score=exact,
                    success=fit.success,
                    nit=fit.nit,
                    **dict(zip(names, v)),
                )
            )
    best = min(log, key=lambda x: x["score"])
    return np.array([best[k] for k in names]), log


def lower(s, p, wts):
    # Defensible lower bound for ANY bounded pose, even if fitting fails.
    # Minorize the norm by a supporting plane at a candidate direction.
    r, n, L, a, j = s
    v, log = search("joint", s, p, wts, certificate=True)
    R, _ = rotate(v[3:])
    d = r @ R.T + v[:3] - r - L[:, None] * n
    ell = norm(d, axis=1)
    h = ell / L - 1 + p[j]
    l = d / ell[:, None]
    # Any hinge multiplier in [0,E] works. Omit H (nonnegative).
    w = a * wts[j] * E * np.clip(h / 2e-7, 0, 1)
    a0 = w @ (
        p[j] - 1 - (l * n).sum(1) - norm(r, axis=1) * (BOX[3:] @ BOX[3:]) / (2 * L)
    )
    grad = (w / L) @ np.column_stack([l, np.cross(r, l)])
    return max(0.0, a0 - abs(grad) @ BOX - 1e-10)


def cone(G):
    # maximize strict common closing margin in a unit box
    res = linprog(
        np.r_[np.zeros(G.shape[1]), -1],
        A_ub=np.c_[-G, np.ones(len(G))],
        b_ub=np.zeros(len(G)),
        bounds=(-1, 1),
    )
    assert res.success
    return -res.fun


def preflight():
    g = np.array([[1.0, 0, 0], [-1.0, 0, 0]])
    assert cone(g) == 0 and cone(g[:1]) == 1
    # Antipodal collinear anchors at +/-2, moving ends +/-1.
    for theta in np.linspace(-np.pi, np.pi, 101):
        q = g @ Rotation.from_rotvec([0, 0, theta]).as_matrix().T
        assert norm(2 * g - q + [0.1, 0, 0], axis=1).sum() >= 2 - 1e-12
    rows = []
    for mesh in ["intermediate", "refined"]:
        s = sites(mesh)
        r, n, L, a, k = s
        G = np.c_[n, np.cross(r, n)]
        # Origin in interior via positive margin along all 12 signed basis rays.
        rays = []
        for b in np.vstack((np.eye(6), -np.eye(6))):
            fit = linprog(np.ones(len(G)), A_eq=G.T, b_eq=b)
            assert fit.success and norm(G.T @ fit.x - b) < 1e-8
            rays.append(1 / fit.fun)
        assert abs(cone(G)) < 1e-9
        for start in [0, 0.005, 0.01, 0.02, 0.03, 0.04]:
            p = e.data(e.Design(mesh=mesh, p=start), 95000)[4]
            w = (E * a * p[k]) @ G
            assert abs(w[2]) < 1e-10
            rows.append(
                dict(
                    mesh=mesh,
                    sites=len(k),
                    start=start,
                    min_ray=min(rays),
                    min_L=L.min(),
                    max_L=L.max(),
                    radius=norm(r, axis=1).max(),
                    sum_N=E * a @ p[k],
                    **dict(zip(["Fx", "Fy", "Fz", "Mx", "My", "Mz"], w)),
                )
            )
        for kind in ["shift", "spin", "pivot", "joint"]:
            u = np.linspace(-0.3, 0.35, 6 if kind == "joint" else 3)
            fun = lambda x: objective(x, kind, s, p, np.ones(48), 1e-6)
            _, grad = fun(u)
            fd = np.array(
                [(fun(u + h)[0] - fun(u - h)[0]) / 2e-5 for h in np.eye(len(u)) * 1e-5]
            )
            assert norm(fd - grad) < 1e-7, (grad, fd)
    pd.DataFrame(rows).to_csv(OUT / "balance.csv", index=False)
    print("PASS opposing and parallel, ray closure, geometry, gradients, axial balance")


if __name__ == "__main__":
    preflight()
