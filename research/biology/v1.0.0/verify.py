"""Verify the released native scores, controls, contrasts, provenance and figure inputs."""

from common import *


def load(name):
    return pd.read_csv(OUT / (name + ".csv"))


s = load("evidence")
assert set(s.source_id) == set(
    pd.read_csv(folder("independent-checks") / "ledger.csv").source_id
)
assert len(s) == 18 and s.family.nunique() == 16 and not s.isna().any().any()
assert not s.direct_target_weight.any() and (s.blind_for_9F == "no").all()
b = load("weight_checks")
assert b.groupby(["assay", "model"]).size().to_dict() == {
    ("adhikari", "constant"): 12,
    ("camp", "constant"): 9,
    ("camp", "saturation_fc_0p25"): 5,
}
f = load("fibrils").pivot(index="scenario", columns="model", values="absolute_error")
assert (f.signed_exponential < f.constant).all()
d = load("dental")
assert d.n.tolist() == [46, 35, 35, 34, 34, 10]
assert (d.high_N < 0).all() and d.iloc[0][
    ["above20", "above20_low", "above20_high"]
].tolist() == [18, 17, 19]
assert np.isclose(
    d.diff_N.iloc[0],
    (read("independent-checks", "pig_check.csv").eval("ColG-PBS")).mean(),
)
q = load("predictions").pivot(index="strain_fraction", columns="model")
assert np.allclose(q.raw_ratio.access, q.raw_ratio.protection)
assert np.allclose(q.normalized_early_ratio.access, 1)
assert (
    q.raw_ratio.minimum.idxmin() == 0.04
    and q.raw_ratio.minimum.loc[0.08] > q.raw_ratio.minimum.loc[0.04]
)
assert np.allclose(
    load("prior_odds").prior_protect, load("prior_odds").posterior_protect
)
assert len(load("transfer")) == 40
c = load("contrasts")
assert len(c) == 92
assert np.allclose(c.C_N - c.B_N, c.delta_N, atol=1e-8)
keys = ["task", "batch", "case", "policy"]
assert not c.duplicated(keys).any()
d = read("relaxation", "curves.csv")
m = read("motion", "effects.csv")
from compare import laws

for r in c.itertuples():
    if r.task == "9D":
        level = 0 if r.policy == "wait" else int(r.policy[5:]) / 100
        row = d[(d.case == laws[r.case]) & (d.batch == r.batch) & (d.r == level)].iloc[
            0
        ]
        assert np.allclose(
            [row.B_N, row.C_N, row.gain_pct], [r.B_N, r.C_N, r.gain_pct], atol=1e-7
        )
    elif r.case != "ref_matched8" and r.policy != "wait":
        row = m[
            (m.case == r.case) & (m.batch == r.batch) & (m.policy == r.policy)
        ].iloc[0]
        assert np.allclose(
            [r.delta_N, r.adjusted_N, r.relief_pct, r.gain_pct],
            [row.delta_N, row.adjusted_N, row.relief, row.gain],
            atol=1e-7,
        )
for task, ref in [("9D", "ref"), ("9E", "ref_matched8")]:
    v = c[c.task == task].set_index(["case", "batch", "policy"]).sort_index()
    for col in ["B_N", "C_N", "area_pp", "cut_pp", "relief_pct", "adjusted_N"]:
        assert np.allclose(
            v.loc[ref, col].sort_index(), v.loc["access", col].sort_index()
        )
h = load("history_checks")
assert len(h) == 14 and h.max_abs_change.max() == 0 and h.max_activity_gap_h.max() > 4
l = load("local")
assert len(l) == 624
assert np.allclose(l[l.case == "flat"].first_cut_pp, 0)
assert np.allclose(l[l.case == "ref"].first_activity_h, 0)
i = l.set_index(["case", "seed", "policy", "third"]).sort_index()
for col in ["first_cut_pp", "final_cut_pp", "peak_delta_N"]:
    assert np.allclose(
        i.loc["ref", col].sort_index(), i.loc["access", col].sort_index(), atol=1e-8
    )
p = load("discordance").query("task=='9E' and case=='ref' and policy=='joint'")
assert p[
    [
        "n",
        "relief_and_more_cuts",
        "more_cuts_more_area",
        "relief_higher_peak",
        "lower_area_higher_peak",
    ]
].sum().tolist() == [64, 64, 12, 20, 4]
print(
    "PASS 18 sources, 26 molecular sensitivity settings, 46+10 root pairs, 92 contrasts, 14 matched history checks, 624 regional records"
)
