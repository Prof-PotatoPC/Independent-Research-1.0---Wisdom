"""Generate cloned trajectories. No arm is dropped on a null or failed detection."""

from dataclasses import asdict
import pandas as pd
from engine import *
import fixtures

LAWS = {0: "protect", 1: "flat", 2: "accelerate", 5: "mimic"}
DESIGNS = [Design(), Design("hour1", hours=1), Design("hour4", hours=4)]
for code, name in LAWS.items():
    for i, link in enumerate(["soft", "strength", "disconnect"]):
        if (code, i) != (0, 2):
            DESIGNS.append(Design(name + "_" + link, law=code, link=i))
for key, levels in [
    ("p", [0.0, 0.01, 0.04]),
    ("residual_half", [0.5, 8]),
    ("tau", [5, 3600]),
    ("sensor", [0.02, 1.0]),
    ("access", [1, 2, 3]),
    ("rec", [60]),
    ("half", [0.5, 0]),
    ("k", [0.001, 0.01, 0.2, 0.5]),
]:
    for x in levels:
        DESIGNS.append(Design(f"{key}_{x}", **{key: x}))
DESIGNS.extend(
    [
        Design("fragile", low=0.05, high=0.55),
        Design("resistant", low=0.40, high=0.95),
        Design("exhaust", half=0, k=0.5),
        Design("mixed", half=0, k=0.145),
        Design("fine", dt=150),
        Design("finer", dt=75),
        Design("mesh", mesh="refined"),
    ]
)


def save(frame, name):
    frame.to_csv(
        OUT / (name + ".csv.gz"),
        index=False,
        float_format="%.12g",
        compression=dict(method="gzip", mtime=0, compresslevel=4),
    )


def example(d, seed):
    series = []
    cells = []
    for arm in ARMS:
        v, s, tr = simulate(d, seed, arm, tape if arm == "E" else None)
        log, f, cmd, _, _, _, _, p, S, factor, live = s
        if arm == "C":
            tape = cmd
        body = np.vstack([np.c_[log, -np.ones(len(log))], tr])
        df = pd.DataFrame(
            body,
            columns=[
                "s",
                "z_mm",
                "memory_mm",
                "force_N",
                "stage",
                "net_mJ",
                "positive_mJ",
                "rupture_id",
            ],
        )
        df["phase"] = [
            [
                "start",
                "soak",
                "disconnect",
                "recenter",
                "return",
                "recover",
                "pull",
                "rupture",
                "release",
                "limit",
            ][int(i)]
            for i in df.stage
        ]
        df["frame"] = np.arange(len(df))
        series.append(df.assign(arm=arm, seed=seed))
        area, L, axis = data(d, seed)[:3]
        a = np.empty((len(body), 48, 7))
        a[: len(log)] = f
        mask = live.copy()
        for j, row in enumerate(tr, len(log)):
            if row[-1] >= 0:
                mask[int(row[-1])] = False
            r = row[1] / L
            e = np.sqrt(1 + r * (r - 2 * axis)) - 1 + p
            a[j] = f[-1]
            a[j, :, 0] = e
            a[j, :, 1] = area * S * mask * (E * np.maximum(e, 0) + H * np.maximum(e - TRANS, 0))
            a[j, :, 3] = mask
            a[j, :, 5] = mask * factor
            a[j, :, 6] = mask * S
        cell = pd.DataFrame(a.reshape(-1, 7), columns=FIELDS)
        cell["frame"] = np.repeat(df.frame.values, 48)
        cell["patch"] = np.tile(np.arange(48), len(df))
        cells.append(cell.assign(arm=arm, seed=seed))
    df = pd.concat(series, ignore_index=True)
    df.to_csv(OUT / "example.csv", index=False)
    save(pd.concat(cells), "example_patches")


FIELDS = ["strain", "bundle_N", "cut", "live", "dose_h", "energy_ratio", "fiber_scale"]


