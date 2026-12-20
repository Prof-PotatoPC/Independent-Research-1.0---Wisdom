"""Run before the wider design. Fixtures are never counted as assigned cases."""

from engine import *
import pandas as pd


def check():
    rows = []
    d = Design(hours=1)
    for label, kw in [
        ("complete", dict(forced=600, count=48)),
        ("retained", {}),
        ("short", dict(limit=0.01)),
        ("partial", dict(forced=600, count=8)),
    ]:
        v, s, tr = simulate(d, 93000, "D", **kw)
        rows.append(dict(test=label, **v))
        if label == "complete":
            assert v["duration_s"] == 600 and v["early"] and np.isnan(v["final_N"]) and not len(tr)
        if label == "retained":
            assert (
                not v["early"]
                and v["duration_s"] == 3600
                and v["final_N"] > 0
                and v["action_s"] == -1
            )
        if label == "short":
            assert v["censored"] and np.isnan(v["final_N"]) and v["observed_N"] > 0
        if label == "partial":
            assert (s[4] > 0).sum() == 8 and v["pull_ruptures"] == 40
    assert (
        not released(True, True, 10.0)
        and not released(True, False, 0.099)
        and released(True, False, 0.1)
    )
    assert not released(False, False, 10.0)
    pd.DataFrame(rows).to_csv(OUT / "fixtures.csv", index=False)
    print(
        "PASS stopped arm, continuing mate, truncated pull, partial loss and contact/time gates",
        flush=True,
    )


if __name__ == "__main__":
    check()
