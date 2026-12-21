"""Sampled quasi-static fixture. All poses are in the Task 5 local frame."""

import numpy as np
from numba import njit
from mechanics import e, sites, E, H, J, BOX, norm, rotate


@njit(cache=True)
def field(s, p, v):
    r, n, L, A, ids = s
    w = v[3:]
    th = np.sqrt(w @ w)
    a = np.sinc(th / np.pi)
    b = 0.5 * np.sinc(0.5 * th / np.pi) ** 2
    # E-weighted tension, signed strain integral, wrench, local extrema, axial tangent
    out = np.zeros((48, 11))
    out[:, 8] = -1.0
    for i in range(len(A)):
        j = ids[i]
        x, y, z = r[i]
        rx = w[1] * z - w[2] * y
        ry = w[2] * x - w[0] * z
        rz = w[0] * y - w[1] * x
        u = a * rx + b * (w[1] * rz - w[2] * ry)
        h = a * ry + b * (w[2] * rx - w[0] * rz)
        m = a * rz + b * (w[0] * ry - w[1] * rx)
        dx = u + v[0] - L[i] * n[i, 0]
        dy = h + v[1] - L[i] * n[i, 1]
        dz = m + v[2] - L[i] * n[i, 2]
        length = np.sqrt(dx * dx + dy * dy + dz * dz)
        strain = length / L[i] - 1 + p[j]
        stress = e.tension(strain)
        T = A[i] * stress
        out[j, 0] += T
        out[j, 1] += strain * A[i]
        out[j, 2] += T * dx / length
        out[j, 3] += T * dy / length
        out[j, 4] += T * dz / length
        out[j, 5] += T * ((y + h) * dz - (z + m) * dy) / length
        out[j, 6] += T * ((z + m) * dx - (x + u) * dz) / length
        out[j, 7] += T * ((x + u) * dy - (y + h) * dx) / length
        out[j, 8] = max(out[j, 8], strain)
        out[j, 9] = max(
            out[j, 9],
            0.5 * L[i] * (E * max(0.0, strain) ** 2 + H * max(0.0, strain - J) ** 2),
        )
        zdir = dz / length
        out[j, 10] += A[i] * (
            (E * (strain > 0) + H * (strain > J)) * zdir**2 / L[i]
            + stress * (1 - zdir**2) / length
        )
    return out


@njit(cache=True)
def loads(f, b, S, M, k, v, mem):
    F = np.zeros(6)
    for i in range(6):
        F[i] = k * (1 if i < 3 else 25) * (v[i] + 0.541 * (v[i] - mem[i]))
        for j in range(48):
            if M[j]:
                F[i] += b * S[j] * f[j, 2 + i]
    return F


@njit(cache=True)
def rampmem(v, x, m, dt, tau):
    # 1 s readback delay, 1 s linear move, remainder held
    before = v + (m - v) * np.exp(-1 / tau)
    after = e.lag(before, v, x, 1.0, tau)
    return before, after, x + (after - x) * np.exp(-(dt - 2) / tau)


