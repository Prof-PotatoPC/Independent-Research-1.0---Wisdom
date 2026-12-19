"""Separate reduced swine reference. No anatomy or parameters are fitted to the holdouts."""

import json
import numpy as np
import pandas as pd
from scipy.optimize import nnls, curve_fit
from study import OUT, OBS

# (x1, x2, t1, t2, y1, y2, force1, force2) from Figure 10.
CAL = {
    "A": (136, 714, 400, 700, 460, 34, 50, 250),
    "B": (79, 700, 120, 180, 1022, 634, 50, 300),
    "C": (106, 640, 100, 200, 1569, 1194, 50, 300),
}


def convert(panel, rows):
    x1, x2, t1, t2, y1, y2, f1, f2 = CAL[panel]
    scale = (f2 - f1) / (y2 - y1)
    rows = rows.copy()
    rows["time_s"] = t1 + (rows.x_px - x1) * (t2 - t1) / (x2 - x1)
    for key in ["upper", "lower"]:
        rows[key + "_N"] = f1 + (rows["y_" + key + "_px"] - y1) * scale
        y = rows["y_" + key + "_read2_px"]
        if panel == "C":
            y = (y - 3.5) / 8 + 1315
        else:
            y = y / 1.5 + (10 if panel == "A" else 580)
        rows[key + "_read_N"] = f1 + (y - y1) * scale
    rows["read_bound_N"] = np.maximum(
        2 * abs(scale),
        np.fmax(abs(rows.upper_N - rows.upper_read_N), abs(rows.lower_N - rows.lower_read_N)),
    )
    rows["time_bound_s"] = 2 * (t2 - t1) / (x2 - x1)
    return rows


def relax(t, plateau, amplitude, tau):
    return plateau + amplitude * np.exp(-t / tau)


def loading_fit(ramp, tau, target):
    speed = ramp.rate_mm_min / 60
    design = np.column_stack((ramp.dx_mm, speed * tau * (-np.expm1(-ramp.elapsed_s / tau))))
    coeff, _ = nnls(design, target - 50)
    return coeff, 50 + design @ coeff


def creep(t, force, stiffness, g, tau):
    # Analytical standard linear solid compliance under a force ramp followed by a hold.
    rate = 100 / 60
    duration = (force - 50) / rate
    elapsed = t - force / rate
    assert elapsed.min() >= 0
    retardation = tau * (1 + g)
    correction = g * tau * (-np.expm1(-duration / retardation)) * np.exp(-elapsed / retardation)
    return rate * (duration - correction) / stiffness


def main():
    OUT.mkdir(exist_ok=True)
    raw = pd.read_csv(OUT.parent / "figure10.csv")
    a, b, dwell = [convert(k, v) for k, v in raw.groupby("panel")]
    ramp = pd.concat([a, b])
    slow = ramp.panel == "A"
    ramp["elapsed_s"] = ramp.time_s - np.where(slow, 375, 123)
    ramp["rate_mm_min"] = np.where(slow, 0.2, 2.0)
    ramp["dx_mm"] = ramp.elapsed_s * ramp.rate_mm_min / 60
    ramp["mid_N"] = (ramp.upper_N + ramp.lower_N) / 2
    tau = (21.9 + 19.6) / 2
    profiles = []
    for tau_test in [2, 5, 10, tau, 40, 80, 160, 320]:
        for target in ["mid_N", "upper_N", "lower_N"]:
            (k, beta), pred = loading_fit(ramp, tau_test, ramp[target])
            profiles.append(
                dict(
                    target=target,
                    tau_s=tau_test,
                    K_N_mm=k,
                    g=beta / k if k > 0 else np.nan,
                    RMSE_N=np.mean((pred - ramp[target]) ** 2) ** 0.5,
                )
            )
    pd.DataFrame(profiles).to_csv(OUT / "swine_profiles.csv", index=False)
    (k, beta), pred = loading_fit(ramp, tau, ramp.mid_N)
    g = beta / k
    ramp["pred_N"] = pred
    ramp["error_N"] = pred - ramp.mid_N
    ramp.to_csv(OUT / "swine_ramps.csv", index=False)
    # A context-only fit for one black dwell. Its coefficients never enter the predictions.
    t = dwell.time_s - dwell.time_s.iloc[0]
    fits = {}
    for field in ["upper_N", "upper_read_N"]:
        pars, _ = curve_fit(relax, t, dwell[field], p0=[175, 35, 8], bounds=(0, np.inf))
        fits[field] = pars.tolist()
    dwell["fit_N"] = relax(t, *fits["upper_N"])
    dwell.to_csv(OUT / "swine_dwell.csv", index=False)
    data = pd.read_csv(OBS)
    pigs = data[data.condition_id.str.startswith("GADZELLA2025:")]
    peaks = pigs[pigs.analysis_role == "mechanics_fit"].copy()
    # Fit a common end displacement above the 50 N reference on the monotone branch.
    from scipy.optimize import least_squares

    v = peaks.condition_id.map({"GADZELLA2025:0.2mm-min": 0.2, "GADZELLA2025:2mm-min": 2}) / 60

    def tensile(x):
        return 50 + k * x + beta * v * tau * (-np.expm1(-x / (v * tau)))

    end = least_squares(lambda z: tensile(z[0]) - peaks.y_value, [1.0]).x[0]
    peaks["pred_N"] = tensile(end)
    peaks["error_N"] = peaks.pred_N - peaks.y_value
    peaks[
        ["observation_id", "condition_id", "y_value", "reading_uncertainty_y", "pred_N", "error_N"]
    ].to_csv(OUT / "swine_peaks.csv", index=False)
    stats = dict(K_N_mm=k, g=g, tau_s=tau, end_mm=end, dwell_fits=fits)
    (OUT / "swine_parameters.json").write_text(json.dumps(stats, indent=2) + "\n")
    hold = pigs[
        (pigs.analysis_role == "mechanics_holdout") & (pigs.y_variable == "crosshead displacement")
    ]
    comparisons = []
    for name, rows in hold.groupby("series_id"):
        intact = "fig11" in name
        for force in ([175, 200] if intact else [175]):
            fraction = 1 if intact else (15 - 4) / 15
            x = creep(rows.x_value, force, k * fraction, g, tau)
            for (_, r), increment in zip(rows.iterrows(), x):
                comparisons.append(
                    dict(
                        series=name,
                        observation_id=r.observation_id,
                        target_N=force,
                        time_s=r.x_value,
                        observed_mm=r.y_value,
                        read_mm=r.reading_uncertainty_y,
                        pred_mm=1 + increment,
                        error_mm=1 + increment - r.y_value,
                        observed_change_mm=r.y_value - rows.y_value.iloc[0],
                        predicted_change_mm=increment - x.iloc[0],
                        beyond_end=increment > end,
                    )
                )
    pd.DataFrame(comparisons).to_csv(OUT / "swine_holdout.csv", index=False)


if __name__ == "__main__":
    main()
