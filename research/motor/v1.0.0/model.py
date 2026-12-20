"""Guided root with spatial attachments. Units mm, N, MPa, seconds, mJ."""

from dataclasses import dataclass
import sys
import numpy as np
import pandas as pd
from geometry import ROOT, OUT, INTACT

sys.path.insert(0, str(ROOT / "coupling/v1.0.0"))
from kinetics import MATERIAL, rates, survive, multiplier

G, TAU = MATERIAL["g"], MATERIAL["tau_s"]
E = 0.3 * MATERIAL["E1"]
H = MATERIAL["E2"] - MATERIAL["E1"]
TRANS = MATERIAL["transition"]
Q = 0.001
N = 40
ARMS = ["continue", "retreat", "pause", "replay"]
REG = ["cervical", "middle", "apical"]


@dataclass(frozen=True)
class Design:
    name: str
    law: str = "protect"
    access: str = "matched"
    mapping: str = "affine"
    power: int = 1
    mesh: str = "intermediate"
    K: float = 120.0
    depth: float = 0.006
    duration: int = 2
    latency: float = 0.0
    cadence: float = 0.10
    dt: float = 0.05
    speed: float = 0.10
    noise: float = 0.00025
    recovery: float = 2.0
    limit: float = 10.5
    fatigue: bool = False
    strength: int = 0
    branch: float = G
    sensor_bound: float = 1.0

    def __post_init__(self):
        assert self.duration in (1, 2, 3)
        assert self.depth <= 0.009
        assert self.cadence in (0.05, 0.1)
        assert self.dt in (0.05, 0.025)


def baseline(t):
    return 0.003 * (np.floor(t) + min((t % 1) / 0.6, 1.0))


def command(t, start, d, pause=False):
    # During the movement, hold on the same last 0.4 s of every second.
    # A latency extension delays withdrawal only, preserving the rejoin clock.
    elapsed = t - start
    u = baseline(t)
    depth = 0.0 if pause else d.depth
    into = np.clip((elapsed - d.latency) / 0.2, 0, 1)
    back = (
        np.clip((elapsed - 0.3) / 0.3, 0, 1)
        if d.duration == 1
        else np.clip((elapsed - d.duration + 1) / 0.6, 0, 1)
    )
    maneuver = 0.003 * start - depth * into + back * (depth + 0.003 * d.duration)
    return np.where((start > 0) & (elapsed >= 0) & (elapsed < d.duration), maneuver, u)


def residual(f0, f, elapsed, K):
    # Linearized intact axial relaxation under fixed motor command.
    return f0 - f - f0 * G / (1 + G) * elapsed / (TAU * (1 + 80 / K))


def decision(samples, d, threshold):
    r = np.array(
        [residual(samples[0], f, i * d.cadence, d.K) for i, f in enumerate(samples[1:], 1)]
    )
    pairs = np.minimum(r[1:], r[:-1])
    hit = pairs > threshold
    return pairs.max(0), np.where(hit.any(0), (2 + hit.argmax(0)) * d.cadence, np.nan)


def memory(a, z0, z1, dt):
    # Exact convolution over a segment linear in root displacement.
    b = -np.expm1(-dt / TAU)
    gain = 1 - np.divide(TAU * b, dt, out=np.ones_like(b), where=np.asarray(dt) > 0)
    return a + b * (z0 - a) + gain * (z1 - z0)


def equilibrium(u, K, force, z):
    for _ in range(12):
        f, k = force(z)
        r = f - K * (u - z)
        if abs(r).max() < 1.0e-10:
            return z, f
        z = np.where(abs(r) < 1.0e-10, z, z - r / (K + k))
    raise ArithmeticError("unbalanced motor")


