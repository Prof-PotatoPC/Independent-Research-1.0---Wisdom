"""Paired endpoint contrasts across independent nuisance backgrounds."""

import time
from core import *
from scipy.stats import qmc

BOUNDS = dict(
    law=(0, 2),
    k=(0.0005, 0.002),
    alpha=(0.1, 1),
    access=(-0.5, 0.5),
    angle=(-12, 12),
    slack=(0, 0.01),
    g=(0, 0.65),
    tau=(10, 35),
    size=(0.9, 1.1),
    gc=(0.7, 1.3),
    strength=(0, 2),
    depth=(0.003, 0.009),
    duration=(2, 3),
    delay=(0, 0.15),
    recovery=(2, 100),
    K=(60, 240),
    speed=(0.05, 0.2),
    threshold=(0.002, 0.005),
    power=(1, 2),
)


def backgrounds(n, seed):
    u = qmc.LatinHypercube(len(COLS), seed=seed).random(n)
    a, b = np.array(list(BOUNDS.values())).T
    x = pd.DataFrame(a + u * (b - a), columns=COLS)
    x.law = (u[:, 0] * 5).astype(int)
    for key in ["strength", "duration", "delay", "power"]:
        x[key] = np.where(u[:, COLS.index(key)] < 0.5, *BOUNDS[key])
    return x


def screen():
    n = 128
    x = backgrounds(n, 903)
    seeds = np.arange(90000, 90000 + n)
    draws0 = draws(seeds)
    blocks = []
    for key, vals in BOUNDS.items():
        for val in vals:
            blocks.append(x.assign(**{key: val}, factor=key, setting=val, seed=seeds))
    design = pd.concat(blocks, ignore_index=True)
    start = time.perf_counter()
    out = run(design, draws0)
    print("screen seconds", time.perf_counter() - start, flush=True)
    design = pd.concat([design, out[["delta_mN", "retreat_confirmed", "retreat_action_s"]]], axis=1)
    design.to_csv(OUT / "screen.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
    rows = []
    for key, g in design.groupby("factor"):
        lo, hi = g.iloc[:n], g.iloc[n:]
        assert np.array_equal(lo.seed.values, hi.seed.values)
        diff = hi.delta_mN.values - lo.delta_mN.values
        keep = (hi.retreat_confirmed.values * lo.retreat_confirmed.values) > 0
        rows.append(
            dict(
                factor=key,
                low=BOUNDS[key][0],
                high=BOUNDS[key][1],
                mean_abs_mN=abs(diff).mean(),
                median_abs_mN=np.median(abs(diff)),
                p90_abs_mN=np.quantile(abs(diff), 0.9),
                mean_signed_mN=diff.mean(),
                both=keep.sum(),
                conditional_abs_mN=abs(diff[keep]).mean(),
                action_changes=(hi.retreat_action_s.values != lo.retreat_action_s.values).sum(),
            )
        )
    result = pd.DataFrame(rows).sort_values("mean_abs_mN", ascending=False)
    print(result.round(3).to_string(index=False))
    result.to_csv(OUT / "sensitivity.csv", index=False)


if __name__ == "__main__":
    screen()
