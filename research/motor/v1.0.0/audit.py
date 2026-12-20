"""Check the force in each surviving tensile bundle separately from actuator force."""

from trial import *


def audit():
    tab = pd.read_csv(OUT / "extractions.csv")
    rows = []
    for name, x in tab.groupby("design"):
        a = x[x.arm == "retreat"].set_index("seed")
        for comparator in ("continue", "pause", "replay"):
            b = x[x.arm == comparator].set_index("seed")
            u, v = a.reached_pull, b.reached_pull
            rows.append(
                dict(
                    design=name,
                    comparator=comparator,
                    assigned=len(a),
                    both=(u & v).sum(),
                    retreat_only=(u & ~v).sum(),
                    comparator_only=(~u & v).sum(),
                    neither=(~u & ~v).sum(),
                    early_discordant=(a.early != b.early).sum(),
                    early_difference=(a.early.astype(float) - b.early.astype(float)).mean(),
                    censored_either=(a.censored | b.censored).sum(),
                )
            )
    pd.DataFrame(rows).to_csv(OUT / "disposition.csv", index=False)
    d = Design("protect")
    _, th = calibrate(d)
    runs, t, _, _ = simulate(d, th)
    pd.testing.assert_frame_equal(
        tab[tab.design == "protect"].reset_index(drop=True),
        t,
        check_dtype=False,
        atol=1e-12,
        rtol=1e-12,
    )
    v = pd.read_csv(OUT / "survivors.csv.gz").query("design=='protect'").copy()
    lookup = {
        arm: {(round(row[0], 4), row[1]): row for row in run["hist"]} for arm, run in runs.items()
    }
    s = runs["retreat"]["s"]
    for key, time, side, arm in [
        ("pre", "event_s", "pre", "retreat"),
        ("post", "event_s", "regular", "retreat"),
        ("before_motion", "command_s", "regular", "retreat"),
        ("retreat", "compare_s", "regular", "retreat"),
        ("continued", "compare_s", "regular", "continue"),
    ]:
        i = v.seed.to_numpy() - SEEDS[0]
        j = v.patch.to_numpy()
        intact = np.array([lookup[arm][(t, side)][5][a, b] for t, a, b in zip(v[time], i, j)])
        assert not any(lookup[arm][(t, side)][6][a, b] for t, a, b in zip(v[time], i, j))
        strain = v[key].to_numpy()
        stress = E * np.maximum(strain, 0) + H * np.maximum(strain - TRANS, 0)
        v[key + "_bundle_N"] = s.stiff[i, 0] * s.A[j] * intact * stress
        v[key + "_chemical_fraction"] = 1 - intact
    taut = v[v.pre > 0]
    for k in ["pre", "post", "before_motion", "continued"]:
        assert (taut.retreat_bundle_N < taut[k + "_bundle_N"]).all()
    print(len(taut), "taut bundles unloaded. Regional mean tension in N")
    print(
        taut.groupby("region")[
            ["pre_bundle_N", "post_bundle_N", "retreat_bundle_N", "continued_bundle_N"]
        ]
        .mean()
        .to_string()
    )
    v.to_csv(OUT / "local_forces.csv", index=False)


if __name__ == "__main__":
    audit()
