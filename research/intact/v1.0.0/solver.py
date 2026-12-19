"""Small-strain nonlinear, quasistatic tetrahedral FEM. Units are mm, N and s."""

from pathlib import Path
import meshio
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import LinearOperator, cg, factorized

ROOT = Path(__file__).resolve().parents[2]
MESH = ROOT / "anatomy/v1.0.0/meshes"


def tension(extension, stiffness):
    return stiffness * np.maximum(extension, 0)


def equilibrium(x, evaluate, tol, precondition=None):
    """Semismooth Newton on a convex potential. Return only converged states."""
    for iteration in range(40):
        energy, residual, tangent = evaluate(x)
        if np.linalg.norm(residual, np.inf) <= tol:
            return x, iteration
        if precondition is None:
            step = np.linalg.solve(tangent, -residual)
        else:
            step, info = cg(tangent, -residual, M=precondition, rtol=1e-8, maxiter=1000)
            if info:
                raise RuntimeError(f"CG failed: {info}")
        for _ in range(30):
            trial = x + step
            trial_energy = evaluate(trial)[0]
            if trial_energy <= energy + 1e-4 * (residual @ step) + 1e-14:
                break
            step *= 0.5
        else:
            raise RuntimeError("Line search failed")
        x = trial
    raise RuntimeError("Newton failed")


def operator(cells, coefficients, n):
    columns = (3 * cells[:, :, None] + np.arange(3)).reshape(-1)
    return sp.csr_matrix(
        (coefficients.ravel(), columns, np.arange(0, len(columns) + 1, 12)),
        shape=(len(cells), 3 * n),
    )


def elements(points, cells, young, poisson, axes=None):
    edges = points[cells[:, 1:]] - points[cells[:, :1]]
    volume = np.linalg.det(edges) / 6
    assert volume.min() > 0
    inv = np.linalg.inv(edges).transpose(0, 2, 1)
    grad = np.concatenate([-inv.sum(axis=1, keepdims=True), inv], axis=1)
    mu = young / (2 * (1 + poisson))
    lam = 2 * mu * poisson / (1 - 2 * poisson)

    def gram(weights, coefficients):
        mat = operator(cells, coefficients, len(points))
        return mat.T @ sp.diags(weights * volume) @ mat

    stiffness = gram(lam, grad)
    basis = np.eye(3)
    for i in range(3):
        for j in range(i, 3):
            strain = 0.5 * (grad[:, :, i, None] * basis[j] + grad[:, :, j, None] * basis[i])
            stiffness += gram(2 * mu if i == j else 4 * mu, strain)
    if axes is None:
        return stiffness.tocsr()
    strain = (grad * axes[:, None, :]).sum(axis=2)
    fiber = operator(cells, strain[:, :, None] * axes[:, None, :], len(points))
    return stiffness.tocsr(), fiber, volume, grad


def rigid_map(points, grip, fixed, free_pose):
    """Independent interior DOFs plus five free rigid modes for an axial guide."""
    interior = np.flatnonzero(~(grip | fixed))
    dofs = (3 * interior[:, None] + np.arange(3)).ravel()
    transform = sp.csr_matrix(
        (np.ones(len(dofs)), (dofs, np.arange(len(dofs)))), shape=(points.size, len(dofs))
    )
    axial = np.zeros_like(points)
    axial[grip, 2] = 1
    if free_pose:
        modes = np.zeros((len(points), 3, 5))
        modes[grip, :, :2] = np.eye(3)[:, :2]
        for i in range(3):
            modes[grip, :, 2 + i] = np.cross(np.eye(3)[i], points[grip])
        transform = sp.hstack([transform, sp.csr_matrix(modes.reshape(-1, 5))], format="csr")
    return transform, axial.ravel()


