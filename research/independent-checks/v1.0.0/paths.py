"""Exploratory only. Match both motion histories on vehicle after seeing C-B."""

import adapted as e
import pandas as pd
import numpy as np
from pathlib import Path

out = Path(__file__).resolve().parent / "results"
s = pd.read_csv(out / "soak.csv")
rows = []
for key in ["base", "time", "mesh"]:
    d = e.Design(key, **{"base": {}, "time": dict(dt=75), "mesh": dict(mesh="refined")}[key])
    t = s[s.test == key].pivot(index="seed", columns="arm", values="final_N")
    for seed, row in t.iterrows():
        b, state, _ = e.simulate(d, seed, "B")
        f, r, _ = e.simulate(d, seed, "E", state[2])
        np.testing.assert_allclose(state[2], r[2], atol=1e-13, rtol=0)
        np.testing.assert_allclose(b["final_N"], row.B, atol=1e-10, rtol=0)
        rows.append([key, seed, f["final_N"], 1000 * (row.C - row.E - row.B + f["final_N"])])
pd.DataFrame(rows, columns=["test", "seed", "F_final_N", "both_mN"]).to_csv(
    out / "paths.csv", index=False
)
