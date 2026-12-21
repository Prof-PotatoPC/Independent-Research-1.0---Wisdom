"""Re-score archived predictions. Rows within a study do not become independent experiments."""

from common import *
from itertools import product

ledger = pd.read_csv(folder("independent-checks") / "ledger.csv")
sources = pd.read_csv(HERE / "annotations.tsv", sep="\t").merge(
    ledger, on="source_id", validate="one_to_one"
)
assert len(sources) == len(ledger) == 18 and (sources.blind_for_9F == "no").all()
sources["direct_target_weight"] = 0
sources["additional_check"] = np.where(
    sources.source_id.isin(["NETWORK2010", "AFM2016"]),
    "9F article metadata and descriptive read, no new holdout",
    np.where(
        sources.source_id.isin(
            ["CELL2003", "RAT2007", "SWINE2023", "INVERSE2024", "REST2021", "HORSE2026"]
        ),
        "9F abstract metadata check",
        "Task 2 and 9C records",
    ),
)
save("evidence", sources)
urls = sources.set_index("source_id").primary_url.to_dict()


def assay(name):
    return read("cleavage-rules", name + ".csv")


def molecular():
    p = assay("molecular-predictions")
    x = p[(p.split == "holdout") & p.eligible_for_score.astype(bool)]
    scores = assay("molecular-scores")
    keys = ["assay", "scenario", "model", "observation_model"]
    scores = scores.query(
        "split=='holdout' and condition_id=='all' and score_window=='full'"
    ).set_index(keys)
    variants = scores.reset_index()
    selected = variants.groupby(["assay", "scenario"]).weighted_rmse_fraction.idxmin()
    save("weight_checks", variants.loc[selected])
    rows = []
    for key, g in x.groupby(keys):
        g = g.sort_values("time_s")
        t = g.time_s.to_numpy()
        weights = np.diff(np.r_[0, (t[1:] + t[:-1]) / 2, t[-1]])
        if key[1] == "equal_point_spacing":
            weights = np.ones(len(t))
        weights = weights / weights.sum()
        err = g.scoring_residual_fraction.to_numpy()
        rmse = np.sqrt(weights @ err**2)
        scaled = np.sqrt(weights @ (err / g.scale_fraction.to_numpy()) ** 2)
        assert np.isclose(rmse, scores.loc[key, "weighted_rmse_fraction"], atol=1e-9)
        assert np.isclose(scaled, scores.loc[key, "scaled_rmse"])
        rows.append(
            dict(
                zip(keys, key),
                force_pN=g.force_pN.iloc[0],
                n_times=len(g),
                rmse_fraction=rmse,
                scaled_rmse=scaled,
                mae_fraction=weights @ abs(err),
                source=g.source_url.iloc[0],
            )
        )
    q = pd.DataFrame(rows)
    save("beads", q)
    wins = []
    for (ass, sc), g in q.groupby(keys[:2]):
        for metric in ["rmse_fraction", "scaled_rmse", "mae_fraction"]:
            best = g.loc[g[metric].idxmin()]
            wins.append(
                dict(
                    assay=ass,
                    setting=sc,
                    metric=metric,
                    model=best.model,
                    observation=best.observation_model,
                    error=best[metric],
                )
            )
    save("bead_preferences", wins)


def tissue():
    f = assay("flynn-heldout-scores")
    assert np.allclose(abs(f.observed - f.predicted), f.absolute_error)
    save("fibrils", f)
    t = assay("tissue-predictions")
    scores = assay("tissue-scores")
    rows = []
    for key, g in t[t.split.isin(["held_out_condition", "all_conditions_fit"])].groupby(
        ["assay", "model", "sensitivity", "split"]
    ):
        a, m, w, split = key
        r = g.prediction - g.observed
        rmse = np.sqrt(np.mean(r**2))
        mae = np.mean(abs(r))
        label = "leave_one_condition_out" if split == "held_out_condition" else split
        q = scores.query(
            "assay==@a and model==@m and sensitivity==@w and split==@label"
        ).iloc[0]
        assert np.allclose([rmse, mae], [q.rmse, q.mae])
        rows.append(
            dict(
                assay=a,
                model=m,
                weights=w,
                split=label,
                rmse=rmse,
                mae=mae,
                unit=g.outcome_unit.iloc[0],
                worst_condition=g.loc[r.abs().idxmax(), "condition_id"],
                source=urls[g.source_id.iloc[0]],
            )
        )
    save("tissue", rows)


