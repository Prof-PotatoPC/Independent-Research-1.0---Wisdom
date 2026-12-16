"""Render the Task 3 research figure from exported model predictions."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


RULES = {
    "constant": ("Constant", "#007782", "--"),
    "bell": ("Signed Bell", "#B95521", "-"),
}
PURPLE = "#7155A2"
FIT_COLORS = ["#8CA1B3", "#4E687E"]
HOLDOUT_COLOR = "#172839"
INK = "#1C2934"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def sorted_values(rows, x, y):
    pairs = sorted((float(row[x]), float(row[y])) for row in rows if row.get(x) and row.get(y))
    return np.asarray(pairs, dtype=float).T


def add_panel_title(ax, panel, title):
    ax.set_title(rf"$\bf{{{panel}}}$  {title}", loc="left", pad=9)


def prepare_axes(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#9DAAB5")
    ax.tick_params(length=3, color="#9DAAB5")
    ax.grid(axis="y", color="#E6EBEF", linewidth=0.65)
    ax.set_axisbelow(True)


def molecular_panels(curves_ax, residual_ax, rows, trajectories, source_name, calibration_conditions, holdout):
    selected = [
        row for row in rows
        if row["scenario"] == "primary" and row["observation_model"] == "single"
        and row["condition_id"] in {*calibration_conditions, holdout}
    ]
    baseline = [row for row in selected if row["model"] == "constant"]
    axis_scale = 60
    forces = {}
    for index, condition_id in enumerate([*calibration_conditions, holdout]):
        condition_rows = [row for row in baseline if row["condition_id"] == condition_id]
        forces[condition_id] = float(condition_rows[0]["force_pN"])
        color = HOLDOUT_COLOR if condition_id == holdout else FIT_COLORS[index]
        uncensored = [row for row in condition_rows if not row["graphical_upper_bound_fraction"]]
        time, values = sorted_values(uncensored, "time_s", "observed_fraction")
        label = f'{forces[condition_id]:g} pN · {"holdout" if condition_id == holdout else "fit"}'
        if source_name.startswith("Camp") and not forces[condition_id]:
            label = "0 pN nominal · fit"
        curves_ax.scatter(time / axis_scale, values, color=color, s=17, label=label, zorder=5)
        bounds = [row for row in condition_rows if row["graphical_upper_bound_fraction"]]
        if bounds:
            x, y = sorted_values(bounds, "time_s", "graphical_upper_bound_fraction")
            curves_ax.scatter(x / axis_scale, y, marker="v", facecolors="white", edgecolors=color, s=23, zorder=5)

    held = [row for row in selected if row["condition_id"] == holdout]
    holdout_curves = [
        row for row in trajectories
        if row["scenario"] == "primary" and row["observation_model"] == "single"
        and row["condition_id"] == holdout
    ]
    saturation = sorted({row["model"] for row in held if row["model"].startswith("saturation")})
    for ax, variable, relevant in (
        (curves_ax, "predicted_fraction", holdout_curves),
        (residual_ax, "scoring_residual_fraction", held),
    ):
        if saturation:
            profiles = []
            for name in saturation:
                x, y = sorted_values([row for row in relevant if row["model"] == name], "time_s", variable)
                profiles.append(y)
            ax.fill_between(
                x / axis_scale, np.min(profiles, axis=0), np.max(profiles, axis=0),
                color=PURPLE, alpha=0.22, label="Saturation scale range", zorder=1,
            )
        for model, (label, color, linestyle) in RULES.items():
            x, y = sorted_values([row for row in relevant if row["model"] == model], "time_s", variable)
            ax.plot(x / axis_scale, y, label=label, linewidth=1.6, color=color, linestyle=linestyle, zorder=3)

    holdout_readings = [
        row for row in held if row["model"] == "constant" and row["scale_fraction"] and row["observed_fraction"]
        and not row["graphical_upper_bound_fraction"] and float(row["time_s"]) > 0
    ]
    min_bars = 4 if source_name.startswith("Camp") else 3
    for row in holdout_readings[::min_bars]:
        curves_ax.errorbar(
            float(row["time_s"]) / axis_scale, float(row["observed_fraction"]),
            yerr=float(row["scale_fraction"]), ecolor="#3D4E5B", linewidth=0.65,
            capsize=1.7, fmt="none", alpha=0.7, zorder=4,
        )
    curves_ax.set(
        ylabel="Beads remaining (fraction)", xlabel="Elapsed time (min)",
        ylim=(-0.04, 1.06),
    )
    curves_ax.legend(loc="upper right", ncol=2, handlelength=1.5, columnspacing=0.75, fontsize=7.2,
                     frameon=True, facecolor="white", edgecolor="none", framealpha=0.94)
    residual_ax.axhline(0, linewidth=0.85, color="#87939E")
    residual_ax.set(ylabel="Bound-aware residual (fraction)", xlabel="Elapsed time (min)")
    residual_ax.legend(loc="best", handlelength=1.6, fontsize=7.2)


def flynn_panel(ax, output_dir):
    radial_curves = [
        row for row in read_csv(output_dir / "flynn-curves.csv")
        if row["scenario"] == "radial_SE"
    ]
    floor_models = sorted({row["model"] for row in radial_curves if row["model"].startswith("saturation_floor")})
    responses = []
    for model in floor_models:
        x, y = sorted_values([row for row in radial_curves if row["model"] == model], "x_value", "predicted")
        responses.append(y)
    ax.fill_between(x, np.min(responses, axis=0), np.max(responses, axis=0),
                    color=PURPLE, alpha=0.22, label="Assumed floor range")
    for key, style in [("constant", RULES["constant"]), ("signed_exponential", ("Signed exponential", "#B95521", "-"))]:
        label, color, line = style
        x, y = sorted_values([row for row in radial_curves if row["model"] == key], "x_value", "predicted")
        ax.plot(x, y, color=color, linestyle=line, linewidth=1.6, label=label)
    labeled = set()
    for row in read_csv(output_dir / "flynn-predictions-residuals.csv"):
        if row["scenario"] != "radial_SE" or row["model"] != "constant" or row["condition"] == "control":
            continue
        is_holdout = row["analysis_role"] == "holdout"
        label = "High-load holdout ± SD" if is_holdout else "Fit observations ± SD"
        ax.errorbar(float(row["x_value"]), float(row["observed"]), yerr=float(row["source_SD"]),
                    fmt="s" if is_holdout else "o", color=HOLDOUT_COLOR if is_holdout else FIT_COLORS[1],
                    capsize=2, markersize=4.5, linewidth=1, label=label if label not in labeled else None, zorder=5)
        labeled.add(label)
    ax.set(xlabel="Initial axial load (pN per monomer)", ylabel="Signed radial change (nm/s)",
           xticks=[0, 5, 10, 15, 20, 25], xlim=(-1.5, 26))
    ax.legend(loc="lower right", fontsize=7.2, ncol=2, columnspacing=0.75, handlelength=1.5)
    add_panel_title(ax, "E", "Flynn · bovine scleral fibrils")


def mansoor_panel(ax, output_dir):
    rows = [
        row for row in read_csv(output_dir / "tissue-predictions.csv")
        if row["assay"] == "Mansoor tendon" and row["sensitivity"] == "source_CI_log"
        and row["split"] == "held_out_condition"
    ]
    source = [row for row in rows if row["model"] == "constant"]
    x = np.array([float(row["loading_low"]) for row in source])
    y = np.array([float(row["observed"]) for row in source])
    lo = np.array([float(row["source_interval_low"]) for row in source])
    hi = np.array([float(row["source_interval_high"]) for row in source])
    ax.errorbar(x, y, yerr=[y-lo, hi-y], marker="o", linestyle="none", label="Source estimate and 95% CI",
                markersize=4, color=HOLDOUT_COLOR, elinewidth=1, capsize=2, zorder=4)
    markers = [
        ("constant", -5, "Constant", RULES["constant"][1], "s"),
        ("signed_monotone", 0, "Signed monotone", RULES["bell"][1], "D"),
        ("heel_point_minimum", 5, "Heel-point minimum", PURPLE, "^"),
    ]
    for model, shift, label, color, symbol in markers:
        x, y = sorted_values([row for row in rows if row["model"] == model], "loading_low", "prediction")
        ax.scatter(x+shift, y, s=29, marker=symbol, facecolor="white", edgecolor=color, linewidth=1.1,
                   label=label, zorder=5)
    ax.set(xlabel="Static strain (% of heel-point strain)", ylabel="Force-derived degradation rate (1/h)",
           xticks=[0, 50, 100, 150], xlim=(-13, 163))
    ax.legend(loc="upper right", ncol=2, handlelength=1.4, columnspacing=0.65, fontsize=7.2)
    add_panel_title(ax, "F", "Mansoor · decellularized porcine patellar tendon")


def tissue_panels(flynn_ax, mansoor_ax, output_dir):
    flynn_panel(flynn_ax, output_dir)
    mansoor_panel(mansoor_ax, output_dir)


def render(output_dir):
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.titlesize": 11,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "pdf.fonttype": 42,
    })
    fig, axes = plt.subplots(3, 2, figsize=(12, 11), layout="constrained")
    for ax in axes.ravel():
        prepare_axes(ax)
    molecular = read_csv(output_dir / "molecular-predictions.csv")
    trajectories = read_csv(output_dir / "molecular-trajectories.csv")
    camp_title = "Camp · recombinant human type I tethers"
    adhikari_title = "Adhikari · human heterotrimeric type I tethers"
    molecular_panels(
        axes[0, 0], axes[1, 0], molecular, trajectories, camp_title,
        ["camp4_zero", "camp4_3p6"], "camp4_9p4",
    )
    molecular_panels(
        axes[0, 1], axes[1, 1], molecular, trajectories, adhikari_title,
        ["adhi2b_0p25", "adhi2b_5p2"], "adhi2b_15",
    )
    add_panel_title(axes[0, 0], "A", camp_title)
    add_panel_title(axes[0, 1], "B", adhikari_title)
    add_panel_title(axes[1, 0], "C", "Camp · 9.4 pN prediction residuals")
    add_panel_title(axes[1, 1], "D", "Adhikari · 15 pN prediction residuals")
    tissue_panels(axes[2, 0], axes[2, 1], output_dir)
    fig.suptitle("Cleavage-rule predictions in published collagen assays", fontsize=17, fontweight="bold")
    metadata = {"Title": "Cleavage-rule predictions in published collagen assays", "Creator": "Task 3 analysis v1.0.0"}
    fig.savefig(output_dir / "figure-1.pdf", metadata={**metadata, "CreationDate": None, "ModDate": None})
    fig.savefig(output_dir / "figure-1.png", dpi=220, metadata=metadata)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    render(parser.parse_args().output_dir)
