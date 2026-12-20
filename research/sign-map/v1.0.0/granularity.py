"""Split every sector into two angular subpatches. Keep the same failed territory."""

import meshio
from core import *
from grid import SEEDS, cases


def split():
    m = meshio.read(ROOT / "anatomy/v1.0.0/meshes/intermediate.vtu")
    tag = m.cell_data["domain"][1] == 12
    tri = m.points[m.cells_dict["triangle"][tag]]
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    z = tri.mean(1)
    third, axis, L = [m.cell_data[key][1][tag] for key in ["third", "axis", "chord_mm"]]
    band = (z[:, 2] > np.choose(third.astype(int) - 1, [-1.42, -4.90, -8.38])).astype(int)
    sec = np.minimum(15, ((np.arctan2(z[:, 1], z[:, 0]) + np.pi) * 8 / np.pi).astype(int))
    ids = ((third - 1) * 32 + band * 16 + sec).astype(int)
    parent = ids // 2
    az = np.arctan2(z[:, 1], z[:, 0])
    # Eccentric apical sections leave some fixed half-sectors empty.
    medians = np.array([np.median(az[parent == i]) for i in range(48)])
    ids = 2 * parent + (az > medians[parent])
    A = np.bincount(ids, weights=area)
    assert A.min() > 0
    np.testing.assert_allclose(A.reshape(-1, 2).sum(1), geometry("intermediate")[0][0])
    return np.stack(
        [A, np.bincount(ids, weights=area * L) / A, np.bincount(ids, weights=area * axis[:, 2]) / A]
    )


def main():
    c = cases().query("case in [70,71,72,74,79,90,91,92]")
    table = pd.read_csv(OUT / "paired.csv.gz")
    ref = table[table.case.isin(c.case)]
    x = c.loc[c.index.repeat(len(SEEDS)), COLS].to_numpy(dtype=float).copy(order="C")
    b, gc, noise, event = draws(SEEDS)
    geo = split()
    out = []
    for spread in [0.0, 0.05]:
        strength = gc.repeat(2, axis=1) * (1 + np.tile([-spread, spread], 48))
        a = batch(
            x,
            geo,
            geometry("intermediate")[1],
            b,
            strength,
            noise,
            event.repeat(2, axis=1),
            0.05,
            2,
        )
        v = ref[["case", "seed", "delta_mN", "retreat_confirmed"]].copy()
        v["split_mN"] = 1000 * (a[:, 1, 0] - a[:, 0, 0])
        v["confirmed96"] = a[:, 1, 6]
        v["spread"] = spread
        out.append(v)
    v = pd.concat(out)
    v.to_csv(OUT / "subpatches.csv", index=False)
    print(
        v.query("retreat_confirmed==1 and confirmed96==1")
        .groupby(["case", "spread"])[["delta_mN", "split_mN"]]
        .mean()
    )


if __name__ == "__main__":
    main()
