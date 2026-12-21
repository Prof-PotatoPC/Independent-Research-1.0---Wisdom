"""Execute one independent seed batch and save both numerical repeats and reference histories."""

from relaxation import *
import sys, time
import pandas as pd
from dataclasses import asdict, replace

laws = {0: "protect", 1: "flat", 2: "accelerate", 5: "access"}
variants = dict(
    short=dict(half=0.5),
    persistent=dict(half=0.0),
    low=dict(k=0.001),
    moderate=dict(k=0.01),
    high=dict(k=0.2),
    mixed=dict(half=0.0, k=0.145),
    exhaust=dict(half=0.0, k=0.5),
    cervical=dict(access=1),
    apical=dict(access=2),
    attenuated=dict(access=3),
    decay=dict(residual_half=8.0),
    fast_decay=dict(residual_half=0.5),
    fragile=dict(low=0.05, high=0.55),
    resistant=dict(low=0.4, high=0.95),
    fast_matrix=dict(tau=5.0),
    slow_matrix=dict(tau=3600.0),
    long_recovery=dict(rec=60.0),
)


def cases():
    for p in [0.02, 0.0, 0.005, 0.01, 0.03, 0.04]:
        for h in [1, 4, 16]:
            for i, label in laws.items():
                yield e.Design(f"{label}-{int(1000*p):02d}-{h}", p=p, hours=h, law=i), (
                    64 if p == 0.02 else 32
                )
    for name, kw in variants.items():
        yield e.Design(name, **kw), 32
    for i in [0, 1, 2]:
        for j in [0, 1]:
            yield e.Design(laws[i] + "-link" + str(j), law=i, link=j), 32
    for s in ["split", "split_independent"]:
        yield e.Design(s, mesh="split"), 32


def variants_of(d):
    yield "base", d
    if d.mesh != "split":
        yield "time", replace(d, dt=75)
        yield "mesh", replace(d, mesh="refined")


def regional(key, g, log, f, d, full=False):
    t = log[:, 0]
    sample = np.unique(np.minimum(t[-1], np.linspace(0, d.hours * 3600, 13)))
    ids = np.arange(len(t)) if full else np.searchsorted(t, sample, "right") - 1
    x = reg(g[0], f, ids)
    return [
        (*key, t[i], int(log[i, 4]), log[i, 1], log[i, 2], log[i, 3], e.REG[k], *x[j, k])
        for j, i in enumerate(ids)
        for k in range(3)
    ]


def one(d, seed, test, first, history, examples, pulls):
    g = e.data(d, seed)
    rows = []
    for r in (0.0, 0.25, 0.5, 0.75, 1.0):
        vals, log, f, tape, tr = arm(d, g, r)
        if r == 0:
            B = log, f
        den, num, weighted, actual = integrated(*B, log, f)
        veh, vlog, vf, _, vt = arm(d, g, r, False)
        replay = arm(d, g, r, False, tape)[0]
        if r == 0:
            baseV = veh
        assert np.max(np.abs(baseV[:15] - veh[:15])) < 1e-10
        assert veh[8] == replay[8] == 0 and not veh[6] and not replay[6]
        assert vals[7] == 0 and vals[13] + vals[14] == len(g[0])
        assert abs(vals[16] - vals[15] * (1 - r)) < 1e-11
        if r == 1.0:
            assert vals[17] == 0
        if not d.p:
            assert not den and not num
        key = (d.name, seed, r)
        rows.append(
            [
                *key,
                test,
                *vals,
                den,
                num,
                weighted,
                actual,
                *veh[[0, 1, 2, 3, 4, 19, 20]],
                *replay[[0, 1, 2, 3, 4, 19, 20]],
            ]
        )
        if test == "base":
            if first or d.p == 0.02 and d.hours == 16 and "-" in d.name and d.name.endswith("-16"):
                history.extend(regional(key, g, log, f, d))
            if first:
                for kind, x, y, z in [("enzyme", log, f, tr), ("vehicle", vlog, vf, vt)]:
                    examples.extend(regional((*key, kind), g, x, y, d, True))
                    if len(z):
                        pulls.extend([(*key, kind, *t) for t in z])
    return rows


def write(data, name, cols):
    pd.DataFrame(data, columns=cols).to_csv(
        out / (name + ".csv.gz"),
        index=False,
        compression=dict(method="gzip", compresslevel=3, mtime=0),
        float_format="%.12g",
    )


def run(batch):
    start = time.time()
    seed0 = {"main": 95000, "check": 95100}[batch]
    runs = []
    history = []
    examples = []
    pulls = []
    design = []
    for i, (case, n) in enumerate(cases()):
        for tag, d in variants_of(case):
            design.append(dict(test=tag, n=n, **asdict(d)))
            for seed in range(seed0, seed0 + n):
                runs.extend(one(d, seed, tag, seed == seed0, history, examples, pulls))
        if i % 4 == 0:
            print(batch, i, case.name, len(runs), round(time.time() - start, 1), flush=True)
    if batch == "main":
        pd.DataFrame(design).to_csv(out / "designs.csv", index=False)
    keys = ["case", "seed", "r"]
    labels = "s stage z_mm memory_mm force_N third strain tension_N cut area dose_h strength stiffness".split()
    write(
        runs,
        "runs_" + batch,
        keys
        + ["test"]
        + cols
        + ["paired_B_Nh", "paired_C_Nh", "fixed_weight_C_Nh", "total_common_time_C_Nh"]
        + [
            prefix + k
            for prefix in ["vehicle_", "replay_"]
            for k in ["peak_N", "whole_N", "net_mJ", "positive_mJ", "release_s", "on_mJ", "off_mJ"]
        ],
    )
    write(history, "regional_" + batch, keys + labels)
    write(examples, "events_" + batch, keys + ["medium"] + labels)
    write(
        pulls,
        "pulls_" + batch,
        keys + ["medium"] + "s z_mm memory_mm force_N stage net_mJ positive_mJ loss_id".split(),
    )
    print("finished", batch, len(runs), time.time() - start, flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
