"""Independent site-level replay for the first held-out incisor, without patch averaging of tension."""

from analysis import read
from mechanics import e, OUT, sites, rotate, E, H, J, norm
from motion_trial import simulate
import numpy as np
import pandas as pd


def run():
    seed = 96100
    d = e.Design()
    paths = read("motions")
    paths = paths[(paths.case == "ref") & (paths.seed == seed)]
    r, n, L, a, k = sites(d.mesh)
    g = e.data(d, seed)
    b = g[0].sum() / a.sum()
    B = simulate(d, seed)
    df = pd.DataFrame(
        dict(
            site=np.arange(len(k)) + 1,
            patch=k,
            third=1 + k // 16,
            x=r[:, 0],
            y=r[:, 1],
            z=r[:, 2],
            nx=n[:, 0],
            ny=n[:, 1],
            nz=n[:, 2],
            area=a,
            L=L,
            p=g[4][k],
        )
    )

    def tension(v):
        D = r @ rotate(v[3:])[0].T - r + v[:3]
        y = norm(D - L[:, None] * n, axis=1) / L - 1 + g[4][k]
        return a * b * (E * y.clip(0) + H * (y - J).clip(0)), y

    rows = []
    for policy in ["joint", "encoder", "shift", "spin", "pivot", "axial"]:
        path = paths[(paths.arm == "C") & (paths.policy == policy)][
            ["tx", "ty", "tz", "rx", "ry", "rz"]
        ].to_numpy()
        C = simulate(d, seed, 2, path)
        oldB = oldC = tension(np.zeros(6))[0]
        base = np.zeros(len(a))
        fixed = np.zeros(len(a))
        peak = np.zeros(len(a))
        for i, x in enumerate(path):
            B1, _ = tension(B["path"][i, :6])
            C1, y = tension(x)
            fb = B["patch"][i]
            fc = C["patch"][i]
            w = (fb[:, 2] * fb[:, 3] * fc[:, 3])[k] / 3600
            base += w * (2 * oldB + (d.dt - 2) * B1)
            fixed += w * (2 * oldC + (d.dt - 2) * C1)
            peak = np.maximum(peak, y * fc[k, 3])
            if np.any(x != (path[i - 1] if i else np.zeros(6))):
                delta = (C1 - oldC) * fc[k, 2] * fc[k, 3]
                for j in range(3):
                    m = (k // 16 == j) & (fc[k, 3] > 0)
                    rows.append(
                        dict(
                            policy=policy,
                            tick_s=i * d.dt,
                            third=j + 1,
                            live_mm2=a[m].sum(),
                            down_mm2=a[m & (delta < -1e-14)].sum(),
                            up_mm2=a[m & (delta > 1e-14)].sum(),
                            delta_N=delta[m].sum(),
                            worst_y=y[m].max(),
                        )
                    )
            oldC = C1
            oldB = B1
        for name, v in [
            ("passive_Nh", base),
            ("fixed_Nh", fixed),
            ("peak_strain", peak),
        ]:
            df[policy + "_" + name] = v
    df.to_csv(
        OUT / "sites.csv.gz",
        index=False,
        float_format="%.12g",
        compression={"method": "gzip", "mtime": 1},
    )
    pd.DataFrame(rows).to_csv(
        OUT / "site_changes.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    run()
