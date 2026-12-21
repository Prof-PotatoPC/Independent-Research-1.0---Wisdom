"""Resample entire matched realizations. Adjacent schedule donors travel together."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent / "results"


def read(name):
    return pd.read_csv(out / (name + ".csv"))


def weight(n):
    return (
        np.random.default_rng(9477).multinomial(n, np.full(n, 1 / n), 5000).repeat(128 // n, axis=1)
    )


w = {k: weight(k) for k in [64, 128]}


def stats(a, block=128):
    a = np.asarray(a, float)
    assert len(a) == 128
    m = np.isfinite(a)
    x = a[m]
    r = dict(n=len(x))
    if not len(x):
        return r
    b = w[block][:, m]
    b = b[b.sum(1) > 0]
    bs = b @ x / b.sum(1)
    return dict(
        **r,
        mean=x.mean(),
        sd=x.std(ddof=1),
        median=np.median(x),
        minimum=x.min(),
        maximum=x.max(),
        mcse=bs.std(ddof=1),
        **{"p" + str(q): np.percentile(bs, q) for q in [0.5, 2.5, 5, 95, 97.5, 99.5]}
    )


def label(r, band):
    lo, hi = r["p2.5"], r["p97.5"]
    return (
        "lower"
        if hi < -band
        else "higher" if lo > band else "within" if max(abs(lo), abs(hi)) <= band else "unresolved"
    )


bands = []


def compare(case, metric, z, block=128):
    b = z["base"]
    r = stats(b, block)
    band = worst = float(metric.endswith("mN"))
    for k in ["time", "mesh", "split"]:
        a = z[k]
        delta = abs(a - b)
        avg = abs(a.mean() - b.mean())
        r.update(
            {
                k + "_mae": delta.mean(),
                k + "_shift": avg,
                k + "_max": delta.max(),
                k + "_membership": (a.isna() != b.isna()).sum(),
                k + "_mean": a.mean(),
            }
        )
        if k != "split":
            band += max(delta.mean(), avg)
            worst += delta.max()
    bands.append(
        dict(
            case=case,
            metric=metric,
            **r,
            band=band,
            strict=worst,
            decision=label(r, band),
            strict_decision=label(r, worst)
        )
    )


guid = read("guided")
rows = []
reps = []
for case, g in guid.groupby("case"):
    for subset in ["confirmed", "policy", "replay"]:
        z = {}
        for test, x in g.groupby("test"):
            x = x.set_index("seed").sort_index()
            ok = x.retreat_confirmed.eq(1)
            v = x.delta_mN
            if subset == "replay":
                ok &= (x.replay_action_s > 0) & (x.retreat_action_s != x.replay_action_s)
                v = x.timing_mN
            if subset == "policy":
                ok[:] = True
            z[test] = v.where(ok)
            rows.append(
                dict(case=case, law=x.law.iloc[0], subset=subset, test=test, **stats(z[test], 64))
            )
        compare(case, subset + "_mN", z, 64)
        if subset == "confirmed":
            v = z["base"].dropna()
            mask = {90: v < -1, 91: v.abs() <= 1, 92: v > 1}[case]
            if mask.any():
                reps.append(["guided", str(case), "confirmed", v[mask].index[0], v[mask].iloc[0]])
pd.DataFrame(rows).to_csv(out / "guided_summary.csv", index=False)
s = read("soak")
assert not s.censored.any()
pairs = []
summary = []
calls = []
for test, g in s.groupby("test", sort=False):
    a, b, c, d, e = [g[g.arm == k].sort_values("seed").set_index("seed") for k in "ABCDE"]
    assert (a.final_N == d.final_N).all() and (d.action_s < 0).all()
    assert np.array_equal(a.index, np.arange(94000, 94128))
    for x in (b, c, d, e):
        assert a.index.equals(x.index)
    done = c.final_N.notna() & b.final_N.notna()
    reached = c.scheduled & b.scheduled
    q = pd.DataFrame(
        dict(
            test=test,
            CB_mN=1000 * (c.final_N - b.final_N),
            BA_mN=1000 * (b.final_N - a.final_N),
            DA_mN=1000 * (d.final_N - a.final_N),
            interaction_mN=1000 * (c.final_N - b.final_N - d.final_N + a.final_N),
            replay_adjusted_mN=1000 * (c.final_N - b.final_N - e.final_N + a.final_N),
            cut_pp=100 * (c.cleavage - b.cleavage).where(reached),
            area_pp=100 * (c.area - b.area).where(reached),
            work_mJ=c.net_mJ - b.net_mJ,
            whole_mN=1000 * (c.whole_N - b.whole_N),
            early_CB=c.early.astype(float) - b.early,
            early_BA=b.early.astype(float) - a.early,
        )
    )
    pairs.append(q.reset_index())
    for key in q.columns[1:]:
        summary.append(dict(test=test, metric=key, **stats(q[key])))
    calls.append(
        dict(
            test=test,
            complete=done.sum(),
            B_early=b.early.sum(),
            C_early=c.early.sum(),
            discordant=(b.early != c.early).sum(),
            C_calls=(c.action_s >= 0).sum(),
            C_below=c.false_samples.sum(),
            C_missed_ticks=c.missed.sum(),
            C_missed_cases=((c.truth_s >= 0) & (c.action_s < 0)).sum(),
            different_area=(q.area_pp.abs() > 1e-10).sum(),
            B_force=b.final_N.mean(),
            C_force=c.final_N.mean(),
            B_cut=b.cleavage[b.scheduled].mean(),
            C_cut=c.cleavage[c.scheduled].mean(),
        )
    )
    if test in ["base", "mixed"]:
        masks = (
            {
                "inactive": c.action_s < 0,
                "below": c.false_samples > 0,
                "verified": (c.action_s == c.truth_s) & (c.truth_s >= 0),
            }
            if test == "base"
            else {"early": c.early}
        )
        for k, mask in masks.items():
            reps.append(
                [
                    "soak",
                    test,
                    k,
                    c.index[mask].min(),
                    q.CB_mN[mask].iloc[0] if mask.any() else None,
                ]
            )
p = pd.concat(pairs)
p.to_csv(out / "pairs.csv", index=False)
pd.DataFrame(summary).to_csv(out / "soak_summary.csv", index=False)
pd.DataFrame(calls).to_csv(out / "disposition.csv", index=False)
pd.DataFrame(reps, columns=["study", "case", "type", "seed", "peak_change_mN"]).to_csv(
    out / "examples.csv", index=False
)
for key in ["CB_mN", "cut_pp", "area_pp"]:
    compare("soak", key, p.pivot(index="seed", columns="test", values=key))
follow = read("followup")
rr = []
for name, f in follow.groupby("case"):
    z = {"base": p[p.test == name].set_index("seed").CB_mN}
    for tag, g in f.groupby("test"):
        values = g.pivot(index="seed", columns="arm", values="final_N")
        z[tag] = 1000 * (values.C - values.B)
        area = g[g.scheduled].pivot(index="seed", columns="arm", values="area")
        rr.append(
            dict(
                case=name,
                test=tag,
                B_early=values.B.isna().sum(),
                C_early=values.C.isna().sum(),
                discordant=(values.B.isna() != values.C.isna()).sum(),
                different_area=(abs(area.C - area.B) > 1e-10).sum(),
                **stats(z[tag])
            )
        )
    compare(name, "CB_mN", z)
pd.DataFrame(rr).to_csv(out / "followup_summary.csv", index=False)
pd.DataFrame(bands).to_csv(out / "resolution.csv", index=False)
rivals = []
for k, g in read("errors").groupby("model"):
    z = g.pivot(index="seed", columns="arm", values="peak_error_mN")
    rms = lambda x: np.sqrt((x * x).mean())
    rivals.append(
        dict(
            model=k,
            trace_rmse_mN=rms(g.trace_rmse_mN),
            max_mN=g.max_mN.max(),
            peak_rmse_mN=rms(g.peak_error_mN),
            paired_rmse_mN=rms(z[1] - z[0]),
            action_changes=g.changed_action.sum(),
            dose_s=g.dose_s.mean(),
        )
    )
pd.DataFrame(rivals).to_csv(out / "rivals.csv", index=False)
print(
    pd.DataFrame(bands)[
        [
            "case",
            "metric",
            "n",
            "mean",
            "p2.5",
            "p97.5",
            "mcse",
            "band",
            "strict",
            "decision",
            "strict_decision",
        ]
    ].to_string(index=False)
)
paths = read("paths").pivot(index="seed", columns="test", values="both_mN")
r = stats(paths.base)
dt = abs(paths.time - paths.base)
dm = abs(paths.mesh - paths.base)
band = 1 + dt.mean() + dm.mean()
pd.DataFrame(
    [
        dict(
            **r,
            time_mae=dt.mean(),
            mesh_mae=dm.mean(),
            band=band,
            strict=1 + dt.max() + dm.max(),
            decision=label(r, band)
        )
    ]
).to_csv(out / "path_summary.csv", index=False)
