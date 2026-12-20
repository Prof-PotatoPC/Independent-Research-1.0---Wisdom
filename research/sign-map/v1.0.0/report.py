"""Summaries use cluster sandwich Monte Carlo SE of a conditional paired mean."""

from core import *
from scipy.stats import t as student
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


def assess(q, subset):
    masks = []
    values = []
    timing = subset == "timing"
    for key in ["base", "fine", "mesh"]:
        mask = q[key + "_retreat_confirmed"].values > 0
        if timing:
            other = q[key + "_replay_action_s"].values
            mask &= (other > 0) & (q[key + "_retreat_action_s"].values != other)
        if subset == "policy":
            mask[:] = True
        masks.append(mask)
        values.append(q[key + ("_timing_mN" if timing else "_delta_mN")].values)
    use = masks[0]
    y = values[0][use]
    result = dict(
        subset=subset,
        n=len(y),
        mean=y.mean(),
        sd=y.std(ddof=1),
        below=(y < -1).sum(),
        within=(abs(y) <= 1).sum(),
        above=(y > 1).sum(),
    )
    for n in [0, 5, 25, 50, 75, 95, 100]:
        result["p" + str(n)] = np.percentile(y, n)
    # Influence of the ratio estimator in each independent exchange block.
    residual = (use * (values[0] - y.mean())).reshape(-1, 2).sum(1)
    G = len(residual)
    se = np.sqrt(G / (G - 1) * (residual @ residual)) / len(y)
    result["mcse"] = se
    result["first_half"] = values[0][:G][use[:G]].mean()
    result["second_half"] = values[0][G:][use[G:]].mean()
    band = 1.0
    for tag, v, mask in zip(["time", "mesh"], values[1:], masks[1:]):
        a = abs(v[use] - y)
        shift = abs(v[mask].mean() - y.mean())
        result[tag + "_mean_abs"] = a.mean()
        result[tag + "_max_abs"] = a.max()
        result[tag + "_mean_shift"] = shift
        result[tag + "_changed"] = int((use != mask).sum())
        band += max(shift, a.mean())
    result["band"] = band
    for lev in [90, 95, 99]:
        h = student.ppf(0.5 + lev / 200, G - 1) * se
        lo, hi = y.mean() - h, y.mean() + h
        result["lo" + str(lev)] = lo
        result["hi" + str(lev)] = hi
        result["label" + str(lev)] = (
            "lower"
            if hi < -band
            else "higher" if lo > band else "small" if lo >= -band and hi <= band else "uncertain"
        )
    return result


def summary():
    c = pd.read_csv(OUT / "cases.csv")
    q = pd.read_csv(OUT / "refinement.csv.gz")
    v = pd.read_csv(OUT / "paired.csv.gz")
    assert (v[["seed", "case"]] == q[["seed", "case"]]).all().all()
    assert np.allclose(v.delta_mN, q.base_delta_mN)
    assert (v.retreat_lower == v.retreat_taut).all()
    assert (v.retreat_confirmed == (v.retreat_action_s > 0)).all()
    assert np.array_equal(
        v.replay_action_s.values, v.retreat_action_s.values[np.arange(len(v)) ^ 1]
    )
    rec = []
    for key, data in q.groupby("case"):
        for subset in ["confirmed", "policy", "timing"]:
            rec.append(dict(case=key, **assess(data, subset)))
    t = c.merge(pd.DataFrame(rec), on="case")
    t.to_csv(OUT / "effects.csv", index=False)
    group = []
    primary = t.query('case<120 and subset=="confirmed"')
    for keys in [
        ["recovery"],
        ["recovery", "angle"],
        ["recovery", "profile"],
        ["recovery", "angle", "profile"],
    ]:
        for _, data in primary.groupby(keys):
            vals = {k: data.iloc[0][k] for k in keys}
            labels = set(data.label95)
            group.append(
                dict(
                    **vals,
                    cells=len(data),
                    minimum_mN=data["mean"].min(),
                    maximum_mN=data["mean"].max(),
                    agreement=next(iter(labels)) if len(labels) == 1 else "mixed",
                    labels=" ".join(sorted(labels)),
                )
            )
    pd.DataFrame(group).to_csv(OUT / "agreement.csv", index=False)
    print(t.groupby(["subset", "label95"]).size())
    return t


