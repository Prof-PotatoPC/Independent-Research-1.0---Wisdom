"""Independent release checks. Run with assertions enabled."""

import meshio
import numpy as np
import pandas as pd
from kinetics import OUT, LAWS, MAPS, STRAINS, rates, survive, rupture, multiplier
from spatial import Coupled


def checks():
    fixed = pd.read_csv(OUT / "fixed.csv")
    assert len(fixed) == 13 * 4 * 21
    assert fixed.abs_analytic_error.max() < 1e-13
    assert (fixed.k_initial_per_s >= 0).all()
    assert set(fixed.strain) == set(STRAINS)
    assert (fixed.query("access=='vehicle'").cleaved == 0).all()
    onset = fixed.query("exposure_s==0 and strain==0")
    assert (onset.reaction_N == 0).all()
    for _, group in fixed.groupby(["law", "access", "strain"]):
        np.testing.assert_allclose(
            group.integrity, np.exp(-group.k_initial_per_s * group.exposure_s), atol=1e-13, rtol=0
        )
        assert (np.diff(group.integrity) <= 0).all()
    for m in MAPS:
        for law in LAWS:
            e = np.linspace(-0.2, 0.2, 401)
            k, c = rates(e, law, m)
            assert np.isfinite(k).all() and (k >= 0).all() and (c == 1).all()
            np.testing.assert_allclose(k[e <= 0], 0.001)
            np.testing.assert_allclose(k[e >= 0.08], k[-1])
            s = survive(1.0, k, 3.0)
            assert (survive(s, rates(e, law, m, "vehicle")[0], 7.0) == s).all()
    print(
        "PASS fixed strain, clamping, sham and exposure stop, analytic error",
        fixed.abs_analytic_error.max(),
    )

    b = rupture([False, False], [0.01, 0.03], 0.02)
    assert np.array_equal(rupture(b, [0, 0], 0.02), [False, True])
    np.testing.assert_allclose(multiplier(np.array([0.8, 1.0]), b, 2), [0.64, 0.0])
    assert survive(1.0, 0.0, 10.0) == 1.0
    # Independent energy derivative and stress check in both nonlinear branches.
    model = Coupled("coarse")
    e = np.resize([-0.01, 0.04, 0.13], len(model.vol))
    f0, k0, _ = model.elastic_fiber(e)
    model.s = np.full_like(e, 0.8)
    model.broken[::4] = True
    f, k, w = model.elastic_fiber(e)
    for a, a0 in [(f, f0), (k, k0)]:
        np.testing.assert_allclose(a, a0 * 0.8 * (~model.broken), rtol=1e-13, atol=1e-16)
    h = 1e-6
    plus, minus = model.elastic_fiber(e + h), model.elastic_fiber(e - h)
    np.testing.assert_allclose((plus[0] - minus[0]) / (2 * h), k, rtol=1e-9, atol=1e-13)
    np.testing.assert_allclose((plus[2] - minus[2]) / (2 * h), f.sum(), rtol=1e-9)
    print("PASS separate prescribed rupture, partial chemical damage, tangent and potential")

    d = pd.read_csv(OUT / "regional.csv")
    assert d.case.nunique() == 18 and not d.isna().any().any()
    assert (d.ruptured == 0).all() and (d.hazard_per_s >= 0).all() and (d.min_J > 0).all()
    np.testing.assert_allclose(d.integrity + d.cleaved, 1.0, atol=1e-13, rtol=0)
    assert d.whole_balance_N.max() < 1e-7 and d.whole_moment_Nmm.max() < 1e-7
    assert d.whole_residual_N.max() < 1.01e-9
    assert (d.loc[d.access == "vehicle", "cleaved"] == 0).all()
    for _, rows in d.groupby(["case", "region"]):
        assert rows.exposure_s.iloc[-1] == 10 and (np.diff(rows.exposure_s) > 0).all()
        for col in ("cleaved", "whole_removed_mJ", "relative_dose_s"):
            assert np.min(np.diff(rows[col])) >= -1e-13
    cols = ["cleaved", "whole_force_N", "strain", "fiber_scale"]
    np.testing.assert_allclose(
        d[d.case == "protect"][cols], d[d.case == "mimic"][cols], rtol=0, atol=1e-12
    )
    assert (d[d.case == "mimic"].relative_concentration < 0.9).any()
    sweep = pd.read_csv(OUT / "sensitivity.csv")
    assert len(sweep) == 1620 and (sweep.k_initial_per_s >= 0).all()
    assert sweep.cleaved_10s.between(0.0, 1.0).all()
    print("PASS coupled histories, paired access mimic, balance, positivity and sensitivity grid")

    vtk = meshio.read(OUT / "protect.vtu")
    p = vtk.points[vtk.cells_dict["tetra"]]
    v = np.linalg.det(p[:, 1:] - p[:, :1]) / 6
    assert len(v) == 46152 and v.min() > 0
    for time in (0, 1, 2, 5, 10):
        for j, name in enumerate(("cervical", "middle", "apical"), 1):
            mask = vtk.cell_data["third"][0] == j
            row = d[(d.case == "protect") & (d.region == name) & (d.exposure_s == time)].iloc[0]
            for key in ("cleaved", "strain", "fiber_scale", "ruptured"):
                x = vtk.cell_data[f"{key}_{time}s"][0]
                np.testing.assert_allclose(
                    np.average(x[mask], weights=v[mask]), row[key], atol=1e-13, rtol=0
                )
    print("PASS regional averages independently recovered from 46,152 tetrahedra at five times")
    windows = pd.read_csv(OUT / "windows.csv")
    assert len(windows) == 180 and (windows.relaxed_per_s > 0).all()
    print(
        "PASS assumed window sensitivity, max absolute slope-ratio difference",
        (windows.window_ratio - windows.initial_ratio).abs().max(),
    )
    assert len(pd.read_csv(OUT / "bead_scores.csv")) == 25
    assert len(pd.read_csv(OUT / "fibrils.csv")) == 2
    print("PASS native-scale holdout coverage")


if __name__ == "__main__":
    checks()
