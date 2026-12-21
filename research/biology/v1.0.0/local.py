"""Replay existing 9E tapes to resolve the missing passive patch-level cuts."""

import sys
from common import *

sys.path.insert(0, str(folder("motion")))
from motion_trial import simulate
from mechanics import names, e

rows = []
for batch, start in [("main", 96100), ("check", 96200)]:
    poses = read("motion", "poses_" + batch + ".csv.gz")
    poses = poses[
        (poses.test == "base") & (poses.seed < start + 8) & poses.arm.isin(["B", "C"])
    ]
    runs = read("motion", "runs_" + batch + ".csv")
    runs = runs[runs.test == "base"].set_index(["case", "seed", "policy"]).sort_index()
    cuts = read("motion", "patches_" + batch + ".csv.gz")
    cuts = cuts.set_index(["case", "seed", "policy", "patch"]).sort_index()
    for case, settings in [
        ("ref", {}),
        ("access", {"law": 5}),
        ("flat", {"law": 1}),
        ("accel", {"law": 2}),
        ("fast", {"residual_half": 0.5}),
        ("soft", {"link": 0}),
    ]:
        d = e.Design(**settings)
        for seed in range(start, start + 8):
            A = e.data(d, seed)[0]
            for pol in ["wait", "joint", "encoder"] + (
                ["taper"] if case == "fast" else []
            ):
                v = poses[
                    (poses.case == case) & (poses.seed == seed) & (poses.policy == pol)
                ]
                tape = (
                    v.set_index("tick_s")[names]
                    .reindex(np.arange(192) * 300)
                    .ffill()
                    .fillna(0.0)
                    .to_numpy()
                )
                result = simulate(d, seed, 2, tape)
                ref = runs.loc[(case, seed, pol)]
                ref = ref[ref.arm == ("B" if pol == "wait" else "C")].iloc[0]
                for col in ["cut", "area", "dose_h", "peak_N"]:
                    assert abs(result["row"][col] - ref[col]) < 1e-7, (
                        case,
                        seed,
                        pol,
                        col,
                    )
                if pol == "wait":
                    B = result
                    continue
                assert np.allclose(
                    1 - result["S"], cuts.loc[(case, seed, pol)].cut, atol=1e-8, rtol=0
                )
                # One chemistry update. Every patch is intact at its start and finish.
                b, c = B["patch"], result["patch"]
                assert b[1, :, 3].all() and c[1, :, 3].all()
                for j in range(3):
                    mask = slice(j * 16, (j + 1) * 16)

                    def avg(x):
                        return np.average(x[mask], weights=A[mask])

                    rows.append(
                        dict(
                            case=case,
                            batch=batch,
                            seed=seed,
                            policy=pol,
                            third=j + 1,
                            first_strain_pp=100 * avg(c[0, :, 5] - b[0, :, 5]),
                            first_cut_pp=100 * avg(b[1, :, 2] - c[1, :, 2]),
                            first_activity_h=avg(c[1, :, 7] - b[1, :, 7]),
                            final_cut_pp=100 * avg(B["S"] - result["S"]),
                            final_area_pp=100 * avg(result["M"].astype(float) - B["M"]),
                            peak_delta_N=result["row"]["peak_N"] - B["row"]["peak_N"],
                        )
                    )
save("local", rows)
x = pd.DataFrame(rows)
groups = x.groupby(["case", "policy", "third"])
save(
    "local_means",
    groups[
        [
            "first_strain_pp",
            "first_cut_pp",
            "first_activity_h",
            "final_cut_pp",
            "final_area_pp",
        ]
    ]
    .agg(["mean", "min", "max"])
    .pipe(lambda f: f.set_axis(["_".join(col) for col in f], axis=1))
    .reset_index(),
)
print("PASS local replay, rows", len(x))
