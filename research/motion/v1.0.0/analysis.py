"""Paired bootstrap, discretization changes, regional summaries and decision rules."""

from pathlib import Path
import pandas as pd
import numpy as np

out = Path(__file__).resolve().parent / "results"


def read(name):
    frames = []
    for batch in ("main", "check"):
        paths = list(out.glob(name + "_" + batch + ".csv*"))
        assert len(paths) == 1
        frames.append(pd.read_csv(paths[0]).assign(batch=batch))
    return pd.concat(frames, ignore_index=True)


def summarize():
    p = read("pairs")
    r = read("runs")
    rng = np.random.default_rng(91005)
    stats = []
    metrics = [
        "B_N",
        "C_N",
        "relief",
        "actual",
        "delta_N",
        "passive_N",
        "vehicle_N",
        "interaction_N",
        "adjusted_N",
        "cut_pp",
        "area_pp",
        "relaxed",
        "tightened",
        "common_Nh",
        "fixed_Nh",
        "bound_pct",
    ]
    for key, g in p[p.test == "base"].groupby(["batch", "case", "policy"]):
        x = g[metrics].to_numpy()
        n = len(g)
        assert np.isfinite(x[:, :2]).all()
        valid = np.isfinite(x).all(0)
        pick = (np.random.default_rng(91006) if key[2] == "taper" else rng).integers(
            n, size=(5000, n)
        )
        draw = x[pick].mean(1)
        # Percent peak effect is a ratio of matched sample means.
        gain = 100 * (1 - draw[:, 1] / draw[:, 0])
        est = x.mean(0)
        row = dict(zip(["batch", "case", "policy"], key))
        row.update(
            n=n,
            gain=100 * (1 - est[1] / est[0]),
            gain_lo=np.percentile(gain, 2.5),
            gain_hi=np.percentile(gain, 97.5),
        )
        for i, k in enumerate(metrics):
            if valid[i]:
                row.update(
                    {
                        k: est[i],
                        k + "_lo": np.percentile(draw[:, i], 2.5),
                        k + "_hi": np.percentile(draw[:, i], 97.5),
                        k + "_sd": x[:, i].std(ddof=1),
                    }
                )
        row["lower_count"] = (g.delta_N < -1e-9).sum()
        row["upper_count"] = (g.delta_N > 1e-9).sum()
        stats.append(row)
    a = pd.DataFrame(stats)
    a.to_csv(out / "effects.csv", index=False, float_format="%.10g")
    shifts = []
    for (batch, policy), g in p[p.case == "ref"].groupby(["batch", "policy"]):
        base = g[g.test == "base"].set_index("seed")
        if len(g) == len(base):
            continue
        row = dict(batch=batch, policy=policy)
        mean = 0.001
        strict = 0.001
        rel = 0.0
        relstrict = 0.0
        price = 100 / base.B_N.mean()
        margin = 0.001 * price
        for test in ["time", "mesh", "both"]:
            alt = g[g.test == test].set_index("seed")
            orig = base.loc[alt.index]
            shift = abs(alt.delta_N - orig.delta_N)
            drel = abs(alt.relief - orig.relief)
            G = lambda x: -100 * x.delta_N.mean() / x.B_N.mean()
            row.update(
                {
                    test + "_N": alt.delta_N.mean(),
                    test + "_mae_N": shift.mean(),
                    test + "_max_N": shift.max(),
                    test + "_relief": alt.relief.mean(),
                    test + "_mae_pp": drel.mean(),
                    test + "_max_pp": drel.max(),
                    test + "_gain": G(alt),
                }
            )
            if test != "both":
                mean += shift.mean()
                strict += shift.max()
                rel += drel.mean()
                relstrict += drel.max()
                margin += max(shift.mean() * price, abs(G(alt) - G(orig)))
        st = a[(a.batch == batch) & (a.policy == policy) & (a.case == "ref")].iloc[0]
        row.update(
            delta_N=st.delta_N,
            normal_N=mean,
            strict_N=strict,
            upper_N=st.delta_N_hi + mean,
            strict_upper_N=st.delta_N_hi + strict,
            relief_margin=rel,
            strict_relief_margin=relstrict,
            relief_floor=st.relief_lo - rel,
            gain_margin=margin,
            gain_floor=st.gain_lo - margin,
        )
        shifts.append(row)
    pd.DataFrame(shifts).to_csv(
        out / "resolution.csv", index=False, float_format="%.10g"
    )
    r.groupby(["case", "test", "batch", "policy", "arm"]).mean(
        numeric_only=True
    ).reset_index().to_csv(out / "means.csv", index=False, float_format="%.10g")
    patches = read("patches")
    patches["third"] = patches.patch // 16 + 1
    q = patches.groupby(["case", "policy", "batch", "third"])
    x = q[
        [
            "B_Nh",
            "fixed_Nh",
            "actual_Nh",
            "common_mm2h",
            "relaxed_mm2h",
            "tightened_mm2h",
        ]
    ].sum()
    x["worst_strain"] = q.worst_strain.max()
    x["relief"] = 100 * (1 - x.fixed_Nh / x.B_Nh.where(x.B_Nh > 1e-10))
    x["tight_pct"] = 100 * x.tightened_mm2h / x.common_mm2h
    x["relaxed_pct"] = 100 * x.relaxed_mm2h / x.common_mm2h
    x.to_csv(out / "regions.csv", float_format="%.10g")
    print(
        a[(a.case == "ref")][
            [
                "batch",
                "policy",
                "relief",
                "actual",
                "gain",
                "delta_N",
                "delta_N_lo",
                "delta_N_hi",
                "adjusted_N",
                "bound_pct",
            ]
        ]
        .round(5)
        .to_string(index=False)
    )
    print(pd.DataFrame(shifts).round(5).to_string(index=False))


if __name__ == "__main__":
    summarize()
