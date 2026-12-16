"""Reproduce the Camp roadmap check and conditional PDL transfer scenarios."""

import argparse
import csv
from itertools import product
import math
from pathlib import Path


FOLD_MARGINS = (1.10, 1.25, 1.50)
# These are assumed contrasts, not fitted scale parameters.
LOG_RESPONSE_SCALING = (0.10, 0.50, 1.00)


def read_csv(path, key):
    with path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    return {row[key]: row for row in rows}


def write_csv(path, rows):
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def value(row):
    return float(row["y_value"])


def fold_side(ratio, margin):
    if ratio < 1.0 / margin:
        return "below"
    if ratio > margin:
        return "above"
    return "within"


def envelope_side(low, high, margin):
    low_side = fold_side(low, margin)
    high_side = fold_side(high, margin)
    return low_side if low_side == high_side else "crosses a boundary"


def source_endpoint_box(row, add_reading_error=True):
    magnitude = float(row["reading_uncertainty_y"] or 0.0) if add_reading_error else 0.0
    low = float(row["source_ci_low"]) if row["source_ci_low"] else value(row)
    high = float(row["source_ci_high"]) if row["source_ci_high"] else value(row)
    return low - magnitude, high + magnitude


def ratio_box(function, numerator_row, denominator_row):
    return extrema(
        function,
        source_endpoint_box(numerator_row),
        source_endpoint_box(denominator_row),
    )


def extrema(function, *boxes):
    values = [function(*corner) for corner in product(*boxes)]
    return min(values), max(values)


def camp_diagnostic(observations, conditions, sources):
    reference = observations["camp_reported_zero"]
    low = observations["camp_reported_3p6_slow"]
    high = observations["camp_reported_9p4_slow"]
    assert reference["y_unit"] == low["y_unit"] == high["y_unit"] == "1/s"
    low_force_row = conditions[low["condition_id"]]
    high_force_row = conditions[high["condition_id"]]
    assert low_force_row["load_unit"] == high_force_row["load_unit"] == "pN"
    low_force = float(low_force_row["load_value"])
    high_force = float(high_force_row["load_value"])
    low_sd = float(low_force_row["load_uncertainty"])
    high_sd = float(high_force_row["load_uncertainty"])

    ratio_low = value(low) / value(reference)
    ratio_reported = value(high) / value(reference)
    force_cases = (
        ("nominal", low_force, high_force),
        ("smallest ratio from one-SD force corners", low_force - low_sd, high_force + high_sd),
        ("largest ratio from one-SD force corners", low_force + low_sd, high_force - high_sd),
    )
    rows = []
    for scenario, training_force, heldout_force in force_cases:
        beta = math.log(ratio_low) / training_force
        predicted_ratio = math.exp(beta * heldout_force)
        predicted_rate = value(reference) * predicted_ratio
        rows.append({
            "case": scenario,
            "reference_rate_per_s": value(reference),
            "training_force_pN": training_force,
            "training_slow_rate_per_s": value(low),
            "heldout_force_pN": heldout_force,
            "heldout_reported_slow_rate_per_s": value(high),
            "beta_per_pN": beta,
            "training_ratio_1": ratio_low,
            "heldout_predicted_ratio_1": predicted_ratio,
            "heldout_reported_ratio_1": ratio_reported,
            "heldout_predicted_rate_per_s": predicted_rate,
            "heldout_residual_rate_per_s": value(high) - predicted_rate,
            "reported_over_predicted": ratio_reported / predicted_ratio,
            "source_ids": "camp_reported_zero|camp_reported_3p6_slow|camp_reported_9p4_slow",
            "source_url": sources["CAMP2011"]["primary_url"],
            "input_provenance": "M source-fitted rates and reported force means/SD; A one-log-slope relation and SD-corner perturbations",
        })
    return rows


