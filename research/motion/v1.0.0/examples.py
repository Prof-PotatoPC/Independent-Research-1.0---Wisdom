"""Export outcome-selected extremes in addition to the unselected first seeds."""

from analysis import read, out
from mechanics import e, names
from motion_trial import simulate
import pandas as pd
import numpy as np

x = read("pairs").query("case=='ref' and test=='base' and policy=='joint'")
p = read("poses").query("case=='ref' and test=='base' and policy=='joint' and arm=='C'")
rows = []
motions = []
cols = read("motions").columns[:-1]
for label, i in [
    ("most_relief", x.relief.idxmax()),
    ("largest_increase", x.delta_N.idxmax()),
    ("largest_decrease", x.delta_N.idxmin()),
]:
    row = x.loc[i]
    seed = int(row.seed)
    tape = (
        p[p.seed == seed]
        .set_index("tick_s")[names]
        .reindex(np.arange(192) * 300)
        .ffill()
        .fillna(0)
        .to_numpy()
    )
    for arm, y, peak in [
        ("B", simulate(e.Design(), seed), row.B_N),
        ("C", simulate(e.Design(), seed, 2, tape), row.C_N),
    ]:
        assert abs(y["row"]["peak_N"] - peak) < 1e-8
        key = ["ref", "base", seed, "wait" if arm == "B" else "joint", arm]
        rows.extend([[label, *key, *r] for r in y["pull"]])
        motions.extend([[label, *key, j * 300, *r] for j, r in enumerate(y["path"])])
for name, data, head in [
    ("example_pulls", rows, read("pulls").columns[:-1]),
    ("example_paths", motions, cols),
]:
    pd.DataFrame(data, columns=["selection", *head]).to_csv(
        out / (name + ".csv.gz"),
        index=False,
        float_format="%.12g",
        compression={"method": "gzip", "mtime": 1},
    )
