"""Passive guided 48-patch benchmark. Units N, mm, s, mJ, MPa except hourly kinetics."""

from pathlib import Path
import sys
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "sign-map/v1.0.0"))
import core
from core import E, H, TRANS, rate, lag

K = 10.0
ARMS = "ABCDE"
REG = ("cervical", "middle", "apical")
SEEDS = np.arange(93000, 93064)


@dataclass(frozen=True)
class Design:
    name: str = "primary"
    hours: int = 16
    p: float = 0.02
    law: int = 0  # 0 protective, 1 flat, 2 accelerating, 5 access mimic
    link: int = 2  # 0 stiffness, 1 stiffness and strength, 2 also disconnection
    k: float = 0.05
    half: float = 8.0  # zero denotes persistence
    residual_half: float = 0.0
    tau: float = 20.75
    sensor: float = 0.10  # micrometers
    access: int = 0
    low: float = 0.15
    high: float = 0.85
    rec: float = 2.0
    dt: int = 300
    mesh: str = "intermediate"


@lru_cache(None)
def specimen(seed):
    rng = np.random.default_rng(seed)
    return (
        rng.uniform(0.9, 1.1),
        rng.uniform(0.014, 0.026, 48),
        rng.random(48),
        rng.uniform(-0.01, 0.01, 193),
    )


def data(d, seed):
    (area, L, v), km = core.geometry(d.mesh)
    b, gc, u, noise = specimen(seed)
    # Fix residual tensile projections to balance along the only free axis.
    pos = np.maximum(v, 0) @ area
    neg = np.maximum(-v, 0) @ area
    prestress = d.p * np.where(v > 0, neg / pos, 1.0)
    assert abs((area * v) @ prestress) < 1.0e-12 and prestress.max() < TRANS
    access = np.repeat(
        ([1.0, 1.0, 1.0], [1.0, 0.6, 0.2], [0.2, 0.6, 1.0], [0.25, 0.25, 0.25])[d.access], 16
    )
    return area * b, L, v, km * b, prestress, gc / b, d.low + (d.high - d.low) * u, noise, access


@njit(cache=True)
def tension(y):
    return E * max(y, 0.0) + H * max(y - TRANS, 0.0)


@njit(cache=True)
def energy(z, L, v, p, kmA):
    r = z / L
    y = max(0.0, np.sqrt(1 + r * (r - 2 * v)) - 1 + p)
    return 0.5 * (kmA * z * z + L * (E * y * y + H * max(0.0, y - TRANS) ** 2))


@njit(cache=True)
def reaction(z, a, area, L, v, km, p, live, S):
    f = km * (z + 0.541 * (z - a))
    kt = 0.0
    for j in range(48):
        if live[j]:
            r = z / L[j]
            l = np.sqrt(1 + r * (r - 2 * v[j]))
            y = l - 1 + p[j]
            h = (r - v[j]) / l
            w = area[j] * S[j]
            stress = tension(y)
            f += w * stress * h
            kt += w / L[j] * ((E * (y > 0) + H * (y > TRANS)) * h * h + stress * (1 - h * h) / l)
    return f, kt


@njit(cache=True)
def move(z, a, dt, tau, area, L, v, km, p, live, S, passive, target):
    x = z if passive else target
    gain = 1 + tau * np.expm1(-dt / tau) / dt if dt else 0.0
    for _ in range(15):
        m = lag(a, z, x, dt, tau) if dt else a
        f, kt = reaction(x, m, area, L, v, km, p, live, S)
        if not passive or abs(f + K * x) < 1e-11:
            return x, m, f
        x -= (f + K * x) / (K + kt + km * (1 + 0.541 * (1 - gain)))
    raise ValueError("Unbalanced guide")


@njit(cache=True)
def integral(t0, t1, half):
    if not half:
        return (t1 - t0) / 3600.0
    lam = np.log(2.0) / half
    return np.exp(-lam * t0 / 3600.0) * (-np.expm1(-lam * (t1 - t0) / 3600.0)) / lam


@njit(cache=True)
def record(log, fields, n, t, z, a, f, p, live, S, dose, area, L, v, factor, stage, net, pos):
    log[n] = np.array([t, z, a, f, stage, net, pos])
    for j in range(48):
        r = z / L[j]
        y = np.sqrt(1 + r * (r - 2 * v[j])) - 1 + p[j]
        fields[n, j, 0] = y
        fields[n, j, 1] = area[j] * S[j] * tension(y) * live[j]
        fields[n, j, 2] = 1 - S[j]
        fields[n, j, 3] = live[j]
        fields[n, j, 4] = dose[j]
        fields[n, j, 5] = factor[j] * live[j]
        fields[n, j, 6] = S[j] * live[j]


@njit(cache=True)
def released(detached, contact, available):
    return detached and not contact and available >= 0.1 - 1e-12


