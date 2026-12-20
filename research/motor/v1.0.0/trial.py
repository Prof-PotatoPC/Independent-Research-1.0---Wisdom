"""Matched experiment. The detector has no access to simulated loss labels."""

from model import *

SEEDS = np.arange(31000, 31000 + N)
PARTNER = np.arange(N) ^ 1


def mean3(x, w):
    return np.array(
        [np.average(a, weights=b, axis=1) for a, b in zip(np.split(x, 3, axis=1), np.split(w, 3))]
    ).T


def heard(scores, d, threshold):
    # The decision is latched at the first pair of consecutive positive readings.
    return decision(scores, d, threshold)


def eligibility(detached, contact, free_for):
    return detached & np.logical_not(contact) & (free_for >= 0.1 - 1.0e-9)


def condition(d, arm, threshold, donor=None):
    s, clock, timer, noise = setup(d, SEEDS)
    tstep = round(d.dt * 1000)
    start = np.full(N, -1.0) if donor is None else donor[PARTNER].copy()
    trigger = np.full(N, -1.0)
    f = np.zeros((N, 1))
    peak = f.copy()
    u = f.copy()
    work = f.copy()
    positive = f.copy()
    logs = []
    hist = []
    lost_at = np.zeros_like(clock, dtype=float)
    pre = {}
    backward = u.copy()
    total = u.copy()

    def save(t, f, side, cmd):
        hist.append(
            (t, side, cmd[:, 0].copy(), s.z[:, 0].copy(), f[:, 0].copy(), s.s.copy(), s.dead.copy())
        )

    save(0, f, "regular", u)
    for ms in range(tstep, 10001, tstep):
        tick = ms / 10
        t = tick / 100
        cmd = command(t, start, d, arm == "pause")[:, None]
        before = s.step(cmd, d.dt)
        du = cmd - u
        total += abs(du)
        backward += np.maximum(-du, 0)
        dw = 0.5 * (before + f) * du
        positive += np.maximum(dw, 0)
        work += dw
        u = cmd
        peak = np.maximum(peak, before)
        f = before
        timer -= d.dt * (s.z / 0.02) ** 2
        lost = ((clock == tick) | (timer <= 0)) & ~s.dead
        if lost.any():
            lost_at[lost] = tick
            pre[tick] = (s.z.copy(), before.copy())
            if d.name == "protect":
                save(t, before, "pre", u)
            f = s.loss(lost, u)
            peak = np.maximum(peak, f)
        save(t, f, "regular", u)
        p = tick % 100 or 100
        if p < 60 or p % round(100 * d.cadence):
            continue
        y = observe(f, noise, int(tick), d)
        if p == 60:
            samples = []
        samples.append(y)
        if p != 100:
            continue
        score, when = heard(samples, d, threshold)
        now = t
        ok = np.isfinite(when)
        first = ok & (trigger < 0)
        trigger[first] = now
        allowed = first & (now >= 3) & (now + d.duration <= 10)
        if arm in ["retreat", "pause"]:
            start[allowed] = now
        logs.append((now, score, when, first, allowed, np.array(samples)))
    assert np.isclose(ms / tstep * d.dt, 10.0)
    if d.access == "matched":
        np.testing.assert_allclose(s.dose, 10.0, rtol=0, atol=1e-12)
    assert np.allclose(u, 0.03) and np.allclose(total[:, 0], 0.03 + 2 * backward[:, 0])
    assert not s.dead.all(1).any()
    # Audit against hidden events only after all decisions have been made.
    audit = []
    for now, score, when, first, allowed, readings in logs:
        for i in range(N):
            elapsed = when[i]
            dt = now - 0.4 + elapsed
            match = (lost_at[i] > round((now - 0.4) * 100)) & (
                lost_at[i]
                <= round((now - 0.4 + (elapsed - d.cadence if np.isfinite(elapsed) else 0.4)) * 100)
            )
            audit.append(
                dict(
                    seed=SEEDS[i],
                    hold_end_s=now,
                    drop_N=score[i],
                    threshold_N=threshold,
                    confirmation_s=dt,
                    hit=np.isfinite(elapsed),
                    first=first[i],
                    eligible=allowed[i],
                    actuated=bool(arm in ["retreat", "pause"] and allowed[i]),
                    matched_partial=bool(
                        np.isfinite(elapsed) and match.any() and (lost_at[i] == 0).any()
                    ),
                    readings_N=" ".join(f"{v:.3f}" for v in readings[:, i]),
                )
            )
    audit = pd.DataFrame(audit)
    return dict(
        s=s,
        hist=hist,
        pre=pre,
        audit=audit,
        lost=lost_at,
        trigger=trigger,
        start=start,
        f=f,
        peak=peak,
        work=work,
        positive=positive,
        total=total,
        backward=backward,
    )


