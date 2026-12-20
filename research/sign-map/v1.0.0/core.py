"""Compiled guided bundle experiments, with Task 8 used as an independent regression."""

from pathlib import Path
import sys
from functools import lru_cache
import numpy as np
import pandas as pd
from numba import njit, prange

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
ROOT = HERE.parents[1]
T8 = ROOT / "motor/v1.0.0"
sys.path.insert(0, str(T8))
import model
from kinetics import PROXY, ANCHORS

E, H, TRANS = model.E, model.H, model.TRANS
R, C, D, U = np.log(
    [
        PROXY.loc[k, "proxy_ratio_1"]
        for k in (
            ANCHORS["protect"],
            ANCHORS["minimum"],
            "tendon_static_D_over_slack",
            ANCHORS["accelerate"],
        )
    ]
)
LAWS = ["protect", "flat", "accelerate", "minimum", "saturate", "access_only"]
# Units mm, s, N, radians for internal angles.
BASE = dict(
    law=0,
    k=0.001,
    alpha=0.5,
    access=0.0,
    angle=0.0,
    slack=0.0,
    g=0.541,
    tau=20.75,
    size=1.0,
    gc=1.0,
    strength=0.0,
    depth=0.006,
    duration=2.0,
    delay=0.0,
    recovery=2.0,
    K=120.0,
    speed=0.10,
    threshold=0.002632052632878042,
    power=1.0,
)
COLS = list(BASE)


@lru_cache(None)
def geometry(mesh):
    s = model.Socket(model.Design("geo", mesh=mesh), [123])
    return np.array([s.A, s.L, s.v]), s.km


def draws(seeds, reference=False):
    seeds = np.asarray(seeds)
    b = []
    gc = []
    noise = []
    events = []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        b.append(rng.uniform(0.9, 1.1))
        gc.append(rng.uniform(0.7, 1.3, 48) * 0.02)
        noise.append(rng.uniform(-0.00025, 0.00025, 1001))
        # Task 8's first partial loss only, without secondary events.
        events.append(model.plan([seed])[0])
    events = np.asarray(events)
    events[events == 970] = 0
    if reference:
        events = model.plan(seeds)
        noise = np.array(noise)
        noise[38:40, 470:501] -= 0.015
    return tuple(np.asarray(v) for v in (b, gc, noise, events))


@njit(cache=True)
def rate(e, law, alpha, access):
    x = min(2.0, max(0.0, e / 0.04))
    intrinsic = 0.0
    if law == 0:
        intrinsic = R * x
    if law == 2:
        intrinsic = U * x
    if law == 3:
        intrinsic = C * min(x, 1.0) + (D - C) * max(0.0, min(1.0, 2 * (x - 1.0)))
    if law == 4:
        intrinsic = R * np.expm1(-4 * x) / np.expm1(-4.0)
    activity = 1 + access * min(1.0, x)
    if law == 5:
        activity *= np.exp(alpha * R * x)
    return np.exp(alpha * intrinsic) * activity, activity


@njit(cache=True)
def force(z, a, km, g, area, L, v, live, S, slack, power):
    f = km * (z + g * (z - a))
    tangent = 0.0
    for j in range(len(L)):
        if live[j]:
            r = z / L[j]
            e = np.sqrt(1 + r * (r - 2 * v[j])) - 1
            y = e - slack
            if y > 0:
                h = (r - v[j]) / (1 + e)
                stress = E * y + H * max(0.0, y - TRANS)
                w = area[j] * S[j] ** power
                f += w * stress * h
                tangent += (
                    w / L[j] * ((E + H * (y > TRANS)) * h * h + stress * (1 - h * h) / (1 + e))
                )
    return f, tangent


@njit(cache=True)
def lag(a, z0, z, dt, tau):
    b = -np.expm1(-dt / tau)
    return a + b * (z0 - a) + (1 - tau * b / dt) * (z - z0)


