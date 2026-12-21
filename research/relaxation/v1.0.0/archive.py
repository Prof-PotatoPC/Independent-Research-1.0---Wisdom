"""First reproduce the inspected starting-state result, without relief."""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
base = here.parents[1] / "conditioning/v1.0.0"
sys.path.insert(0, str(base))
import engine as e
import fixtures

out = here / "results"
out.mkdir(exist_ok=True)
if __name__ == "__main__":
    fixtures.OUT = out
    fixtures.check()
    old = pd.read_csv(base / "results/runs.csv").set_index(["design", "seed", "arm"])
    rows = []
    local = []
    for p, name in [
        (0.0, "p_0.0"),
        (0.01, "p_0.01"),
        (0.02, "primary"),
        (0.04, "p_0.04"),
        (0.005, None),
        (0.03, None),
    ]:
        d = e.Design(p=p)
        for seed in range(93000, 93064):
            A, L, v, km, pr, *_ = e.data(d, seed)
            T = A * pr * e.E
            assert abs(T @ v) < 1e-11
            for j in range(len(A)):
                local.append([seed, p, j, e.REG[j // 16], pr[j], T[j], -T[j] * v[j]])
            for arm in "AB":
                r, _, _ = e.simulate(d, seed, arm)
                err = np.nan
                if name:
                    before = old.loc[name, seed, arm]
                    keys = [
                        "final_N",
                        "area",
                        "strength",
                        "stiffness",
                        "cleavage",
                        "net_mJ",
                        "whole_N",
                    ]
                    err = max(abs(before[k] - r[k]) for k in keys)
                    assert err < 1e-9
                rows.append(
                    dict(
                        p=p,
                        seed=seed,
                        arm=arm,
                        origin=name or "added",
                        max_error=err,
                        T_N=T.sum(),
                        balance_N=-T @ v,
                        **r
                    )
                )
    df = pd.DataFrame(rows)
    df.to_csv(out / "starts.csv", index=False)
    pd.DataFrame(
        local, columns=["seed", "p", "patch", "region", "strain", "tension_N", "axial_N"]
    ).to_csv(out / "local.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
    peak = df.pivot(index="seed", columns=["arm", "p"], values="final_N")
    z = pd.DataFrame({k: peak[k, 0.0] - peak[k, 0.02] for k in "AB"})
    z.columns = ["vehicle_N", "enzyme_N"]
    z["interaction_N"] = z.enzyme_N - z.vehicle_N
    z.to_csv(out / "start_differences.csv")
    print(
        df.groupby(["p", "arm"])[["T_N", "final_N", "cleavage", "area"]].mean(),
        z.mean(),
        df.max_error.max(),
    )