def pull(d, run):
    s = run["s"]
    if d.strength:
        s.thresholds()
        assert (s.crit > s.z).all()
    z0 = s.z.copy()
    f = run["f"]
    columns = {}

    def root(z, dt):
        nonlocal f
        s.a = memory(s.a, s.z, z, dt)
        dw0 = f
        dz = z - s.z
        s.z = z
        f = s.force(z, s.a)[0]
        return 0.5 * (dw0 + f) * dz

    # Take over at actual pose. Isolate preloaded actuator at fixed root position.
    spring = f * f / (2 * d.K)
    columns["spring_handoff_mJ"] = spring
    columns["conditioning_net_mJ"] = run["work"]
    columns["conditioning_positive_mJ"] = run["positive"]
    columns["conditioning_peak_N"] = run["peak"]
    peak = run["peak"].copy()
    for stage, seconds in [("return", 1.0), ("recovery", d.recovery)]:
        net = np.zeros_like(f)
        pos = net.copy()
        high = f.copy()
        for j in range(1, round(seconds / d.dt) + 1):
            z = z0 * (1 - j / round(seconds / d.dt)) if stage == "return" else z0 * 0.0
            dw = root(z, d.dt)
            net += dw
            pos += np.maximum(dw, 0)
            high = np.maximum(high, f)
        peak = np.maximum(peak, high)
        columns[stage + "_net_mJ"] = net
        columns[stage + "_positive_mJ"] = pos
        columns[stage + "_peak_N"] = high
    assert np.max(abs(s.z)) == 0
    columns["memory_at_pull_mm"] = s.a.copy()
    # Merge all crossing positions with regular root samples. Both sides at each jump.
    dz = 0.002 * d.dt / 0.05
    limit = min(0.50, d.limit)
    grid = np.arange(dz, limit, dz)
    steps = np.sort(
        np.c_[np.broadcast_to(grid, (N, len(grid))), np.minimum(s.crit, limit), np.full(N, limit)],
        1,
    )
    net = f * 0
    pos = f * 0
    high = f * 0
    when = f * 0
    drop_at = np.full_like(s.s, np.nan)
    detach = np.full_like(f, np.nan)
    for x in steps.T:
        z = x[:, None]
        dw = root(z, (z - s.z) / d.speed)
        net += dw
        pos += np.maximum(dw, 0)
        when = np.where(f > high, z, when)
        high = np.maximum(high, f)
        broken = (s.crit <= z) & ~s.dead
        if broken.any():
            drop_at[broken] = s.crit[broken]
            s.dead |= broken
            f = s.force(z, s.a)[0]
            detach = np.where(s.dead.all(1, keepdims=True) & np.isnan(detach), z, detach)
    # Last loss opens a contact-free corridor. Confirm for one 0.1 s resolution interval.
    # Beyond the last loss the reaction is identically zero.
    clear = eligibility(np.isfinite(detach), False, (d.limit - detach) / d.speed)
    rel = np.where(clear, detach / d.speed + 0.1, np.nan)
    columns.update(
        final_net_mJ=net,
        final_positive_mJ=pos,
        observed_final_N=high,
        final_peak_N=np.where(clear, high, np.nan),
        peak_at_mm=when,
        whole_peak_N=np.maximum(peak, high),
        detach_mm=detach,
        release_mm=rel * d.speed,
        release_from_pull_s=rel,
        release_clock_s=11 + d.recovery + rel,
        censored=~clear,
        early=np.zeros_like(clear),
        reached_pull=np.ones_like(clear),
        total_net_mJ=run["work"] + columns["return_net_mJ"] + net,
        total_positive_mJ=run["positive"] + columns["return_positive_mJ"] + pos,
        full_clearance_clock_s=np.where(
            clear & (d.limit >= 10.5), 11 + d.recovery + 10.5 / d.speed, np.nan
        ),
    )
    return {k: v[:, 0] for k, v in columns.items()}, drop_at