def spatial_table():
    v = pd.read_csv(OUT / "paired.csv.gz").query("seed==92002")
    c = pd.read_csv(OUT / "cases.csv").query("profile in ['strength','stiffness']")
    v = c.merge(v, on="case")
    x = pd.read_csv(OUT / "spatial.csv")
    f = x.pivot(
        index=["mesh", "dt_s", "angle", "law", "rec", "strength"], columns="arm", values="peak_N"
    ).reset_index()
    f["hybrid_mN"] = 1000 * (f[1] - f[0])
    f = f.merge(
        v[["angle", "law_name", "recovery", "strength", "delta_mN"]],
        left_on=["angle", "law", "rec", "strength"],
        right_on=["angle", "law_name", "recovery", "strength"],
        validate="many_to_one",
    )
    f["shift_mN"] = f.hybrid_mN - f.delta_mN
    f.to_csv(OUT / "hybrid.csv", index=False)
    print(f.groupby(["mesh", "dt_s"]).shift_mN.agg(["min", "max"]))
    assert len(f) == 50


colors = {"lower": "#136e68", "higher": "#ac4626", "small": "#e7ecf1", "uncertain": "#f4ce76"}


def plot(t):
    fig, axs = plt.subplots(2, 3, figsize=(13, 8.35))
    fig.subplots_adjust(top=0.79, bottom=0.24, left=0.116, right=0.976, wspace=0.095, hspace=0.48)
    ink = "#172d45"
    fig.text(
        0.035,
        0.93,
        "When does retreat lower the later peak?",
        fontsize=23,
        weight="bold",
        color=ink,
    )
    fig.text(
        0.036,
        0.876,
        "FDI 31  /  Mean paired change in millinewtons after a confirmed break  /  Negative favors retreat",
        fontsize=13,
        color=ink,
    )
    for i, prof in enumerate(["stiffness", "strength"]):
        for j, a in enumerate([-12, 0, 12]):
            ax = axs[i, j]
            data = t.query("subset=='confirmed' and profile==@prof and angle==@a")
            for r, law in enumerate(LAWS[:5]):
                for col, rec in enumerate([2, 20, 60, 100]):
                    row = data.query("law_name==@law and recovery==@rec").iloc[0]
                    color = colors[row.label95]
                    ax.add_patch(plt.Rectangle((col, r), 1, 1, fc=color, ec="white", lw=2))
                    ax.text(
                        col + 0.5,
                        r + 0.5,
                        f'{row["mean"]:+.2f}',
                        ha="center",
                        va="center",
                        size=11,
                        color="white" if row.label95 in ["higher", "lower"] else ink,
                        weight="bold",
                    )
            ax.set(xlim=(0, 4), ylim=(5, 0))
            ax.set_xticks(np.arange(4) + 0.5, ["2 s", "20 s", "60 s", "100 s"])
            ax.set_yticks(
                np.arange(5) + 0.5,
                ["Protective", "Flat", "Accelerating", "Minimum", "Plateau"] if j == 0 else [],
            )
            ax.set_title(
                ("Stiffness only" if i == 0 else "Stiffness + strength") + f"   /   {a:+d}°",
                fontsize=12,
                color=ink,
                weight="bold",
                pad=9,
            )
            ax.tick_params(length=0, colors=ink, pad=5)
            ax.spines[:].set_visible(False)
    fig.legend(
        handles=[
            Patch(facecolor=colors[k], label=title)
            for k, title in [
                ("lower", "Lower"),
                ("higher", "Higher"),
                ("small", "Within resolution"),
                ("uncertain", "Overlaps boundary"),
            ]
        ],
        loc="lower center",
        bbox_to_anchor=(0.52, 0.132),
        ncol=4,
        frameon=False,
        fontsize=12,
    )
    fig.text(
        0.036,
        0.089,
        "Columns give recovery time. Angles shift fiber elevation. Each cell uses the same 160 virtual assignments before trigger selection.",
        size=11,
        color=ink,
    )
    fig.text(
        0.036,
        0.051,
        "Colors compare 95% Monte Carlo intervals with 1 mN plus mesh and time-step changes. Human variation and model error remain unknown.",
        size=10.7,
        color=ink,
    )
    fig.savefig(OUT / "sign-map.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    result = summary()
    plot(result)
    spatial_table()
