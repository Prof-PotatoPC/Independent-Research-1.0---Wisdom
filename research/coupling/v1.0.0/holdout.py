"""Recompute withheld observables, using frozen calibration and nuisance estimates."""

import numpy as np
import pandas as pd
from scipy.linalg import expm
from kinetics import OUT, FIT, ROOT, survive

DATA = pd.read_csv(ROOT / "evidence/v1.0.0/cleavage-observations.csv").set_index("observation_id")


def beads(ref, force, bg, t):
    def rate(f):
        delta = f - ref.reference_force_pN
        if ref.model == "constant":
            slope = 0.0
        elif ref.model == "bell":
            slope = ref.beta_pN_inv * delta
        else:
            assert ref.model.startswith("saturation")
            slope = ref.saturation_log_drop * np.expm1(-max(delta, 0) / ref.saturation_scale_pN)
        return ref.rate_s_inv * np.exp(slope)

    k = rate(force)
    single = survive(1.0, k, t)
    w = ref.fast_or_initial_double_fraction
    if ref.observation_model == "mixture":
        fast = k * ref.fast_component_s_inv / ref.rate_s_inv
        single = (1 - w) * single + w * survive(1.0, fast, t)
    elif ref.observation_model == "two_tether":
        # Two -> one -> zero. Independent matrix exponential check.
        exit_rate = 2 * rate(force / 2)
        gen = np.array([[-exit_rate, 0.0], [exit_rate, -k]])
        single = (expm(gen * t) @ [w, 1 - w]).sum()
    else:
        assert ref.observation_model == "single"
    return single * survive(1.0, bg, t)


def molecular():
    params = pd.read_csv(FIT / "molecular-parameters.csv").query("scenario=='primary'")
    old = pd.read_csv(FIT / "molecular-predictions.csv").query(
        "scenario=='primary' and split=='holdout'"
    )
    scores = pd.read_csv(FIT / "molecular-scores.csv").query(
        "scenario=='primary' and split=='holdout' and score_window=='full' and condition_id!='all'"
    )
    keys = ["assay", "model", "observation_model"]
    points, results = [], []
    for key, p in params.groupby(keys):
        ref = p.query("split=='fit'").sort_values("force_pN").iloc[0]
        h = p.query("split=='holdout'").iloc[0]
        assert h.condition_id == {"camp": "camp4_9p4", "adhikari": "adhi2b_15"}[key[0]]
        group = old.groupby(keys).get_group(key).sort_values("time_s").copy()
        obs = DATA.loc[group.observation_id]
        assert (obs.analysis_role == "holdout").all() and (obs.condition_id == h.condition_id).all()
        t = obs.x_value.to_numpy()
        pred = np.array([beads(ref, h.force_pN, h.fitted_background_s_inv, time) for time in t])
        np.testing.assert_allclose(pred, group.predicted_fraction, atol=1e-11, rtol=0)
        y = obs.y_value.to_numpy()
        upper = group.graphical_upper_bound_fraction.to_numpy()
        err = np.where(np.isfinite(upper), np.minimum(upper - pred, 0), y - pred)
        group["observed_fraction"] = y
        group["predicted_fraction"] = pred
        group["scoring_residual_fraction"] = err
        group["residual_fraction"] = np.where(np.isfinite(upper), np.nan, y - pred)
        points.append(group)
        take = group.eligible_for_score.to_numpy()
        t, err = t[take], err[take]
        weights = np.diff(np.r_[0.0, (t[:-1] + t[1:]) / 2, t[-1]]) / t[-1]
        rmse = np.sqrt(weights @ (err**2))
        np.testing.assert_allclose(
            rmse, scores.groupby(keys).get_group(key).weighted_rmse_fraction, atol=1e-11, rtol=0
        )
        results.append(
            dict(
                zip(keys, key),
                rate_source="Task 3 fit from D",
                condition=h.condition_id,
                force_pN=h.force_pN,
                scored_times=len(t),
                weighted_RMSE_fraction=rmse,
                source_url=ref.source_url,
            )
        )
    pd.concat(points).to_csv(OUT / "beads.csv", index=False)
    pd.DataFrame(results).to_csv(OUT / "bead_scores.csv", index=False)


def fibrils():
    params = pd.read_csv(FIT / "flynn-parameters.csv").query("scenario=='radial_SE'")
    old = (
        pd.read_csv(FIT / "flynn-predictions-residuals.csv")
        .query(
            "scenario=='radial_SE' and condition=='high' and model in ['constant','signed_exponential']"
        )
        .copy()
    )
    assert len(old) == 2
    for i, r in old.iterrows():
        source = DATA.loc[r.observation_id]
        assert source.analysis_role == "holdout" and source.y_unit == "nm/s"
        p = params[params.model == r.model].set_index("parameter").estimate
        erosion = p.effective_erosion_slack * np.exp(p.get("rate_exponent", 0.0) * r.x_value)
        assert erosion >= 0
        pred = p.radial_background_drift - erosion
        np.testing.assert_allclose(pred, r.predicted, atol=1e-12, rtol=0)
        old.loc[i, ["observed", "predicted", "residual_obs_minus_pred"]] = [
            source.y_value,
            pred,
            source.y_value - pred,
        ]
    old.to_csv(OUT / "fibrils.csv", index=False)


if __name__ == "__main__":
    molecular()
    fibrils()
