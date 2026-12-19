"""Audit the exported histories and compare simulation, calibration and reserved measurements."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).parent / "results"


def read(name):
    return pd.read_csv(OUT / (name + ".csv"))


def summarize():
    c = read("cases").set_index("case")
    h = read("history")
    assert c.max_balance_N.max() < 1e-7 and c.max_moment_Nmm.max() < 1e-7
    assert c.min_J.min() > 0 and c.max_residual.max() <= 1.01e-9
    assert h.groupby("case").diss_mJ.diff().min() > -1e-11
    peak = h[h.time_s == 6].set_index("case")
    metrics = c[["peak_N", "end_N", "work_mJ"]].join(peak.filter(regex="mean|p95"))
    delta = pd.DataFrame(
        {
            "mesh_change": abs(metrics.loc["refined_fine"] - metrics.loc["intermediate_fine"]),
            "time_change": abs(metrics.loc["refined32"] - metrics.loc["refined_fine"]),
            "solver_change": abs(metrics.loc["tight"] - metrics.loc["coarse"]),
        }
    )
    # The two solver-tolerance cases share the ramp only.
    delta.loc["end_N", "solver_change"] = np.nan
    delta["screen"] = delta.sum(axis=1)
    delta["reference"] = metrics.loc["refined32"]
    delta.to_csv(OUT / "resolution.csv")
    assert delta.loc["peak_N", "screen"] < 0.01 * c.loc["refined32", "peak_N"]
    assert c.loc["refined32", "max_gap_mJ"] < 0.01 * c.loc["refined32", "work_mJ"]
    # Upper limit of the aligned tangent loss ratio over Wu et al. 2019 test frequencies.
    par = json.loads((OUT / "material.json").read_text())
    w = 2 * np.pi * np.array([0.5, 1, 2, 5, 10]) * par["tau_s"]
    loss = par["g"] * w / (1 + (1 + par["g"]) * w**2)
    dma = pd.DataFrame(
        dict(
            sample=[1, 1, 2, 2, 3, 3],
            region=["cervical", "middle"] * 3,
            tan_delta=[0.138, 0.184, 0.183, 0.107, 0.078, 0.143],
            SD=[0.027, 0.061, 0.053, 0.007, 0.008, 0.035],
        )
    )
    dma["matrix_max"] = loss.max()
    dma.to_csv(OUT / "human_dynamic.csv", index=False)
    print(delta)
    print(c.loc["refined32"])


def plot():
    h = read("history")
    h = h[h.case == "refined32"]
    ramps = read("swine_ramps")
    dwell = read("swine_dwell")
    hold = read("swine_holdout")
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    navy, teal, rust = "#213851", "#00776d", "#ac4a23"
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e2e6ea")
        ax.set_axisbelow(True)
    a, b, c, d = axes.flat
    a.plot(np.r_[0, h.time_s], np.r_[0, h.force_N], color=navy, lw=2)
    a.axvline(6, color="grey", linestyle=":")
    a.set(xlabel="Time (s)", ylabel="Axial reaction (N)", ylim=(0, 2.2))
    a.text(8, 0.65, "Hold at 0.024 mm", color=navy)
    for panel, group in ramps.groupby("panel"):
        color = teal if panel == "A" else rust
        b.fill_between(group.dx_mm, group.lower_N, group.upper_N, color=color, alpha=0.12)
        b.scatter(group.dx_mm, group.mid_N, color=color, s=18)
        b.plot(
            group.dx_mm, group.pred_N, color=color, label=f"{group.rate_mm_min.iloc[0]:g} mm/min"
        )
    b.set(xlabel="Travel since 50 N (mm)", ylabel="Force (N)")
    b.legend(frameon=False)
    t = dwell.time_s - dwell.time_s.min()
    c.errorbar(t, dwell.upper_N, yerr=dwell.read_bound_N, color=teal, fmt="o", ms=4, capsize=2)
    c.plot(t, dwell.fit_N, color=navy)
    c.set(xlabel="Time since first reading (s)", ylabel="Force (N)")
    c.text(0.97, 0.9, "Single dwell", ha="right", transform=c.transAxes, color=navy)
    for (series, force), group in hold[hold.series.str.contains("fig11")].groupby(
        ["series", "target_N"]
    ):
        if force == 175:
            d.plot(group.time_s, group.observed_change_mm, "o-", color=teal, ms=4, alpha=0.8)
        if series.endswith("blue"):
            d.plot(group.time_s, group.predicted_change_mm, linestyle="--", color=rust)
    d.set(xlabel="Experiment time (s)", ylabel="Travel since 300 s (mm)", ylim=(-0.05, 0.5))
    d.text(308, 0.4, "Four observed traces", color=teal)
    d.text(465, 0.035, "Both model loads", color=rust)
    for ax, title in zip(
        axes.flat,
        [
            "FDI 31  /  simulated ramp and hold",
            "Swine  /  continuous loading fit",
            "Swine  /  relaxation fit",
            "Swine  /  held-out intact creep",
        ],
    ):
        ax.set_title(title, loc="left", pad=10, fontweight="bold", color=navy)
    fig.tight_layout(pad=2.3)
    fig.savefig(OUT / "comparison.png", dpi=165)


if __name__ == "__main__":
    summarize()
    plot()
