"""Observe selected solves in the unchanged Task 9 loop. No changes to archived code."""

import sys, inspect
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "sign-map/v1.0.0"))
import spatial_check as sc

rows = []


def observe(t, m, strain):
    if t in (0.1, 5.8, 6.0, 7.0, 10.0):
        rows.append(np.array([strain, 1 - m.s, 1 - m.broken]))


source = inspect.getsource(sc.test)
assert source.count("hist.append(") == 1
env = dict(vars(sc), observe=observe)
exec(
    source.replace("hist.append(", "observe(t,m,strain)\n            hist.append("), env
)
h, p = env["test"]("intermediate", 0, "protect", 0.1)
(here / ".cache").mkdir(exist_ok=True)
np.savez(
    here / ".cache/solves",
    cells=rows,
    history=h[["t_s", "z_mm", "reaction_N", "cleaved", "tip_strain"]].values,
    peaks=p.peak_N.values,
)