@njit(cache=True)
def pull(
    z, a, km0, g, tau, area, L, v, live, S, slack, power, thresholds, strength, rec, speed, dt
):
    # Exact memory under linear return and constant-position recovery.
    a = lag(a, z, 0.0, 1.0, tau) * np.exp(-rec / tau)
    total = area.sum()
    km = km0 * area[live].sum() / total
    cuts = np.full(len(L), np.inf)
    for j in range(len(L)):
        if not live[j]:
            continue
        target = thresholds[j] * S[j] ** strength
        lo = 0.0
        hi = 0.6
        for _ in range(45):
            x = (lo + hi) * 0.5
            r = x / L[j]
            y = max(0.0, np.sqrt(1 + r * (r - 2 * v[j])) - 1 - slack)
            energy = 0.5 * (km0 / total * x * x + L[j] * (E * y * y + H * max(0.0, y - TRANS) ** 2))
            if energy < target:
                lo = x
            else:
                hi = x
        if not (0.04 < hi < 0.59999):
            raise ValueError("break range")
        cuts[j] = hi
    peak = 0.0
    where = 0.0
    z = 0.0
    step = 0.002 * dt / 0.05
    grid = step
    mask = live.copy()
    for j in np.argsort(cuts):
        if not np.isfinite(cuts[j]):
            break
        while True:
            x = min(cuts[j], grid)
            # a(x) for linear pull starting with memory a at z=0.
            memory = x + a * np.exp(-x / (speed * tau)) + speed * tau * np.expm1(-x / (speed * tau))
            f = force(x, memory, km, g, area, L, v, mask, S, slack, power)[0]
            if f > peak:
                peak = f
                where = x
            if x == cuts[j]:
                break
            grid += step
        mask[j] = False
        km -= km0 * area[j] / total
        z = x
    if not z > 0:
        raise ValueError("early release")
    return peak, where, z, a