def frames(d, arm, r):
    s = r["s"]
    initial = r["hist"][-1]
    audit = r["audit"]
    hit = audit[audit["first"] & audit.matched_partial].seed
    out = dict(
        seed=SEEDS,
        arm=arm,
        trigger_hold_end_s=r["trigger"],
        action_s=r["start"],
        confirmed=np.isin(SEEDS, hit) & (r["trigger"] >= 3) & (r["trigger"] + d.duration <= 10),
        donor_seed=SEEDS[PARTNER] if arm == "replay" else -1,
        z_end_mm=s.z[:, 0],
        exposure_s=10.0,
        motor_path_mm=r["total"][:, 0],
        backward_mm=r["backward"][:, 0],
        count_lost=s.dead.sum(1),
        cleaved=(1 - s.s) @ s.W,
        ruptured_area=s.dead @ s.W,
        relative_dose_s=s.dose @ s.W,
    )
    for k, x in [("cleaved", 1 - s.s), ("ruptured", s.dead), ("dose_s", s.dose)]:
        for name, val in zip(REG, mean3(x, s.W).T):
            out[name + "_" + k] = val
    ends, final = pull(d, r)
    out.update(ends)
    assert np.array_equal(s.s, initial[5])
    return pd.DataFrame(out), final


def events(d, arm, r, final):
    rows = []
    for i, seed in enumerate(SEEDS):
        ticks = r["lost"][i]
        for t in np.unique(ticks[ticks > 0]):
            z, f = r["pre"][t]
            ids = np.flatnonzero(ticks == t)
            rows.append(
                dict(
                    seed=seed,
                    arm=arm,
                    stage="conditioning",
                    clock_s=t / 100,
                    cause="timer" if d.fatigue else "prescribed",
                    z_mm=z[i, 0],
                    patches=" ".join(map(str, ids)),
                    count=len(ids),
                    force_before_N=f[i, 0],
                )
            )
        for j in np.flatnonzero(np.isfinite(final[i])):
            rows.append(
                dict(
                    seed=seed,
                    arm=arm,
                    stage="pull",
                    clock_s=11 + d.recovery + final[i, j] / d.speed,
                    cause="mechanical",
                    z_mm=final[i, j],
                    patches=str(j),
                    count=1,
                )
            )
    return pd.DataFrame(rows)


def simulate(d, th):
    runs = {}
    tables = []
    logs = []
    hidden = []
    for arm in ARMS:
        donor = runs["retreat"]["start"] if arm == "replay" else None
        r = runs[arm] = condition(d, arm, th, donor)
        table, final = frames(d, arm, r)
        tables.append(table)
        logs.append(r["audit"].assign(arm=arm))
        hidden.append(events(d, arm, r, final))
    assert np.array_equal(runs["retreat"]["trigger"], runs["continue"]["trigger"])
    for key in ["retreat", "pause"]:
        for left, right in zip(runs["continue"]["hist"], runs[key]["hist"]):
            common = (runs[key]["start"] < 0) | (left[0] <= runs[key]["start"])
            for u, v in zip(left[2:], right[2:]):
                assert np.array_equal(u[common], v[common])
    for arm in ARMS:
        assert np.array_equal(runs[arm]["s"].gc, runs["continue"]["s"].gc)
        assert np.array_equal(runs[arm]["s"].stiff, runs["continue"]["s"].stiff)
    np.testing.assert_allclose(
        runs["replay"]["total"], runs["retreat"]["total"][PARTNER], atol=1e-12
    )
    return runs, *(
        pd.concat(parts, ignore_index=True).assign(design=d.name)
        for parts in [tables, logs, hidden]
    )