def dental():
    t = pd.read_csv(folder("evidence") / "tooth-force-observations.csv").dropna(
        subset=["pair_id"]
    )
    t["arm"] = t.condition_id.str.split(":").str[-1]
    rows = []
    for source, ctrl, exp, count in [
        ("TOHAR2022", "PBS", "ColG", 46),
        ("ANSBACHER2023", "ColG", "ColG-variant", 10),
    ]:
        d = t[t.condition_id.str.startswith(source)]
        assert set(d.y_unit) == {"N"} and set(d.provenance) == {"D"}
        y = d.pivot(index="pair_id", columns="arm", values="y_value")
        u = d.pivot(index="pair_id", columns="arm", values="reading_uncertainty_y")
        assert len(y) == count and not y.isna().any().any() and not u.isna().any().any()
        for omit in (["none", "T1", "T2", "T3", "T4"] if count == 46 else ["none"]):
            use = ~y.index.str.contains("_" + omit + "_")
            a, b = y[ctrl][use], y[exp][use]
            ea, eb = u[ctrl][use], u[exp][use]
            diff = b - a
            low = 1 - (b + eb) / (a - ea)
            high = 1 - (b - eb) / (a + ea)
            rows.append(
                dict(
                    source=source,
                    omitted_panel=omit,
                    comparator=ctrl,
                    treated=exp,
                    n=len(a),
                    control_N=a.mean(),
                    treated_N=b.mean(),
                    diff_N=diff.mean(),
                    low_N=(diff - ea - eb).mean(),
                    high_N=(diff + ea + eb).mean(),
                    reduction_pct=100 * (1 - b.mean() / a.mean()),
                    mean_pair_pct=100 * (1 - b / a).mean(),
                    above20=sum(1 - b / a > 0.2),
                    above20_low=sum(low > 0.2),
                    above20_high=sum(high > 0.2),
                    scope=(
                        "all visible"
                        if count == 46
                        else "selected readable subset only"
                    ),
                    url=urls[source],
                )
            )
    save("dental", rows)


def stress():
    t = assay("transfer-proxy-contrasts").set_index("proxy_id")
    f = "flynn_low_over_slack_background_subtracted"
    rows = []
    for lung, alpha, w in product(
        ["lung_600kPa_linear_loss", "lung_600kPa_log_loss"],
        [0, 0.1, 0.5, 1],
        [0, 0.25, 0.5, 0.75, 1],
    ):
        row = dict(proxy=lung, log_transfer=alpha, flynn_weight=w, deng_weight=1 - w)
        for col in ["proxy_ratio_1", "proxy_low_1", "proxy_high_1"]:
            row[col] = np.exp(
                alpha * (w * np.log(t.loc[f, col]) + (1 - w) * np.log(t.loc[lung, col]))
            )
        for fold in [1.1, 1.25, 1.5]:
            row["screen_" + str(fold)] = (
                "below"
                if row["proxy_ratio_1"] < 1 / fold
                else "above" if row["proxy_ratio_1"] > fold else "inside"
            )
        rows.append(row)
    save("transfer", rows)
    # Equal likelihoods for matched protective and access-only histories only.
    save(
        "prior_odds",
        [
            dict(
                prior_protect=p,
                prior_access=1 - p,
                likelihood_ratio=1,
                posterior_protect=p,
                posterior_access=1 - p,
            )
            for p in [0.1, 0.5, 0.9]
        ],
    )
    # 9C's existing dimensionless candidate laws. These are assumed scenarios.
    ratios = t.proxy_ratio_1
    rows = []
    for strain in [0, 0.01, 0.02, 0.04, 0.06, 0.08]:
        x = strain / 0.04
        protect = ratios[f] ** (0.5 * x)
        accel = ratios["lung_600kPa_linear_loss"] ** (0.5 * x)
        valley = ratios["tendon_static_C_over_slack"] ** (0.5 * min(1, x)) * (
            ratios["tendon_static_D_over_slack"] / ratios["tendon_static_C_over_slack"]
        ) ** (0.5 * max(x - 1, 0))
        for model, intrinsic, activity in [
            ("protection", protect, 1),
            ("flat", 1, 1),
            ("acceleration", accel, 1),
            ("access", 1, protect),
            ("minimum", valley, 1),
        ]:
            rows.append(
                dict(
                    model=model,
                    strain_fraction=strain,
                    normalized_early_ratio=intrinsic,
                    local_activity_ratio=activity,
                    raw_ratio=intrinsic * activity,
                    input_class="E proxy with A transfer",
                )
            )
    save("predictions", rows)


if __name__ == "__main__":
    molecular()
    tissue()
    dental()
    stress()
    print("PASS ledger join, native scores and original-scale pair counts")
