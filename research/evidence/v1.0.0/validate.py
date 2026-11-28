"""Check links between the v1.0.0 evidence tables and the frozen assignments."""

import csv
from collections import Counter, defaultdict
from functools import cache
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent


@cache
def read(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def indexed(rows, column):
    result = {}
    for row in rows:
        key = row[column]
        assert key and key not in result, (column, key)
        result[key] = row
    return result


def check_num(row, keys, positive=False):
    for key in keys:
        if row[key]:
            value = float(row[key])
            assert isfinite(value) and (not positive or value >= 0), (key, row)


@cache
def reading_ids(name):
    return {row["observation_id"] for row in read(name)}


def validate():
    sources = indexed(read("source-ledger.csv"), "source_id")
    conditions = indexed(read("conditions.csv"), "condition_id")
    cleavage = read("cleavage-observations.csv")
    tooth = read("tooth-force-observations.csv")
    observations = indexed(cleavage + tooth, "observation_id")
    references = {row["source_id"] for row in conditions.values()}
    assert references == set(sources), references.symmetric_difference(sources)
    for row in conditions.values():
        assert row["role"] and row["source_locator"] and row["provenance"] == "M", row
        check_num(row, ("concentration_value", "temperature_c", "exposure_value",
                        "load_value", "load_low", "load_high"))

    assignments = defaultdict(set)
    roles_by_series = defaultdict(set)
    for row in observations.values():
        condition = conditions[row["condition_id"]]
        key = row["observation_id"]
        assert all(row[field] for field in (
            "analysis_role", "series_id", "series_level", "source_locator", "y_variable",
            "y_value", "y_unit", "provenance", "measurement_status", "estimator",
        )), key
        assert row["provenance"] in {"M", "D"}, key
        if row["x_value"]:
            assert row["x_unit"] and row["x_variable"], key
        if row["n_reported"]:
            assert int(row["n_reported"]) > 0 and row["n_unit"], key
        if row["series_level"] == "pooled_curve":
            assert not row["n_reported"] and not row["specimen_id"] and not row["cluster_id"], key
            roles_by_series[row["series_id"]].add(row["analysis_role"])
        if row["estimator"] == "within_segment_rescan_only":
            assert row["analysis_role"] == "context", key
        check_num(row, ("x_value", "y_value", "source_ci_low", "source_ci_high"))
        check_num(row, ("source_uncertainty_value", "reading_uncertainty_x", "reading_uncertainty_y"), positive=True)
        if row["source_ci_low"] and row["source_ci_high"]:
            assert float(row["source_ci_low"]) <= float(row["source_ci_high"]), key
        if row["source_uncertainty_value"]:
            assert row["source_uncertainty_type"], key
        if row["provenance"] == "D":
            assert row["reading_file"] and row["reading_id"], key
            assert row["reading_uncertainty_y"] and row["reading_uncertainty_type"], key
            assert row["reading_id"] in reading_ids(row["reading_file"]), key
        assignments[condition["source_id"], row["analysis_role"]].add(row["condition_id"])

    for expect in (
        ("CAMP2011", "fit", {"camp4_zero", "camp4_3p6"}),
        ("CAMP2011", "holdout", {"camp4_9p4"}),
        ("ADHIKARI2012", "fit", {"adhi2b_0p25", "adhi2b_5p2"}),
        ("ADHIKARI2012", "holdout", {"adhi2b_15"}),
        ("FLYNN2013", "fit", {"FLYNN2013-zero", "FLYNN2013-low"}),
        ("FLYNN2013", "holdout", {"FLYNN2013-high"}),
    ):
        source, role, expected_conditions = expect
        assert assignments[source, role] == expected_conditions, expect
    assert all(not {"fit", "holdout"}.issubset(roles) for roles in roles_by_series.values())
    assert any(
        row["condition_id"] == "FLYNN2013-high" and row["limit_type"] == "right_censored"
        for row in cleavage
    )

    pairs = defaultdict(list)
    for row in tooth:
        if row["pair_id"]:
            assert row["series_level"] == "pair_contribution" and row["y_unit"] == "N", row
            pairs[row["pair_id"]].append(row)
    pairs_by_source = Counter()
    for pair_id, rows in pairs.items():
        assert len(rows) == 2 and len({row["site"] for row in rows}) == 1, pair_id
        sources_in_pair = {conditions[row["condition_id"]]["source_id"] for row in rows}
        assert len(sources_in_pair) == 1 and all(not row["cluster_id"] for row in rows), pair_id
        source_id = sources_in_pair.pop()
        arms = {row["condition_id"].rsplit(":", 1)[-1] for row in rows}
        assert arms == {"ColG", "PBS" if source_id == "TOHAR2022" else "ColG-variant"}, pair_id
        if source_id == "ANSBACHER2023":
            assert all(":T2:" not in row["condition_id"] for row in rows), pair_id
        pairs_by_source[source_id] += 1
    assert pairs_by_source == {"TOHAR2022": 46, "ANSBACHER2023": 10}
    print(
        f"PASS {len(sources)} sources, {len(conditions)} conditions, "
        f"{len(cleavage)} cleavage/proxy rows and {len(tooth)} tooth-force/mechanics rows"
    )
    print("PASS reading joins, units, uncertainty bounds, pooled series, frozen roles and dental pairs")


if __name__ == "__main__":
    validate()
