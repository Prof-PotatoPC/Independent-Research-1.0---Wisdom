"""Check released tables independently of optimizer state and saved decisions."""

from analysis import read, out
import pandas as pd
import numpy as np
from mechanics import e, names
from motion_trial import simulate

r = read("runs")
p = read("pairs")
s = read("search")
u = read("poses")
m = read("motions")
f = read("pulls")
a = read("patches")
l = read("losses")
k = ["case", "test", "seed", "policy"]
key = k + ["arm"]
assert not r.duplicated(key).any() and not p.duplicated(k).any()
assert (
    (r.gap_mm > 0.020).all()
    and (r.point_mm_s <= 0.04).all()
    and (r.rad_s <= 0.0022).all()
)
assert (
    (r.energy_cap < 1).all()
    and (r.force_cap_N < 2).all()
    and (r.moment_cap_Nmm < 12).all()
)
assert (r.peak_force_N <= r.force_cap_N + 1e-8).all() and (
    r.peak_torque_Nmm <= r.moment_cap_Nmm + 1e-8
).all()
assert (r.max_strain <= r.strain_cap + 1e-9).all()
assert not r.early.any() and not r.censored.any() and (r.lost + r.ruptured == 48).all()
assert (
    r.set_index(key).lost
    == l.groupby(key).size().reindex(r.set_index(key).index, fill_value=0)
).all()
assert (r.loc[r.arm.isin(list("ADEF")), "cut"] == 0).all()
assert set(p.seed).isdisjoint(range(96000, 96008))
assert len(p.query("case=='ref' and test=='base' and policy=='joint'")) == 64
assert not s.groupby(k + ["block"]).start.nunique().ne(3).any()
assert s.score.min() > -1e-12
assert (p.relief <= p.bound_pct + 1e-6)[p.bound_pct.notna()].all()
assert (p.query("case=='p0'").relief.isna()).all()
assert (p.query("case=='flat'").cut_pp.abs() < 1e-9).all()
for C, D in [("C", "E"), ("B", "F")]:
    z = u
    sub = lambda arm: z[z.arm == arm].set_index(k + ["tick_s"])[names].sort_index()
    pd.testing.assert_frame_equal(sub(C), sub(D))
axial = r.policy.isin(["wait", "axial"])
assert (r.loc[axial, "travel_rad"] == 0).all()
r0 = r.query("case=='ref' and test=='base' and arm=='C'")
for col in ["travel_mm", "travel_rad"]:
    x = r0.pivot(index="seed", columns="policy", values=col)
    assert max(abs(x.joint - x.reverse)) < 1e-10
base = p.query("test=='base'").set_index(k)
replay = a.groupby(k)[["B_Nh", "fixed_Nh", "actual_Nh"]].sum().reindex(base.index)
assert np.allclose(replay, base[["common_Nh", "fixed_Nh", "actual_Nh"]], atol=1e-9)
x = r.pivot(index=k, columns="arm", values="peak_N")
b = x.xs("wait", level="policy")
pc = p.set_index(k)
y = x.reindex(pc.index)
w = b.reindex(pc.index.droplevel("policy")).reset_index(drop=True)
assert np.allclose(y.C.to_numpy() - w.B.to_numpy(), pc.delta_N, atol=1e-8)
assert np.allclose(
    (y.C - y.E).to_numpy() - (w.B - w.F).to_numpy(), pc.adjusted_N, atol=1e-8
)
assert np.allclose(
    (y.C - y.D).to_numpy() - (w.B - w.A).to_numpy(), pc.interaction_N, atol=1e-8
)
for col in ["peak_N", "area", "cut"]:
    view = r.query(
        "test=='base' and seed%100<8 and case in ['ref','access'] and policy in ['joint','encoder','axial','wait']"
    )
    assert (
        view.pivot(index=["seed", "policy", "arm"], columns="case", values=col)
        .diff(axis=1)
        .iloc[:, 1]
        .abs()
        .max()
        < 1e-6
    )
peak = f[f.stage >= 6].groupby(key).force_N.max()
assert np.allclose(peak, r.set_index(key).loc[peak.index].peak_N, atol=1e-8)
assert np.allclose(f.groupby(key).tail(1).stage, 8)
assert np.allclose(m.groupby(key).head(1).tick_s, 0)
sites_df = pd.read_csv(out / "sites.csv.gz")
for kind in ["joint", "encoder", "axial", "pivot", "spin", "shift"]:
    row = base.loc["ref", "base", 96100, kind]
    assert abs(row.fixed_Nh - sites_df[kind + "_fixed_Nh"].sum()) < 1e-7
    assert abs(row.common_Nh - sites_df[kind + "_passive_Nh"].sum()) < 1e-7
    sub = m.query("seed==96100 and case=='ref' and arm=='C' and policy==@kind")
    tape = sub[names].to_numpy()
    check = simulate(e.Design(), 96100, 2, tape)["row"]
    assert abs(row.C_N - check["peak_N"]) < 1e-7
    assert (
        abs(
            check["net_mJ"]
            - r0[(r0.seed == 96100) & (r0.policy == kind)].net_mJ.iloc[0]
        )
        < 1e-7
    )
print(
    "PASS",
    len(r),
    "runs",
    len(p),
    "comparisons",
    len(f),
    "pull samples",
    len(a),
    "patch records",
)
print(
    "PASS travel, clearance, wrenches, energy, release, controls, weights, bounds, replay, site integration and pull peaks"
)
