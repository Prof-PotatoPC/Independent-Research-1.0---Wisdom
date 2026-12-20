"""Independent limits, early-exit fixtures, matched audit and error screens."""

from trial import *


def checks():
    for k, u, n, x in [
        (6, 0.6, 3, 0.3),
        (6, 0.6, 2, 0.36),
        (6, 0.55, 2, 0.33),
        (6, 0.5, 2, 0.30),
        (6, 0.45, 2, 0.27),
        (6, 0.6 - 0.10001, 2, 0.299994),
        (6, 0.6 - 0.09999, 2, 0.300006),
        (6, 0.6, 2, 0.36),
    ]:
        root, f = equilibrium(np.array([u]), k, lambda z: (2 * n * z, 2 * n), np.zeros(1))
        np.testing.assert_allclose(root, x, atol=1e-12, rtol=0)
    # Independent two-survivor holds, same initial reaction 1.8 N.
    assert np.isclose(2 * 2 * 0.3, 1.2)
    np.testing.assert_allclose(
        equilibrium(np.array([1.8]), 1.0, lambda x: (4 * x - x, 3), np.zeros(1))[0],
        0.45,
        atol=1e-13,
    )
    s = Socket(Design("verify"), [42])
    s.stiff[:] = 1
    z = np.array([[0.024]])
    rows = []
    hist = pd.read_csv(INTACT / "history.csv").query("case=='intermediate_fine'")
    for row in hist.itertuples():
        t = row.time_s
        z = np.array([[row.z_mm]])
        a = z - 0.004 * TAU * (-np.expm1(-min(t, 6) / TAU)) * np.exp(-max(0, t - 6) / TAU)
        f = s.force(z, a)[0].item()
        values = dict(time_s=t, task6_N=row.force_N, reduced_N=f, error_N=f - row.force_N)
        for reg, mean in zip(REG, mean3(s.stretch(z), s.A)[0]):
            values[reg + "_reduced"] = mean
            values[reg + "_task6"] = getattr(row, reg + "_mean")
        rows.append(values)
    data = pd.DataFrame(rows)
    data.to_csv(OUT / "intact_check.csv", index=False)
    print("Task 6 max difference", abs(data.error_N).max(), data.iloc[-1].to_dict())
    assert abs(data.error_N).max() < 0.02
    # Exact finite chord change and conservative force at fixed internal state.
    for x in (0.01, 0.08, 0.24):
        z = np.array([[x]])
        v = s.v
        stretch = np.hypot(s.L * np.sqrt(1 - v * v), s.L * v - x) / s.L - 1
        np.testing.assert_allclose(stretch, s.stretch(z)[0], atol=1e-14)
        h = 1e-7
        deriv = ((s.energy(z + h) - s.energy(z - h)) * s.A).sum() / (2 * h)
        np.testing.assert_allclose(deriv, s.force(z, z)[0], rtol=1e-8)
    assert not eligibility(True, True, 1.0) and not eligibility(False, False, 1.0)
    assert not eligibility(True, False, 0.05)
    # A separate complete loss while sensing. Stop on confirmed release, no final peak.
    s = Socket(Design("fixture"), [123])
    output = []
    exposure = 0.0
    detached = None
    for tick in range(5, 1001, 5):
        cmd = np.array([[baseline(tick / 100)]])
        f = s.step(cmd, 0.05)
        exposure += 0.05
        if tick == 370:
            f = s.loss(np.ones_like(s.dead), cmd)
            detached = exposure
        if detached is not None and eligibility(s.dead.all(), False, exposure - detached):
            assert abs(f.item()) < 1e-10
            output.append(
                dict(
                    test="complete_loss",
                    stage="conditioning",
                    release_s=exposure,
                    exposure_s=exposure,
                    reached_pull=False,
                    final_peak_N=np.nan,
                    censored=False,
                )
            )
            break
    assert np.isclose(exposure, 3.8)
    d = Design("censor", limit=0.06)
    run = condition(d, "continue", 0.003)
    res, _ = pull(d, run)
    assert res["censored"].all() and np.isnan(res["final_peak_N"]).all()
    output.append(
        dict(
            test="short_limit",
            stage="pull",
            release_s=np.nan,
            exposure_s=10,
            reached_pull=True,
            final_peak_N=np.nan,
            observed_lower_N=res["observed_final_N"][0],
            censored=True,
        )
    )
    pd.DataFrame(output).to_csv(OUT / "edge_cases.csv", index=False)
    print("PASS control limits, finite translation, energy gradient, complete loss, censoring")


