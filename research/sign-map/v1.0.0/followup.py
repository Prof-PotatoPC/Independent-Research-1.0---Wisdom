"""Exploratory follow-up for the two negative cells surviving the maximum-error screen."""

from spatial_check import test, OUT, pd

h, r = test("coarse", -12, "saturate", 0.1)
for x, name in [(h, "spatial_history"), (r, "spatial")]:
    y = pd.read_csv(OUT / (name + ".csv"))
    pd.concat([y[y.law != "saturate"], x]).to_csv(OUT / (name + ".csv"), index=False)
