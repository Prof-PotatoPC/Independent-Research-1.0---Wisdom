"""Within-release matched contrasts, seed resampling and equality checks."""

from common import *

laws = {
    "ref": "protect-20-16",
    "access": "access-20-16",
    "flat": "flat-20-16",
    "accel": "accelerate-20-16",
    "soft": "protect-link0",
    "fast": "fast_decay",
}
rng = np.random.default_rng(90513)
summary = []
checks = []
counts = []


def summarize(task, batch, case, policy, contrast):
    # Each pair is one draw. Never pool seeds across interventions or studies.
    a = contrast
    n = len(a)
    assert np.isfinite(a.to_numpy()).all()
    x = a.to_numpy()
    points = x.mean(0)
    draws = x[rng.integers(n, size=(5000, n))].mean(1)
    row = dict(task=task, batch=batch, case=case, policy=policy, n=n)
    for i, name in enumerate(a):
        row[name] = points[i]
        row[name + "_lo"], row[name + "_hi"] = np.quantile(draws[:, i], [0.025, 0.975])
    row["gain_pct"] = -100 * row["delta_N"] / row["B_N"]
    row["gain_lo"], row["gain_hi"] = np.quantile(
        -100
        * draws[:, a.columns.get_loc("delta_N")]
        / draws[:, a.columns.get_loc("B_N")],
        [0.025, 0.975],
    )
    summary.append(row)
    if policy != "wait":
        counts.append(
            dict(
                task=task,
                batch=batch,
                case=case,
                policy=policy,
                n=n,
                relief_and_more_cuts=sum((a.relief_pct > 0) & (a.cut_pp > 1e-8)),
                more_cuts_more_area=sum((a.cut_pp > 1e-8) & (a.area_pp > 1e-8)),
                relief_higher_peak=sum((a.relief_pct > 0) & (a.delta_N > 1e-8)),
                lower_area_higher_peak=sum((a.area_pp < -1e-8) & (a.delta_N > 1e-8)),
                more_cuts_no_area_change=sum(
                    (a.cut_pp > 1e-8) & (a.area_pp.abs() < 1e-8)
                ),
            )
        )


def identity(task, batch, kind, d, left, right, keys, cols, dose=None):
    # Use recorded within-group order to keep both sides of a rupture.
    def view(case):
        v = d[d.case == case].copy()
        v["ordinal"] = v.groupby(keys, sort=False).cumcount()
        return v.set_index(keys + ["ordinal"]).sort_index()

    a, b = view(left), view(right)
    assert len(a) > 0 and a.index.equals(b.index)
    numeric = a[cols].select_dtypes(include="number").columns
    for k in set(cols) - set(numeric):
        assert a[k].equals(b[k])
    change = (a[numeric] - b[numeric]).abs()
    assert change.notna().all().all()
    assert change.to_numpy().max() < 1e-9, (task, kind, change.max())
    checks.append(
        dict(
            task=task,
            batch=batch,
            table=kind,
            rows_each=len(a),
            columns=" / ".join(cols),
            max_abs_change=change.to_numpy().max(),
            max_activity_gap_h=(a[dose] - b[dose]).abs().max() if dose else np.nan,
        )
    )


def ideal(batch):
    d = read("relaxation", "runs_" + batch + ".csv.gz")
    d = d[(d.test == "base") & d.case.isin(laws.values())]
    assert not d.early.any() and not d.censored.any()
    identity(
        "9D",
        batch,
        "runs",
        d,
        laws["ref"],
        laws["access"],
        ["seed", "r"],
        ["peak_N", "cut", "area", "lost", "whole_N", "net_mJ"],
        "dose_h",
    )
    for name, fields in [
        (
            "events",
            [
                "s",
                "stage",
                "third",
                "force_N",
                "tension_N",
                "strain",
                "cut",
                "area",
                "stiffness",
            ],
        ),
        ("pulls", ["s", "stage", "force_N", "loss_id", "z_mm"]),
    ]:
        f = read("relaxation", name + "_" + batch + ".csv.gz")
        identity(
            "9D",
            batch,
            name,
            f[f.medium == "enzyme"],
            laws["ref"],
            laws["access"],
            ["seed", "r"],
            fields,
            "dose_h" if name == "events" else None,
        )
    for case, longname in laws.items():
        base = d[(d.case == longname) & (d.r == 0)].set_index("seed")
        for r in [0, 0.5, 0.75, 1]:
            x = d[(d.case == longname) & (d.r == r)].set_index("seed")
            assert base.index.equals(x.index)
            delta = x.peak_N - base.peak_N
            a = pd.DataFrame(
                dict(
                    B_N=base.peak_N,
                    C_N=x.peak_N,
                    delta_N=delta,
                    relief_pct=100 * (1 - x.fixed_weight_C_Nh / x.paired_B_Nh),
                    B_cut_pct=100 * base.cut,
                    cut_pp=100 * (x.cut - base.cut),
                    B_area_pct=100 * base.area,
                    area_pp=100 * (x.area - base.area),
                    vehicle_N=x.vehicle_peak_N - base.vehicle_peak_N,
                    adjusted_N=delta - x.replay_peak_N + base.replay_peak_N,
                )
            )
            summarize(
                "9D", batch, case, "ideal" + str(int(100 * r)) if r else "wait", a
            )


