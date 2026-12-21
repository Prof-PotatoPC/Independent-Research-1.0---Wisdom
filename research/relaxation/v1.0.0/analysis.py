"""Frozen paired comparisons. Each matrix has one seed per row and one offset per column."""

from pathlib import Path
import numpy as np
import pandas as pd
from functools import lru_cache
import warnings

out = Path(__file__).resolve().parent / "results"
levels = np.arange(5) / 4


@lru_cache(None)
def weights(n):
    return np.random.default_rng(9509).multinomial(n, np.full(n, 1 / n), 5000)


def boot(a):
    w = weights(len(a))
    with np.errstate(invalid="ignore", divide="ignore"):
        return (w @ np.nan_to_num(a)) / (w @ np.isfinite(a).astype(float))


def percent(a, b):
    return -100 * np.nanmean(a, 0) / np.nanmean(b, 0)


def details(vals, samples, desc):
    p = np.nanpercentile(samples, [0.5, 2.5, 5, 95, 97.5, 99.5], axis=0)
    return dict(
        **desc,
        n=np.isfinite(vals).sum(0),
        mean=np.nanmean(vals, 0),
        sd=np.nanstd(vals, axis=0, ddof=1),
        mcse=np.nanstd(samples, axis=0, ddof=1),
        **dict(zip(["lo99", "lo95", "lo90", "hi90", "hi95", "hi99"], p)),
    )


def archive():
    x = pd.read_csv(out / "starts.csv")
    z = pd.read_csv(out / "start_differences.csv")
    df = []
    for (p, arm), g in x.groupby(["p", "arm"]):
        for key in ["T_N", "final_N", "area", "strength", "stiffness", "cleavage"]:
            a = g[key].to_numpy()[:, None]
            df.append(pd.DataFrame(details(a, boot(a), dict(p=p, arm=arm, metric=key))))
    for key in z.columns[1:]:
        a = z[key].to_numpy()[:, None]
        df.append(
            pd.DataFrame(details(a, boot(a), dict(p="0 minus 2%", arm="contrast", metric=key)))
        )
    save(pd.concat(df), "starting_summary")


def save(df, name):
    df.to_csv(out / (name + ".csv"), index=False, float_format="%.10g")


