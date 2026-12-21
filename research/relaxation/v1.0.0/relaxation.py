"""Ideal reversible offset at fixed root position on the 9B passive guide."""

from pathlib import Path
from functools import lru_cache
import numpy as np
from numba import njit
import adapted as e
import core
from granularity import split

out = Path(__file__).resolve().parent / "results"
out.mkdir(exist_ok=True)
original = core.geometry


@lru_cache(None)
def geometry(mesh):
    if mesh == "split":
        return split(), original("intermediate")[1]
    return original(mesh)


core.geometry = geometry


@njit(cache=True)
def fiber(z, p, A, L, v, S, live):
    tension = energy = 0.0
    for j in range(len(A)):
        if live[j]:
            r = z / L[j]
            y = max(0.0, np.sqrt(1 + r * (r - 2 * v[j])) - 1 + p[j])
            tension += A[j] * S[j] * e.tension(y)
            energy += 0.5 * A[j] * S[j] * L[j] * (e.E * y * y + e.H * max(0.0, y - e.TRANS) ** 2)
    return tension, energy


@njit(cache=True)
def integrated(B, F, C, G):
    # Exact jump ordering: left state of each positive-length interval.
    num = den = weighted = all_c = 0.0
    i = j = 0
    while i + 1 < len(B) and j + 1 < len(C):
        if B[i + 1, 0] == B[i, 0]:
            i += 1
            continue
        if C[j + 1, 0] == C[j, 0]:
            j += 1
            continue
        assert B[i, 0] == C[j, 0] and B[i + 1, 0] == C[j + 1, 0]
        dt = (B[i + 1, 0] - B[i, 0]) / 3600
        for k in range(F.shape[1]):
            all_c += dt * G[j, k, 1]
            if F[i, k, 3] and G[j, k, 3]:
                den += dt * F[i, k, 1]
                num += dt * G[j, k, 1]
                weighted += dt * G[j, k, 1] * F[i, k, 6] / G[j, k, 6]
        i += 1
        j += 1
    return den, num, weighted, all_c


@njit(cache=True)
def solve(g, T, dt, tau, k, half, rhalf, law, link, rec, r, control, path):
    A, L, v, km, p0, gc, q, noise, access = g
    residual = p0 * (1 - r)
    log, f, tape, samples, dead, action, truth, p, S, factor, live = e.soak(
        A,
        L,
        v,
        km,
        residual,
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
        0.1,
        control,
        path,
        -1,
        0,
        300,
    )
    # Before relief the copy has original prestress, intact tissue and no drift.
    t0, u0 = fiber(0.0, p0, A, L, v, np.ones(len(A)), np.ones(len(A), np.bool_))
    ton, uon = fiber(0.0, residual, A, L, v, np.ones(len(A)), np.ones(len(A), np.bool_))
    last = log[-1].copy()
    z = last[1]
    endp = p0 * 2 ** (-last[0] / (3600 * rhalf)) if rhalf > 0 else p0.copy()
    toff, uoff = fiber(z, p, A, L, v, S, live)
    t1, u1 = fiber(z, endp, A, L, v, S, live)
    post = e.reaction(z, last[2], A, L, v, km * A[live].sum() / A.sum(), endp, live, S)[0]
    for i in range(len(A)):
        if live[i] and e.energy(z, L[i], v[i], endp[i], km / A.sum()) >= gc[i] * factor[i]:
            raise ValueError("rupture on restoration")
    last[3] = post
    tr, ok = e.extract(
        A, L, v, km, gc, endp, S, factor, live, last, tau, rec, 0.002 * dt / 300, 0.60
    )
    early = not live.any()
    assert early == (len(tr) == 0)
    peak = np.nan
    whole = max(0.0, log[:, 3].max(), post)
    finish = last[0] + 0.1 if early else np.nan
    work = last[5]
    pos = last[6]
    failures = 0
    if len(tr):
        whole = max(whole, tr[:, 3].max())
        work = tr[-1, 5]
        pos = tr[-1, 6]
        failures = np.sum(tr[:, 4] == 7)
        if ok:
            peak = max(0.0, tr[tr[:, 4] >= 6, 3].max())
            finish = tr[-1, 0]
    if control == 2:
        assert np.max(np.abs(path - tape)) < 1e-13
    else:
        assert np.max(np.abs(log[:, 3] + e.K * log[:, 1])) < 1e-10
    vals = np.array(
        [
            peak,
            whole,
            work,
            pos,
            finish,
            last[0],
            1.0 * early,
            1.0 * (not early and not ok),
            np.sum((1 - S) * A) / A.sum(),
            A[live].sum() / A.sum(),
            np.sum(A * S * live) / A.sum(),
            np.sum(A * factor * live) / A.sum(),
            np.sum(A * f[-1, :, 4]) / A.sum(),
            float(np.sum(~live)),
            float(failures),
            t0,
            ton,
            toff,
            t1,
            uon - u0,
            u1 - uoff,
            z,
            last[2],
            post,
            np.abs(log[1:, 1] - log[:-1, 1]).sum(),
        ]
    )
    return vals, log, f, tape, tr


cols = "peak_N whole_N net_mJ positive_mJ release_s soak_s early censored cut area stiffness strength dose_h lost ruptures T0_N Ton_N Toff_N Trestored_N on_mJ off_mJ z_mm memory_mm restored_N travel_mm".split()


@njit(cache=True)
def reg(A, f, ids):
    u = np.empty((len(ids), 3, 7))
    for t, i in enumerate(ids):
        for k in range(3):
            m = len(A) // 3
            a = A[k * m : (k + 1) * m]
            x = f[i, k * m : (k + 1) * m]
            u[t, k, 0] = np.sum(a * x[:, 0]) / a.sum()
            u[t, k, 1] = x[:, 1].sum()
            for h in range(2, 7):
                u[t, k, h] = np.sum(a * x[:, h]) / a.sum()
    return u


def arm(d, g, r, active=True, path=None):
    return solve(
        g,
        d.hours * 3600,
        d.dt,
        float(d.tau),
        d.k if active else 0.0,
        float(d.half),
        float(d.residual_half),
        d.law,
        d.link,
        float(d.rec),
        r,
        0 if path is None else 2,
        np.zeros((1, 3)) if path is None else path,
    )
