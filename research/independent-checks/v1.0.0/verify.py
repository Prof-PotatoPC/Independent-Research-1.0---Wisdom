"""Check archived runs and compare the port against the original engine."""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "conditioning/v1.0.0"))
import engine


def read(k):
    return pd.read_csv(here / "results" / f"{k}.csv")


s = read("soak")
assert len(s) == 24 * 128 * 5 and not s.duplicated(["test", "seed", "arm"]).any()
for frame, fields in [
    (s, ["test", "arm"]),
    (read("guided"), ["test", "case"]),
    (read("followup"), ["case", "test", "arm"]),
]:
    for _, f in frame.groupby(fields):
        assert np.array_equal(np.sort(f.seed), np.arange(94000, 94128))
assert len(read("followup")) == 4 * 5 * 2 * 128
assert len(read("guided")) == 3 * 4 * 128
assert (s.final_N.isna() == (s.early | s.censored)).all() and not s.censored.any()
assert s[s.arm.isin(list("ADE"))].cleavage.eq(0).all()
assert (
    s[["cleavage", "area", "stiffness", "strength"]]
    .apply(lambda x: x.between(-1e-12, 1 + 1e-12))
    .all()
    .all()
)
for seed in [94000, 94001, 94089]:
    for arm in "ABCDE":
        v, state, _ = engine.simulate(
            engine.Design("base"), seed, arm, tape if arm == "E" else None
        )
        if arm == "C":
            tape = state[2]
        x = s[(s.test == "base") & (s.seed == seed) & (s.arm == arm)].iloc[0]
        for k, val in v.items():
            np.testing.assert_allclose(float(x[k]), float(val), atol=1e-10, rtol=0)
# Equal totals need not imply equal membership. Check identities at shutoff.
for seed in range(94000, 94128):
    live = []
    for arm in "BC":
        value, state, _ = engine.simulate(engine.Design("base"), seed, arm)
        live.append(state[-1].copy())
        saved = s[(s.test == "base") & (s.seed == seed) & (s.arm == arm)].iloc[0]
        np.testing.assert_allclose(
            [value["final_N"], value["area"]], [saved.final_N, saved.area], rtol=0, atol=1e-10
        )
    np.testing.assert_array_equal(*live)
g = read("guided")
assert (
    g.retreat_confirmed.eq(1).all()
    and g.retreat_taut.gt(0).all()
    and g.retreat_taut.eq(g.retreat_lower).all()
)
assert np.allclose(g.delta_mN, 1000 * (g.retreat_peak_N - g.advance_peak_N), atol=1e-9)
d = read("disposition").set_index("test")
assert list(d.loc["base", ["C_calls", "C_below", "different_area"]]) == [42, 41, 0]
assert d.loc["mixed", "complete"] == 105 and d.loc["exhaust", "complete"] == 0
assert read("pairs").query("test=='stress_free'").CB_mN.eq(0).all()
assert read("resolution").query("metric=='confirmed_mN'").decision.tolist() == [
    "lower",
    "within",
    "higher",
]
assert read("rivals").set_index("model").loc["access", "max_mN"] <= 1e-7
assert read("analytic_errors").iloc[:, 2:].max().max() < 1e-10
assert len(read("analytic_errors")) == 640
assert (read("pig_check").mean_pct > 20).sum() == 18
assert set(pd.read_csv(here / "screen/hits.csv").id) == set(
    pd.read_csv(here / "screen/triage.csv").id
)
assert set(pd.read_csv(here.parents[1] / "evidence/v1.0.0/source-ledger.csv").source_id) <= set(
    pd.read_csv(here / "ledger.csv").source_id
)
print(
    "PASS 15 original-engine arm checks, 128 survivor identity checks, matched sets, limits, censoring, force contrasts, ledger and source counts"
)
