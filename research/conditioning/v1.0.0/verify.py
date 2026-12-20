"""Executable checks on the prospective contrasts and playback records."""

from run import DESIGNS
from engine import *
import pandas as pd
import fixtures


def checks():
    fixtures.check()
    r = pd.read_csv(OUT / "runs.csv")
    assert len(r) == len(DESIGNS) * 64 * 5
    assert not r.duplicated(["design", "seed", "arm"]).any()
    assert set(r.seed) == set(SEEDS)
    assert (r.final_N.isna() == (r.early | r.censored)).all()
    assert r.early.any() and (r.chemical_losses + r.pull_ruptures == 48).all()
    assert (r.positive_mJ + 1e-12 >= r.net_mJ).all()
    assert (r[r.final_N.notna()].whole_N >= r.final_N.dropna() - 1e-12).all()
    assert (r.query("arm in ['A','D','E']").cleavage == 0.0).all()
    for name in ["p_0.0", "primary", "sensor_0.02", "mixed", "exhaust"]:
        x = r[r.design == name].pivot(index="seed", columns="arm", values="travel_um")
        np.testing.assert_allclose(x.C, x.E, atol=1.0e-10)
        if name == "p_0.0":
            assert x.max().max() < 1e-10
    # Verify the analytic no-strain survivor solution, all laws at zero stretch.
    d = Design()
    exact = 1 - np.exp(-d.k * integral(0, 57600, d.half))
    v = r.query("design=='p_0.0' and arm in ['B','C']")
    np.testing.assert_allclose(v.cleavage, exact, atol=1e-12, rtol=0)
    for level in ["soft", "strength", "disconnect"]:
        protect = "primary" if level == "disconnect" else "protect_" + level
        x = r.query("design==@protect")
        y = r[r.design == "mimic_" + level]
        for key in ["cleavage", "area", "strength", "final_N", "action_s", "whole_N", "net_mJ"]:
            np.testing.assert_allclose(x[key], y[key], atol=1e-11, rtol=0)
        f = r[r.design == "flat_" + level].query("arm in ['B','C']")
        np.testing.assert_allclose(f.cleavage, exact, atol=1e-12, rtol=0)
    p = r.query("design=='primary'")
    for arm in "AD":
        assert (p[p.arm == arm].action_s < 0).all()
    active = p.query("arm=='C' and action_s>=0")
    seed = active.seed.min()
    series = pd.read_csv(OUT / "example.csv")
    assert series.seed.eq(seed).all()
    events = pd.read_csv(OUT / "events.csv.gz")
    assert events.id.is_unique
    assert (events.event == "early").sum() == r.early.sum()
    assert (events.event == "chemical").sum() == r.chemical_losses.sum()
    assert (events.event == "mechanical").sum() == r.pull_ruptures.sum()
    assert (events.event == "servo").sum() == (r.action_s >= 0).sum()
    fields = pd.read_csv(OUT / "example_patches.csv.gz")
    for arm, h in series.groupby("arm"):
        x = p.query("seed==@seed and arm==@arm").iloc[0]
        assert (np.diff(h.s) >= 0).all()
        np.testing.assert_allclose(h[h.stage >= 6].force_N.max(), x.final_N, rtol=1e-12)
        live = fields[fields.arm == arm].pivot(index="frame", columns="patch", values="live")
        assert (np.diff(live, axis=0) <= 0).all() and live.iloc[-1].sum() == 0
        y = fields[fields.arm == arm].pivot(index="frame", columns="patch", values="cut")
        assert (np.diff(y, axis=0) >= 0).all()
        assert (np.ptp(y[h.stage.to_numpy() >= 4].values, axis=0) == 0.0).all()
        np.testing.assert_allclose(
            np.average(y.iloc[-1], weights=core.geometry("intermediate")[0][0]),
            x.cleavage,
            atol=1e-11,
        )
    # Initial internal tension and opposing signed projections, no net axial load.
    rows = []
    for config in [Design(p=0), Design(p=0.01), Design(), Design(p=0.04)]:
        for seed in SEEDS:
            area, L, v, km, p0 = data(config, seed)[:5]
            bundle = area * E * p0
            axial = -v * bundle
            assert abs(sum(axial)) < 1e-12
            rows.append(
                [
                    seed,
                    config.p,
                    bundle.sum(),
                    axial[axial > 0].sum(),
                    axial[axial < 0].sum(),
                    axial.sum(),
                ]
            )
    pd.DataFrame(
        rows, columns=["seed", "prestrain", "sum_bundle_N", "positive_N", "negative_N", "net_N"]
    ).to_csv(OUT / "balance.csv", index=False)
    gates = pd.read_csv(ROOT / "motor/v1.0.0/results/edge_cases.csv").set_index("test")
    assert gates.final_peak_N.isna().all() and gates.loc["short_limit", "censored"]
    assert not gates.loc["complete_loss", "reached_pull"]
    gap = pd.read_csv(ROOT / "motor/v1.0.0/results/clearance.csv")
    assert gap.certified_gap_lower_mm.min() - 0.015 > 0.020 and r.peak_drift_um.max() < 15
    assert not r.censored.any()
    assert r.early.sum() == 276
    assert (p.query("arm=='C'").missed == 0).all()
    paths = pd.read_csv(OUT / "paths.csv")
    assert len(paths) == 64 * len(DESIGNS)
    hist = r.pivot(index=["design", "seed"], columns="arm", values="travel_um")
    np.testing.assert_allclose(hist.C, hist.E, atol=1.0e-11)
    np.testing.assert_allclose(
        hist.B, paths.set_index(["design", "seed"]).sort_index().F_travel_um, atol=1.0e-11
    )
    y = pd.read_csv(OUT / "pairs.csv").query("contrast=='C-B'")
    ref = y.query("design=='primary'")
    assert ref.area.eq(0).all() and (ref.cleavage > 0).sum() == 13
    check = pd.read_csv(OUT / "threshold_check.csv")
    z = check.query("refinement=='base'").merge(y, on=["design", "seed"], validate="one_to_one")
    assert len(z) == 128
    np.testing.assert_allclose(z.peak_diff_N, z.final_N, atol=1e-11)
    sensor = pd.read_csv(OUT / "sensor_audit.csv")
    assert (sensor.action_s >= 0).sum() == 13 and (sensor.truth_s > 0).sum() == 1
    assert (sensor.unloaded.sum(), sensor.reloaded.sum()) == (172, 361)
    assert (p[p.arm == "B"].chemical_losses.values == p[p.arm == "C"].chemical_losses.values).all()
    assert events.query(
        "design=='primary' and seed==93007 and arm=='C' and event=='servo'"
    ).id.tolist() == [456970]
    print(
        "PASS matched cases, terminal states, survival, zero exposure, access equivalence, replay, force balance, playback and event IDs"
    )


if __name__ == "__main__":
    checks()
