"""Post-run diagnostics. F is vehicle on the passive enzyme trajectory for a path-matched contrast."""

from run import DESIGNS
from engine import *
import pandas as pd


def main():
    base = pd.read_csv(OUT / "runs.csv").set_index(["design", "seed", "arm"]).sort_index()
    calls = []
    path = []
    tensions = []
    effects = []
    rng = np.random.default_rng(9139)
    weights = rng.multinomial(64, np.full(64, 1 / 64), 5000)
    for d in DESIGNS:
        for seed in SEEDS:
            k = d.name, seed
            x = base.loc[k]
            b, s, _ = simulate(d, seed, "B")
            f, replay, _ = simulate(d, seed, "E", s[2])
            np.testing.assert_allclose(s[2], replay[2], atol=1.0e-13)
            np.testing.assert_allclose(b["final_N"], x.loc["B", "final_N"], atol=1e-11)
            path.append(
                [
                    *k,
                    f["travel_um"],
                    f["final_N"],
                    f["net_mJ"],
                    x.loc["C", "final_N"] - x.loc["E", "final_N"],
                    b["final_N"] - f["final_N"],
                    (x.loc["C", "final_N"] - b["final_N"]) - (x.loc["E", "final_N"] - f["final_N"]),
                ]
            )
            if d.name not in ("primary", "p_0.0", "residual_half_0.5", "residual_half_8", "p_0.04"):
                continue
            c, t, _ = simulate(d, seed, "C")
            for arm, u in [("B", s), ("C", t)]:
                for hour in (0, 1, 4, 8, 16):
                    j = np.flatnonzero(u[0][:, 0] == hour * 3600)[-1]
                    tensions.append(
                        [*k, arm, hour, u[1][j, :, 1].sum(), u[0][j, 3], u[1][j, :, 3].sum()]
                    )
            if d.name != "primary":
                continue
            log, fields, cmd, samples, dead, action, truth, *_ = t
            np.testing.assert_array_equal(s[4] > 0, dead > 0)
            rising = 0
            unseen = 0
            earlier = 0
            for ts, actual, read, ideal, call in samples:
                pre = np.flatnonzero((log[:, 0] == ts) & (log[:, 4] != 3))[-1]
                prev = np.flatnonzero(log[:, 0] < ts)[-1]
                inc = fields[pre, :, 1] - fields[prev, :, 1] > 1.0e-12
                if inc.any():
                    rising += 1
                    if not call:
                        unseen += 1
                if call:
                    post = pre + 1
                    assert log[post, 4] == 3
                    delta = fields[post, :, 1] - fields[pre, :, 1]
                    down = delta < -1e-12
                    up = delta > 1e-12
                    assert down.any() and up.any()
                    assert np.all(fields[post, down, 0] < fields[pre, down, 0])
                    earlier = (inc & down).sum()
            calls.append(
                [
                    seed,
                    action,
                    b["truth_s"],
                    truth,
                    rising,
                    unseen,
                    earlier,
                    down.sum() if action >= 0 else 0,
                    up.sum() if action >= 0 else 0,
                    int((dead > 0).sum()),
                    actual if action >= 0 else np.nan,
                    read if action >= 0 else np.nan,
                ]
            )
    y = pd.DataFrame(
        path,
        columns=[
            "design",
            "seed",
            "F_travel_um",
            "F_final_N",
            "F_net_mJ",
            "C_minus_E_N",
            "B_minus_F_N",
            "interaction_N",
        ],
    )
    y.to_csv(OUT / "paths.csv", index=False)
    for name, h in y.groupby("design"):
        for col in y.columns[-3:]:
            mask = h[col].notna().values
            v = h[col].dropna().values
            if len(v):
                w = weights[:, mask]
                w = w[w.sum(1) > 0]
                bs = w @ v / w.sum(1)
                effects.append(
                    [name, col, len(v), v.mean(), bs.std(ddof=1), *np.percentile(bs, [2.5, 97.5])]
                )
            else:
                effects.append([name, col, 0, *[np.nan] * 4])
    pd.DataFrame(
        effects, columns=["design", "contrast", "n", "mean_N", "mcse_N", "p2.5", "p97.5"]
    ).to_csv(OUT / "path_effects.csv", index=False)
    pd.DataFrame(
        calls,
        columns=[
            "seed",
            "action_s",
            "passive_truth_s",
            "truth_s",
            "ticks_with_local_rise",
            "unanswered_rise_ticks",
            "risen_then_relaxed",
            "unloaded",
            "reloaded",
            "chemical_losses",
            "actual_um",
            "reading_um",
        ],
    ).to_csv(OUT / "sensor_audit.csv", index=False)
    pd.DataFrame(
        tensions, columns=["design", "seed", "arm", "hour", "sum_bundle_N", "force_N", "live_count"]
    ).to_csv(OUT / "tension.csv", index=False)


if __name__ == "__main__":
    main()
