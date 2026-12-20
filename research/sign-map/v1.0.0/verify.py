"""Independent saved-output and sign checks. Does not change any upstream release."""

from core import *
from grid import cases, SEEDS
from kinetics import rates


def test():
    for name in ["regression", "rivals", "spatial_history", "bead_scores", "effects"]:
        assert (OUT / (name + ".csv")).exists()
    assert pd.read_csv(OUT / "regression.csv").max_abs.max() < 1e-8
    for law in range(5):
        for alpha in [0.1, 0.5, 1.0]:
            for e in [-0.01, 0.0, 0.002, 0.04, 0.056, 0.08, 0.12]:
                got = rate(e, law, alpha, 0.0)[0]
                want = rates(np.array([e]), LAWS[law], k0=1.0, alpha=alpha)[0][0]
                np.testing.assert_allclose(got, want, rtol=1e-12)
    q = pd.read_csv(OUT / "paired.csv.gz")
    c = cases()
    assert len(q) == 160 * 160 and not q.duplicated(["case", "seed"]).any()
    assert np.array_equal(q.seed.values, np.tile(SEEDS, len(c)))
    for arm in ["advance", "retreat", "replay"]:
        assert q[arm + "_detach_mm"].between(0.04, 0.6).all()
        assert q[arm + "_cleaved"].between(-1e-12, 1.0).all()
        veh = q.case.isin(c.query("profile=='vehicle'").case)
        assert abs(q.loc[veh, arm + "_cleaved"]).max() < 1e-12
        assert (q.loc[veh, arm + "_dose_s"] == 0).all()
        flat = q.case.isin(c.query("profile=='stiffness' and law==1").case)
        np.testing.assert_allclose(
            q.loc[flat, arm + "_cleaved"], 1 - np.exp(-0.01), atol=1e-12, rtol=0
        )
    for col, arm in [("delta_mN", "advance"), ("timing_mN", "replay")]:
        np.testing.assert_allclose(
            q[col], 1000 * (q.retreat_peak_N - q[arm + "_peak_N"]), atol=1e-9, rtol=0
        )
    assert (q.retreat_lower == q.retreat_taut).all()
    assert q.query("retreat_confirmed==1").retreat_taut.min() > 0
    assert pd.read_csv(OUT / "screen.csv.gz").shape[0] == 4864
    assert len(pd.read_csv(OUT / "subpatches.csv")) == 2560
    h = pd.read_csv(OUT / "spatial_history.csv")
    assert h.min_J.min() > 0 and h.residual_N.max() < 1.01e-9
    assert len(pd.read_csv(OUT / "hybrid.csv")) == 50
    assert (
        abs(pd.read_csv(OUT / "rivals.csv").query("model=='access_only'").max_peak_mN.iloc[0])
        < 1e-8
    )
    effects = pd.read_csv(OUT / "effects.csv")
    assert len(effects) == 480
    assert effects.query('subset=="timing"').label95.eq("small").all()
    s = effects.query("subset=='confirmed'").copy()
    a = q.query("retreat_confirmed==1").groupby("case").delta_mN
    np.testing.assert_allclose(a.mean(), s["mean"], atol=1e-10)
    assert np.array_equal(a.size(), s.n)
    # Test a much stricter screen based on worst individual numerical discrepancy.
    band = 1 + s.time_max_abs + s.mesh_max_abs
    labels = np.select(
        [s.hi95 < -band, s.lo95 > band, (s.lo95 >= -band) & (s.hi95 <= band)],
        ["lower", "higher", "small"],
        default="uncertain",
    )
    s = s.assign(max_band=band, max_label=labels)
    s[["case", "n", "mean", "band", "label95", "max_band", "max_label"]].to_csv(
        OUT / "strict.csv", index=False
    )
    print(pd.crosstab(s.query("case<120").label95, s.query("case<120").max_label))
    print(
        "Passed kinetic endpoints, Task 8 regression, matching, release, dose, unloading, 3D and sign checks."
    )


if __name__ == "__main__":
    test()