class Socket:
    def __init__(
        self,
        level,
        params,
        free=False,
        tooth=False,
        bone=False,
        half=False,
        offset=0.0,
        radial=False,
        matrix_fraction=0.7,
        tol=1e-9,
    ):
        mesh = meshio.read(MESH / f"{level}.vtu")
        tags = mesh.cell_data["domain"][0]
        levels = mesh.point_data["level"]
        cells = mesh.cells_dict["tetra"]
        pdl = tags == 2
        start = levels[cells[pdl]].max()
        end = levels.max() if not half else start + (levels.max() - start) // 2
        use = pdl | (tooth & (tags == 1)) | (bone & (tags == 3) & (levels[cells].max(1) <= end))
        ids, local = np.unique(cells[use], return_inverse=True)
        local = local.reshape(-1, 4)
        points = self.points = mesh.points[ids]
        lv = levels[ids]
        self.grip = points[:, 2] >= 6 if tooth else lv == 0
        self.fixed = lv == (end if bone else start)
        self.free = free
        self.tol = tol
        self.map, self.drive = rigid_map(points, self.grip, self.fixed, free)
        axes = mesh.cell_data["axis"][0][pdl]
        self.third = mesh.cell_data["third"][0][pdl]
        self.cells = local[tags[use] == 2]
        if radial:
            col = mesh.point_data["column"][ids]
            order = np.argsort(col[lv == 0])
            diff = points[lv == start][np.argsort(col[lv == start])] - points[lv == 0][order]
            axes = diff[col[self.cells] - 1].mean(1)
            axes /= np.linalg.norm(axes, axis=1, keepdims=True)
        self.g, self.tau = params["g"], params["tau_s"]
        self.e0 = params["transition"]
        self.k0 = (1 - matrix_fraction) * params["E1"]
        self.k1 = params["E2"] - params["E1"]
        self.offset = offset
        self.matrix, self.fiber, self.vol, self.grad = elements(
            points, self.cells, params["E1"] * matrix_fraction, 0.35, axes
        )
        self.solid = sp.csr_matrix(self.matrix.shape)
        for tag, modulus in [(1, 18000.0), (3, 1000.0)]:
            sub = local[tags[use] == tag]
            if len(sub):
                self.solid += elements(points, sub, modulus, 0.3)
        self.linear = self.matrix + self.solid
        self.reduced = (self.map.T @ self.linear @ self.map).tocsr()
        self.viscous = (self.map.T @ self.matrix @ self.map).tocsr()
        self.B = (self.fiber @ self.map).tocsr()
        self.BT = self.B.T.tocsr()
        base = self.reduced + self.BT @ sp.diags(self.vol * self.k0) @ self.B
        if tooth or bone:
            apply = factorized(base.tocsc())
        else:
            diag = base.diagonal()
            apply = lambda x: x / diag
        self.precondition = LinearOperator(base.shape, matvec=apply)
        self.x = np.zeros(self.map.shape[1])
        self.history = np.zeros(points.size)
        self.work = self.diss = self.prev_force = self.prev_z = 0.0

    def elastic_fiber(self, strain):
        e = strain + self.offset
        # Reference stress is balanced by an initial counterstress.
        initial = tension(self.offset, self.k0) + tension(self.offset - self.e0, self.k1)
        stress = tension(e, self.k0) + tension(e - self.e0, self.k1) - initial
        slope = self.k0 * (e > 0) + self.k1 * (e > self.e0)
        stored = 0.5 * self.k0 * (np.maximum(e, 0) ** 2 - max(self.offset, 0) ** 2)
        stored += (
            0.5 * self.k1 * (np.maximum(e - self.e0, 0) ** 2 - max(self.offset - self.e0, 0) ** 2)
        )
        return (
            self.vol * stress,
            self.vol * slope,
            self.vol @ stored - initial * (self.vol @ strain),
        )

    def advance(self, z, dt):
        prescribed = z * self.drive
        decay = self.tau / (self.tau + dt)
        factor = self.g * decay
        K = self.reduced + factor * self.viscous
        forcing = self.map.T @ (
            self.linear @ prescribed + factor * (self.matrix @ (prescribed - self.history))
        )
        bias = self.fiber @ prescribed

        def evaluate(x):
            kx = K @ x
            f, slope, stored = self.elastic_fiber(self.B @ x + bias)
            tangent = LinearOperator(
                K.shape, matvec=lambda v: K @ v + self.BT @ (slope * (self.B @ v)), dtype=float
            )
            return x @ (0.5 * kx + forcing) + stored, kx + forcing + self.BT @ f, tangent

        x, it = equilibrium(self.x, evaluate, self.tol, self.precondition)
        u = prescribed + self.map @ x
        strain = self.fiber @ u
        f, _, energy = self.elastic_fiber(strain)
        lag = decay * (u - self.history)
        visc = self.g * (self.matrix @ lag)
        static = self.linear @ u
        reaction = static + visc + self.fiber.T @ f
        force = reaction @ self.drive
        self.diss += dt / self.tau * (lag @ visc)
        self.work += 0.5 * (force + self.prev_force) * (z - self.prev_z)
        energy += 0.5 * (u @ static + lag @ visc)
        self.history = u - lag
        self.x, self.prev_z, self.prev_force = x, z, force
        boundary = self.grip | self.fixed
        forces = reaction.reshape(-1, 3)[boundary]
        moment = np.cross(self.points[boundary], forces).sum(0)
        gradient = u.reshape(-1, 3)[self.cells].transpose(0, 2, 1) @ self.grad
        J = np.linalg.det(gradient + np.eye(3))
        assert J.min() > 0 and self.diss >= -1e-12
        pose = x[-5:] if self.free else np.zeros(5)
        result = dict(
            z_mm=z,
            force_N=force,
            work_mJ=self.work,
            stored_mJ=energy,
            diss_mJ=self.diss,
            energy_gap_mJ=self.work - energy - self.diss,
            iterations=it,
            residual=np.max(abs(self.map.T @ reaction)),
            balance_N=np.linalg.norm(forces.sum(0)),
            moment_Nmm=np.linalg.norm(moment),
            min_J=J.min(),
            max_grad=np.linalg.norm(gradient, axis=(1, 2)).max(),
            x_mm=pose[0],
            y_mm=pose[1],
            rx_rad=pose[2],
            ry_rad=pose[3],
            rz_rad=pose[4],
        )
        for i, name in enumerate(["cervical", "middle", "apical"], 1):
            mask = self.third == i
            result[name + "_mean"] = np.average(strain[mask], weights=self.vol[mask])
            result[name + "_p95"] = np.percentile(strain[mask], 95)
        return result