def motion(batch):
    def get(name):
        d = read(
            "motion",
            name + "_" + batch + (".csv" if name in ["runs", "pairs"] else ".csv.gz"),
        )
        return d[
            (d.test == "base")
            & d.case.isin(laws)
            & d.policy.isin(["wait", "joint", "encoder", "taper"])
        ]

    r = get("runs")
    assert not r.early.any() and not r.censored.any()
    for name, cols, dose in [
        ("runs", ["cut", "area", "lost", "peak_N", "whole_N", "integral_Nh"], "dose_h"),
        (
            "motions",
            [
                "tick_s",
                "tx",
                "ty",
                "tz",
                "rx",
                "ry",
                "rz",
                "cut",
                "area",
                "pre_N",
                "post_N",
            ]
            + [
                u + "_" + v
                for u in ["pre", "post", "end"]
                for v in ["Fx", "Fy", "Fz", "Mx", "My", "Mz"]
            ],
            None,
        ),
        (
            "patches",
            ["patch", "fixed_Nh", "cut", "live", "death_s"],
            "dose_last_left_h",
        ),
        ("pulls", ["second", "stage", "force_N", "loss_id", "z_mm"], None),
    ]:
        df = r if name == "runs" else get(name)
        identity(
            "9E",
            batch,
            name,
            df[(df.seed % 100 < 8) & df.arm.isin(["B", "C"])],
            "ref",
            "access",
            ["seed", "policy", "arm"],
            cols,
            dose,
        )
    pairs = get("pairs")
    for case in laws:
        b = r[(r.case == case) & (r.arm == "B")].set_index("seed")
        for pol in ["wait", "joint", "encoder"] + (["taper"] if case == "fast" else []):
            x = (
                b
                if pol == "wait"
                else r[(r.case == case) & (r.arm == "C") & (r.policy == pol)].set_index(
                    "seed"
                )
            )
            assert b.index.equals(x.index)
            t = pairs[(pairs.case == case) & (pairs.policy == pol)].set_index("seed")
            if pol != "wait":
                assert np.allclose(t.delta_N, x.peak_N - b.peak_N, atol=1e-8)
                assert np.allclose(t.cut_pp, 100 * (x.cut - b.cut), atol=1e-8)
            a = pd.DataFrame(
                dict(
                    B_N=b.peak_N,
                    C_N=x.peak_N,
                    delta_N=x.peak_N - b.peak_N,
                    relief_pct=t.relief if pol != "wait" else 0,
                    B_cut_pct=100 * b.cut,
                    cut_pp=100 * (x.cut - b.cut),
                    B_area_pct=100 * b.area,
                    area_pp=100 * (x.area - b.area),
                    vehicle_N=t.vehicle_N if pol != "wait" else 0,
                    adjusted_N=t.adjusted_N if pol != "wait" else 0,
                )
            )
            summarize("9E", batch, case, pol, a)
            if case == "ref":
                summarize("9E", batch, "ref_matched8", pol, a[a.index % 100 < 8])


if __name__ == "__main__":
    for batch in ["main", "check"]:
        ideal(batch)
        motion(batch)
    save("contrasts", summary)
    save("history_checks", checks)
    save("discordance", counts)
    print("PASS paired cases, archived histories", len(summary), len(checks))
