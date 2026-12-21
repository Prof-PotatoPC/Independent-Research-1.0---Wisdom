"""Build a self-contained selection from frozen archives. Run with assertions enabled."""

import base64, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import meshio

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0, str(R / "motion/v1.0.0"))
from motion_trial import simulate, field, loads
from mechanics import sites, e

assert __debug__
cache = HERE / ".cache"
cache.mkdir(exist_ok=True)
manifest = {}
sources = {}


def src(task, file):
    p = R / task / "v1.0.0" / file
    sources[str(p.relative_to(R))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p


def read(task, file):
    return pd.read_csv(src(task, "results/" + file))


def dump(k, obj):
    raw = json.dumps(
        obj, separators=(",", ":"), allow_nan=False, default=lambda x: x.item()
    ).encode()
    data = gzip.compress(raw, 6, mtime=0)
    (cache / k).write_bytes(base64.b64encode(data))
    manifest[k] = dict(
        bytes=len(data),
        sha256_json=hashlib.sha256(raw).hexdigest(),
        ids=[a["id"] for a in obj.get("arms", [])],
    )
    print(k, len(data), flush=True)


def arr(x, n=9):
    return np.round(np.asarray(x, float), n).tolist()


def skin(m, tet):
    faces = np.vstack(
        [tet[:, idx] for idx in ([1, 2, 3], [0, 3, 2], [0, 1, 3], [0, 2, 1])]
    )
    _, ix, num = np.unique(
        np.sort(faces, axis=1), axis=0, return_counts=True, return_index=True
    )
    ix = ix[num == 1]
    f = faces[ix]
    a, b, c = m.points[f].transpose(1, 0, 2)
    outside = (np.cross(b - a, c - a) * (m.points[tet.T.flatten()[ix]] - a)).sum(1)
    f[outside > 0] = f[outside > 0, ::-1]
    u, j = np.unique(f.ravel(), return_inverse=True)
    return dict(p=arr(m.points[u].ravel(), 6), i=j.tolist()), ix % len(tet)


s = sites("intermediate")
r, n, L, a, ids = s
A, l, v, km, p, *_ = e.data(e.Design(), 96100)
m = meshio.read(src("anatomy", "meshes/intermediate.vtu"))
tooth, bone = [
    skin(m, m.cells_dict["tetra"][m.cell_data["domain"][0] == i])[0] for i in (1, 3)
]
root = m.points[m.cells_dict["triangle"][m.cell_data["domain"][1] == 12]]
assert np.max(abs(root.mean(1) - r)) < 1e-10
table = read("motion", "sites.csv.gz")
assert np.allclose(
    table[["x", "y", "z", "nx", "ny", "nz", "L", "area", "p"]],
    np.c_[r, n, L, a, p[ids]],
    rtol=0,
    atol=1e-9,
)
dump(
    "anatomy",
    dict(
        tooth=tooth,
        bone=bone,
        tri=arr(root.ravel(), 6),
        sites=arr(np.c_[r, n, L, a, ids, p[ids]], 11),
        patch=arr(np.c_[A / A.sum(), l, v, p], 12),
        material=[e.E, e.H, e.TRANS],
    ),
)
checks = {}


def compare(name, x, y, tol=1e-7):
    assert np.shape(x) == np.shape(y), (name, np.shape(x), np.shape(y))
    diff = float(np.max(np.abs(np.array(x) - np.array(y))))
    assert diff <= tol, (name, diff)
    checks[name] = max(checks.get(name, 0), diff)


# Records [seconds, z mm, force N, phase, loss ID, field index, pose or null, net mJ].
# Preserve repeated times and source row order within arm.
def add_pull(arm, tr):
    for t, z, _, f, stage, w, _, loss in tr:
        arm["frames"].append(
            [
                round(t, 9),
                round(z, 12),
                round(f, 10),
                int(stage),
                int(loss),
                -1,
                None,
                round(w, 10),
            ]
        )
    if len(tr):
        compare("final peak N", arm["peak"], max(tr[tr[:, 4] >= 6, 3]))


def match(df, case, seed, pol, arm):
    return df[
        (df.case == case)
        & (df.seed == seed)
        & (df.policy == pol)
        & (df.arm == arm)
        & (df.test == "base")
    ]


def motion(batch, start):
    def get(k):
        return read(
            "motion",
            k + "_" + batch + (".csv" if k in ["pairs", "runs"] else ".csv.gz"),
        )

    runs, pairs, paths, pulls, reads = map(
        get, ["runs", "pairs", "motions", "pulls", "readings"]
    )
    xp, xu = [read("motion", "example_" + k + ".csv.gz") for k in ("paths", "pulls")]
    effects = read("motion", "effects.csv")
    for case, kw in [
        ("ref", {}),
        ("access", dict(law=5)),
        ("fast", dict(residual_half=0.5)),
        ("soft", dict(link=0)),
        ("flat", dict(law=1)),
        ("accel", dict(law=2)),
        ("ref", {}),
    ]:
        select = kw == {} and ("ref" + str(start)) in manifest
        seed = start + (13 if batch == "main" else 17) if select else start
        if batch == "check" and case not in ("ref", "access"):
            continue
        d = e.Design(**kw)
        g = e.data(d, seed)
        arms = []
        for pol, letter in [
            ("wait", "B"),
            ("joint", "C"),
            ("encoder", "C"),
            ("wait", "A"),
            ("wait", "F"),
            ("joint", "D"),
            ("joint", "E"),
            ("encoder", "D"),
            ("encoder", "E"),
            ("axial", "C"),
            ("shift", "C"),
            ("spin", "C"),
            ("pivot", "C"),
            ("reverse", "C"),
        ]:
            if len(arms) >= (
                2 if select else 14 if case == "ref" else 9 if case == "access" else 3
            ):
                break

            def rows(df):
                return match(df, case, seed, pol, letter)

            row = rows(runs).iloc[0]
            path = rows(xp if select else paths).iloc[:, -39:].to_numpy(float)
            pull = rows(xu if select else pulls).iloc[:, -8:].to_numpy(float)
            compare("tick s", path[:, 0], np.arange(192) * 300, 0)
            y = simulate(
                d, seed, 2, np.ascontiguousarray(path[:, 1:7]), active=letter in "BC"
            )
            for col in ["cut", "area", "dose_h", "peak_N", "gap_mm"]:
                compare("9E " + col, y["row"][col], row[col])
            compare("9E motion all columns", path[:, 1:], y["path"])
            compare("9E pull all columns", pull, y["pull"])
            fs = y["patch"]
            ax = g[0]

            def flds(h, side):
                return np.c_[
                    h[:, 4 + side],
                    h[:, side] * h[:, 2],
                    1 - h[:, 2],
                    h[:, 3],
                    h[:, 7],
                    (h[:, 1] - h[:, 0]) * h[:, 2],
                ]

            arm = dict(
                id=f"{case}/base/{seed}/{pol}/{letter}",
                pol=pol,
                letter=letter,
                peak=row.peak_N,
                gap=row.gap_mm,
                area=row.area,
                cut=row.cut,
                dose=row.dose_h,
                action=row.action_s,
                frames=[],
                fields=[],
                sensors=rows(reads)
                .iloc[:, 5:12]
                .replace({np.nan: None})
                .values.tolist(),
                offset=2,
                b=g[0].sum() / a.sum(),
            )
            if letter == "C":
                q = pairs[
                    (pairs.case == case)
                    & (pairs.seed == seed)
                    & (pairs.policy == pol)
                    & (pairs.test == "base")
                ].iloc[0]
                ci = effects[
                    (effects.case == case)
                    & (effects.batch == batch)
                    & (effects.policy == pol)
                ].iloc[0]
                compare("9E paired N", row.peak_N - arms[0]["peak"], q.delta_N)
                arm.update(
                    relief=q.relief,
                    tight=q.tightened,
                    delta=q.delta_N,
                    band=[ci.delta_N, ci.delta_N_lo, ci.delta_N_hi, int(ci.n)],
                )
            old = np.zeros(6)
            mem = old
            work = 0.0
            for i, line in enumerate(path):
                t = line[0]
                w = line[1:]
                pose = w[:6]
                h = fs[i]
                pr = p * (2 ** (-t / 1800) if case == "fast" else 1)
                left = loads(
                    field(s, pr, old),
                    arm["b"],
                    h[:, 2],
                    h[:, 3] > 0,
                    g[3] * w[32],
                    old,
                    mem,
                )[2]
                for side in (0, 1):
                    arm["fields"].append(arr(flds(h, side), 10))
                for dt, force, phase, side in [
                    (0, left, 10, 0),
                    (1, w[8], 11, 0),
                    (2, w[14], 12, 1),
                    (300, w[20], 13, 1),
                ]:
                    z = pose if side else old
                    arm["frames"].append(
                        [
                            int(t + dt),
                            round(z[2], 12),
                            round(force, 11),
                            phase,
                            -1,
                            2 * i + side,
                            arr(z, 13),
                            round(w[30] if side else work, 11),
                        ]
                    )
                old, mem, work = pose, w[24:30], w[30]
            # Recover the shutoff value via the unchanged final update, never by interpolation.
            dose = h[:, 7].copy()
            if letter in "BC":
                for j in range(48):
                    for b0, b1, k in [(57300, 57302, 4), (57302, 57600, 5)]:
                        dose[j] += (
                            e.integral(b0, b1, 8)
                            * e.rate(h[j, k] if h[j, 3] else 0.0, d.law, 0.5, 0.0)[1]
                        )
            compare("shutoff activity h", np.average(dose, weights=ax), row.dose_h)
            pr = p * (2**-32 if case == "fast" else 1)
            f = field(s, pr, old)
            terminal = loads(f, arm["b"], y["S"], y["M"], g[3] * row.area, old, mem)[2]
            arm["fields"].append(
                arr(
                    np.c_[
                        f[:, 1] * arm["b"] / ax,
                        f[:, 0] * arm["b"] * y["M"] * y["S"],
                        1 - y["S"],
                        y["M"],
                        dose,
                        np.zeros(48),
                    ],
                    10,
                )
            )
            arm["frames"].append(
                [57600, old[2], terminal, 14, -1, 384, arr(old, 13), work]
            )
            add_pull(arm, pull)
            arms.append(arm)
        dump(case + str(seed), dict(arms=arms))


for args in [("main", 96100), ("check", 96200)]:
    motion(*args)
for seed, test in [
    (93000, "primary"),
    (94000, "base"),
    (94089, "base"),
    (94002, "mixed"),
]:
    table = (
        read("conditioning", "runs.csv").rename(columns={"design": "test"})
        if seed == 93000
        else read("independent-checks", "soak.csv")
    )
    d = e.Design(test, **(dict(k=0.145, half=0) if test == "mixed" else {}))
    arms = []
    for letter in "BC":
        row = table[
            (table.test == test) & (table.seed == seed) & (table.arm == letter)
        ].iloc[0]
        val, state, tr = e.simulate(d, seed, letter)
        for key in [
            "action_s",
            "area",
            "release_s",
            "cleavage",
            "duration_s",
            "truth_s",
            "samples",
        ]:
            compare("9BC " + key, val[key], row[key])
        log, fields, _, samples = state[:4]
        arm = dict(
            id=f"{test}/{seed}/guide/{letter}",
            pol="wait" if letter == "B" else "latch",
            letter=letter,
            action=row.action_s,
            peak=None if row.early else row.final_N,
            area=row.area,
            cut=row.cleavage,
            early=row.release_s if row.early else None,
            offset=2,
            frames=[],
            fields=arr(fields[:, :, :5], 10),
            sensors=arr(samples),
            b=e.specimen(seed)[0],
        )
        for i, (t, z, _, f, k, w, _) in enumerate(log):
            arm["frames"].append([t, z, f, int(k), -1, i, None, w])
        assert bool(row.early) == (len(tr) == 0)
        add_pull(arm, tr)
        arms.append(arm)
    dump("guide" + str(seed), dict(arms=arms))


def basic(tag, title):
    return dict(id=tag, pol=title, letter="", frames=[], fields=[])


def record(arm, t, z, f, stage, values=None, loss=-1, motor=None):
    idx = -1
    if values is not None:
        idx = len(arm["fields"])
        arm["fields"].append(values)
    arm["frames"].append([t, z, f, stage, loss, idx, None, None, motor])


events, pulls, runs = [
    read("relaxation", k + "_main.csv.gz") for k in ["events", "pulls", "runs"]
]
curves = read("relaxation", "curves.csv")
for law in ["protect", "flat", "accelerate", "access"]:
    case = law + "-20-16"
    arms = []
    for rate in [0, 0.5, 0.75, 1]:

        def subset(tab):
            part = tab[(tab.case == case) & (tab.r == rate)]
            if "medium" in tab:
                return part[part.medium == "enzyme"]
            if "test" in tab:
                return part[(part.test == "base") & (part.seed == 95000)]
            return part[part.batch == "main"]

        row = subset(runs).iloc[0]
        ci = subset(curves).iloc[0]
        part = subset(events)
        assert list(part.third) == list(e.REG) * (len(part) // 3)
        arm = basic(
            f"{case}/base/95000/enzyme/{rate}",
            f"{int(rate*100)}% offset" if rate else "Passive",
        )
        arm.update(
            peak=row.peak_N,
            area=row.area,
            cut=row.cut,
            relief=100 * (1 - row.fixed_weight_C_Nh / row.paired_B_Nh),
            gain=[ci.gain_pct, ci.lo95, ci.hi95],
            offset=2,
        )
        for k, values in zip(
            part.iloc[::3].itertuples(),
            part[["strain", "tension_N", "cut", "area", "dose_h"]]
            .to_numpy()
            .reshape(-1, 3, 5),
        ):
            record(arm, k.s, k.z_mm, k.force_N, [20, 21, 22][k.stage], arr(values))
        add_pull(arm, subset(pulls).iloc[:, -8:].to_numpy())
        arms.append(arm)
    dump("ideal" + law, dict(arms=arms))
starts = read("relaxation", "starts.csv").query("arm=='B' and seed==93000")
dump(
    "start",
    dict(rows=starts[["p", "T_N", "cleavage", "area", "final_N"]].values.tolist()),
)
eq = read("biology", "history_checks.csv")
assert len(eq) == 14 and eq.max_abs_change.max() == 0
pred = read("biology", "predictions.csv")
dump(
    "laws",
    dict(rows=pred.iloc[:, :5].values.tolist(), checks=eq.fillna("").values.tolist()),
)
fixed = read("coupling", "fixed.csv")
arms = []
for law in ["flat", "protect", "accelerate"]:
    arm = basic(f"fixed/{law}/matched/0.04", law.title())
    for k in fixed[
        (fixed.law == law) & (fixed.access == "matched") & (fixed.strain == 0.04)
    ].itertuples():
        record(
            arm,
            k.exposure_s,
            k.travel_mm,
            k.reaction_N,
            23,
            [[k.strain, None, k.cleaved, None, k.relative_dose_s]],
        )
    arms.append(arm)
dump("fixed", dict(arms=arms))
mol = read("cleavage-rules", "molecular-predictions.csv")
bg = read("cleavage-rules", "molecular-background.csv")
for name, ctrl in [("camp4_9p4", "camp4_control"), ("adhi2b_15", "adhi_s1_16p8")]:
    x = mol[
        (mol.condition_id == name)
        & (mol.scenario == "primary")
        & (mol.observation_model == "single")
    ]
    observed = x[x.model == "constant"]
    lines = x.pivot(index="time_s", columns="model", values="predicted_fraction")
    dump(
        name,
        dict(
            rows=observed[["time_s", "observed_fraction", "reading_allowance_fraction"]]
            .join(lines, on="time_s")
            .values.tolist(),
            url=x.iloc[0].source_url,
            bg=bg[bg.condition_id == ctrl].iloc[0].background_rate_s_inv,
        ),
    )
aligned = read("motor", "aligned.csv.gz").query("seed==31000")
ex = read("motor", "extractions.csv").query("seed==31000 and design=='protect'")
det = read("motor", "detections.csv.gz").query("seed==31000 and design=='protect'")
loss = read("motor", "losses.csv.gz").query(
    "seed==31000 and design=='protect' and stage=='conditioning'"
)
arms = []
for name in ["continue", "retreat", "pause", "replay"]:
    arm = basic("protect/31000/" + name, name.title())
    row = ex[ex.arm == name].iloc[0]
    arm.update(
        peak=row.final_peak_N,
        action=row.action_s,
        call=row.trigger_hold_end_s,
        readouts=det[det.arm == name][
            ["hold_end_s", "readings_N", "hit"]
        ].values.tolist(),
        loss=loss[loss.arm == name][["clock_s", "patches"]].values.tolist(),
    )
    groups = [aligned[(aligned.arm == name) & (aligned.region == reg)] for reg in e.REG]
    for group in zip(*(q.itertuples() for q in groups)):
        k = group[0]
        assert all(
            (k.time_s, k.side, k.force_N) == (u.time_s, u.side, u.force_N)
            for u in group
        )
        record(
            arm,
            k.time_s,
            k.root_mm,
            k.force_N,
            24 if k.side == "pre" else 25,
            [
                [u.survivor_strain, None, u.cleaved, None, None, None, u.failed]
                for u in group
            ],
            motor=k.motor_mm,
        )
    arms.append(arm)
dump("motor", dict(arms=arms))

c = e.core
guided = read("independent-checks", "guided.csv").query("seed==94000 and test=='base'")
grid = read("sign-map", "cases.csv")
draw = [q[0] for q in c.draws([94000])]
for row in guided.itertuples():
    x = grid[grid.case == row.case][c.COLS].to_numpy(float)[0]
    arms = []
    for policy, name in enumerate(["advance", "retreat", "replay"]):
        h = np.empty((200, 6))
        result = c.simulate(
            x, *c.geometry("intermediate"), *draw, 0.05, policy, row.replay_action_s, h
        )
        compare("guided peak N", result[0], getattr(row, name + "_peak_N"))
        compare("guided terminal cut", result[7], getattr(row, name + "_cleaved"))
        arm = basic(f"base/94000/{row.case}/{name}", name.title())
        arm.update(
            peak=result[0],
            call=result[4],
            action=result[5],
            loss=[[t / 100, j] for j, t in enumerate(draw[3]) if t],
        )
        for t, u, z, f, cut, _ in h:
            record(arm, round(t, 8), z, f, 26, [[None, None, cut]], motor=u)
        arms.append(arm)
    dump("brief" + str(row.case), dict(arms=arms))
rivals = read("independent-checks", "traces.csv")
for policy in [0, 1]:
    arms = []
    for law in ["protection", "access", "flat", "damage_only"]:
        arm = basic(f"short/94000/{law}/{policy}", law.replace("_", " ").title())
        for k in rivals[(rivals.model == law) & (rivals.arm == policy)].itertuples():
            record(arm, k.s, k.z_mm, k.force_N, 26, [[None, None, k.cut]], motor=k.u_mm)
        arms.append(arm)
    dump("rivals" + str(policy), dict(arms=arms))
# Map each outer triangular face to its unique adjacent PDL tetrahedron.
from scipy.spatial import cKDTree

fem = meshio.read(src("coupling", "results/protect.vtu"))
surf, owners = skin(fem, fem.cells_dict["tetra"])
xyz = np.array(surf["p"]).reshape(-1, 3)[np.array(surf["i"]).reshape(-1, 3)]
wall = m.points[m.cells_dict["triangle"][m.cell_data["domain"][1] == 23]]
dist, ix = cKDTree(xyz.mean(1)).query(wall.mean(1))
assert len(np.unique(ix)) == len(r) and dist.max() < 1e-6
cells = owners[ix]
axis = m.cell_data["axis"][0][m.cell_data["domain"][0] == 2]
assert np.array_equal(
    fem.cell_data["third"][0], m.cell_data["third"][0][m.cell_data["domain"][0] == 2]
)
dump(
    "surface",
    dict(
        tri=arr(wall.ravel(), 6),
        cells=cells.tolist(),
        axis=arr(axis[cells]),
        regions=fem.cell_data["third"][0][cells].tolist(),
    ),
)
reg = read("coupling", "regional.csv").query("case=='protect' and region=='whole'")
arm = basic("protect/intermediate/matched/hold", "Protective hold")
for k in reg.itertuples():
    t = int(k.exposure_s)
    values = None
    if t in [0, 1, 2, 5, 10]:
        strain, cut, broken = [
            fem.cell_data[f"{key}_{t}s"][0][cells]
            for key in ["strain", "cleaved", "ruptured"]
        ]
        values = arr(np.array([strain, cut, 1 - broken]), 8)
    record(arm, k.clock_s, k.z_mm, k.whole_force_N, 27, values)
dump("hold", dict(arms=[arm]))
solves = np.load(cache / "solves.npz")
hist = read("sign-map", "spatial_history.csv").query("mesh=='intermediate'")
peaks = read("sign-map", "spatial.csv").query("mesh=='intermediate'")
compare(
    "FE history",
    hist[["t_s", "z_mm", "reaction_N", "cleaved", "tip_strain"]].values,
    solves["history"],
)
compare("FE hybrid peaks", peaks.peak_N.values, solves["peaks"])
arms = []
idx = 0
for j in [0, 1]:
    arm = basic(f"intermediate/92002/protect/{j}", ("Advance", "Retreat")[j])
    arm.update(
        call=6,
        action=6 if j else -1,
        loss=[[5.8, 47]],
        peak=peaks[(peaks.arm == j) & (peaks.rec == 2) & (peaks.strength == 0)]
        .iloc[0]
        .peak_N,
    )
    for k in hist[hist.arm == j].itertuples():
        values = None
        if k.t_s in [0.1, 5.8, 6.0, 7.0, 10.0]:
            values = arr(solves["cells"][idx][:, cells], 8)
            idx += 1
        record(
            arm,
            k.t_s,
            k.z_mm,
            k.reaction_N,
            28 if k.t_s == 5.8 and k.loss else 29,
            values,
            motor=k.motor_mm,
        )
    arms.append(arm)
assert idx == 12
dump("spatial", dict(arms=arms))
effect = read("sign-map", "effects.csv")
effect = effect[
    (effect.subset == "confirmed") & effect.case.isin([20, 30, 74, 79, 90, 91, 92])
]
assert len(effect) == 7
dump(
    "signs",
    dict(
        rows=effect[
            [
                "case",
                "law_name",
                "recovery",
                "n",
                "mean",
                "lo95",
                "hi95",
                "band",
                "label95",
            ]
        ].values.tolist()
    ),
)
(HERE / "cases.json").write_text(
    json.dumps(
        dict(version="1.0.0", cases=manifest, inputs=sources, max_errors=checks),
        indent=2,
    )
    + "\n"
)
print(checks)
