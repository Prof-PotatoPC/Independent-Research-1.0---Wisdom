"""Post-screen refinement. Same seeds, no new validation data."""

from experiments import e, geometry, out, seeds, pd, configs

rows = []
for name in ("higher", "fragile", "mixed", "persistent"):
    for mesh, dt, test in [
        ("intermediate", 75, "time"),
        ("refined", 300, "mesh"),
        ("refined", 75, "both"),
        ("split", 300, "split"),
        ("split", 300, "split_independent"),
    ]:
        d = e.Design(test, mesh=mesh, dt=dt, **configs[name])
        for seed in seeds:
            for arm in "BC":
                v, s, t = e.simulate(d, seed, arm)
                rows.append(dict(case=name, test=test, seed=seed, arm=arm, **v))
pd.DataFrame(rows).to_csv(out / "followup.csv", index=False)
