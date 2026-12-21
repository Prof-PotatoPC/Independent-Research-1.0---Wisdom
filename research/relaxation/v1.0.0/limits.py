from relaxation import *
import pandas as pd


def check():
    orig = pd.read_csv(out / "starts.csv")
    for p in [0.0, 0.005, 0.01, 0.02, 0.03, 0.04]:
        d = e.Design(p=p)
        g = e.data(d, 93000)
        for active, key in [(True, "B"), (False, "A")]:
            a = arm(d, g, 0.0, active)[0]
            row = orig.query("seed==93000 and p==@p and arm==@key").iloc[0]
            np.testing.assert_allclose(
                a[[0, 1, 2, 8, 9, 10, 11]],
                row[
                    ["final_N", "whole_N", "net_mJ", "cleavage", "area", "stiffness", "strength"]
                ].values.astype(float),
                atol=1e-10,
                rtol=0,
            )
            for r in [0.25, 0.5, 0.75, 1.0]:
                b = arm(d, g, r, active)[0]
                if not p or not active:
                    np.testing.assert_allclose(a[:15], b[:15], atol=1e-10, rtol=0)
                if not active:
                    assert abs(b[19] + b[20]) < 1e-12 and b[8] == 0
                if r == 1.0:
                    assert b[16] == b[17] == 0
    print("PASS passive, zero tension, vehicle and full relief", flush=True)


if __name__ == "__main__":
    check()
