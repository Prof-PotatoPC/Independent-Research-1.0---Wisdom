"""Full-information twin solutions and untouched fixed encoder targets."""

from mechanics import OUT, e, sites, search, lower, names
from motion_trial import simulate
import pandas as pd
import numpy as np


def optimize(d, seed, B, kind, polish=False):
    g = e.data(d, seed)
    s = sites(d.mesh)
    b = g[0].sum() / s[3].sum()
    N = len(B["path"])
    targets = []
    log = []
    lb = 0.0
    for i, ids in enumerate(np.split(np.arange(N), 4)):
        p = g[4].copy()
        f = B["patch"][ids]
        scale = np.ones(len(ids))
        if d.residual_half > 0:
            scale = 2 ** (-ids * d.dt / (3600 * d.residual_half))
        weights = f[:, :, 2] * f[:, :, 3] * b
        # Representative time for a decaying offset. Accept only on actual replay.
        average = p * scale.mean()
        if p.max() == 0:
            x = np.zeros(6)
            hist = []
        else:
            x, hist = search(kind, s, average, weights.mean(0), polish)
        targets.append(x)
        log.extend(dict(block=i, **h) for h in hist)
        if kind == "joint" and d.law in (0, 5) and d.p > 0:
            # No chemical loss possible on this subset, even at the fastest relaxed hazard.
            worst = 1 - np.exp(-d.k * e.integral(0, (ids[-1] + 1) * d.dt, d.half))
            safe = np.ones(48, bool) if d.link != 2 else (g[6] > worst + 1e-10)
            lb += (
                lower(s, p * scale.min(), safe * weights.min(0))
                * len(ids)
                * d.dt
                / 3600
            )
    return np.array(targets), log, lb


def train():
    d = e.Design()
    pp = []
    rows = []
    for seed in range(96000, 96008):
        B = simulate(d, seed)
        target, trace, _ = optimize(d, seed, B, "joint", True)
        pp.append(target)
        rows.extend(dict(seed=seed, **r) for r in trace)
    pd.DataFrame(rows).to_csv(OUT / "training.csv", index=False)
    mean = np.mean(pp, axis=0)
    pd.DataFrame(mean, columns=names).to_csv(OUT / "encoder.csv", index=False)
    print(mean)
    for c in [2, 3]:
        C = simulate(d, 96000, c, np.repeat(mean, 48, axis=0) if c == 2 else mean)
        print(C["row"])


if __name__ == "__main__":
    train()
