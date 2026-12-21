"""Repeat previously inspected scores. Preserve units and study IDs."""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
root = here.parents[1]
out = here / "results"
sys.path.insert(0, str(root / "coupling/v1.0.0"))
import holdout

holdout.OUT = out
holdout.molecular()
holdout.fibrils()
source = pd.read_csv(root / "evidence/v1.0.0/tooth-force-observations.csv").set_index(
    "observation_id"
)
m = root / "intact/v1.0.0/results"
wu = pd.read_csv(m / "human.csv").query("split=='challenge'").set_index("observation_id")
wu["observed"] = source.loc[wu.index, "y_value"]
wu["difference"] = wu.prediction - wu.observed
np.testing.assert_allclose(wu.difference, wu.error)
wu.to_csv(out / "human_check.csv")
sw = pd.read_csv(m / "swine_holdout.csv")
rows = []
for (series, target), g in sw.groupby(["series", "target_N"]):
    x, y = g.sort_values("time_s").iloc[[0, -1]].to_dict("records")
    a, b = source.loc[x["observation_id"]], source.loc[y["observation_id"]]
    obs = b.y_value - a.y_value
    pred = y["pred_mm"] - x["pred_mm"]
    np.testing.assert_allclose([obs, pred], [y["observed_change_mm"], y["predicted_change_mm"]])
    rows.append(
        [
            series,
            target,
            x["time_s"],
            y["time_s"],
            obs,
            pred,
            pred - obs,
            a.reading_uncertainty_y + b.reading_uncertainty_y,
            g.beyond_end.any(),
        ]
    )
pd.DataFrame(
    rows,
    columns=[
        "series",
        "target_N",
        "t0_s",
        "t1_s",
        "observed_mm",
        "predicted_mm",
        "error_mm",
        "reading_mm",
        "outside",
    ],
).to_csv(out / "swine_check.csv", index=False)
p = source.loc[
    source.index.str.startswith("Tohar_2022_T") & (source.series_level == "pair_contribution")
].copy()
p["arm"] = p.index.str.split("-").str[-1]
f = p.pivot(index="pair_id", columns="arm", values="y_value")
u = p.pivot(index="pair_id", columns="arm", values="reading_uncertainty_y")
assert len(f) == 46 and f.notna().all().all()
for k, name in [(0, "mean"), (1, "low"), (-1, "high")]:
    f[name + "_pct"] = 100 * (1 - (f.ColG + k * u.ColG) / (f.PBS - k * u.PBS))
print(f.mean())
f.to_csv(out / "pig_check.csv")
