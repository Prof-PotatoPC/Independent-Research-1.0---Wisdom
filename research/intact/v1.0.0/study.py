"""Reproduce the Task 6 intact socket and material runs with a single BLAS thread."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import json
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
from solver import Socket, ROOT

OUT = Path(__file__).parent / "results"
OBS = ROOT / "evidence/v1.0.0/tooth-force-observations.csv"


def human(data):
    # Continuous groups only, Gadzella et al. Table of inverse solutions.
    g = np.mean([0.562, 0.520])
    tau = np.mean([21.9, 19.6])
    rows = data[data.condition_id.str.startswith("WU2018:")].copy()
    rows["rate_N_min"] = rows.condition_id.str.extract(r"-(\d)N$").astype(int)
    rows["split"] = np.where(rows.rate_N_min == 5, "challenge", "fit")
    rows["prediction"] = np.nan
    fit = rows.split == "fit"
    values = {}
    for key, group in rows[fit].groupby("y_variable"):
        weights = 1 / group.source_uncertainty_value.fillna(1) ** 2
        values[key] = np.average(group.y_value, weights=weights)
        rows.loc[rows.y_variable == key, "prediction"] = values[key]
    # Match early aligned ramp secant at the shared 60 s duration.
    r = 0.7 * g * tau / 60 * (1 - np.exp(-60 / tau))
    first = values["E1"] / (1 + r)
    params = dict(
        E1=first,
        E2=first + values["E2"] - values["E1"],
        transition=values["bilinear strain breakpoint"],
        g=g,
        tau_s=tau,
    )
    rows["error"] = rows.prediction - rows.y_value
    rows["error_SD"] = rows.error / rows.source_uncertainty_value
    rows[
        [
            "observation_id",
            "split",
            "rate_N_min",
            "y_variable",
            "y_unit",
            "y_value",
            "source_uncertainty_value",
            "prediction",
            "error",
            "error_SD",
        ]
    ].to_csv(OUT / "human.csv", index=False)
    (OUT / "material.json").write_text(json.dumps(params, indent=2) + "\n")
    return params


def run_socket(label, params, level="coarse", steps=4, hold=True, **options):
    start = perf_counter()
    socket = Socket(level, params, **options)
    seconds = np.linspace(0, 6, steps + 1)
    if hold:
        seconds = np.r_[seconds, np.linspace(6, 66, 2 * steps + 1)[1:]]
    rows = []
    for prev, t in zip(seconds, seconds[1:]):
        result = socket.advance(0.024 * min(1, t / 6), t - prev)
        rows.append(dict(case=label, level=level, time_s=t, dt_s=t - prev, **result))
    frame = pd.DataFrame(rows)
    peak = frame.loc[frame.force_N.idxmax()]
    summary = dict(
        case=label,
        level=level,
        steps=steps,
        peak_N=peak.force_N,
        end_N=frame.force_N.iloc[-1],
        end_s=seconds[-1],
        work_mJ=frame.work_mJ.iloc[-1],
        max_balance_N=frame.balance_N.max(),
        max_moment_Nmm=frame.moment_Nmm.max(),
        max_residual=frame.residual.max(),
        max_gap_mJ=frame.energy_gap_mJ.abs().max(),
        min_J=frame.min_J.min(),
        max_grad=frame.max_grad.max(),
        runtime_s=perf_counter() - start,
    )
    print(label, summary["peak_N"], summary["runtime_s"], flush=True)
    return frame, summary


def main():
    OUT.mkdir(exist_ok=True)
    params = human(pd.read_csv(OBS))
    cases = []
    for level in ["coarse", "intermediate", "refined"]:
        cases.append(run_socket(level, params, level))
    for level in ["coarse", "intermediate", "refined"]:
        cases.append(run_socket(level + "_fine", params, level, steps=16))
    cases.append(run_socket("refined32", params, "refined", steps=32))
    for n in [8, 32]:
        cases.append(run_socket(f"time{n}", params, steps=n))
    for name, options in [
        ("free", dict(free=True)),
        ("tight", dict(tol=1e-10)),
        ("tooth", dict(tooth=True)),
        ("bone", dict(bone=True)),
        ("both", dict(tooth=True, bone=True)),
        ("short_bone", dict(bone=True, half=True)),
        ("pre", dict(offset=0.02)),
        ("slack", dict(offset=-0.02)),
        ("radial", dict(radial=True)),
        ("less_matrix", dict(matrix_fraction=0.4)),
        ("more_matrix", dict(matrix_fraction=0.95)),
    ]:
        cases.append(run_socket(name, params, hold=False, **options))
    for name, change in [
        ("elastic", dict(g=0)),
        ("slow", dict(tau_s=2 * params["tau_s"])),
        ("fast", dict(tau_s=0.5 * params["tau_s"])),
    ]:
        cases.append(run_socket(name, dict(params, **change)))
    pd.concat([pair[0] for pair in cases]).to_csv(OUT / "history.csv", index=False)
    summary = pd.DataFrame([pair[1] for pair in cases])
    summary["peak_change_pct"] = 100 * (summary.peak_N / summary.peak_N.iloc[0] - 1)
    summary.to_csv(OUT / "cases.csv", index=False)


if __name__ == "__main__":
    main()
