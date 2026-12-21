"""Analytic stress-free assay and independent event-based pull, no imports from the solvers."""

from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import pandas as pd

here = Path(__file__).resolve().parent
out = here / "results"
geo = pd.read_csv(here.parents[1] / "motor/v1.0.0/results/intermediate.csv")
A, L, v = geo[["area_mm2", "chord_mm", "axis_z"]].values.T
E, H, J = 0.1213611536650452, 2.4423183075226738, 0.1005
km = 52.53298446417131


def reference(seed, enzyme):
    rng = np.random.default_rng(seed)
    b = rng.uniform(0.9, 1.1)
    G = rng.uniform(0.014, 0.026, 48)
    q = rng.uniform(0.15, 0.85, 48)
    S = np.exp(-float(enzyme) * 0.05 * (8 / np.log(2)) * 0.75)
    live = (1 - S) < q
    # Uniform survival until and after each disconnection (zero load).
    w = A[live].sum() / A.sum()

    def excess(z, i):
        y = max(0, np.hypot(1 - v[i] * z / L[i], z / L[i] * np.sqrt(1 - v[i] ** 2)) - 1)
        return (
            b / 2 * (km * z * z / A.sum() + L[i] * (E * y * y + H * max(0, y - J) ** 2))
            - G[i] * S * S
        )

    roots = np.array(
        [brentq(excess, 0, 0.60, args=(i,), xtol=1e-14) if live[i] else -1 for i in range(48)]
    )
    z = roots[live, None]
    ratio = z / L
    chord = np.hypot(1 - v * ratio, ratio * np.sqrt(1 - v * v))
    y = chord - 1
    stress = E * y.clip(min=0) + H * (y - J).clip(min=0)
    attached = roots >= z
    bundle = (attached * stress * A * b * S * (ratio - v) / chord).sum(1)
    matrix = (
        b
        * km
        * (attached @ A / A.sum())
        * (z[:, 0] + 0.541 * 0.1 * 20.75 * (1 - np.exp(-z[:, 0] / (0.1 * 20.75))))
    )
    return np.array([1 - S, w, w * S, w * S * S, max(bundle + matrix)])


t = pd.read_csv(out / "soak.csv").query("test=='stress_free'")
cols = ["cleavage", "area", "stiffness", "strength", "final_N"]
errors = []
for i, x in t.iterrows():
    r = reference(int(x.seed), x.arm in "BC")
    errors.append([x.seed, x.arm, *abs(r - x[cols].to_numpy(float))])
assert (t.travel_um == 0).all() and (t.action_s < 0).all()
df = pd.DataFrame(errors, columns=["seed", "arm", *cols])
print(df[cols].max())
assert df[cols].max().max() < 1e-10
df.to_csv(out / "analytic_errors.csv", index=False)
