"""Paired randomization-unit summaries. Percentile intervals describe the synthetic draws."""

from engine import *
import pandas as pd

TERMINAL = ["cleavage", "area", "stiffness", "strength", "dose_h", "chemical_losses"]
ALL = ["early", "whole_N", "positive_mJ", "net_mJ", "release_s"]
POLICIES = {
    "C-B": "CB",
    "B-A": "BA",
    "D-A": "DA",
    "interaction": "CBDA",
    "E-A": "EA",
    "matched_interaction": "CBEA",
}


def compare(df):
    effects = []
    pairs = []
    count = []
    boot = np.random.default_rng(9139).multinomial(64, np.full(64, 1 / 64), 5000)
    for name, g in df.groupby("design", sort=False):
        x = {a: g[g.arm == a].set_index("seed").sort_index() for a in ARMS}
        for a in ARMS:
            np.testing.assert_array_equal(x[a].index, SEEDS)
        done = np.stack([x[a].final_N.notna() for a in ARMS])
        scheduled = np.stack([x[a].scheduled for a in ARMS])
        for contrast, letters in POLICIES.items():
            idx = [ARMS.index(a) for a in letters]
            complete = done[idx].all(0)
            at_end = scheduled[idx].all(0)
            y = np.stack(
                [x[a][["final_N"] + TERMINAL + ALL].to_numpy(dtype=float) for a in letters]
            )
            r = y[0] - y[1]
            if len(y) == 4:
                r -= y[2] - y[3]
            t = pd.DataFrame(r, columns=["final_N"] + TERMINAL + ALL)
            t.loc[~at_end, TERMINAL] = np.nan
            t.loc[~complete, "final_N"] = np.nan
            t["final_common_ABCD_N"] = t.final_N.where(done[:4].all(0))
            t["final_common_ABCDE_N"] = t.final_N.where(done.all(0))
            pairs.append(t.assign(design=name, contrast=contrast, seed=SEEDS))
            if len(y) == 2:
                i, j = idx
                count.append(
                    dict(
                        design=name,
                        contrast=contrast,
                        both=complete.sum(),
                        first_only=(done[i] & ~done[j]).sum(),
                        second_only=(~done[i] & done[j]).sum(),
                        neither=(~done[i] & ~done[j]).sum(),
                        censored=sum(x[a].censored.sum() for a in letters),
                        early_discordance=(x[letters[0]].early != x[letters[1]].early).sum(),
                    )
                )
            for metric in t:
                vals = t[metric].to_numpy()
                mask = np.isfinite(vals)
                s = vals[mask]
                row = dict(design=name, contrast=contrast, metric=metric, n=len(s))
                if len(s):
                    weight = boot[:, mask]
                    weight = weight[weight.sum(axis=1) > 0]
                    bs = weight @ s / weight.sum(axis=1)
                    row.update(
                        mean=s.mean(),
                        sd=s.std(ddof=1) if len(s) > 1 else np.nan,
                        mcse=bs.std(ddof=1) if len(s) > 1 else np.nan,
                        median=np.median(s),
                        min=s.min(),
                        max=s.max(),
                        negative=(s < -1e-12).sum(),
                        positive=(s > 1e-12).sum(),
                        ties=(abs(s) <= 1e-12).sum(),
                        replicates=len(bs),
                    )
                    if len(s) > 1:
                        for p in [0.5, 2.5, 5, 95, 97.5, 99.5]:
                            row[f"p{p:g}"] = np.percentile(bs, p)
                effects.append(row)
    p = pd.concat(pairs, ignore_index=True)
    e = pd.DataFrame(effects)
    p.to_csv(OUT / "pairs.csv", index=False)
    e.to_csv(OUT / "effects.csv", index=False)
    pd.DataFrame(count).to_csv(OUT / "disposition.csv", index=False)
    e.query("design=='primary'").to_csv(OUT / "primary.csv", index=False)
    resolution = []
    for metric in ["final_N", "cleavage", "area", "net_mJ", "positive_mJ", "whole_N"]:
        y = p.query("contrast=='C-B'").pivot(index="seed", columns="design", values=metric)
        out = dict(metric=metric, base=y.primary.mean())
        band = worst = 0.001 if metric.endswith("_N") else 0.0
        for k in ["fine", "finer", "mesh"]:
            delta = abs(y[k] - y.primary)
            shift = abs(y[k].mean() - y.primary.mean())
            out.update(
                {
                    k + "_shift": shift,
                    k + "_mae": delta.mean(),
                    k + "_max": delta.max(),
                    k + "_membership": (y[k].isna() != y.primary.isna()).sum(),
                }
            )
            if k != "fine":
                band += max(shift, delta.mean())
                worst += delta.max()
        resolution.append(dict(**out, band=band, strict=worst))
    pd.DataFrame(resolution).to_csv(OUT / "resolution.csv", index=False)


def pig(df):
    a = pd.read_csv(ROOT / "evidence/v1.0.0/tooth-force-observations.csv")
    t = a[
        a.observation_id.str.startswith("Tohar_2022_T", na=False)
        & (a.series_level == "pair_contribution")
    ].copy()
    t["arm"] = t.observation_id.str.split("-").str[-1]
    y = t.pivot(index="pair_id", columns="arm", values="y_value")
    b = t.pivot(index="pair_id", columns="arm", values="reading_uncertainty_y")
    assert len(y) == 46 and not y.isna().any().any()
    y["reduction_pct"] = 100 * (1 - y.ColG / y.PBS)
    y["low_pct"] = 100 * (1 - (y.ColG + b.ColG) / (y.PBS - b.PBS))
    y["high_pct"] = 100 * (1 - (y.ColG - b.ColG) / (y.PBS + b.PBS))
    y.to_csv(OUT / "pig_endpoint.csv")
    print("Pig descriptive only", y.mean(), 100 * (1 - y.ColG.mean() / y.PBS.mean()))
    print(
        "16h synthetic primary mean reduction",
        100
        * (
            1
            - df.query("design=='primary' and arm=='B'").final_N.values
            / df.query("design=='primary' and arm=='A'").final_N.values
        ).mean(),
    )


def main():
    t = pd.read_csv(OUT / "runs.csv")
    t["acted"] = t.action_s >= 0
    t["missed_any"] = t.missed > 0
    t["noiseless_first"] = t.truth_s > 0
    t["missed_case"] = t.noiseless_first & ~t.acted
    t["false_case"] = t.acted & ~t.noiseless_first
    t["missed_case"] &= t.arm.isin(["C", "D"])
    means = t.groupby(["design", "arm"])[
        [
            "final_N",
            "whole_N",
            "net_mJ",
            "positive_mJ",
            "release_s",
            "cleavage",
            "area",
            "strength",
            "stiffness",
            "dose_h",
            "travel_um",
            "peak_drift_um",
            "chemical_losses",
        ]
    ].mean()
    # Summarize terminal quantities at the scheduled endpoint only.
    for k in TERMINAL:
        means[k] = t[t.scheduled].groupby(["design", "arm"])[k].mean()
    nums = t.groupby(["design", "arm"])[
        [
            "early",
            "censored",
            "scheduled",
            "acted",
            "missed_any",
            "missed_case",
            "false_case",
            "samples",
            "missed",
            "false_samples",
        ]
    ].sum()
    means.join(nums).to_csv(OUT / "arms.csv")
    compare(t)
    pig(t)


if __name__ == "__main__":
    main()