def audit():
    allruns = pd.read_csv(OUT / "extractions.csv")
    combos = allruns.groupby(["design", "seed"])
    assert (combos.size() == 4).all() and len(combos) == 30 * N
    assert all(allruns[k].dtype == bool for k in ["censored", "reached_pull", "early"])
    assert (allruns.exposure_s == 10).all() and (allruns.reached_pull & ~allruns.censored).all()
    assert allruns.cleaved.between(0, 1).all()
    assert (allruns.total_positive_mJ >= allruns.total_net_mJ - 1e-12).all()
    assert (allruns.query("design=='vehicle'").cleaved == 0).all()
    np.testing.assert_allclose(
        allruns.query("design=='flat'").cleaved, 1 - np.exp(-0.01), atol=1e-13, rtol=0
    )
    for col in ["final_peak_N", "cleaved", "motor_path_mm", "total_net_mJ"]:
        np.testing.assert_allclose(
            allruns.query("design=='protect'")[col],
            allruns.query("design=='access_only'")[col],
            atol=1e-12,
            rtol=0,
        )
    for name, d in allruns.groupby("design"):
        r, c, o = [d[d.arm == arm].set_index("seed") for arm in ["retreat", "continue", "replay"]]
        inactive = r.action_s < 0
        for col in ["final_peak_N", "total_net_mJ", "cleaved", "release_clock_s"]:
            np.testing.assert_array_equal(r.loc[inactive, col], c.loc[inactive, col])
        np.testing.assert_allclose(r.motor_path_mm.sum(), o.motor_path_mm.sum(), rtol=1e-12)
        np.testing.assert_array_equal(r.action_s.to_numpy()[PARTNER], o.action_s.to_numpy())
    b = pd.read_csv(OUT / "losses.csv.gz")
    assert (b.groupby(["design", "arm", "seed"])["count"].sum() == 48).all()
    q = pd.read_csv(OUT / "detector_audit.csv")
    assert (q.true_groups == q.true_calls + q.misses).all() and (
        q.hits == q.true_calls + q.false_calls
    ).all()
    pair = pd.read_csv(OUT / "pairs.csv")
    cols = []
    for comp in ["continue", "pause", "replay"]:
        block = pair[pair.comparator == comp]
        for metric in [
            "final_peak_N",
            "whole_peak_N",
            "total_net_mJ",
            "total_positive_mJ",
            "cleaved",
            "release_clock_s",
        ]:
            wide = block.pivot(index="seed", columns="design", values=metric)
            mesh = abs(wide.refined - wide.protect)
            dt = abs(wide.fine_dt - wide.protect)
            # Also account for changed trigger sets via operational contrasts.
            sensor = Q if metric.endswith("_N") else 0
            cols.append(
                dict(
                    comparator=comp,
                    metric=metric,
                    mean_abs_mesh=mesh.mean(),
                    mean_abs_dt=dt.mean(),
                    max_abs_mesh=mesh.max(),
                    max_abs_dt=dt.max(),
                    operational_screen=mesh.mean() + dt.mean() + sensor,
                    mean_change_triggered=(mesh + dt)[
                        block[block.design == "protect"].confirmed.to_numpy()
                    ].mean()
                    + sensor,
                    confirmed_screen_max=(mesh + dt)[
                        block[block.design == "protect"].confirmed.to_numpy()
                    ].max()
                    + sensor,
                )
            )
    pd.DataFrame(cols).to_csv(OUT / "resolution.csv", index=False)
    print(
        "PASS paired controls, release, dose, replay exposure, detector counts and numerical differences"
    )


if __name__ == "__main__":
    checks()
    audit()
