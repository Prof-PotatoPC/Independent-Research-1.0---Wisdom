"""Compare synthetic force observables, preserving common prescribed damage."""

from core import *
from grid import SEEDS


def traces(kind):
    kw = dict(BASE)
    kw.update(
        dict(protect={}, flat=dict(law=1), access_only=dict(law=5), vehicle=dict(k=0.0))[kind]
    )
    x = np.array(list(kw.values()), dtype=float)
    arrays = draws(SEEDS)
    hist = []
    peaks = []
    for j in range(len(SEEDS)):
        for arm in [0, 1]:
            tr = np.empty((200, 6))
            res = simulate(
                x, *geometry("intermediate"), *(v[j] for v in arrays), 0.05, arm, -1.0, tr
            )
            hist.append(tr)
            peaks.append(res)
    return np.array(hist), np.array(peaks)


def main():
    ref, base = traces("protect")
    rows = []
    example = []
    for kind in ["protect", "flat", "access_only", "vehicle"]:
        h, v = traces(kind)
        if kind == "vehicle":
            v[:, 8] = 0.0  # zero active enzyme
        if kind == "access_only":
            np.testing.assert_allclose(h, ref, rtol=0, atol=1e-12)
            np.testing.assert_allclose(v[:, :8], base[:, :8], rtol=0, atol=1e-12)
            assert (v[:, 8] < base[:, 8]).all()
        err = (h[:, :, 3] - ref[:, :, 3]) * 1000
        diff = (v[:, 0] - base[:, 0]) * 1000
        paired = diff[1::2] - diff[::2]
        rows.append(
            dict(
                model=kind,
                n_pairs=len(paired),
                trace_rmse_mN=np.sqrt((err**2).mean()),
                max_trace_mN=abs(err).max(),
                peak_rmse_mN=np.sqrt((diff**2).mean()),
                max_peak_mN=abs(diff).max(),
                delta_rmse_mN=np.sqrt((paired**2).mean()),
                max_delta_mN=abs(paired).max(),
                changed_actions=(v[:, 5] != base[:, 5]).sum(),
                mean_relative_dose_s=v[:, 8].mean(),
            )
        )
        for arm in [0, 1]:
            example.append(
                pd.DataFrame(
                    h[4 + arm],
                    columns=["time_s", "u_mm", "z_mm", "force_N", "cleaved", "memory_mm"],
                ).assign(model=kind, arm=arm, seed=92002)
            )
    print(pd.DataFrame(rows).round(5).to_string(index=False))
    pd.DataFrame(rows).to_csv(OUT / "rivals.csv", index=False)
    pd.concat(example).to_csv(OUT / "rival_example.csv", index=False)


if __name__ == "__main__":
    main()
