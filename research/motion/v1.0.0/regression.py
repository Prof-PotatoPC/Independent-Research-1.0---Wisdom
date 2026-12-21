from mechanics import e, ROOT
import pandas as pd
import numpy as np
from motion_trial import tests

tests()
d = e.Design()
old = pd.read_csv(ROOT / "conditioning/v1.0.0/results/runs.csv")
for arm in "ABCDE":
    v, s, t = e.simulate(d, 93000, arm, tape if arm == "E" else None)
    if arm == "C":
        tape = s[2]
    row = old[(old.design == "primary") & (old.seed == 93000) & (old.arm == arm)].iloc[
        0
    ]
    assert abs(row.final_N - v["final_N"]) < 1e-10
print("PASS five 9B reference peaks, seed 93000")
