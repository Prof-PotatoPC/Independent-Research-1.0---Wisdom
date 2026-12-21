"""Post-grid joint refinement of the reference. No retuning of the frozen rule."""

from run import *

rows = []
for batch, first in [("main", 95000), ("check", 95100)]:
    for name, law in [("protect", 0), ("flat", 1), ("accelerate", 2), ("access", 5)]:
        d = e.Design(name + "-20-16", mesh="refined", dt=75, law=law)
        for seed in range(first, first + 64):
            g = e.data(d, seed)
            for r in (0.0, 0.25, 0.5, 0.75, 1.0):
                v = arm(d, g, r)[0]
                if r == 0:
                    b = v[0]
                rows.append([batch, d.name, seed, r, b, v[0], v[0] - b, v[8], v[9]])
    print(batch, flush=True)
pd.DataFrame(
    rows, columns=["batch", "case", "seed", "r", "B_N", "C_N", "CB_N", "cut", "area"]
).to_csv(out / "joint.csv", index=False)
