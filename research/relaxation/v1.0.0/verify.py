"""Independent checks on archived rows. No solver import or model recalibration."""

from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent / "results"


def table(name):
    return pd.read_csv(out / (name + ".csv"))


def close(a, b, t=2e-9):
    np.testing.assert_allclose(a, b, rtol=0, atol=t, equal_nan=True)


old = table("starts")
assert old.max_error.notna().sum() == 512 and old.max_error.max() < 1e-9
assert old.balance_N.abs().max() < 1e-11
assert len(old) == 6 * 64 * 2
local = pd.read_csv(out / "local.csv.gz").groupby(["p", "seed"])
assert local.axial_N.sum().abs().max() < 1e-11
close(local.tension_N.sum(), old.query("arm=='A'").sort_values(["p", "seed"]).T_N)
fixtures = table("fixtures").set_index("test")
assert fixtures.loc["complete", "early"] and fixtures.loc["short", "censored"]
assert fixtures.loc["retained", "final_N"] > 0 and fixtures.loc["partial", "pull_ruptures"] == 40
curves = table("curves")
tgt = table("targets")
joint = table("joint")
assert len(joint) == 2 * 64 * 4 * 5 and joint.C_N.notna().all()
design = table("designs")
for name, start in [("main", 95000), ("check", 95100)]:
    x = pd.read_csv(out / f"runs_{name}.csv.gz")
    assert len(x) == 51680 and len(x) == 5 * design.n.sum()
    assert not x.duplicated(["case", "test", "seed", "r"]).any()
    for (case, test), g in x.groupby(["case", "test"]):
        n = int(design.loc[(design.name == case) & (design.test == test), "n"].iloc[0])
        assert np.array_equal(g.seed, np.arange(start, start + n).repeat(5))
        assert np.array_equal(g.r, np.tile(np.arange(5) / 4, n))
    assert x.peak_N.isna().eq(x.early.astype(bool) | x.censored.astype(bool)).all()
    assert x.censored.sum() == 0 and x.early.sum() > 0 and x.vehicle_peak_N.notna().all()
    assert (x.lost + x.ruptures == np.where(x.case.str.startswith("split"), 96, 48)).all()
    for k in ["cut", "area", "strength", "stiffness"]:
        assert x[k].between(0, 1).all()
    close(x.Ton_N, x.T0_N * (1 - x.r))
    close(x.query("r==1").Toff_N, 0.0)
    close(x.query("r==0").on_mJ, 0.0)
    close(x.query("r==0").off_mJ, 0.0)
    close(x.query("r==0").Trestored_N, x.query("r==0").Toff_N)
    assert x.groupby(["case", "seed", "test"]).vehicle_peak_N.nunique().max() == 1
    zero = x[x.case.str.contains("-00-")]
    assert zero.T0_N.eq(0).all() and zero.paired_B_Nh.eq(0).all()
    assert zero.groupby(["case", "seed", "test"]).peak_N.nunique().max() == 1
    p = x[x.case.str.match("protect-[0-9]")]
    access = x[x.case.str.match("access-[0-9]")]
    assert np.array_equal(p.seed, access.seed)
    for col in ["peak_N", "whole_N", "cut", "area", "lost", "ruptures", "net_mJ", "Trestored_N"]:
        close(p[col], access[col])
    assert (p.dose_h.values > access.dose_h.values + 1e-7).any()
    flat = x[x.case.str.match("flat-[0-9]")]
    assert flat.groupby(["case", "seed", "test"]).cut.nunique().max() == 1
    full = x[x.case.str.match("(protect|access|accelerate|flat)-[0-9]") & x.r.eq(1)]
    hours = full.case.str.split("-").str[-1].astype(float)
    close(full.cut, 1 - np.exp(-0.05 * 8 * (1 - 2 ** (-hours / 8)) / np.log(2)), 1e-10)
    assert full.groupby(["test", "seed", "case"]).size().max() == 1
    assert (
        full.groupby([hours, "seed", "test", full.case.str.split("-").str[1]])
        .peak_N.nunique()
        .max()
        == 1
    )
    z = x[x.test.eq("base")].copy()
    z = z.merge(
        z[z.r == 0][["case", "seed", "peak_N"]].rename(columns={"peak_N": "b"}), on=["case", "seed"]
    )
    z["cb"] = z.peak_N - z.b
    z["eligible_B"] = z.b.where(z.cb.notna())
    q = z.groupby(["case", "r"])
    c = curves[curves.batch.eq(name)].set_index(["case", "r"]).sort_index()
    close(q.cb.count(), c.pulls)
    close(q.cb.mean(), c.CB_N)
    close(-100 * q.cb.mean() / q.eligible_B.mean(), c.gain_pct, 2e-7)
    ev = pd.read_csv(out / f"events_{name}.csv.gz")
    assert ev.groupby(["case", "r", "medium"]).ngroups == 97 * 5 * 2
    assert (ev.groupby(["case", "r", "medium", "third"]).cut.diff().dropna() >= -1e-10).all()
    assert (ev.groupby(["case", "r", "medium", "third"]).area.diff().dropna() <= 1e-10).all()
    assert ev[ev.medium.eq("vehicle")].cut.eq(0).all()
    assert ev.z_mm.abs().max() <= 0.015
    pl = pd.read_csv(out / f"pulls_{name}.csv.gz")
    peaks = pl[pl.stage >= 6].groupby(["case", "r", "medium"]).force_N.max().unstack()
    first = z[z.seed.eq(start)].set_index(["case", "r"]).sort_index()
    close(peaks.enzyme, first.peak_N)
    close(peaks.vehicle, first.vehicle_peak_N)
    print(
        name,
        "PASS",
        len(x),
        "triples, analytic limiting assay, balance, replay endpoints, release flags, law and paired checks",
    )
for row in tgt.itertuples():
    data = curves[curves.case == row.case]
    for key, attr in [("safe_low", "least_r"), ("strict_low", "strict_r")]:
        eligible = data[(data.pulls == data.assigned) & (data[key] >= row.target_pct)]
        shared = eligible.groupby("r").size()
        close(getattr(row, attr), shared[shared == 2].index.min())
print("PASS starting states, fixtures, all target decisions and joint-grid coverage")