def main():
    fixtures.check()
    pd.DataFrame([asdict(d) for d in DESIGNS]).to_csv(OUT / "designs.csv", index=False)
    output = []
    regions = []
    events = []
    local = []
    snapshots = []
    readings = []
    for d in DESIGNS:
        for seed in SEEDS:
            base = data(d, seed)[0]
            w = base.reshape(3, 16)
            w = w / w.sum(1, keepdims=True)
            for arm in ARMS:
                key = (d.name, seed, arm)
                v, s, tr = simulate(d, seed, arm, tape if arm == "E" else None)
                log, fields, cmd, samples, dead, action, truth, p, S, factor, live = s
                if arm == "C":
                    tape = cmd
                if arm == "E":
                    np.testing.assert_allclose(cmd, tape, atol=1e-13)
                if arm in "AD":
                    assert action < 0 and np.max(abs(log[:, 1])) < 1e-12
                if arm == "B":
                    B = log.copy()
                if arm == "C":
                    n = np.sum(log[:, 0] < action) if action >= 0 else len(log)
                    np.testing.assert_array_equal(log[:n], B[:n])
                if v["early"]:
                    assert np.isnan(v["final_N"])
                assert np.all(np.diff(fields[:, :, 2], axis=0) >= -1e-13)
                assert np.all(np.diff(fields[:, :, 3], axis=0) <= 0)
                assert v["chemical_losses"] + v["pull_ruptures"] == 48
                output.append(dict(design=d.name, seed=seed, arm=arm, **v))
                terminal = (fields[-1].reshape(3, 16, 7) * w[:, :, None]).sum(1)
                for j in range(3):
                    snapshots.append((*key, REG[j], *terminal[j]))
                if d.name == "primary" or (d.name == "sensor_0.02" and arm == "C"):
                    for row in samples:
                        readings.append((*key, *row))
                if action >= 0:
                    idx = np.flatnonzero(log[:, 4] == 3)[0]
                    for j in range(48):
                        if fields[idx, j, 3]:
                            local.append(
                                (
                                    *key,
                                    action,
                                    j,
                                    fields[0, j, 0],
                                    fields[0, j, 1],
                                    *fields[idx - 1, j, :2],
                                    *fields[idx, j, :2],
                                    fields[idx, j, 2],
                                )
                            )
                # Keep all primary times and hourly end-of-step records elsewhere.
                keep = (
                    np.ones(len(log), bool)
                    if d.name == "primary"
                    else (log[:, 0] % 3600 == 0) | (log[:, 4] >= 2)
                )
                keep[-1] = True
                sub = log[keep]
                avg = (fields[keep].reshape(-1, 3, 16, 7) * w[None, :, :, None]).sum(2)
                for h, row in enumerate(sub):
                    for j in range(3):
                        regions.append((*key, REG[j], *row[:5], *avg[h, j]))
                for j in np.flatnonzero(dead > 0):
                    events.append((*key, dead[j], "chemical", j))
                if action >= 0:
                    events.append((*key, action, "servo", -1))
                for row in tr[tr[:, 4] == 7]:
                    events.append((*key, row[0], "mechanical", int(row[-1])))
                events.append((*key, v["release_s"], "early" if v["early"] else "release", -1))
        print(d.name, flush=True)
    df = pd.DataFrame(output)
    df.to_csv(OUT / "runs.csv", index=False)
    ids = ["design", "seed", "arm"]
    pd.DataFrame(snapshots, columns=ids + ["region"] + FIELDS).to_csv(
        OUT / "terminal.csv", index=False
    )
    save(
        pd.DataFrame(
            regions, columns=ids + ["region", "s", "z_mm", "memory_mm", "force_N", "stage"] + FIELDS
        ),
        "regions",
    )
    save(
        pd.DataFrame(readings, columns=ids + ["s", "actual_um", "encoder_um", "truth", "call"]),
        "encoder",
    )
    pd.DataFrame(
        local,
        columns=ids
        + ["s", "patch", "initial", "initial_N", "before", "before_N", "after", "after_N", "cut"],
    ).to_csv(OUT / "survivors.csv", index=False)
    ev = pd.DataFrame(events, columns=ids + ["s", "event", "patch"]).sort_values(
        ids + ["s"], kind="stable"
    )
    ev["id"] = np.arange(1, len(ev) + 1)
    save(ev, "events")
    choices = df.query("design=='primary' and arm=='C' and not early")
    active = choices[choices.action_s >= 0]
    example(DESIGNS[0], int((active if len(active) else choices).iloc[0].seed))


if __name__ == "__main__":
    main()
