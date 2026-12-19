"""Mechanical verification with Task 4 targets, an affine patch and a cohesive coupon."""

import numpy as np
import meshio
import pandas as pd
from solver import equilibrium, tension, elements, MESH
from study import OUT


def spring_fixture(B, initial, k, support, load, tol):
    def internal(q):
        extension = initial + B @ q
        forces = tension(extension, k)
        matrix = support + B.T @ ((k * (extension > 0))[:, None] * B)
        potential = 0.5 * (extension @ forces + q @ support @ q) - q @ load
        return potential, B.T @ forces + support @ q - load, matrix

    return equilibrium(np.zeros(len(load)), internal, tol)[0]


def benchmarks(tol):
    results = []

    def check(name, value, target, unit):
        error = abs(value - target)
        limit = (1e-9 if unit in ("mm", "rad", "1") else 1e-8) + 1e-9 * abs(target)
        assert error <= limit, (name, value, target)
        results.append(
            dict(
                test=name,
                tol=tol,
                value=value,
                reference=target,
                unit=unit,
                error=error,
                limit=limit,
            )
        )

    def axial(label, mode, expected, count=2, command=0.6, K=6.0):
        if mode == "fixed":
            x = 0.3
        else:
            stiffness, load = (0.0, 1.8) if mode == "force" else (K, K * command)
            # Start with taut fibers for the pure load-controlled case.
            reference = command if command > 0 else 0.3
            q = spring_fixture(
                np.ones((count, 1)),
                reference,
                2.0,
                np.array([[stiffness]]),
                np.array([load - stiffness * reference]),
                tol,
            )
            x = reference + q[0]
        T = tension(np.full(count, x), 2.0)
        F = {"force": 1.8, "fixed": T.sum(), "motor": K * (command - x)}[mode]
        check(label + "_x", x, expected[0], "mm")
        for i, t in enumerate(T):
            check(f"{label}_T{i+1}", t, expected[1], "N")
        check(label + "_F", F, expected[2], "N")
        check(label + "_residual", F - T.sum(), 0, "N")
        if count == 2 and mode == "motor":
            assert F < (3.6 if K > 6 else 1.8)
        return x

    for mode in ["fixed", "force", "motor"]:
        axial("intact_" + mode, mode, (0.3, 0.6, 1.8), 3)
    axial("A1", "fixed", (0.3, 0.6, 1.2))
    axial("A2", "force", (0.45, 0.9, 1.8))
    for label, d, x in [
        ("A3", 0, 0.36),
        ("A4", 0.05, 0.33),
        ("A5", 0.1, 0.3),
        ("A6", 0.15, 0.27),
        ("A7a", 0.6, 0),
        ("A7b", 0.65, -0.05),
        ("A8a", 0.09999, 0.300006),
        ("A8b", 0.10001, 0.299994),
    ]:
        axial(label, "motor", (x, 2 * max(x, 0), 4 * max(x, 0)), command=0.6 - d)
    stiff = []
    for label, n, u, x in [
        ("intact", 3, 0.6, 600000 / 1000001),
        ("cut", 2, 0.6, 900000 / 1500001),
        ("retreat", 2, 0.55, 825000 / 1500001),
    ]:
        value = axial("A9_" + label, "motor", (x, 2 * x, 2 * n * x), n, u, 6e6)
        assert abs(value - u) < 1e-6 and abs(2 * n * (value - u)) < 4e-6
        stiff.append(value)
    assert 0 < stiff[1] - stiff[0] < 2.01e-7
    for label, n, v, expected in [
        ("intact", 2, 0.4, (0, 0, 0.2, 0.2, 0.8)),
        ("cut", 1, 0.4, (0.05, 0.05, 0.2, 0.3, 0.7)),
        ("retreat", 1, 0.325, (0.01875, 0.04375, 0.175, 0.2625, 0.6125)),
    ]:
        B = np.array([[1, -1]] * 2 + [[1, 1]] * n)
        q = spring_fixture(B, 0.2, 1.0, 2 * np.eye(2), np.array([2 * v, 0]), tol)
        T = tension(0.2 + B @ q, 1.0)
        F = 2 * (v - q[0])
        for key, val, ref, unit in zip(
            ["q", "angle", "L", "R", "F"],
            [*q, T[0], T[-1], F],
            expected,
            ["mm", "rad", "N", "N", "N"],
        ):
            check("G2_" + label + key, val, ref, unit)
        check("G2_force_" + label, F - T.sum(), 0, "N")
        check("G2_moment_" + label, 2 * q[1] + B[:, 1] @ T, 0, "N mm")
    for stage in ["intact", "cut", "retreat"]:
        lever = np.array([[-1, 0], [1, 0], [1, 0], [0, 0]], float)
        anchor = np.array([[-1, -1], [1, -1], [0.25, -1], [0, -1]])
        shift = np.zeros(2)
        expected = [0.1, 0.1, 0, 0.2 if stage == "intact" else 0]
        force = np.array([0, sum(expected)])
        moment = 0.0
        if stage == "retreat":
            lever = lever @ np.array([[24, 7], [-7, 24]]) / 25
            shift[1] = -0.1
            r, o = np.sqrt(3485) / 50 - 0.9, np.sqrt(18965) / 100 - 1.3
            expected = [0, r, o, 0]
            force = r * np.array([-2, 59]) / np.sqrt(3485) + o * np.array([71, 118]) / np.sqrt(
                18965
            )
            moment = (24 * force[1] - 7 * force[0]) / 25
        delta = lever + shift - anchor
        length = np.linalg.norm(delta, axis=1)
        T = tension(length - [0.9, 0.9, 1.3, 0.8], np.array([1, 1, 1, int(stage == "intact")]))
        reaction = T[:, None] * delta / length[:, None]
        for i, t in enumerate(T):
            check(f"G1_{stage}_T{i}", t, expected[i], "N")
        for i, f in enumerate(reaction.sum(0)):
            check(f"G1_{stage}_F{i}", f, force[i], "N")
        check(
            "G1_" + stage + "_moment",
            lever[:, 0] @ reaction[:, 1] - lever[:, 1] @ reaction[:, 0],
            moment,
            "N mm",
        )
    return results


