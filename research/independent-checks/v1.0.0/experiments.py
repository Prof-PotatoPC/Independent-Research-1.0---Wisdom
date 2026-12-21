"""Paired replays and challenges. Run adapt.py first."""

import adapted as e
import core as c
from grid import cases
from granularity import split
import pandas as pd
import numpy as np
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path

out = Path(__file__).resolve().parent / "results"
out.mkdir(exist_ok=True)
seeds = np.arange(94000, 94128)
original = c.geometry


@lru_cache(None)
def geometry(mesh):
    if mesh == "split":
        return split(), original("intermediate")[1]
    return original(mesh)


c.geometry = geometry


def guided():
    d = c.draws(seeds)
    rows = []
    for tag, mesh, dt in [
        ("base", "intermediate", 0.05),
        ("time", "intermediate", 0.025),
        ("mesh", "refined", 0.05),
        ("split", "split", 0.05),
    ]:
        v = cases().query("case in [90,91,92]")
        x = v.loc[v.index.repeat(len(seeds))].reset_index(drop=True)
        draws = d
        if tag == "split":
            b, g, n, event = d
            draws = b, g.repeat(2, axis=1), n, event.repeat(2, axis=1)
        a = c.run(x, draws, mesh, dt, True)
        rows.append(a.assign(seed=np.tile(seeds, 3), test=tag, law=x.law_name, case=x["case"]))
    pd.concat(rows).to_csv(out / "guided.csv", index=False)
    # Same prescribed mechanical damage, no fitted parameters. Short-recovery 9 reference.
    hist = []
    base = None
    errors = []
    for name, pars in [
        ("protection", {}),
        ("flat", dict(law=1)),
        ("access", dict(law=5)),
        ("damage_only", dict(k=0.0)),
    ]:
        x = np.array(list(dict(c.BASE, **pars).values()), float)
        for i, seed in enumerate(seeds):
            for arm in (0, 1):
                h = np.empty((200, 6))
                r = c.simulate(x, *geometry("intermediate"), *(z[i] for z in d), 0.05, arm, -1.0, h)
                if name == "protection":
                    hist.append((h, r))
                ref, br = hist[i * 2 + arm]
                err = 1000 * (h[:, 3] - ref[:, 3])
                if name == "access":
                    np.testing.assert_allclose(h, ref, atol=1e-10, rtol=0)
                    np.testing.assert_allclose(r[:8], br[:8], atol=1e-10, rtol=0)
                errors.append(
                    [
                        name,
                        seed,
                        arm,
                        np.mean(err**2) ** 0.5,
                        max(abs(err)),
                        1000 * (r[0] - br[0]),
                        r[5] != br[5],
                        r[8] if name != "damage_only" else 0,
                    ]
                )
                if i == 0:
                    pd.DataFrame(
                        h, columns=["s", "u_mm", "z_mm", "force_N", "cut", "memory_mm"]
                    ).assign(seed=seed, arm=arm, model=name).to_csv(
                        out / "traces.csv",
                        index=False,
                        mode="a" if arm or name != "protection" else "w",
                        header=not arm and name == "protection",
                    )
    pd.DataFrame(
        errors,
        columns=[
            "model",
            "seed",
            "arm",
            "trace_rmse_mN",
            "max_mN",
            "peak_error_mN",
            "changed_action",
            "dose_s",
        ],
    ).to_csv(out / "errors.csv", index=False)
    print("guided complete", flush=True)


configs = dict(
    base={},
    time=dict(dt=75),
    mesh=dict(mesh="refined"),
    split=dict(mesh="split"),
    split_independent=dict(mesh="split"),
    stress_free=dict(p=0.0),
    higher=dict(p=0.04),
    decay=dict(residual_half=8),
    cervical=dict(access=1),
    apical=dict(access=2),
    persistent=dict(half=0),
    short=dict(half=0.5),
    soft=dict(link=0),
    strength=dict(link=1),
    fragile=dict(low=0.05, high=0.55),
    resistant=dict(low=0.4, high=0.95),
    slow_sensor=dict(cadence=600),
    slower_sensor=dict(cadence=1200),
    long_recovery=dict(rec=60),
    flat=dict(law=1),
    acceleration=dict(law=2),
    access=dict(law=5),
    mixed=dict(half=0, k=0.145),
    exhaust=dict(half=0, k=0.5),
)


def passive():
    rows = []
    traces = []
    test = []
    pd.DataFrame([asdict(e.Design(name, **kw)) for name, kw in configs.items()]).to_csv(
        out / "designs.csv", index=False
    )
    refs = {}
    for name, kw in configs.items():
        d = e.Design(name, **kw)
        for seed in seeds:
            for arm in "ABCDE":
                v, s, t = e.simulate(d, seed, arm, tape if arm == "E" else None)
                log, fields, command, samples, dead, action, truth, p, S, factor, live = s
                if arm == "C":
                    tape = command
                if arm == "E":
                    np.testing.assert_allclose(tape, command, rtol=0, atol=1e-13)
                if arm in "ADE":
                    assert v["cleavage"] == 0
                assert np.isnan(v["final_N"]) == (v["early"] or v["censored"])
                assert (np.diff(fields[:, :, 2], axis=0) >= -1e-13).all()
                if name == "base" and arm in "BC":
                    refs[seed, arm] = (log.copy(), t.copy())
                if name == "access" and arm in "BC":
                    for a, b in zip(refs[seed, arm], (log, t)):
                        np.testing.assert_allclose(a, b, rtol=0, atol=1e-10)
                rows.append(dict(test=name, seed=seed, arm=arm, **v))
                if name == "base" and arm == "C" and action >= 0:
                    j = np.where(log[:, 4] == 3)[0][0]
                    diff = fields[j, :, 1] - fields[j - 1, :, 1]
                    traces.append(
                        [seed, action, *samples[-1, 1:4], (diff < 0).sum(), (diff > 0).sum()]
                    )
        print(name, flush=True)
    pd.DataFrame(rows).to_csv(out / "soak.csv", index=False)
    pd.DataFrame(
        traces,
        columns=["seed", "s", "drift_um", "read_um", "true_crossing", "relaxed", "tightened"],
    ).to_csv(out / "calls.csv", index=False)


if __name__ == "__main__":
    guided()
    passive()