@njit(cache=True)
def simulate(p, geo, km0, b, gc, noise, events, dt, policy, schedule, trace):
    (
        law,
        k,
        alpha,
        access,
        angle,
        slack,
        g,
        tau,
        size,
        threshold,
        strength,
        depth,
        duration,
        delay,
        rec,
        K,
        speed,
        bound,
        power,
    ) = p
    area = geo[0] * size**2 * b
    L = geo[1] * size
    v = np.sin(np.arcsin(geo[2]) + angle * np.pi / 180)
    km0 *= size * b
    km = km0
    n = len(L)
    live = np.ones(n, np.bool_)
    S = np.ones(n)
    dose = np.zeros(n)
    a = z = f = u = 0.0
    start = -1.0 if policy != 2 else schedule
    first = -1.0
    matched = 0.0
    prior = False
    f0 = 0.0
    recent = -1.0
    old = np.zeros(n)
    taut = 0
    lower = 0
    step = round(1000 * dt)
    gain = 1 + tau * np.expm1(-dt / tau) / dt
    for ms in range(step, 10001, step):
        t = ms / 1000
        u = 0.003 * (np.floor(t) + min((t % 1) / 0.6, 1.0))
        h = t - start
        if start > 0 and 0 <= h < duration:
            ret = min(1.0, max(0.0, (h - delay) / 0.2))
            back = min(1.0, max(0.0, (h - duration + 1) / 0.6))
            u = 0.003 * start - depth * ret + back * (depth + 0.003 * duration)
        for j in range(n):
            r = z / L[j]
            e = np.sqrt(1 + r * (r - 2 * v[j])) - 1 - slack
            ratio, c = rate(e, law, alpha, access)
            S[j] *= np.exp(-k * dt * ratio)
            dose[j] += c * dt
        x = z
        for it in range(12):
            m = lag(a, z, x, dt, tau)
            f, kt = force(x, m, km, g, area, L, v, live, S, slack, power)
            err = f - K * (u - x)
            if abs(err) < 1e-10:
                break
            x -= err / (K + kt + km * (1 + g * (1 - gain)))
        else:
            raise ValueError("equilibrium")
        z = x
        a = m
        if ms % 10 == 0 and ms // 10 > 0 and np.any(events == ms // 10):
            recent = t
            old = np.sqrt(1 + (z / L) ** 2 - 2 * v * z / L) - 1 - slack
            live[events == ms // 10] = False
            km = km0 * area[live].sum() / area.sum()
            for it in range(12):
                f, kt = force(z, a, km, g, area, L, v, live, S, slack, power)
                err = f - K * (u - z)
                if abs(err) < 1e-10:
                    break
                z -= err / (K + kt + km * (1 + g))
            else:
                raise ValueError("loss")
        if z < -1e-10 or z >= 0.04:
            raise ValueError("outside guide")
        pos = ms % 1000 or 1000
        if pos >= 600 and ms % 100 == 0 and first < 0:
            y = np.round((f + noise[ms // 10]) / 0.001) * 0.001
            if pos == 600:
                f0 = y
                prior = False
            else:
                signal = f0 - y - f0 * 0.541 / 1.541 * (pos - 600) / 1000 / (20.75 * (1 + 80 / K))
                if prior and signal > bound:
                    first = (ms + 1000 - pos) / 1000
                    if first >= 3 and first + duration <= 10:
                        matched = (
                            1.0 if recent > first - 0.4 + 1e-8 and recent <= t - 0.1 + 1e-8 else 0.0
                        )
                        if policy == 1:
                            start = first
                prior = signal > bound
        if policy == 1 and start > 0 and abs(t - start - delay - 0.2) < 1e-7:
            new = np.sqrt(1 + (z / L) ** 2 - 2 * v * z / L) - 1 - slack
            taut = np.sum(live & (old > 0))
            lower = np.sum(live & (old > 0) & (new < old))
        if trace.shape[0]:
            trace[ms // step - 1] = np.array([t, u, z, f, 1 - (area * S).sum() / area.sum(), a])
    peak, where, end, mem = pull(
        z,
        a,
        km0,
        g,
        tau,
        area,
        L,
        v,
        live,
        S,
        slack,
        power,
        gc * threshold / b,
        strength,
        rec,
        speed,
        dt,
    )
    return np.array(
        [
            peak,
            where,
            end,
            mem,
            first,
            start,
            matched,
            1 - (area * S).sum() / area.sum(),
            (area * dose).sum() / area.sum(),
            taut,
            lower,
        ]
    )


@njit(cache=True, parallel=True)
def batch(x, geo, km, b, gc, noise, events, dt, policies):
    n = len(x)
    out = np.zeros((n, policies, 11))
    for i in prange(n):
        idx = i % len(b)
        for arm in range(2):
            out[i, arm] = simulate(
                x[i],
                geo,
                km,
                b[idx],
                gc[idx],
                noise[idx],
                events[idx],
                dt,
                arm,
                -1.0,
                np.empty((0, 6)),
            )
    if policies == 3:
        for i in prange(n):
            idx = i % len(b)
            out[i, 2] = simulate(
                x[i],
                geo,
                km,
                b[idx],
                gc[idx],
                noise[idx],
                events[idx],
                dt,
                2,
                out[i ^ 1, 1, 5],
                np.empty((0, 6)),
            )
    return out


def run(x, d, mesh="intermediate", dt=0.05, replay=False):
    a = x[COLS].to_numpy(dtype=float).copy(order="C")
    if replay:
        assert np.array_equal(a[::2], a[1::2])
    v = batch(a, *geometry(mesh), *d, dt, 3 if replay else 2)
    assert np.array_equal(v[:, 0, 4], v[:, 1, 4])
    assert np.array_equal(v[:, 0, 6], v[:, 1, 6])
    names = [
        "peak_N",
        "peak_mm",
        "detach_mm",
        "memory_mm",
        "call_s",
        "action_s",
        "confirmed",
        "cleaved",
        "dose_s",
        "taut",
        "lower",
    ]
    tab = pd.DataFrame(
        {
            f"{arm}_{key}": v[:, i, j]
            for i, arm in enumerate(["advance", "retreat", "replay"][: v.shape[1]])
            for j, key in enumerate(names)
        }
    )
    tab["delta_mN"] = 1000 * (v[:, 1, 0] - v[:, 0, 0])
    if replay:
        tab["timing_mN"] = 1000 * (v[:, 1, 0] - v[:, 2, 0])
    assert np.all(tab.loc[tab.retreat_action_s < 0, "delta_mN"] == 0)
    return tab


def regression():
    seeds = np.arange(31000, 31040)
    t = pd.read_csv(T8 / "results/extractions.csv")
    rows = []
    for name, kw in [
        ("protect", {}),
        ("strength", dict(strength=2)),
        ("flat", dict(law=1)),
        ("long_recovery", dict(recovery=100)),
    ]:
        x = pd.DataFrame([dict(BASE, **kw)] * 40)
        tab = run(x, draws(seeds, True), replay=True)
        for label, arm in [("advance", "continue"), ("retreat", "retreat"), ("replay", "replay")]:
            old = t.query("design==@name and arm==@arm").sort_values("seed")
            for key, col in [
                ("peak_N", "final_peak_N"),
                ("action_s", "action_s"),
                ("cleaved", "cleaved"),
                ("memory_mm", "memory_at_pull_mm"),
            ]:
                err = abs(tab[label + "_" + key].values - old[col].values).max()
                rows.append(dict(design=name, arm=arm, field=key, max_abs=err))
                assert err < 1e-8, (name, label, key, err)
    pd.DataFrame(rows).to_csv(OUT / "regression.csv", index=False)
    print("Task 8 regression passed")


if __name__ == "__main__":
    regression()
