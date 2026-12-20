"""Summaries use the paired specimen, clustered by replay exchange pair."""

from dataclasses import asdict
from trial import *

DESIGNS = [
    Design("protect"),
    Design("vehicle", "flat", "vehicle"),
    Design("flat", "flat"),
    Design("saturate", "saturate"),
    Design("minimum", "minimum"),
    Design("accelerate", "accelerate"),
    Design("access_only", "flat", "mimic"),
    Design("recruited", mapping="recruited"),
    Design("energy", mapping="energy"),
    Design("quadratic", power=2),
    Design("strength", strength=2),
    Design("fatigue", fatigue=True),
    Design("deep", depth=0.009),
    Design("shallow", depth=0.003),
    Design("short", duration=1),
    Design("long", duration=3),
    Design("delayed", latency=0.15),
    Design("faster_sensor", cadence=0.05),
    Design("noisy", noise=0.001, sensor_bound=1.5),
    Design("soft", K=60),
    Design("stiff", K=240),
    Design("slow_pull", speed=0.05),
    Design("fast_pull", speed=0.2),
    Design("long_recovery", recovery=100),
    Design("elastic", branch=0.0),
    Design("coarse", mesh="coarse"),
    Design("refined", mesh="refined"),
    Design("fine_dt", dt=0.025),
    Design("fatigue_fine", dt=0.025, fatigue=True),
    Design("fatigue_flat", "flat", fatigue=True),
]
METRICS = [
    "final_peak_N",
    "whole_peak_N",
    "total_net_mJ",
    "total_positive_mJ",
    "release_clock_s",
    "early",
    "cleaved",
    "ruptured_area",
] + [name + "_" + what for name in REG for what in ["cleaved", "ruptured"]]