@njit(cache=True)
def integrate(
    s,
    g,
    T,
    dt,
    tau,
    half,
    k,
    rhalf,
    law,
    link,
    control,
    targets,
    noise,
    err,
    sensor,
    forced,
):
    A, L, vz, km, initial, gc, q, enc, access = g
    total = A.sum()
    b = total / s[3].sum()
    p = initial.copy()
    N = T // dt
    S = np.ones(48)
    M = np.ones(48, np.bool_)
    factor = np.ones(48)
    dose = np.zeros(48)
    death = np.zeros(48)
    x = np.zeros(6)
    mem = np.zeros(6)
    act = -1
    tr = np.zeros((N, 38))
    # patch snapshots during all positive-duration intervals
    fs = np.zeros((N, 48, 9))
    reading = np.full((N, 6), np.nan)
    f = field(s, p, x)
    work = pos = 0.0
    maxfrac = 0.0
    for i in range(N):
        t = i * dt
        old = x.copy()
        stiffness = km * A[M].sum() / total
        if control <= 1:
            # Passive target equilibrated with this tick's state and end-hold memory.
            if control == 1 and t > 0 and t % 300 == 0 and act < 0:
                reading[i, 2] = 0.02 * np.round((old[2] * 1000 + enc[t // 300]) / 0.02)
                if abs(reading[i, 2]) >= sensor - 1e-12:
                    act = t
            if act >= 0:
                x[2] = 0.0
            else:
                ff = f
                for it in range(12):
                    mm = rampmem(old, x, mem, dt, tau)[2]
                    res = loads(ff, b, S, M, stiffness, x, mm)[2] + e.K * x[2]
                    if abs(res) < 1e-11:
                        break
                    deriv = e.K + stiffness * (
                        1
                        + 0.541 * tau * (-np.expm1(-1 / tau)) * np.exp(-(dt - 2) / tau)
                    )
                    for j in range(48):
                        if M[j]:
                            deriv += b * S[j] * ff[j, 10]
                    x[2] -= res / deriv
                    ff = field(s, p, x)
                else:
                    raise ValueError("unbalanced")
        elif control == 2:
            x = targets[i].copy()
        elif i % (N // 4) == 0:
            h = i // (N // 4)
            for j in range(6):
                # Encoder linear units micrometres, angular units mrad
                scale = 0.02 if j < 3 else 0.002
                reading[i, j] = (
                    scale
                    * err
                    * np.round(
                        (old[j] * 1000 + noise[h, j] * scale * err) / (scale * err)
                    )
                )
                x[j] = min(
                    BOX[j], max(-BOX[j], old[j] + targets[h, j] - reading[i, j] * 0.001)
                )
        diff = x - old
        before, after, newmem = rampmem(old, x, mem, dt, tau)
        post = field(s, p, x) if np.any(diff != 0) else f
        preF = loads(f, b, S, M, stiffness, old, before)
        postF = loads(post, b, S, M, stiffness, x, after)
        endF = loads(post, b, S, M, stiffness, x, newmem)
        dw = 0.5 * ((preF + postF) @ diff)
        work += dw
        pos += max(0.0, dw)
        tr[i, 0:6] = x
        tr[i, 6:12] = preF
        tr[i, 12:18] = postF
        tr[i, 18:24] = endF
        tr[i, 24:30] = newmem
        tr[i, 30] = work
        tr[i, 31] = pos
        tr[i, 32] = A[M].sum() / total
        tr[i, 33] = np.sum(A * (1 - S)) / total
        # Two seconds left quadrature (delay and ramp), then post-pose hold.
        wa = e.integral(t, t + 2, half)
        wb = e.integral(t + 2, t + dt, half)
        for j in range(48):
            fs[i, j, 0] = f[j, 0] * b * M[j]
            fs[i, j, 1] = post[j, 0] * b * M[j]
            fs[i, j, 2] = S[j]
            fs[i, j, 3] = M[j]
            y0 = f[j, 1] * b / A[j]
            y1 = post[j, 1] * b / A[j]
            fs[i, j, 4] = y0
            fs[i, j, 5] = y1
            fs[i, j, 6] = max(f[j, 8], post[j, 8]) if M[j] else 0.0
            fs[i, j, 7] = dose[j]
            fs[i, j, 8] = factor[j]
            tr[i, 34] += fs[i, j, 0] * S[j]
            tr[i, 35] += fs[i, j, 1] * S[j]
            tr[i, 36] = max(tr[i, 36], fs[i, j, 6])
            m0, c0 = e.rate(y0 if M[j] else 0.0, law, 0.5, 0.0)
            m1, c1 = e.rate(y1 if M[j] else 0.0, law, 0.5, 0.0)
            S[j] *= np.exp(-k * access[j] * (wa * m0 + wb * m1))
            dose[j] += access[j] * (wa * c0 + wb * c1) * (k > 0)
            if link > 0:
                factor[j] = max(0.2, S[j]) ** 2
            if M[j]:
                # Test both ends, pessimistically using post-step survival.
                Y = max(f[j, 9], post[j, 9]) + 0.5 * km / total * max(
                    old[:3] @ old[:3] + 25 * (old[3:] @ old[3:]),
                    x[:3] @ x[:3] + 25 * (x[3:] @ x[3:]),
                )
                maxfrac = max(maxfrac, Y / (gc[j] * factor[j]))
                if maxfrac >= 1:
                    raise ValueError("mechanical loss during soak")
                if (link == 2 and 1 - S[j] >= q[j]) or t + dt == forced:
                    M[j] = False
                    death[j] = t + dt
        tr[i, 37] = maxfrac
        mem = newmem
        if rhalf > 0:
            p = initial * 2 ** (-(t + dt) / (3600 * rhalf))
            f = field(s, p, x)
        else:
            f = post
        if not M.any():
            break
    return tr[: i + 1], fs[: i + 1], reading[: i + 1], death, S, M, factor, p, dose, act


def constraints(s, g, tr):
    # Interpolate the pose vector, including return. Exponential is 1-Lipschitz
    # from rotation-vector speed to angular speed. Use a full-surface radius of 10 mm.
    path = np.vstack([np.zeros(6), tr[:, :6], np.zeros(6)])
    v = norm(path[:, :3], axis=1)
    w = norm(path[:, 3:], axis=1)
    speed = norm(np.diff(path[:, :3], axis=0), axis=1)
    turn = norm(np.diff(path[:, 3:], axis=0), axis=1)
    gap = 0.040 - (v + 10 * w).max()
    assert gap > 0.020 and (abs(path) <= BOX + 1e-12).all()
    assert (speed + 10 * turn).max() <= 0.04 and turn.max() <= 0.0022
    forces = tr[:, 6:24].reshape(-1, 6)
    # Continuous envelope, including memory, eigenstrain, arbitrary live sets & return.
    r, n, L, a, j = s
    A, _, _, km, p, gc, *_ = g
    b = A.sum() / a.sum()
    # Convex norm along the endpoint chord plus max exponential interpolation error.
    radius = norm(r, axis=1)
    disp = np.zeros(len(a))
    for h in np.unique(path, axis=0):
        disp = np.maximum(
            disp, norm(r @ (rotate(h[3:])[0] - np.eye(3)).T + h[:3], axis=1)
        )
    disp += radius * turn.max() ** 2 / 8 + 1e-12
    lim = p[j] + disp / L
    tension = b * a @ (E * lim + H * np.maximum(lim - J, 0))
    fcap = km * 2.082 * v.max() + tension
    mcap = km * 25 * 2.082 * w.max() + b * (a * radius) @ (
        E * lim + H * np.maximum(lim - J, 0)
    )
    energy = 0.5 * (
        km / A.sum() * (v.max() ** 2 + 25 * w.max() ** 2)
        + L * (E * lim**2 + H * np.maximum(lim - J, 0) ** 2)
    )
    ratio = (energy / (gc[j] * 0.04)).max()
    assert tr[:, 37].max() < 1 and ratio < 1 and fcap < 2 and mcap < 12, (
        ratio,
        fcap,
        mcap,
    )
    return dict(
        gap_mm=gap,
        point_mm_s=(speed + 10 * turn).max(),
        rad_s=turn.max(),
        force_cap_N=fcap,
        moment_cap_Nmm=mcap,
        energy_cap=ratio,
        peak_force_N=norm(forces[:, :3], axis=1).max(),
        peak_torque_Nmm=norm(forces[:, 3:], axis=1).max(),
        travel_mm=speed.sum(),
        travel_rad=turn.sum(),
        max_strain=tr[:, 36].max(),
        strain_cap=lim.max(),
    )


def simulate(
    d, seed, control=0, targets=None, active=True, err=1.0, forced=-1, limit=0.60
):
    g = e.data(d, seed)
    s = sites(d.mesh)
    n = d.hours * 3600 // d.dt
    assert n % 4 == 0
    if targets is None:
        targets = np.zeros((n, 6))
    if control == 2:
        assert targets.shape == (n, 6)
    if control == 3:
        assert targets.shape == (4, 6)
    noise = np.random.default_rng(seed + 500000).uniform(-0.5, 0.5, (4, 6))
    tr, fs, read, death, S, M, factor, p, dose, act = integrate(
        s,
        g,
        n * d.dt,
        d.dt,
        d.tau,
        d.half,
        d.k if active else 0.0,
        d.residual_half,
        d.law,
        d.link,
        control,
        np.ascontiguousarray(targets),
        noise,
        err,
        d.sensor,
        forced,
    )
    info = constraints(s, g, tr)
    A, L, v, km, _, gc = g[:6]
    t = len(tr) * d.dt
    x = tr[-1, :6]
    mem = tr[-1, 24:30]
    k = km * A[M].sum() / A.sum()
    # Use the existing reduced engine from the start of the return.
    # Replace its return work with the 6-axis version, preserving axial memory.
    fz = e.reaction(x[2], mem[2], A, L, v, k, p, M, S)[0]
    state = np.array([t, x[2], mem[2], fz, 0.0, *tr[-1, 30:32]])
    pull, ok = e.extract(
        A, L, v, km, gc, p, S, factor, M, state, d.tau, d.rec, 0.002 * d.dt / 300, limit
    )
    early = not M.any()
    assert early == (len(pull) == 0)
    whole = max(0.0, tr[:, [8, 14, 20]].max())
    peak = release = np.nan
    net, pos = state[5:]
    if early:
        release = t + 0.1
    else:
        f = field(s, p, x)
        F = loads(f, A.sum() / s[3].sum(), S, M, k, x, mem)
        start = F.copy()
        endF = loads(
            field(s, p, np.zeros(6)),
            A.sum() / s[3].sum(),
            S,
            M,
            k,
            np.zeros(6),
            e.lag(mem, x, np.zeros(6), 1.0, d.tau),
        )
        # Fold rotation and lateral work into return. Axial reduced quadrature
        # is kept for the full pull. Return correction uses endpoint trapezoid.
        extra = -0.5 * ((start + endF) @ x - (start[2] + endF[2]) * x[2])
        frac = np.minimum(np.arange(1, len(pull) + 1) / 40, 1.0)
        pull[:, 5] += extra * frac
        pull[:, 6] += max(0.0, extra) * frac
        whole = max(whole, pull[:, 3].max(), start[2])
        net, pos = pull[-1, 5:7]
        if ok:
            peak = max(0.0, pull[pull[:, 4] >= 6, 3].max())
            release = pull[-1, 0]
    info.update(
        peak_N=peak,
        whole_N=whole,
        release_s=release,
        net_mJ=net,
        positive_mJ=pos,
        soak_mJ=state[5],
        soak_positive_mJ=state[6],
        early=int(early),
        censored=int(not early and not ok),
        seconds=t,
        action_s=act,
        cut=A @ (1 - S) / A.sum(),
        area=A @ M / A.sum(),
        stiffness=A @ (M * S) / A.sum(),
        strength=A @ (M * factor) / A.sum(),
        dose_h=A @ dose / A.sum(),
        lost=sum(~M),
        ruptured=sum(pull[:, 4] == 7),
        T0_N=tr[0, 34],
        integral_Nh=(tr[:, 34] * 2 + tr[:, 35] * (d.dt - 2)).sum() / 3600,
    )
    return dict(row=info, path=tr, patch=fs, read=read, loss=death, pull=pull, S=S, M=M)


def tests():
    d = e.Design(hours=1)
    for forced, limit in [(600, 0.60), (-1, 0.01), (-1, 0.60)]:
        y = simulate(d, 95000, forced=forced, limit=limit)["row"]
        assert bool(y["early"]) == (forced == 600) and bool(y["censored"]) == (
            limit == 0.01
        )
        assert np.isnan(y["peak_N"]) == (forced == 600 or limit == 0.01)
    assert not e.released(True, True, 1.0) and not e.released(True, False, 0.099)
    print("PASS early stop, retained, censored, contact, confirmation")


if __name__ == "__main__":
    tests()