@njit(cache=True)
def soak(
    area,
    L,
    v,
    km0,
    p0,
    gc,
    q,
    noise,
    access,
    T,
    dt,
    tau,
    k,
    half,
    rhalf,
    law,
    link,
    sensor,
    control,
    replay,
    forced,
    forced_n,
):
    # control: 0 passive, 1 encoder servo, 2 imposed C history
    steps = T // dt
    log = np.zeros((3 * steps + 1, 7))
    fields = np.empty((3 * steps + 1, 48, 7))
    tape = np.zeros((steps, 3))
    samples = np.zeros((steps, 5))
    deadtime = np.zeros(48)
    total = area.sum()
    live = np.ones(48, np.bool_)
    S = np.ones(48)
    factor = S.copy()
    dose = np.zeros(48)
    z = a = f = net = pos = 0.0
    peak = 0.0
    action = -1
    truth = -1
    n = 0
    ns = 0
    p = p0.copy()
    km = km0
    f = reaction(z, a, area, L, v, km, p, live, S)[0]
    if abs(f) > 1e-10:
        raise ValueError("prestrain")
    record(log, fields, 0, 0.0, z, a, f, p, live, S, dose, area, L, v, factor, 0.0, net, pos)
    for i in range(steps):
        t = dt * (i + 1)
        w = integral(t - dt, t, half)
        for j in range(48):
            r = z / L[j]
            y = (np.sqrt(1 + r * (r - 2 * v[j])) - 1 + p[j]) if live[j] else 0.0
            mult, c = rate(y, law, 0.5, 0.0)
            S[j] *= np.exp(-k * w * access[j] * mult)
            dose[j] += w * access[j] * c * (k > 0)
            if link > 0:
                factor[j] = max(0.2, S[j]) ** 2
        if rhalf > 0:
            p = p0 * 2.0 ** (-t / (3600.0 * rhalf))
        for phase in range(3):
            jump = False
            if phase == 1:
                for j in range(48):
                    if live[j] and (
                        (link == 2 and 1 - S[j] >= q[j]) or (t == forced and j < forced_n)
                    ):
                        live[j] = False
                        deadtime[j] = t
                        jump = True
                if jump:
                    km = km0 * area[live].sum() / total
            if phase == 2 and t % 300 == 0 and t < T and control != 2 and action < 0:
                reading = 0.02 * np.round((z * 1000 + noise[t // 300]) / 0.02)
                changed = abs(z * 1000) >= sensor
                if changed and truth < 0:
                    truth = t
                call = abs(reading) >= sensor - 1e-12
                samples[ns] = np.array([float(t), z * 1000, reading, changed * 1.0, call * 1.0])
                ns += 1
                if control == 1 and call:
                    action = t
                    jump = True
            target = 0.0 if control != 2 else replay[i, phase]
            if phase > 0 and not jump and (control != 2 or z == target):
                tape[i, phase] = z
                continue
            x, m, newf = move(
                z,
                a,
                dt if phase == 0 else 0,
                tau,
                area,
                L,
                v,
                km,
                p,
                live,
                S,
                action < 0 and control != 2,
                target,
            )
            if abs(x) > 0.015:
                raise ValueError("corridor")
            for j in range(48):
                if live[j] and energy(x, L[j], v[j], p[j], km0 / total) >= gc[j] * factor[j]:
                    raise ValueError("unexpected mechanical failure in soak")
            dw = 0.5 * (newf + f) * (x - z)
            net += dw
            pos += max(0.0, dw)
            z = x
            a = m
            f = newf
            peak = max(peak, f)
            tape[i, phase] = z
            n += 1
            record(
                log,
                fields,
                n,
                float(t),
                z,
                a,
                f,
                p,
                live,
                S,
                dose,
                area,
                L,
                v,
                factor,
                float(phase + 1),
                net,
                pos,
            )
            if released(not live.any(), False, 0.1):
                # The free corridor persists analytically. Stop at onset, log confirmation separately.
                return (
                    log[: n + 1],
                    fields[: n + 1],
                    tape,
                    samples[:ns],
                    deadtime,
                    action,
                    truth,
                    p,
                    S,
                    factor,
                    live,
                )
    return (
        log[: n + 1],
        fields[: n + 1],
        tape,
        samples[:ns],
        deadtime,
        action,
        truth,
        p,
        S,
        factor,
        live,
    )


@njit(cache=True)
def extract(area, L, v, km0, gc, p, S, factor, live, last, tau, rec, dz, limit):
    # Columns: clock, root, memory, reaction, stage, net, positive, patch lost
    t, z, a, f, _, net, pos = last
    mask = live.copy()
    total = area.sum()
    km = km0 * area[mask].sum() / total
    trace = np.zeros((round(limit / dz) + 500, 8))
    if not mask.any():
        return trace[:0], False
    n = 0
    start = z
    for i in range(1, 42):
        x = start * (1 - i / 40.0) if i <= 40 else 0.0
        dt = 0.025 if i <= 40 else rec
        m = lag(a, z, x, dt, tau)
        newf = reaction(x, m, area, L, v, km, p, mask, S)[0]
        dw = 0.5 * (newf + f) * (x - z)
        net += dw
        pos += max(0.0, dw)
        t += dt
        z = x
        a = m
        f = newf
        trace[n] = np.array([t, z, a, f, 4.0 if i <= 40 else 5.0, net, pos, -1.0])
        n += 1
    cuts = np.full(48, np.inf)
    for j in range(48):
        if mask[j]:
            lo = 0.0
            hi = 0.6
            for it in range(48):
                mid = 0.5 * (lo + hi)
                if energy(mid, L[j], v[j], p[j], km0 / total) < gc[j] * factor[j]:
                    lo = mid
                else:
                    hi = mid
            if not 0.015 < hi < 0.5999:
                raise ValueError("rupture threshold")
            cuts[j] = hi
    grid = dz
    t0 = t
    a0 = a
    for j in np.argsort(cuts):
        if not mask[j]:
            continue
        stop = min(cuts[j], limit)
        while True:
            x = min(grid, stop)
            m = lag(a0, 0.0, x, x / 0.1, tau)
            newf = reaction(x, m, area, L, v, km, p, mask, S)[0]
            dw = 0.5 * (newf + f) * (x - z)
            net += dw
            pos += max(0.0, dw)
            t = t0 + x / 0.1
            z = x
            a = m
            f = newf
            trace[n] = np.array([t, z, a, f, 6.0, net, pos, -1.0])
            n += 1
            if x == stop:
                break
            grid += dz
        if cuts[j] > limit:
            return trace[:n], False
        mask[j] = False
        km = km0 * area[mask].sum() / total
        f = reaction(x, a, area, L, v, km, p, mask, S)[0]
        trace[n] = np.array([t, z, a, f, 7.0, net, pos, float(j)])
        n += 1
        if not mask.any():
            ok = released(True, False, (limit - z) / 0.1)
            x = min(z + 0.01, limit)
            trace[n] = np.array(
                [
                    t0 + x / 0.1,
                    x,
                    lag(a0, 0.0, x, x / 0.1, tau),
                    0.0,
                    8.0 if ok else 9.0,
                    net,
                    pos,
                    -1.0,
                ]
            )
            return trace[: n + 1], ok
    raise ValueError("missing terminal state")


def simulate(d, seed, arm, tape=None, forced=-1, count=0, limit=0.60):
    g = data(d, seed)
    active = arm in "BC"
    control = 1 if arm in "CD" else 2 if arm == "E" else 0
    if arm == "E":
        assert tape is not None
    s = soak(
        *g,
        d.hours * 3600,
        d.dt,
        d.tau,
        d.k if active else 0.0,
        d.half,
        d.residual_half,
        d.law,
        d.link,
        d.sensor,
        control,
        np.zeros((1, 3)) if tape is None else tape,
        forced,
        count
    )
    log, fields, commands, samples, dead, action, truth, p, S, factor, live = s
    tr, ok = extract(
        *g[:4], g[5], p, S, factor, live, log[-1], d.tau, d.rec, 0.002 * d.dt / 300, limit
    )
    early = not live.any()
    assert (len(tr) == 0) == early
    high = max(0.0, tr[tr[:, 4] >= 6, 3].max()) if not early else np.nan
    overall = max(0.0, log[:, 3].max(), 0.0 if early else tr[:, 3].max())
    last = log[-1] if early else tr[-1]
    val = dict(
        duration_s=log[-1, 0],
        scheduled=log[-1, 0] == d.hours * 3600,
        early=early,
        censored=not ok and not early,
        final_N=high if ok else np.nan,
        observed_N=high,
        whole_N=overall,
        net_mJ=last[5],
        positive_mJ=last[6],
        release_s=log[-1, 0] + 0.1 if early else last[0] if ok else np.nan,
        action_s=action,
        truth_s=truth,
        samples=len(samples),
        missed=int(np.sum((samples[:, 3] == 1) & (samples[:, 4] == 0))),
        false_samples=int(np.sum((samples[:, 3] == 0) & (samples[:, 4] == 1))),
        peak_drift_um=abs(log[:, 1]).max() * 1000,
        travel_um=abs(np.diff(log[:, 1])).sum() * 1000,
        cleavage=np.average(1 - S, weights=g[0]),
        area=np.average(live, weights=g[0]),
        stiffness=np.average(S * live, weights=g[0]),
        strength=np.average(factor * live, weights=g[0]),
        dose_h=np.average(fields[-1, :, 4], weights=g[0]),
        chemical_losses=int((dead > 0).sum()) if forced < 0 else 0,
        pull_ruptures=int(np.sum(tr[:, 4] == 7)),
    )
    return val, s, tr