def summaries(t):
    aligned = t[t.arm == "retreat"].set_index("seed")
    shared = aligned.confirmed
    rows = []
    stats = []
    counts = np.random.default_rng(8401).multinomial(N // 2, [2 / N] * (N // 2), size=5000)
    for arm in ["continue", "pause", "replay"]:
        b = t[t.arm == arm].set_index("seed")
        diff = aligned[METRICS].astype(float) - b[METRICS].astype(float)
        done = ~aligned.censored & ~b.censored & aligned.reached_pull & b.reached_pull
        equal = (aligned.backward_mm - b.backward_mm).abs() < 1e-10
        masks = {"policy": np.ones(N, bool), "confirmed": shared & done}
        if arm == "replay":
            masks["equal_motion"] = shared & done & equal
            masks["different_time"] = shared & done & equal & (aligned.action_s != b.action_s)
        rows.append(
            diff.assign(
                comparator=arm,
                confirmed=shared,
                complete=done,
                same_backward=equal,
                retreat_s=aligned.action_s,
                other_s=b.action_s,
            ).reset_index()
        )
        for group, keep in masks.items():
            weights = np.repeat(counts, 2, axis=1)[:, keep]
            weights = weights[weights.sum(1) > 0]
            selected = diff.loc[keep]
            if not len(selected):
                continue
            assert not selected.isna().any().any()
            boot = weights @ selected.to_numpy() / weights.sum(1)[:, None]
            for j, k in enumerate(METRICS):
                x = selected[k]
                stats.append(
                    dict(
                        comparator=arm,
                        subset=group,
                        metric=k,
                        n=len(x),
                        mean=x.mean(),
                        median=x.median(),
                        min=x.min(),
                        max=x.max(),
                        lower=(x < -1e-10).sum(),
                        higher=(x > 1e-10).sum(),
                        **{
                            f"p{q:g}": np.percentile(boot[:, j], q)
                            for q in [0.5, 2.5, 5, 95, 97.5, 99.5]
                        },
                    )
                )
    return pd.concat(rows), pd.DataFrame(stats)


def aligned(d, runs, t):
    rows = []
    traces = []
    ra = runs["retreat"]
    s = ra["s"]
    lookup = {
        k: {round(h[0], 4): h for h in v["hist"] if h[1] == "regular"} for k, v in runs.items()
    }
    for i in np.flatnonzero(t[t.arm == "retreat"].confirmed.to_numpy()):
        action = ra["start"][i]
        tt = ra["lost"][i]
        times = tt[(tt > round((action - 0.4) * 100)) & (tt <= action * 100)]
        event = times.min()
        pre_z = ra["pre"][event][0][i, 0]
        post_z = lookup["retreat"][event / 100][3][i]
        at = round(action + d.latency + 0.2, 4)
        a = lookup["retreat"][at]
        b = lookup["continue"][at]
        same = (tt == 0) | (tt > action * 100)
        strains = [
            s.stretch(z) for z in (pre_z, post_z, lookup["retreat"][action][3][i], a[3][i], b[3][i])
        ]
        for j in np.flatnonzero(same):
            rows.append(
                dict(
                    seed=SEEDS[i],
                    patch=j,
                    region=REG[j // 16],
                    area_mm2=s.A[j],
                    event_s=event / 100,
                    command_s=action,
                    compare_s=at,
                    pre=strains[0][j],
                    post=strains[1][j],
                    before_motion=strains[2][j],
                    retreat=strains[3][j],
                    continued=strains[4][j],
                    broken_by_compare=a[6][i, j],
                    lost_later=tt[j] > action * 100,
                    cleaved_retreat=1 - a[5][i, j],
                    cleaved_continue=1 - b[5][i, j],
                )
            )
        if d.name != "protect":
            continue
        for arm, run in runs.items():
            for time, side, u, z, f, chem, dead in run["hist"]:
                if side == "pre" and round(time * 100) not in tt:
                    continue
                for j, name in enumerate(REG):
                    mask = same & (np.arange(48) // 16 == j)

                    def avg(x):
                        return np.average(x[mask], weights=s.A[mask])

                    traces.append(
                        dict(
                            seed=SEEDS[i],
                            arm=arm,
                            region=name,
                            time_s=time,
                            side=side,
                            since_loss_s=time - event / 100,
                            motor_mm=u[i],
                            root_mm=z[i],
                            force_N=f[i],
                            survivor_strain=avg(s.stretch(z[i])),
                            cleaved=avg(1 - chem[i]),
                            failed=avg(dead[i]),
                        )
                    )
    return pd.DataFrame(rows), pd.DataFrame(traces)


def audit_hits(d, a, b):
    out = []
    for arm in ARMS:
        v = a[a.arm == arm]
        events = b[(b.arm == arm) & (b.stage == "conditioning")].copy()
        ticks = np.rint(events.clock_s.to_numpy() * 1000).astype(int)
        events["bin"] = (ticks - 1) // round(d.cadence * 1000)
        # One positive call per hold, credit the first eligible event bin only.
        groups = events.groupby(["seed", "bin"]).clock_s.min().reset_index()
        tp = 0
        for h in v[v.hit].itertuples():
            g = groups[
                (groups.seed == h.seed)
                & (groups.clock_s > h.hold_end_s - 0.4 + 1e-8)
                & (groups.clock_s <= h.confirmation_s - d.cadence + 1e-8)
            ]
            tp += int(len(g) > 0)
        out.append(
            dict(
                arm=arm,
                true_groups=len(groups),
                hits=v.hit.sum(),
                true_calls=tp,
                false_calls=v.hit.sum() - tp,
                misses=len(groups) - tp,
                first=v["first"].sum(),
                first_eligible=v.eligible.sum(),
                commands=v.actuated.sum(),
                repeat=(v.hit & ~v["first"]).sum(),
            )
        )
    return pd.DataFrame(out)


def main():
    results = {}
    designs = []

    def add(name, df, d):
        results.setdefault(name, []).append(df.assign(design=d.name))

    thresholds = [calibrate(d) for d in DESIGNS]
    for d, (worst, th) in zip(DESIGNS, thresholds):
        designs.append(dict(**asdict(d), worst_sham_N=worst, threshold_N=th))
        runs, t, a, b = simulate(d, th)
        diff, stats = summaries(t)
        survivors, trace = aligned(d, runs, t)
        for name, data in [
            ("extractions", t),
            ("detections", a),
            ("losses", b),
            ("pairs", diff),
            ("analysis", stats),
            ("detector_audit", audit_hits(d, a, b)),
            ("survivors", survivors),
        ]:
            add(name, data, d)
        if d.name == "protect":
            trace.to_csv(
                OUT / "aligned.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
            )
        print(
            d.name,
            th,
            stats.query(
                "metric=='final_peak_N' and comparator=='continue' and subset=='confirmed'"
            )[["n", "mean"]].values,
            flush=True,
        )
    pd.DataFrame(designs).to_csv(OUT / "designs.csv", index=False)
    for name, parts in results.items():
        data = pd.concat(parts, ignore_index=True)
        if len(data) > 5000:
            data.to_csv(
                OUT / (name + ".csv.gz"), index=False, compression={"method": "gzip", "mtime": 0}
            )
        else:
            data.to_csv(OUT / (name + ".csv"), index=False)


if __name__ == "__main__":
    main()