def patch():
    points = np.vstack([np.zeros(3), np.eye(3)])
    K, B, V, _ = elements(points, np.array([[0, 1, 2, 3]]), 2.0, 0.25, np.array([[0, 0, 1.0]]))
    # Exact uniaxial stress state and rigid rotation on one linear tetrahedron.
    u = (points * [-0.01, -0.01, 0.04]).ravel()
    np.testing.assert_allclose(B @ u, 0.04, atol=1e-13)
    np.testing.assert_allclose(u @ K @ u, 2 * 0.04**2 * V[0], rtol=1e-12)
    rigid = (np.cross([0.001, -0.002, 0.003], points) + 0.03).ravel()
    assert np.max(abs(K @ rigid)) < 1e-12 and abs((B @ rigid)[0]) < 1e-12


def cohesive(gap, maximum):
    # Irreversible mode I, compression penalty independent of damage.
    peak, onset, final = 0.5, 0.005, 0.08
    maximum = np.maximum(maximum, gap)
    secant = peak * np.maximum(final - maximum, 0) / ((final - onset) * np.maximum(maximum, onset))
    return (
        np.minimum(peak / onset, secant) * np.maximum(gap, 0) + peak / onset * np.minimum(gap, 0),
        maximum,
    )


def coupon(level, steps):
    mesh = meshio.read(MESH / f"{level}.vtu")
    tri = mesh.points[mesh.cells_dict["triangle"][mesh.cell_data["domain"][1] == 12]]
    areas = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    # Progressive opening along the root, same prescribed profile on all grids.
    scale = 0.5 + 0.5 * np.clip((tri.mean(1)[:, 2] + 10.122) / 10.446, 0, 1)
    history = np.zeros_like(scale)
    reaction = work = peak = 0.0
    for u in np.linspace(0, 0.16, steps + 1)[1:]:
        traction, history = cohesive(u * scale, history)
        current = np.sum(areas * scale * traction)
        peak = max(peak, current)
        work += 0.5 * (reaction + current) * 0.16 / steps
        reaction = current
    assert reaction < 1e-10
    exact = 0.02 * areas.sum()
    return dict(
        level=level,
        steps=steps,
        area_mm2=areas.sum(),
        work_mJ=work,
        exact_mJ=exact,
        relative_error=(work - exact) / exact,
        peak_generalized_N=peak,
    )


def main():
    OUT.mkdir(exist_ok=True)
    patch()
    results = benchmarks(1e-10) + benchmarks(1e-11)
    pd.DataFrame(results).to_csv(OUT / "benchmarks.csv", index=False)
    stress, h = cohesive(0.04, 0.0)
    assert np.isclose(cohesive(0.02, h)[0], 0.5 * stress)
    assert cohesive(0.02, 0.08)[0] == 0 and cohesive(-0.001, 0.08)[0] < 0
    cases = [
        coupon(level, n) for level in ("coarse", "intermediate", "refined") for n in (40, 160, 640)
    ]
    frame = pd.DataFrame(cases)
    fine = frame[frame.steps == 640]
    assert fine.relative_error.abs().max() < 0.001
    assert abs(fine.work_mJ.iloc[-1] / fine.work_mJ.iloc[-2] - 1) < 0.005
    frame.to_csv(OUT / "cohesive.csv", index=False)
    print(len(results), "benchmark comparisons passed")
    print(frame)


if __name__ == "__main__":
    main()
