"""Exploratory refinement of threshold-sensitive cases identified after the screen."""

from run import DESIGNS
from engine import *
from dataclasses import replace
import pandas as pd


def main():
    rows = []
    for name in ["fragile", "half_0"]:
        d = next(item for item in DESIGNS if item.name == name)
        for case, change in [
            ("base", {}),
            ("time", dict(dt=75)),
            ("geometry", dict(mesh="refined")),
            ("both", dict(mesh="refined", dt=75)),
        ]:
            for seed in SEEDS:
                b, s, _ = simulate(replace(d, **change), seed, "B")
                c, t, _ = simulate(replace(d, **change), seed, "C")
                assert not (b["early"] or c["early"])
                rows.append(
                    [
                        name,
                        case,
                        seed,
                        c["action_s"],
                        c["cleavage"] - b["cleavage"],
                        c["area"] - b["area"],
                        c["chemical_losses"] - b["chemical_losses"],
                        c["final_N"] - b["final_N"],
                        ",".join(map(str, np.flatnonzero((s[4] > 0) != (t[4] > 0)))),
                    ]
                )
    a = pd.DataFrame(
        rows,
        columns=[
            "design",
            "refinement",
            "seed",
            "action_s",
            "cut_diff",
            "area_diff",
            "loss_diff",
            "peak_diff_N",
            "different_patches",
        ],
    )
    a.to_csv(OUT / "threshold_check.csv", index=False)
    print(a.groupby(["design", "refinement"]).peak_diff_N.mean())
    print(a[a.loss_diff != 0].to_string(index=False))


if __name__ == "__main__":
    main()