class Socket:
    def __init__(self, d, seeds):
        self.d = d
        geo = pd.read_csv(OUT / (d.mesh + ".csv"))
        self.A = geo.area_mm2.to_numpy()
        self.L = geo.chord_mm.to_numpy()
        self.v = geo.axis_z.to_numpy()
        self.W = self.A / self.A.sum()
        self.n = n = len(seeds)
        self.s = np.ones((n, 48))
        self.dead = np.zeros_like(self.s, bool)
        self.z = np.zeros((n, 1))
        self.a = self.z.copy()
        self.dose = self.s * 0
        self.stiff = np.ones_like(self.z)
        # Fit one matrix scale to the intermediate Task 6 peak at the same ramp.
        z = np.array([[0.024]])
        lag = 0.004 * TAU * (-np.expm1(-6 / TAU))
        self.km = 0.0
        self.km = (1.9101438061837235 - self.force(z, self.z)[0][0, 0]) / (0.024 + G * lag)
        self.rng = [np.random.default_rng(seed) for seed in seeds]
        self.stiff = np.array([r.uniform(0.9, 1.1) for r in self.rng])[:, None]
        self.gc = np.array([0.020 * r.uniform(0.7, 1.3, 48) for r in self.rng])
        # Mechanical failure on crossing a local reference energy threshold.
        self.thresholds()

    def thresholds(self):
        target = self.gc * self.s**self.d.strength
        lo = self.s * 0
        hi = self.s * 0.5
        for _ in range(48):
            mid = (lo + hi) / 2
            low = self.energy(mid) < target
            lo, hi = np.where(low, mid, lo), np.where(low, hi, mid)
        self.crit = hi
        assert np.max(abs(self.energy(hi) - target)) < 1e-12 and hi.min() > 0.04

    def stretch(self, z):
        return np.sqrt(1 + (z / self.L) ** 2 - 2 * self.v * z / self.L) - 1

    def energy(self, z):
        e = self.stretch(z)
        return (
            0.5
            * self.stiff
            * (
                self.km / self.A.sum() * z * z
                + self.L * (E * np.maximum(e, 0) ** 2 + H * np.maximum(e - TRANS, 0) ** 2)
            )
        )

    def force(self, z, a, da=0.0):
        e = self.stretch(z)
        proj = (z / self.L - self.v) / (1 + e)
        coeff = self.stiff * self.A * multiplier(self.s, self.dead, self.d.power)
        stress = E * np.maximum(e, 0) + H * np.maximum(e - TRANS, 0)
        tangent = (E * (e > 0) + H * (e > TRANS)) * proj**2 + stress * (1 - proj**2) / (1 + e)
        km = self.stiff * self.km * ((~self.dead) * self.W).sum(1, keepdims=True)
        f = km * (z + self.d.branch * (z - a)) + (coeff * stress * proj).sum(1, keepdims=True)
        return f, km * (1 + self.d.branch * (1 - da)) + (coeff * tangent / self.L).sum(
            1, keepdims=True
        )

    def step(self, u, dt, active=True):
        if active:
            k, c = rates(self.stretch(self.z), self.d.law, self.d.mapping, self.d.access)
            self.s = survive(self.s, k, dt)
            self.dose += dt * c
        b = memory(self.a, self.z, self.z, dt)
        gain = 1 + TAU * np.expm1(-dt / TAU) / dt
        z, f = equilibrium(
            u, self.d.K, lambda x: self.force(x, b + gain * (x - self.z), gain), self.z
        )
        self.a = b + gain * (z - self.z)
        self.z = z
        assert z.min() >= -1e-12 and np.all(z < self.crit)
        return f

    def loss(self, dead, u):
        self.dead |= dead
        self.z, f = equilibrium(u, self.d.K, lambda x: self.force(x, self.a), self.z)
        assert np.all(self.z < self.crit)
        return f


def plan(seeds):
    # Adjacent independent draws exchange schedules. All 40 assignments fixed before play.
    clock = np.zeros((len(seeds), 48), int)
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed + 60000)
        j = rng.integers(0, 48)
        ids = (j + np.arange(rng.integers(1, 5))) % 48
        if i < 32:
            clock[i, ids] = rng.integers(2, 8) * 100 + rng.choice([70, 80])
            if i % 4 == 0:
                clock[i, (j + 12) % 48] = 970
        elif i < 34:
            clock[i, ids] = 430  # outside sampling hold
        elif i < 36:
            clock[i, ids] = 970  # too late
        # indices 36,37 have no cuts. 38,39 have instrument artifacts only.
    return clock


def label(i):
    return "partial" if i < 32 else ("ramp", "late", "sham", "artifact")[(i - 32) // 2]


def setup(d, seeds):
    s = Socket(d, seeds)
    clock = plan(seeds)
    # Extra challenge: accumulated load-dependent timer, independent of observations.
    timer = np.full_like(s.s, np.inf)
    if d.fatigue:
        for i, r in enumerate(s.rng):
            timer[i, r.choice(48, 8, replace=False)] = r.uniform(0.02, 3.0, 8)
        clock[:] = 0
    noise = np.array([r.uniform(-d.noise, d.noise, 1001) for r in s.rng])
    return s, clock, timer, noise


def observe(f, noise, t, d):
    v = f[:, 0] + noise[:, t]
    if not d.fatigue and 470 <= t <= 500:
        v[38:40] -= 0.015
    return np.round(v / Q) * Q


def calibrate(d):
    # Independent no-break plateaus including the effect of smooth chemistry.
    s, _, _, noise = setup(d, range(8000, 8032))
    worst = 0.0
    for tick in range(5, 1001, 5):
        f = s.step(np.full((32, 1), baseline(tick / 100)), 0.05)
        p = tick % 100 or 100
        if p < 60 or p % round(100 * d.cadence):
            continue
        val = observe(f, noise, tick, d)
        if p == 60:
            first = val
        else:
            worst = max(worst, residual(first, val, (p - 60) / 100, d.K).max())
    threshold = worst + d.sensor_bound * (2 * d.noise + Q) + 1e-9
    blank = np.ones((round(0.4 / d.cadence) + 1, 1))
    assert np.isnan(decision(blank, d, threshold)[1]).all()
    blank[1:] -= 0.03
    assert np.isfinite(decision(blank, d, threshold)[1]).all()
    return float(worst), float(threshold)
