"""Paired simulation and audit archives. Run separately for each batch."""

import sys
from dataclasses import replace
from time import perf_counter
import numpy as np
import pandas as pd
from mechanics import e, OUT, names
from motion_trial import simulate
from optimize import optimize


def comparisons(d, seed, B, C, lb):
    N = min(len(B["patch"]), len(C["patch"]))
    b, c = B["patch"][:N], C["patch"][:N]
    A = e.data(d, seed)[0]
    same = b[:, :, 3] * c[:, :, 3]

    def integ(f, S):
        return ((2 * f[:, :, 0] + (d.dt - 2) * f[:, :, 1]) * S * same).sum(0) / 3600

    base = integ(b, b[:, :, 2])
    fixed = integ(c, b[:, :, 2])
    actual = integ(c, c[:, :, 2])
    U = b[:, :, 0] - c[:, :, 0]
    V = b[:, :, 1] - c[:, :, 1]

    def frac(test):
        return ((2 * test(U) + (d.dt - 2) * test(V)) * same).sum(0) * A / 3600

    common = same.sum(0) * A * d.dt / 3600
    down = frac(lambda x: x > 1e-12)
    up = frac(lambda x: x < -1e-12)
    val = dict(
        common_Nh=sum(base),
        fixed_Nh=sum(fixed),
        actual_Nh=sum(actual),
        relief=100 * (1 - sum(fixed) / sum(base)) if sum(base) > 1e-12 else np.nan,
        actual=100 * (1 - sum(actual) / sum(base)) if sum(base) > 1e-12 else np.nan,
        relaxed=sum(down) / sum(common),
        tightened=sum(up) / sum(common),
        bound_pct=100 * (1 - lb / B["row"]["integral_Nh"]) if lb > 0 else np.nan,
    )
    if lb > 0:
        assert sum(fixed) >= lb - 1e-8
    local = np.column_stack(
        [
            base,
            fixed,
            actual,
            common,
            down,
            up,
            c[:, :, 6].max(0),
            1 - C["S"],
            C["M"],
            C["loss"],
            c[-1, :, 7],
        ]
    )
    return val, local


