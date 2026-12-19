"""Numerical slope sensitivity only. Empirical blank and resolution unavailable."""

import numpy as np
import pandas as pd
from kinetics import LAWS, OUT, STRAINS, rates, survive


def main():
    rows = []
    for law in LAWS:
        for strain in STRAINS[1:]:
            k = rates([0.0, strain], law)[0]
            for dt in (0.5, 0.25):
                t = np.arange(0, 10 + dt, dt)
                s = np.ones((len(t), 2))
                for j in range(1, len(t)):
                    s[j] = survive(s[j - 1], k, dt)
                g = 1 - s
                for q in (0.0001, 0.0005, 0.001):
                    eligible = np.flatnonzero((t >= 2 * dt) & (g.min(1) > q) & (g.max(1) < 0.05))
                    assert len(eligible) >= 2
                    for index in eligible[:2]:
                        x = t[: index + 1]
                        slopes = x @ g[: index + 1] / (x @ x)
                        rows.append(
                            dict(
                                kind="virtual_only_assumed_resolution",
                                law=law,
                                strain=strain,
                                q_A=q,
                                dt_s=dt,
                                first=index == eligible[0],
                                endpoint_s=t[index],
                                relaxed_per_s=slopes[0],
                                stretched_per_s=slopes[1],
                                window_ratio=slopes[1] / slopes[0],
                                initial_ratio=k[1] / k[0],
                            )
                        )
    pd.DataFrame(rows).to_csv(OUT / "windows.csv", index=False)


if __name__ == "__main__":
    main()
