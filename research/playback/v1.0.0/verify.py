"""Compare browser downloads with upstream rows, independently of UI code."""

import base64, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation

here = Path(__file__).resolve().parent
root = here.parents[1]
cache = here / ".cache"
assert __debug__


def read(task, file):
    return pd.read_csv(root / task / "v1.0.0/results" / file)


def browser(name):
    return pd.read_csv(cache / (name + ".csv"))


def check(x, y, tol=1e-8):
    np.testing.assert_allclose(x, y, atol=tol, rtol=0)


meta = json.loads((here / "cases.json").read_text())
for key, row in meta["cases"].items():
    blob = gzip.decompress(base64.b64decode((cache / key).read_bytes()))
    assert hashlib.sha256(blob).hexdigest() == row["sha256_json"]
    obj = json.loads(blob)
    for arm in obj.get("arms", []):
        frames = arm["frames"]
        assert np.all(np.diff([f[0] for f in frames]) >= 0)
        for i, f in enumerate(frames):
            if f[3] == 7:
                assert frames[i - 1][:2] == f[:2] and frames[i - 1][3] == 6
for k, h in meta["inputs"].items():
    assert hashlib.sha256((root / k).read_bytes()).hexdigest() == h
assert (
    hashlib.sha256((root.parent / "docs/viewer/index.html").read_bytes()).hexdigest()
    == json.loads((here / "browser.json").read_text())["sha256"]
)
x = browser("ref")
assert set(x.id) == {
    "ref/base/96100/" + name for name in ["wait/B", "joint/C", "encoder/C"]
}
site = read("motion", "sites.csv.gz").query("site==8").iloc[0]
assert site.patch == 18 and (x.site_or_face == 8).all()
r = site[["x", "y", "z"]].to_numpy(float)
n = site[["nx", "ny", "nz"]].to_numpy(float)
m = read("motion", "motions_main.csv.gz").query(
    "case=='ref' and seed==96100 and test=='base'"
)
pull = read("motion", "pulls_main.csv.gz").query(
    "case=='ref' and seed==96100 and test=='base'"
)
pairs = read("motion", "pairs_main.csv").query(
    "case=='ref' and seed==96100 and test=='base'"
)
peaks = {}
for key, a in x.groupby("id"):
    pol, arm = key.split("/")[-2:]

    def select(df):
        return df[(df.policy == pol) & (df.arm == arm)]

    b = select(m)
    pose = b[["tx", "ty", "tz", "rx", "ry", "rz"]].to_numpy()
    old = np.vstack([np.zeros(6), pose[:-1]])
    for stage, q, dt, col in [
        ("Pre-move", old, 1, "pre_Fz"),
        ("Post-move", pose, 2, "post_Fz"),
        ("Held", pose, 300, "end_Fz"),
    ]:
        y = a[a.stage == stage]
        check(y.s.values, b.tick_s.values + dt, 0)
        check(y.activity_s.values, b.tick_s.values, 0)
        check(y.axial_N.values, b[col].values)
        check(
            y[["tx_mm", "ty_mm", "tz_mm", "rx_rad", "ry_rad", "rz_rad"]].values,
            q,
            1e-12,
        )
        strain = (
            np.linalg.norm(
                Rotation.from_rotvec(q[:, 3:]).apply(r) - r + q[:, :3] - site.L * n,
                axis=1,
            )
            / site.L
            - 1
            + site.p
        )
        check(y.strain.values, np.where(y.live, strain, np.nan))
    p = select(pull)
    y = a[a.s > 57600]
    check(
        y[["s", "z_mm", "axial_N", "net_mJ"]].values,
        p[["second", "z_mm", "force_N", "net_mJ"]].values,
    )
    check(y.loss_id.fillna(-1).values, p.loss_id.values, 0)
    peaks[pol] = y[y.stage == "Pull"].axial_N.max()
    check(peaks[pol], a.later_peak_N.iloc[0])
    if pol != "wait":
        check(a.delta_N.iloc[0], pairs[pairs.policy == pol].delta_N.iloc[0])
for pol in ["joint", "encoder"]:
    check(peaks[pol] - peaks["wait"], pairs[pairs.policy == pol].delta_N.iloc[0])
print(
    "PASS 1,728 poses, forces and site strains, reduced pulls, peaks and paired differences",
    peaks,
)
tie = browser("tie")
a, b = [t for _, t in tie.groupby("id")]
cols = [
    "s",
    "axial_N",
    "strain",
    "cut",
    "live",
    "later_peak_N",
    "loss_id",
    "activity_s",
]
check(a[cols].values, b[cols].values)
assert abs(a.active_h.values - b.active_h.values).max() > 0.01
print("PASS matched access tie with different activity")
fe = browser("fe")
hist = read("sign-map", "spatial_history.csv").query("mesh=='intermediate'")
check(fe[["s", "z_mm", "axial_N"]].values, hist[["t_s", "z_mm", "reaction_N"]].values)
vals = fe[fe.cut.notna()]
assert len(vals) == 12
cell = int(vals.patch_or_cell.iloc[0])
sol = np.load(cache / "solves.npz")["cells"][:, :, cell]
check(vals.cut.values, sol[:, 1])
check(vals.strain.values, np.where(sol[:, 2], sol[:, 0], np.nan))
motor = browser("motor")
old = read("motor", "aligned.csv.gz").query("seed==31000")
for name in ["continue", "retreat", "pause", "replay"]:
    y = motor[motor.id.str.endswith(name) & (motor.region == "Middle")]
    o = old[(old.arm == name) & (old.region == "middle")]
    check(
        y[["s", "axial_N", "z_mm", "strain", "cut"]].values,
        o[["time_s", "force_N", "root_mm", "survivor_strain", "cleaved"]].values,
    )
    assert list(y[y.stage == "Pre-loss"].s) == [6.8, 9.7]
print("PASS FE snapshots, pre/post 5.8 s and four-arm aligned histories")
sys.path.insert(0, str(root / "conditioning/v1.0.0"))
import engine as e

for seed, name, action in [(94089, "event", 51300), (94000, "silent", -1)]:
    df = browser(name)
    val, state, tr = e.simulate(e.Design("base"), seed, "C")
    y = df[df.id.str.endswith("/C") & (df.s <= 57600)]
    check(y[["s", "z_mm", "axial_N"]].values, state[0][:, [0, 1, 3]])
    assert val["action_s"] == action and (y.action_s == action).all()
    if action > 0:
        assert y[y.s == action].stage.tolist() == [
            "Soak",
            "Chemical loss",
            "Instant latch",
        ]
    else:
        assert "Instant latch" not in y.stage.values
print("PASS 9C action and no-action controls, file hashes and event order")