def stream(batch):
    start = perf_counter()
    seed0 = 96100 if batch == "main" else 96200
    encoder = pd.read_csv(OUT / "encoder.csv", float_precision="round_trip").to_numpy()
    rows = []
    summary = []
    logs = []
    moves = []
    sensors = []
    losses = []
    maps = []
    traces = []
    pulls = []
    corrections = []
    legacy = []

    def save(case, test, d, seed, policy, arm, y, local=None):
        key = [case, test, seed, policy, arm]
        rows.append(key + list(y["row"].values()))
        path = y["path"]
        changes = np.flatnonzero(
            np.any(np.diff(path[:, :6], axis=0, prepend=np.zeros((1, 6))) != 0, axis=1)
        )
        for i in changes:
            moves.append(key + [i * d.dt, *path[i, :6]])
        for i in np.flatnonzero(np.isfinite(y["read"]).any(1)):
            sensors.append(
                key
                + [
                    i * d.dt,
                    *y["read"][i],
                    *(path[i - 1, :6] if i else np.zeros(6)),
                    *path[i, :6],
                ]
            )
        for j in np.flatnonzero(y["loss"]):
            losses.append(key + [j, y["loss"][j]])
        if local is not None and test == "base":
            maps.extend([key + [j, *r] for j, r in enumerate(local)])
        if seed == seed0 and test == "base":
            traces.extend([key + [i * d.dt, *z] for i, z in enumerate(path)])
            pulls.extend([key + list(z) for z in y["pull"]])
        if arm == "C" and test == "base":
            A = e.data(d, seed)[0]
            for i in changes:
                f = y["patch"][i]
                delta = (f[:, 1] - f[:, 0]) * f[:, 2]
                for h in range(3):
                    sl = slice(16 * h, 16 * h + 16)
                    a = A[sl]
                    m = f[sl, 3]
                    z = delta[sl]
                    corrections.append(
                        key
                        + [
                            i * d.dt,
                            h + 1,
                            m @ a,
                            (z < -1e-12) @ a,
                            (z > 1e-12) @ a,
                            f[sl, 0] @ f[sl, 2],
                            f[sl, 1] @ f[sl, 2],
                            f[sl, 6].max(),
                        ]
                    )

    base = e.Design()
    cases = [
        ("ref", base),
        ("one", replace(base, hours=1)),
        ("four", replace(base, hours=4)),
        ("fast", replace(base, residual_half=0.5)),
        ("soft", replace(base, link=0)),
        ("flat", replace(base, law=1)),
        ("accel", replace(base, law=2)),
        ("access", replace(base, law=5)),
    ]
    cases.extend(("p" + str(i), replace(base, p=i / 1000)) for i in (0, 5, 10, 30, 40))
    configs = [
        ("ref", "base", base, 32),
        ("ref", "time", replace(base, dt=75), 32),
        ("ref", "mesh", replace(base, mesh="refined"), 32),
        ("ref", "both", replace(base, dt=75, mesh="refined"), 4),
    ]
    configs.extend((case, "base", d, 8) for case, d in cases[1:])
    for case, test, d, count in configs:
        for seed in range(seed0, seed0 + count):
            if seed % 8 == 0:
                print(
                    batch,
                    case,
                    test,
                    seed,
                    round(perf_counter() - start, 1),
                    flush=True,
                )
            N = d.hours * 3600 // d.dt
            A = simulate(d, seed, active=False)
            B = simulate(d, seed)
            F = simulate(d, seed, 2, B["path"][:, :6], False)
            assert np.array_equal(F["path"][:, :6], B["path"][:, :6])
            for label, y in zip("ABF", (A, B, F)):
                save(case, test, d, seed, "wait", label, y)
            if case == "ref" and test == "base":
                for arm in "ABCDE":
                    values, soak, tr = e.simulate(
                        d, seed, arm, tape if arm == "E" else None
                    )
                    if arm == "C":
                        tape = soak[2]
                    legacy.append(
                        [
                            seed,
                            arm,
                            values["final_N"],
                            values["action_s"],
                            values["cleavage"],
                            values["area"],
                        ]
                    )

            def evaluate(kind, C, D, lb=0.0):
                E = simulate(d, seed, 2, C["path"][:, :6], False)
                assert np.array_equal(E["path"][:, :6], C["path"][:, :6])
                v, local = comparisons(d, seed, B, C, lb)
                for label, y in zip("CDE", (C, D, E)):
                    save(
                        case,
                        test,
                        d,
                        seed,
                        kind,
                        label,
                        y,
                        local if label == "C" else None,
                    )
                a, b, c, j, u, f = [y["row"]["peak_N"] for y in (A, B, C, D, E, F)]
                summary.append(
                    dict(
                        case=case,
                        test=test,
                        seed=seed,
                        policy=kind,
                        **v,
                        B_N=b,
                        C_N=c,
                        delta_N=c - b,
                        passive_N=b - a,
                        vehicle_N=j - a,
                        interaction_N=(c - b) - (j - a),
                        adjusted_N=(c - u) - (b - f),
                        cut_pp=100 * (C["row"]["cut"] - B["row"]["cut"]),
                        area_pp=100 * (C["row"]["area"] - B["row"]["area"])
                    )
                )

            if test == "base" or case == "ref":
                evaluate(
                    "axial", simulate(d, seed, 1), simulate(d, seed, 1, active=False)
                )
            for err in ([1.0, 10.0] if case == "ref" and test == "base" else [1.0]):
                C = simulate(d, seed, 3, encoder, err=err)
                D = simulate(d, seed, 3, encoder, False, err)
                evaluate("encoder" if err == 1 else "noisy", C, D)
            if case == "fast":
                # Exploratory after failure of long holds. This assumes the exact
                # time constant and updates the scaled training target every tick.
                targets = encoder[0] * 2 ** (
                    -np.arange(N)[:, None] * d.dt / (3600 * d.residual_half)
                )
                evaluate(
                    "taper",
                    simulate(d, seed, 2, targets),
                    simulate(d, seed, 2, targets, False),
                )
            kinds = ["joint"]
            if case == "ref" and test == "base":
                kinds += ["shift", "spin", "pivot"]
            for kind in kinds:
                pp, history, lb = optimize(
                    d,
                    seed,
                    B,
                    kind,
                    seed == seed0 and test == "base" and case in ["ref", "access"],
                )
                logs.extend(
                    dict(case=case, test=test, seed=seed, policy=kind, **h)
                    for h in history
                )
                for reverse in (
                    [False, True]
                    if kind == "joint" and case == "ref" and test == "base"
                    else [False]
                ):
                    poses = np.repeat(pp[::-1] if reverse else pp, N // 4, axis=0)
                    C = simulate(d, seed, 2, poses)
                    D = simulate(d, seed, 2, poses, False)
                    evaluate("reverse" if reverse else kind, C, D, lb)
        print("done", batch, case, test, round(perf_counter() - start, 1), flush=True)
    key = "case test seed policy arm ".split()

    def write(name, data, columns=None, ids=True):
        df = pd.DataFrame(
            data, columns=(key if ids else []) + columns.split() if columns else None
        )
        ext = ".csv.gz" if len(df) > 3000 else ".csv"
        df.to_csv(
            OUT / (name + "_" + batch + ext),
            index=False,
            float_format="%.12g",
            compression=(
                {"method": "gzip", "mtime": 1, "compresslevel": 4}
                if ext.endswith(".gz")
                else None
            ),
        )

    write("runs", rows, " ".join(A["row"]))
    write("pairs", summary)
    write("search", logs)
    write("legacy", legacy, "seed arm peak_N action_s cut area", False)
    write("poses", moves, "tick_s " + " ".join(names))
    write(
        "readings",
        sensors,
        "tick_s " + " ".join(p + j for p in ["read_", "old_", "new_"] for j in names),
    )
    write("losses", losses, "patch second")
    write(
        "patches",
        maps,
        "patch B_Nh fixed_Nh actual_Nh common_mm2h relaxed_mm2h tightened_mm2h worst_strain cut live death_s dose_last_left_h",
    )
    write(
        "motions",
        traces,
        "tick_s "
        + " ".join(names)
        + " "
        + " ".join(
            p + j
            for p in ["pre_", "post_", "end_"]
            for j in ["Fx", "Fy", "Fz", "Mx", "My", "Mz"]
        )
        + " "
        + " ".join("memory_" + j for j in names)
        + " net_mJ pos_mJ area cut pre_N post_N worst_strain damage_ratio",
    )
    write("pulls", pulls, "second z_mm memory_mm force_N stage net_mJ pos_mJ loss_id")
    write(
        "corrections",
        corrections,
        "tick_s third same_mm2 down_mm2 up_mm2 pre_N post_N worst_strain",
    )
    print("saved", batch, round(perf_counter() - start, 1))


if __name__ == "__main__":
    stream(sys.argv[1])
