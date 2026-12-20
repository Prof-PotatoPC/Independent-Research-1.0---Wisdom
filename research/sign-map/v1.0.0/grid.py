"""Conditional slices after screening. Resolution comparisons use identical seeds."""

from core import *
from itertools import product
import time

N = 160
SEEDS = np.arange(92000, 92000 + N)


def cases():
    rows = []
    for profile, kw in [("stiffness", {}), ("strength", {"strength": 2})]:
        for angle, rec, law in product([-12, 0, 12], [2, 20, 60, 100], range(5)):
            rows.append(dict(dict(BASE, **kw), profile=profile, angle=angle, recovery=rec, law=law))
    for profile, kw in [
        ("more", dict(k=0.002, alpha=1)),
        ("slack", dict(slack=0.01)),
        ("elastic", dict(g=0.0)),
        ("less_access", dict(access=-0.5)),
        ("more_access", dict(access=0.5)),
        ("long", dict(duration=3)),
        ("access_only", dict(law=5)),
        ("vehicle", dict(k=0.0)),
    ]:
        for rec, law in product(
            [2, 60], [0, 1, 2] if profile not in ("access_only", "vehicle") else [1]
        ):
            rows.append(dict(dict(BASE, law=law), profile=profile, recovery=rec, **kw))
    x = pd.DataFrame(rows)
    x["case"] = np.arange(len(x))
    x["law_name"] = [LAWS[i] for i in x.law]
    return x


def save(t, name):
    t.to_csv(
        OUT / (name + ".csv.gz"),
        index=False,
        compression=dict(method="gzip", mtime=0, compresslevel=4),
    )


def main():
    c = cases()
    c.to_csv(OUT / "cases.csv", index=False)
    d = draws(SEEDS)
    x = c.loc[c.index.repeat(N)].reset_index(drop=True)
    joint = x[["case"]].copy()
    joint["seed"] = np.tile(SEEDS, len(c))
    for name, mesh, dt in [
        ("base", "intermediate", 0.05),
        ("fine", "intermediate", 0.025),
        ("mesh", "refined", 0.05),
    ]:
        start = time.perf_counter()
        v = run(x, d, mesh, dt, True)
        print(name, len(x), time.perf_counter() - start, flush=True)
        if name == "base":
            for arm in ["advance", "retreat", "replay"]:
                v.loc[x.k == 0, arm + "_dose_s"] = 0.0
            save(pd.concat([joint, v], axis=1), "paired")
        for k in [
            "delta_mN",
            "timing_mN",
            "retreat_confirmed",
            "retreat_action_s",
            "replay_action_s",
        ]:
            joint[name + "_" + k] = v[k]
    save(joint, "refinement")


if __name__ == "__main__":
    main()
