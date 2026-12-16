"""Check the released results and perturb held-out outcomes to detect fitting leakage."""

import argparse
import csv
from math import isclose, isfinite
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from run import DEFAULT_DATA, HERE


FROZEN_MOLECULAR = {
    "camp": ({"camp4_zero", "camp4_3p6"}, "camp4_9p4"),
    "adhikari": ({"adhi2b_0p25", "adhi2b_5p2"}, "adhi2b_15"),
}


def read(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def close(x, y):
    return isclose(float(x), float(y), abs_tol=1e-11, rel_tol=1e-10)


def check_results(data, results):
    evidence = {row["observation_id"]: row for row in read(data / "cleavage-observations.csv")}
    predictions = read(results / "molecular-predictions.csv")
    for assay, (training, heldout) in FROZEN_MOLECULAR.items():
        for split, conditions in (("fit", training), ("holdout", {heldout})):
            assert {row["condition_id"] for row in predictions if row["assay"] == assay and row["split"] == split} == conditions
    for row in predictions:
        source = evidence[row["observation_id"]]
        observed, predicted = float(row["observed_fraction"]), float(row["predicted_fraction"])
        assert source["condition_id"] == row["condition_id"] and close(source["x_value"], row["time_s"])
        assert 0 <= predicted <= 1 and isfinite(observed)
        if row["residual_fraction"]:
            assert close(observed-predicted, row["residual_fraction"]), row
        bound = row["graphical_upper_bound_fraction"]
        if bound:
            assert close(min(0, float(bound)-predicted), row["scoring_residual_fraction"]), row
        if float(row["time_s"]) == 0:
            assert row["eligible_for_score"] == "False", row
    parameters = read(results / "molecular-parameters.csv")
    assert all(row["optimizer_success"] == "True" for row in parameters)

    flynn = read(results / "flynn-heldout-scores.csv")
    assert {row["observation_id"] for row in flynn} == {"FLYNN2013-EARLY-RADIUS-high"}
    for row in flynn:
        assert close(float(row["observed"])-float(row["predicted"]), row["residual_obs_minus_pred"]), row
    assert all(
        row["censor_time_s"] == "14400" and row["fibrils_surviving"] == "3"
        for row in read(results / "flynn-censoring.csv")
    )
    for row in read(results / "tissue-predictions.csv"):
        if row["prediction"]:
            assert close(float(row["observed"])-float(row["prediction"]), row["residual_observed_minus_prediction"]), row

    roadmap = read(results / "camp-roadmap-check.csv")[0]
    assert close(0.1 ** (9.4/3.6), roadmap["heldout_predicted_ratio_1"])
    print(f"PASS source joins, residuals, censoring, and convergence ({len(predictions)} molecular prediction rows)")


def perturb_holdouts(data, results):
    changed_tissue = {"MANSOOR26-S3D-degradation-rate", "DENG2024:F4c:D-6"}
    with TemporaryDirectory(prefix="cleavage-holdout-") as work:
        work = Path(work)
        alternate = work / "evidence"
        shutil.copytree(data, alternate)
        observations = alternate / "cleavage-observations.csv"
        rows = read(observations)
        count = 0
        for row in rows:
            if row["analysis_role"] == "holdout" or row["observation_id"] in changed_tissue:
                row["y_value"] = str(0.85*float(row["y_value"]) + 0.01)
                count += 1
        assert count > len(changed_tissue)
        with observations.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        for name in ["molecular", "flynn", "tissue"]:
            subprocess.run(
                [sys.executable, str(HERE / f"{name}.py"), "--data-dir", str(alternate), "--output-dir", str(work)],
                check=True,
            )
        for filename in [
            "molecular-parameters.csv", "molecular-trajectories.csv",
            "flynn-parameters.csv", "flynn-curves.csv",
        ]:
            assert (work / filename).read_bytes() == (results / filename).read_bytes(), filename
        for filename in ["molecular-scores.csv", "flynn-heldout-scores.csv"]:
            assert (work / filename).read_bytes() != (results / filename).read_bytes(), filename

        def omitted_predictions(directory):
            return {
                (row["observation_id"], row["model"], row["sensitivity"]): float(row["prediction"])
                for row in read(directory / "tissue-predictions.csv")
                if row["split"] == "held_out_condition" and row["observation_id"] in changed_tissue
            }

        base = omitted_predictions(results)
        other = omitted_predictions(work)
        assert base and base.keys() == other.keys()
        assert all(close(base[key], other[key]) for key in base)
    print("PASS perturbing omitted outcomes preserves trained parameters and omitted-condition predictions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-dir", type=Path, default=HERE / "results")
    args = parser.parse_args()
    check_results(args.data_dir, args.output_dir)
    perturb_holdouts(args.data_dir, args.output_dir)
