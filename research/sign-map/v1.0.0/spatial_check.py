"""3D compliant conditioning using Task 6 operators, then a hybrid Task 8 pull."""

import time
import meshio
from scipy import sparse as sp
from scipy.sparse.linalg import LinearOperator
from core import *
import spatial, solver
from kinetics import MATERIAL, rates, survive

SEED = 92002  # first single apical loss in the independent series


def test(mesh, angle, law, dt):
    tic = time.perf_counter()
    b, gc, noise, event = (v[0] for v in draws([SEED]))
    assert event.max() == 580 and np.array_equal(np.flatnonzero(event), [47])
    m = spatial.Coupled(mesh)
    raw = meshio.read(solver.MESH / (mesh + ".vtu"))
    axis = raw.cell_data["axis"][0][raw.cell_data["domain"][0] == 2].copy()
    theta = np.arcsin(axis[:, 2]) + np.deg2rad(angle)
    axis[:, :2] *= (np.cos(theta) / np.linalg.norm(axis[:, :2], axis=1))[:, None]
    axis[:, 2] = np.sin(theta)
    center = m.points[m.cells].mean(1)
    sector = np.minimum(
        7, ((np.arctan2(center[:, 1], center[:, 0]) + np.pi) * 4 / np.pi).astype(int)
    )
    band = (center[:, 2] > np.choose(m.third.astype(int) - 1, [-1.42, -4.90, -8.38])).astype(int)
    ids = ((m.third - 1) * 16 + band * 8 + sector).astype(int)
    vol = np.bincount(ids, weights=m.vol)
    assert len(vol) == 48 and vol.min() > 0
    P = sp.hstack((m.map, sp.csr_matrix(m.drive[:, None])), format="csr")
    K = 120.0
    spring = sp.csr_matrix(
        ([K], ([P.shape[1] - 1], [P.shape[1] - 1])), shape=(P.shape[1], P.shape[1])
    )

    def matrices(lost):
        live = np.ones(len(ids))
        if lost:
            live[ids == 47] = 0.05
        mat, fib, _, _ = solver.elements(
            m.points, m.cells, 0.7 * MATERIAL["E1"] * b * live, 0.35, axis
        )
        return mat, (P.T @ mat @ P).tocsr(), (fib @ P).tocsr()

    operators = [matrices(False), matrices(True)]
    hist = []
    peaks = []
    for arm in [0, 1]:
        m.s[:] = 1.0
        m.broken[:] = False
        x = np.zeros(P.shape[1])
        a = x.copy()
        strain = m.s * 0
        action = -1.0
        samples = []
        trigger = -1.0

        def solve(dt0, u, dead):
            nonlocal x, a, strain
            mat, B, F = operators[int(dead)]
            decay = m.tau / (m.tau + dt0)
            c = m.g * decay
            L = (1 + c) * B + spring
            rhs = c * (B @ a)
            rhs[-1] += K * u
            Ft = F.T.tocsr()

            def evaluate(y):
                h = L @ y
                f, k, w = m.elastic_fiber(F @ y)
                A = LinearOperator(
                    L.shape, matvec=lambda v: L @ v + Ft @ ((b * k) * (F @ v)), dtype=float
                )
                return y @ (0.5 * h - rhs) + b * w, h - rhs + Ft @ (b * f), A

            diag = L.diagonal()
            pre = LinearOperator(L.shape, matvec=lambda v: v / diag, dtype=float)
            x, _ = solver.equilibrium(x, evaluate, 1e-9, pre)
            resid = np.max(np.abs(evaluate(x)[1]))
            a = x - decay * (x - a)
            strain = F @ x
            disp = (P @ x).reshape(-1, 3)
            J = np.linalg.det(disp[m.cells].transpose(0, 2, 1) @ m.grad + np.eye(3)).min()
            assert resid <= 1.01e-9 and J > 0 and 0 <= x[-1] < 0.04
            apical = (m.third == 3) & ~m.broken
            hist.append(
                dict(
                    mesh=mesh,
                    angle=angle,
                    law=law,
                    dt_s=dt,
                    arm=arm,
                    t_s=t,
                    motor_mm=u,
                    z_mm=x[-1],
                    memory_mm=a[-1],
                    reaction_N=K * (u - x[-1]),
                    cleaved=np.average(1 - m.s, weights=m.vol),
                    tip_strain=np.average(strain[apical], weights=m.vol[apical]),
                    loss=dead,
                    residual_N=resid,
                    min_J=J,
                )
            )
            return K * (u - x[-1])

        for tick in range(round(dt * 100), 1001, round(dt * 100)):
            t = tick / 100
            m.s = survive(m.s, rates(strain, law)[0], dt)
            u = float(model.command(t, action, model.Design("fe")))
            f = solve(dt, u, tick > 580)
            if tick == 580:
                m.broken[ids == 47] = True
                f = solve(0.0, u, True)
            pos = tick % 100 or 100
            if pos >= 60 and pos % 10 == 0:
                if pos == 60:
                    samples = []
                samples.append(np.array([np.round((f + noise[tick]) / 0.001) * 0.001]))
                if (
                    pos == 100
                    and trigger < 0
                    and np.isfinite(
                        model.decision(samples, model.Design("fe"), BASE["threshold"])[1][0]
                    )
                ):
                    trigger = t
                    if arm:
                        action = t
        assert trigger == 6.0
        S = np.bincount(ids, weights=m.s * m.vol) / vol
        (A, L, v), km = geometry(mesh)
        for rec in ([2.0, 60.0, 100.0] if law == "saturate" else [2.0, 60.0]):
            for strength in [0.0, 2.0]:
                pk = pull(
                    x[-1],
                    a[-1],
                    km * b,
                    0.541,
                    20.75,
                    A * b,
                    L,
                    np.sin(np.arcsin(v) + np.deg2rad(angle)),
                    event == 0,
                    S,
                    0.0,
                    1.0,
                    gc / b,
                    strength,
                    rec,
                    0.1,
                    0.05,
                )[0]
                peaks.append(
                    dict(
                        mesh=mesh,
                        angle=angle,
                        law=law,
                        dt_s=dt,
                        arm=arm,
                        rec=rec,
                        strength=strength,
                        peak_N=pk,
                        trigger_s=trigger,
                        n_tets=len(ids),
                    )
                )
    q = pd.DataFrame(hist)
    assert np.array_equal(
        q.query("arm==0 and t_s<=6").z_mm.values, q.query("arm==1 and t_s<=6").z_mm.values
    )
    print(mesh, angle, law, dt, round(time.perf_counter() - tic, 2), flush=True)
    return q, pd.DataFrame(peaks)


if __name__ == "__main__":
    tasks = [
        ("coarse", a, l, 0.10) for a in [0, -12, 12] for l in ["protect", "flat", "accelerate"]
    ]
    tasks += [("coarse", 0, "protect", 0.05), ("intermediate", 0, "protect", 0.10)]
    history = []
    records = []
    for args in tasks:
        h, r = test(*args)
        history.append(h)
        records.append(r)
        pd.concat(history).to_csv(OUT / "spatial_history.csv", index=False)
        pd.concat(records).to_csv(OUT / "spatial.csv", index=False)