def series(x):
    assert np.array_equal(x.r.values.reshape(-1, 5), np.tile(levels, (len(x) // 5, 1)))
    return {k: a.values.reshape(-1, 5) for k, a in x.items() if k not in ["case", "test"]}


def paired(x):
    c = x["peak_N"]
    b = np.broadcast_to(c[:, 0:1], c.shape)
    diff = c - b
    return diff, np.where(np.isfinite(diff), b, np.nan)


def curve(batch, case, g):
    base = series(g[g.test == "base"])
    cb, b = paired(base)
    a = base["vehicle_peak_N"][:, 0:1]
    d = base["vehicle_peak_N"]
    replay = base["replay_peak_N"]
    m = base["early"]
    n = len(m)

    def delta(key):
        c = base[key]
        return c - c[:, 0:1]

    def scheduled(key):
        return np.where((m + m[:, :1]) == 0, delta(key) * 100, np.nan)

    with np.errstate(invalid="ignore", divide="ignore"):
        actual = 100 * (1 - base["paired_C_Nh"] / base["paired_B_Nh"])
        fixed = 100 * (1 - base["fixed_weight_C_Nh"] / base["paired_B_Nh"])
    comp = dict(
        CB_N=cb,
        BA_N=base["peak_N"][:, 0:1] - a + np.zeros_like(cb),
        DA_N=d - a,
        interaction_N=cb - (d - a),
        path_adjusted_N=cb - (replay - replay[:, 0:1]),
        cut_pp=scheduled("cut"),
        area_pp=scheduled("area"),
        stiffness_pp=scheduled("stiffness"),
        strength_pp=scheduled("strength"),
        whole_N=delta("whole_N"),
        net_mJ=delta("net_mJ"),
        positive_mJ=delta("positive_mJ"),
        early=delta("early"),
        release_s=delta("release_s"),
        relief_pct=actual,
        fixed_weight_pct=fixed,
    )
    desc = dict(batch=batch, case=case, r=levels)
    vals = np.hstack(list(comp.values()))
    scores = details(vals, boot(vals), {})
    stats = pd.DataFrame(
        {**desc, "r": np.tile(levels, len(comp)), "metric": np.repeat(list(comp), 5), **scores}
    )
    gain = percent(cb, b)
    gb = -100 * boot(cb) / boot(b)
    radius = np.nanpercentile(np.nanmax(abs(gb - gain), axis=1), 95)
    gq = np.nanpercentile(gb, [0.5, 2.5, 5, 95, 97.5, 99.5], axis=0)
    band = np.ones(5) * 0.001
    strict = band.copy()
    margin = 100 * band / np.nanmean(b, 0)
    worst = margin.copy()
    outrow = {}
    for tag in ["time", "mesh"]:
        if tag not in set(g.test):
            band[:] = strict[:] = margin[:] = worst[:] = np.nan
            continue
        ref = series(g[g.test == tag])
        shift, bb = paired(ref)
        dev = abs(shift - cb)
        mae = np.nanmean(dev, 0)
        mx = np.nanmax(dev, 0)
        avg = abs(np.nanmean(shift, 0) - np.nanmean(cb, 0))
        movement = abs(percent(shift, bb) - gain)
        common = np.maximum(mae, avg)
        band += common
        strict += mx
        margin += np.maximum(100 * common / np.nanmean(b, 0), movement)
        worst += np.maximum(100 * mx / np.nanmean(b, 0), movement)
        outrow.update(
            {
                tag + "_mae_N": mae,
                tag + "_max_N": mx,
                tag + "_mean_shift_N": avg,
                tag + "_G": percent(shift, bb),
                tag + "_switches": (np.isfinite(shift) != np.isfinite(cb)).sum(0),
            }
        )
    paired_all = np.isfinite(cb).all(axis=1)
    area = comp["area_pp"]
    result = pd.DataFrame(
        dict(
            **desc,
            assigned=n,
            pulls=np.isfinite(cb).sum(0),
            early_B=m[:, 0].sum(),
            early_C=m.sum(0),
            discordant=(m != m[:, :1]).sum(0),
            A_N=a.mean(),
            B_N=np.nanmean(b, 0),
            C_N=np.nanmean(np.where(np.isfinite(cb), base["peak_N"], np.nan), 0),
            CB_N=np.nanmean(cb, 0),
            gain_pct=gain,
            mcse_pp=np.nanstd(gb, 0, ddof=1),
            **dict(zip(["lo99", "lo95", "lo90", "hi90", "hi95", "hi99"], gq)),
            sim_low=gain - radius,
            sim_high=gain + radius,
            band_N=band,
            strict_N=strict,
            margin_pp=margin,
            strict_pp=worst,
            safe_low=gain - radius - margin,
            strict_low=gain - radius - worst,
            all_levels_n=paired_all.sum(),
            all_levels_gain=percent(cb[paired_all], b[paired_all]),
            actual_pct=np.nanmean(actual, 0),
            fixed_pct=np.nanmean(fixed, 0),
            cut_pct=100 * np.nanmean(np.where(m == 0, base["cut"], np.nan), 0),
            area_pct=100 * np.nanmean(np.where(m == 0, base["area"], np.nan), 0),
            lost_more=(area < -1e-8).sum(0),
            lower_peak=(cb < -1e-9).sum(0),
            extra_cut_loss_lower=((area < -1e-8) & (cb < -1e-9) & (comp["cut_pp"] > 1e-9)).sum(0),
            **outrow,
        )
    )
    adj = np.diff(gb, axis=1)
    lo, hi = np.nanpercentile(adj, [2.5, 97.5], axis=0)
    err = margin[:-1] + margin[1:]
    change = np.select(
        [lo > err, hi < -err, (lo >= -err) & (hi <= err)],
        ["improves", "reverses", "within"],
        default="unresolved",
    )
    change[(np.isfinite(cb).sum(0)[1:] < n) | (np.isfinite(cb).sum(0)[:-1] < n)] = "partial"
    increments = pd.DataFrame(
        dict(
            batch=batch,
            case=case,
            from_r=levels[:-1],
            to_r=levels[1:],
            gain_change_pp=np.diff(gain),
            lo95=lo,
            hi95=hi,
            margin_pp=err,
            status=change,
        )
    )
    return result, stats, increments


def targets(curves):
    rows = []
    for case, g in curves.groupby("case", sort=False):
        x, y = [g[g.batch == k].reset_index(drop=True) for k in ["main", "check"]]
        valid = (x.pulls == x.assigned) & (y.pulls == y.assigned)
        best = {}
        for k, z in [("main", x), ("check", y)]:
            candid = z[valid].copy()
            if len(candid):
                idx = candid.gain_pct.round(8).idxmax()
                best[k + "_best_r"] = z.r[idx]
                best[k + "_best_gain"] = z.gain_pct[idx]
        for t in (1, 5, 10, 20):
            main = valid & (x.safe_low >= t)
            confirm = valid & (y.safe_low >= t)
            both = main & confirm
            status = (
                "met"
                if both.any()
                else (
                    "no complete level"
                    if not valid.any()
                    else "structural only" if x.margin_pp.isna().all() else "no qualifying level"
                )
            )
            rows.append(
                dict(
                    case=case,
                    target_pct=t,
                    status=status,
                    main_first=x.r[main].min(),
                    check_first=y.r[confirm].min(),
                    least_r=x.r[both].min(),
                    strict_r=x.r[valid & (x.strict_low >= t) & (y.strict_low >= t)].min(),
                    **best,
                )
            )
    save(pd.DataFrame(rows), "targets")


if __name__ == "__main__":
    warnings.filterwarnings(
        "ignore",
        category=RuntimeWarning,
        message="(Mean of empty slice|All-NaN slice encountered|Degrees of freedom <= 0 for slice.)",
    )
    archive()
    tables = []
    for batch in ["main", "check"]:
        data = pd.read_csv(out / f"runs_{batch}.csv.gz")
        for name, rows in data.groupby("case", sort=False):
            tables.append(curve(batch, name, rows))
    c, s, i = [pd.concat(q, ignore_index=True) for q in zip(*tables)]
    save(c, "curves")
    save(s, "paired")
    save(i, "increments")
    targets(c)