def proxy_contrasts(observations, sources):
    rows = []

    def add(name, numerator, denominator, transform, source_id, domain, envelope=None):
        values = transform(value(numerator), value(denominator))
        rows.append({
            "proxy_id": name,
            "domain": domain,
            "source_numerator_id": numerator["observation_id"],
            "source_denominator_id": denominator["observation_id"],
            "source_numerator_value": value(numerator),
            "source_denominator_value": value(denominator),
            "source_unit": numerator["y_unit"],
            "source_provenance": f"{numerator['provenance']}/{denominator['provenance']}",
            "source_url": sources[source_id]["primary_url"],
            "proxy_ratio_1": values,
            "proxy_low_1": envelope[0] if envelope else "",
            "proxy_high_1": envelope[1] if envelope else "",
        })

    camp_reference = observations["camp_reported_zero"]
    for phase in ("slow", "fast"):
        add(
            f"camp_3p6_{phase}_over_unloaded",
            observations[f"camp_reported_3p6_{phase}"],
            camp_reference,
            lambda a, b: a / b,
            "CAMP2011",
            "Recombinant type I collagen tether; loaded source-fitted phase versus nominal-zero aggregate rate",
        )

    # Observed, same-time bead-loss proxies from the calibration conditions.
    # Dividing both cumulative hazards by a common time leaves the ratio unchanged.
    for time in (120, 240):
        high = observations[f"adhi2b_5p2_t{time:04d}"]
        low = observations[f"adhi2b_0p25_t{time:04d}"]
        for proxy, transform in (
            ("cumulative_hazard", lambda a, b: math.log(a) / math.log(b)),
            ("fraction_lost", lambda a, b: (1.0 - a) / (1.0 - b)),
        ):
            add(
                f"adhikari_{time}s_{proxy}",
                high,
                low,
                transform,
                "ADHIKARI2012",
                "Human heterotrimeric type I tether; 5.2 versus 0.25 pN; no subtraction of unmatched load-specific blanks",
                ratio_box(transform, high, low),
            )

    flynn_low = observations["FLYNN2013-EARLY-RADIUS-low"]
    flynn_zero = observations["FLYNN2013-EARLY-RADIUS-zero"]
    flynn_sham = observations["FLYNN2013-EARLY-RADIUS-control"]
    sham_rate = value(flynn_sham)

    def one_sd_box(row):
        estimate = value(row)
        deviation = float(row["source_uncertainty_value"])
        return estimate - deviation, estimate + deviation

    def erosion_ratio(a, b, c):
        return (c - a) / (c - b)

    add(
        "flynn_low_over_slack_background_subtracted",
        flynn_low,
        flynn_zero,
        lambda a, b: erosion_ratio(a, b, sham_rate),
        "FLYNN2013",
        "Native bovine scleral type I fibril; signed radial change inferred from stiffness probes",
        extrema(erosion_ratio, one_sd_box(flynn_low), one_sd_box(flynn_zero), one_sd_box(flynn_sham)),
    )
    rows[-1]["background_observation_id"] = flynn_sham["observation_id"]
    rows[-1]["background_value"] = sham_rate

    tendon_slack = observations["MANSOOR26-S3A-degradation-rate"]
    for label in ("C", "D"):
        loaded = observations[f"MANSOOR26-S3{label}-degradation-rate"]
        add(
            f"tendon_static_{label}_over_slack",
            loaded,
            tendon_slack,
            lambda a, b: a / b,
            "MANSOOR2026",
            "Porcine patellar tendon; source-derived force model; static heel-point (%) groups",
            ratio_box(lambda a, b: a / b, loaded, tendon_slack),
        )

    lung_load = observations["DENG2024:F4c:D-6"]
    lung_no_load = observations["DENG2024:F4c:D"]
    for model, transform in (
        ("linear_loss", lambda a, b: (1.0 - a) / (1.0 - b)),
        ("log_loss", lambda a, b: math.log(a) / math.log(b)),
    ):
        add(
            f"lung_600kPa_{model}",
            lung_load,
            lung_no_load,
            transform,
            "DENG2024",
            "Bovine lung fibers; 600 kPa versus no load; ratio of modulus loss proxies at 60 min",
            ratio_box(transform, lung_load, lung_no_load),
        )
    return rows


def scenario(proxies):
    rows = [
        {
            "proxy_id": "any",
            "assumption": "no transferred constraint",
            "target_ratio_range": "all positive ratios",
            "target_identification": "direction and magnitude unresolved",
            "target_provenance": "A scenario choice; no target data",
        },
        {
            "proxy_id": "any",
            "assumption": "assume exact strain independence",
            "target_ratio_point_1": 1.0,
            "target_identification": "null imposed by assumption",
            "target_provenance": "A",
        },
    ]
    for proxy in proxies:
        ratio = proxy["proxy_ratio_1"]
        sign_range = "0 < R < 1" if ratio < 1 else "R > 1"
        rows.append({
            "proxy_id": proxy["proxy_id"],
            "assumption": "assume direction from proxy point only",
            "target_ratio_range": sign_range,
            "target_identification": "direction imposed by assumption; magnitude and band membership unresolved",
            "target_provenance": "A transfer; E off-target proxy input",
        })
        for scale in LOG_RESPONSE_SCALING:
            point = ratio ** scale
            record = {
                "proxy_id": proxy["proxy_id"],
                "assumption": "assume scaled log ratio",
                "log_response_scale_1": scale,
                "target_ratio_point_1": point,
                "target_identification": "scenario implication only",
                "target_provenance": "A transfer; E off-target proxy input",
            }
            for margin in FOLD_MARGINS:
                record[f"point_vs_{margin:.2f}_fold_band"] = fold_side(point, margin)
                record[f"scale_at_{margin:.2f}_fold_boundary_1"] = (
                    math.log(margin) / abs(math.log(ratio)) if ratio != 1.0 else ""
                )
            if proxy["proxy_low_1"] != "":
                low = proxy["proxy_low_1"] ** scale
                high = proxy["proxy_high_1"] ** scale
                record["target_proxy_sensitivity_low_1"] = low
                record["target_proxy_sensitivity_high_1"] = high
                record["proxy_envelope_vs_1.25_fold_band"] = envelope_side(low, high, 1.25)
            rows.append(record)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    observations = read_csv(args.data_dir / "cleavage-observations.csv", "observation_id")
    conditions = read_csv(args.data_dir / "conditions.csv", "condition_id")
    sources = read_csv(args.data_dir / "source-ledger.csv", "source_id")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    diagnostic = camp_diagnostic(observations, conditions, sources)
    proxies = proxy_contrasts(observations, sources)
    scenarios = scenario(proxies)
    write_csv(args.output_dir / "camp-roadmap-check.csv", diagnostic)
    write_csv(args.output_dir / "transfer-proxy-contrasts.csv", proxies)
    write_csv(args.output_dir / "transfer-scenarios.csv", scenarios)


if __name__ == "__main__":
    main()
