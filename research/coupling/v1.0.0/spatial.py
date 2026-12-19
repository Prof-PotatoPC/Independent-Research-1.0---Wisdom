"""Two-way staggered coupling on Task 6's tied, guided FDI 31 socket."""

import sys
from copy import copy
import numpy as np
import pandas as pd
import meshio
from kinetics import FE, LAWS, MATERIAL, OUT, multiplier, rates, rupture, survive

sys.path.insert(0, str(FE))
from solver import Socket

REGIONS = ("whole", "cervical", "middle", "apical")


class Coupled(Socket):
    def __init__(self, level):
        super().__init__(level, MATERIAL)
        self.s = np.ones_like(self.vol)
        self.broken = np.zeros_like(self.vol, dtype=bool)
        self.power = 1

    def strain(self):
        return self.fiber @ (self.map @ self.x + self.prev_z * self.drive)

    def elastic_fiber(self, strain):
        # Offset is zero. Scale both tensile branches including their potential.
        assert self.offset == 0
        f, slope, _ = super().elastic_fiber(strain)
        scale = multiplier(self.s, self.broken, self.power)
        density = 0.5 * (
            self.k0 * np.maximum(strain, 0) ** 2 + self.k1 * np.maximum(strain - self.e0, 0) ** 2
        )
        return scale * f, scale * slope, (scale * self.vol) @ density


def preload(level):
    model = Coupled(level)
    hist = pd.read_csv(FE / "results/history.csv")
    ramp = hist[(hist.case == level + "_fine") & (hist.time_s <= 6)]
    assert len(ramp) == 16
    for r in ramp.itertuples():
        state = model.advance(r.z_mm, r.dt_s)
        np.testing.assert_allclose(state["force_N"], r.force_N, atol=1e-8, rtol=0)
    if level == "intermediate":
        vtk = meshio.read(FE / "results/intact.vtu")
        pdl = vtk.cell_data["domain"][0] == 2
        np.testing.assert_allclose(
            model.strain(), vtk.cell_data["fiber_strain_6s"][0][pdl], atol=1e-8, rtol=0
        )
    return model, state


def run(start, case, level, law, access="matched", mapping="affine", power=1, dt=1.0, save=False):
    # All changed arrays are rebound. FE sparse operators and the converged ramp are shared.
    model, state = copy(start[0]), start[1]
    model.power = power
    dose = np.zeros_like(model.s)
    removed = 0.0
    rows, snapshots = [], {"third": [model.third]}
    masks = [np.ones(len(model.vol), dtype=bool)] + [model.third == j for j in range(1, 4)]
    strain = model.strain()
    onset = strain.copy()
    for n in range(round(10 / dt) + 1):
        t = dt * n
        k, c = rates(strain, law, mapping, access)
        if n:
            before = model.elastic_fiber(strain)[2]
            model.s = survive(model.s, k, dt)
            model.broken = rupture(model.broken, strain)
            dose += dt * c
            removed += before - model.elastic_fiber(strain)[2]
            state = model.advance(0.024, dt)
            strain = model.strain()
        assert state["balance_N"] < 1e-7 and state["moment_Nmm"] < 1e-7
        assert state["residual"] <= 1.01e-9 and state["min_J"] > 0
        k_now, c_now = rates(strain, law, mapping, access)
        pinned = -np.expm1(-rates(onset, law, mapping, access)[0] * t)
        scale = multiplier(model.s, model.broken, power)
        if save and t in (0, 1, 2, 5, 10):
            for key, val in [
                ("strain", strain),
                ("cleaved", 1 - model.s),
                ("fiber_scale", scale),
                ("ruptured", model.broken.astype("uint8")),
            ]:
                snapshots[f"{key}_{int(t)}s"] = [val]
        for name, mask in zip(REGIONS, masks):
            weights = model.vol[mask]

            def avg(x):
                return np.average(x[mask], weights=weights)

            rows.append(
                dict(
                    case=case,
                    kind="virtual_E+A",
                    level=level,
                    law=law,
                    access=access,
                    mapping=mapping,
                    power=power,
                    dt_s=dt,
                    exposure_s=t,
                    clock_s=6 + t,
                    region=name,
                    volume_mm3=weights.sum(),
                    z_mm=state["z_mm"],
                    whole_force_N=state["force_N"],
                    strain=avg(strain),
                    slack_fraction=avg(strain <= 0),
                    above_8pct=avg(strain > 0.08),
                    strain_min=strain[mask].min(),
                    strain_max=strain[mask].max(),
                    relative_concentration=avg(c_now),
                    relative_dose_s=avg(dose),
                    hazard_per_s=avg(k_now),
                    integrity=avg(model.s),
                    cleaved=avg(1 - model.s),
                    ruptured=avg(model.broken),
                    fiber_scale=avg(scale),
                    frozen_cleaved=avg(pinned),
                    max_cell_delta_frozen=abs((1 - model.s - pinned)[mask]).max(),
                    whole_removed_mJ=removed,
                    whole_corrected_gap_mJ=state["energy_gap_mJ"] - removed,
                    whole_balance_N=state["balance_N"],
                    whole_moment_Nmm=state["moment_Nmm"],
                    whole_residual_N=state["residual"],
                    min_J=state["min_J"],
                )
            )
    if save:
        path = OUT / "protect.vtu"
        meshio.write_points_cells(path, model.points, [("tetra", model.cells)], cell_data=snapshots)
        read = meshio.read(path)
        np.testing.assert_array_equal(read.cells_dict["tetra"], model.cells)
        for key, value in snapshots.items():
            np.testing.assert_array_equal(read.cell_data[key][0], value[0])
    print(case, rows[-4]["whole_force_N"], rows[-4]["cleaved"], flush=True)
    return rows


def main():
    rows = []
    for level in ("intermediate", "coarse", "refined"):
        start = preload(level)
        if level == "intermediate":
            for law in LAWS:
                rows += run(start, law, level, law, save=law == "protect")
            for access in ("vehicle", "low", "high", "mimic"):
                rows += run(start, access, level, "flat", access)
            for m in ("energy", "recruited"):
                rows += run(start, m, level, "protect", mapping=m)
            rows += run(start, "quadratic", level, "protect", power=2)
            for law, access in [("protect", "matched"), ("flat", "vehicle")]:
                rows += run(start, access + "_dt05", level, law, access, dt=0.5)
        else:
            rows += run(start, level + "_protect", level, "protect")
            rows += run(start, level + "_vehicle", level, "flat", "vehicle")
        # Ensure no branch changed the initial state of any clone.
        assert start[0].prev_z == 0.024 and np.all(start[0].s == 1)
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "regional.csv", index=False)
    cols = ["whole_force_N", "cleaved", "strain", "fiber_scale"]
    paired = []
    for active, vehicle in [
        ("coarse_protect", "coarse_vehicle"),
        ("protect", "vehicle"),
        ("refined_protect", "refined_vehicle"),
        ("matched_dt05", "vehicle_dt05"),
    ]:

        def endpoint(case):
            return result[(result.case == case) & (result.exposure_s == 10)].set_index("region")[
                cols
            ]

        diff = endpoint(active) - endpoint(vehicle)
        diff["active"], diff["vehicle"] = active, vehicle
        paired.append(diff)
    pd.concat(paired).to_csv(OUT / "paired_changes.csv")


if __name__ == "__main__":
    main()
