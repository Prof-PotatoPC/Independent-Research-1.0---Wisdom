"""Dependency-free offline review. Reads the versioned release, never a remote service."""

import csv, math, gzip, hashlib, json, base64, sys, time, statistics, re
from pathlib import Path
from html import escape

D = Path(__file__).resolve().parent
R = D.parents[1]
assert __debug__, "Run with assertions enabled"
start = time.perf_counter()


def read(task, name):
    p = R / task / "v1.0.0" / name
    with (gzip.open if p.suffix == ".gz" else open)(
        p, "rt", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def tab(k, n):
    return read(k, "results/" + n + ".csv")


def select(rows, **criteria):
    return [r for r in rows if all(r[k] == str(v) for k, v in criteria.items())]


def one(rows, **criteria):
    x = select(rows, **criteria)
    assert len(x) == 1, (len(x), criteria)
    return x[0]


def num(x, y, eps=1e-8):
    assert abs(float(x) - float(y)) <= eps, (x, y)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(name, rows):
    with (out / name).open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def label(x, y, value, size=18, col="#193347", anchor="start", bold=400):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{col}" font-weight="{bold}">{escape(str(value))}</text>'


def line(x, y, u, v, c="#c7d4d8", w=1):
    return (
        f'<line x1="{x}" x2="{u}" y1="{y}" y2="{v}" stroke="{c}" stroke-width="{w}"/>'
    )


def point(x, y, c, r=5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="white" stroke-width="1.2"/>'


def svg(name, h, body):
    (out / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 {h}" width="940" height="{h}" font-family="DejaVu Sans,sans-serif"><rect width="100%" height="100%" fill="white"/>'
        + body
        + "</svg>\n"
    )


teal = "#00786e"
orange = "#b64c28"
ink = "#16374c"


def published():
    # Digitized ordinates use original image coordinates. Time comes from the nominal observation grid.
    a = one(
        read("evidence", "digitization/molecular-axis-calibrations.csv"),
        calibration_id="adhi_2b",
    )
    raw = select(
        read("evidence", "digitization/molecular-timecourses.csv"), curve_id="adhi2b_15"
    )
    keys = dict(
        scenario="primary",
        model="constant",
        observation_model="single",
        condition_id="adhi2b_15",
    )
    p = one(tab("cleavage-rules", "molecular-parameters"), **keys)
    expected = select(tab("cleavage-rules", "molecular-predictions"), **keys)
    k = float(p["rate_s_inv"]) + float(p["fitted_background_s_inv"])
    rows = []
    scores = []
    for r in raw:
        f = lambda key: float(a[key])
        y = (float(r["read_signal_pixel"]) - f("y0_pixel")) / (
            f("y1_pixel") - f("y0_pixel")
        ) * (f("y1_value") - f("y0_value")) + f("y0_value")
        num(y, r["signal_fraction"], 5.1e-7)
        t = int(r["time_s"])
        pred = math.exp(-k * t)
        target = one(expected, observation_id=r["observation_id"])
        num(pred, target["predicted_fraction"], 1e-12)
        bound = target["graphical_upper_bound_fraction"]
        error = (
            max(0, pred - float(bound)) if bound else float(r["signal_fraction"]) - pred
        )
        if t:
            num(abs(error), abs(float(target["scoring_residual_fraction"])), 1e-12)
            scores.append((t, error))
        rows.append((t, round(y, 6), pred, bound, r["digitization_allowance_fraction"]))
    assert len(rows) == 19 and len(scores) == 18
    edges = (
        [0] + [(a[0] + b[0]) / 2 for a, b in zip(scores, scores[1:])] + [scores[-1][0]]
    )
    rmse = math.sqrt(
        sum((edges[i + 1] - edges[i]) * err**2 for i, (_, err) in enumerate(scores))
        / edges[-1]
    )
    num(rmse, 0.0371040970164, 1e-12)
    write(
        "curve.csv",
        [["seconds", "D_survival", "constant_with_sham", "upper_limit", "D_allowance"]]
        + rows,
    )
    b = label(12, 26, "Adhikari et al.  •  15 pN", 21, ink, bold=700) + label(
        920, 26, "Single phase   /   weighted RMSE 0.0371", 18, teal, "end"
    )
    for u, v, w in [(75, 805, 1200)]:
        x = lambda t: u + v * t / w
        y = lambda z: 301 - z * 238
        for i in range(5):
            z = i / 4
            b += line(u, y(z), u + v, y(z)) + label(
                u - 12, y(z) + 6, "%.2f" % z, 16, ink, "end"
            )
            b += label(x(i * 300), 325, i * 300, 16, ink, "middle")
        b += label(483, 350, "Elapsed time (s)", 17, ink, "middle")
        b += (
            '<polyline points="'
            + " ".join(f"{x(t):.2f},{y(math.exp(-k*t)):.2f}" for t in range(1201))
            + '" fill="none" stroke="'
            + teal
            + '" stroke-width="3.4"/>'
        )
        for t, z, pred, upper, err in rows:
            if upper:
                b += f'<path d="M{x(t)-6} {y(float(upper))-5}h12l-6 10Z" fill="{orange}"/>'
            else:
                b += line(
                    x(t), y(z - float(err)), x(t), y(z + float(err)), orange, 2
                ) + point(x(t), y(z), orange, 5.6)
        b += (
            label(480, 100, "●   Digitized survival fraction", 18, orange)
            + label(480, 127, "▼   Graphical upper limit", 18, orange)
            + label(480, 154, "—   Constant hazard plus sham", 18, teal)
        )
    svg("curve.svg", 362, b)
    print("PASS Adhikari Fig. 2b, 19 ordinates, 18 scores, RMSE", round(rmse, 9))


def peaks():
    effects = tab("motion", "effects")
    res = tab("motion", "resolution")
    summary = [
        [
            "batch",
            "policy",
            "n",
            "relief_pct",
            "delta_N",
            "lo95_N",
            "hi95_N",
            "time_MAE_N",
            "mesh_MAE_N",
            "upper_with_margin_N",
            "gain_pct",
        ]
    ]
    draws = []
    bounds = []
    b = label(10, 24, "A    Integrated relief (%)", 20, ink, bold=700) + label(
        488, 24, "B    Later peak difference (N)", 20, ink, bold=700
    )
    for base, lo, hi, steps in [(221, 0, 14, 4), (505, -0.6, 0.2, 4)]:
        width = 227 if base == 221 else 405
        for j in range(steps + 1):
            val = lo + (hi - lo) * j / steps
            x = base + width * j / steps
            b += line(
                x,
                56,
                x,
                260,
                ink if abs(val) < 0.001 else "#d4dfe2",
                1.6 if abs(val) < 0.001 else 1,
            )
            b += label(
                x, 282, f"{val:.1f}" if abs(val) > 0.001 else "0", 16, ink, "middle"
            )
    for idx, batch in enumerate(["main", "check"]):
        runs = select(tab("motion", "runs_" + batch), case="ref", test="base")
        pairs = select(tab("motion", "pairs_" + batch), case="ref", test="base")
        base = 96100 + idx * 100
        for j, policy in enumerate(["joint", "encoder"]):
            group = select(pairs, policy=policy)
            assert sorted(int(r["seed"]) for r in group) == list(range(base, base + 32))
            for row in group:
                seed = row["seed"]
                B, C = [
                    one(runs, seed=seed, policy=pol, arm=arm)
                    for pol, arm in [("wait", "B"), (policy, "C")]
                ]
                assert all(
                    int(q[k]) == 0 for q in (B, C) for k in ("early", "censored")
                )
                num(float(C["peak_N"]) - float(B["peak_N"]), row["delta_N"])
                num(
                    100 * (1 - float(row["fixed_Nh"]) / float(row["common_Nh"])),
                    row["relief"],
                )
                if not j:
                    draws.append(row)
                    bounds.append(float(row["bound_pct"]))
            effect = one(effects, batch=batch, policy=policy, case="ref")
            m = one(res, batch=batch, policy=policy)
            mean = lambda key: statistics.fmean(float(r[key]) for r in group)
            for key in [
                "delta_N",
                "relief",
                "cut_pp",
                "area_pp",
                "adjusted_N",
                "vehicle_N",
            ]:
                num(mean(key), effect[key])
            num(100 * (1 - mean("C_N") / mean("B_N")), effect["gain"])
            margin = 0.001 + float(m["time_mae_N"]) + float(m["mesh_mae_N"])
            num(margin, m["normal_N"])
            num(float(effect["delta_N_hi"]) + margin, m["upper_N"])
            summary.append(
                [
                    batch,
                    policy,
                    32,
                    mean("relief"),
                    mean("delta_N"),
                    effect["delta_N_lo"],
                    effect["delta_N_hi"],
                    m["time_mae_N"],
                    m["mesh_mae_N"],
                    m["upper_N"],
                    effect["gain"],
                ]
            )
            y = 78 + idx * 47 + j * 109
            c = [teal, orange][idx]
            b += label(
                12, y + 5, ["Full state", "Encoder"][j], 17, ink, bold=700
            ) + label(207, y + 5, ["Main", "Reserve"][idx], 16, c, "end")
            for key, baseX, offset, scale in [
                ("relief", 221, 0, 227 / 14),
                ("delta_N", 505, 0.6, 405 / 0.8),
            ]:
                X = lambda val: round(baseX + (val + offset) * scale, 3)
                left = float(effect[key + "_lo"])
                right = float(effect[key + "_hi"])
                if offset:
                    b += line(X(left - margin), y, X(right + margin), y, "#bdcbd2", 14)
                b += line(X(left), y, X(right), y, c, 4) + point(X(mean(key)), y, c, 7)
                if not offset:
                    b += label(241, y + 5, f"{mean(key):.2f}", 16, c)
    b += (
        line(10, 307, 45, 307, teal, 4)
        + label(55, 313, "Paired 95% interval", 16)
        + line(309, 307, 344, 307, "#bdcbd2", 13)
        + label(355, 313, "Interval plus numerical margin", 16)
        + label(920, 313, "Negative favors motion", 16, ink, "end")
    )
    svg("motion.svg", 329, b)
    write("motion.csv", summary)
    assert len(draws) == 64 and all(
        float(d["relief"]) > 0 and float(d["cut_pp"]) > 0 for d in draws
    )
    assert sum(float(d["delta_N"]) > 0 for d in draws) == 20
    assert sum(float(d["area_pp"]) > 0 for d in draws) == 12
    assert sum(float(d["area_pp"]) < 0 < float(d["delta_N"]) for d in draws) == 4
    assert max(draws, key=lambda d: float(d["delta_N"]))["seed"] == "96217"
    assert 34.78 < max(bounds) < 34.79
    print(
        "PASS matched arms, 64 full-state and 64 encoder pairs, 20 contrary peaks, upper bound",
        max(bounds),
    )
    return draws


def viewer(draws):
    base = R / "playback/v1.0.0"
    case = json.loads((base / "cases.json").read_text())
    run = json.loads((base / "browser.json").read_text())
    html = (R.parent / "docs/viewer/index.html").read_bytes()
    assert run["cases"] == 52 and run["sha256"] == sha(html)
    assert (base / "verification.md").stat().st_size > 1000
    payload = json.loads(
        html.split(b'id="archive" type="application/json">')[1].split(b"</script>")[0]
    )
    assert set(payload) == set(case["cases"])

    def decode(k):
        data = gzip.decompress(base64.b64decode(payload[k]))
        assert sha(data) == case["cases"][k]["sha256_json"]
        return data

    for k in payload:
        decode(k)
    arms = json.loads(decode("ref96100"))["arms"]
    motion = read("motion", "results/motions_main.csv.gz")
    pulls = read("motion", "results/pulls_main.csv.gz")
    site = json.loads(decode("anatomy"))["sites"][7]
    r = site[:3]
    axis = site[3:6]
    L = site[6]
    j = int(site[8])
    assert j == 18
    example = [
        [
            "id",
            "seconds",
            "stage",
            "activity_s",
            "active_h",
            "site8_strain",
            "patch18_cut",
            "axial_N",
            "peak_N",
            "loss_id",
        ]
    ]
    for a in arms[:3]:
        key = dict(
            case="ref", test="base", seed=96100, policy=a["pol"], arm=a["letter"]
        )
        frames = a["frames"]
        (f,) = [u for u in frames if u[0] == 28802]
        stamp = f[5] // 2 * 300
        assert stamp == 28800 and f[3] == 12
        rec = one(motion, tick_s=stamp, **key)
        num(rec["post_Fz"], f[2])
        q = f[6]
        w = q[3:]
        theta = math.hypot(*w)
        cross = lambda a, b: [
            a[k - 2] * b[k - 1] - a[k - 1] * b[k - 2] for k in range(3)
        ]
        v = cross(w, r)
        u = cross(w, v)
        d = [
            q[i]
            + (
                math.sin(theta) / theta * v[i] + (1 - math.cos(theta)) / theta**2 * u[i]
                if theta
                else 0
            )
            - L * axis[i]
            for i in range(3)
        ]
        strain = math.hypot(*d) / L - 1 + site[9]
        patch = a["fields"][f[5]][j]
        num(patch[4], 8 * (1 - 2 ** (-stamp / 28800)) / math.log(2))
        p = select(pulls, **key)
        num(max(float(y["force_N"]) for y in p if y["stage"] == "6"), a["peak"])
        example.append(
            [
                a["id"],
                f[0],
                "post",
                stamp,
                patch[4],
                strain,
                patch[2],
                f[2],
                a["peak"],
                "",
            ]
        )
        if a["pol"] == "joint":
            num(strain, 0.00037950247835)
            num(patch[2], 0.2498670532)
            num(a["peak"] - arms[0]["peak"], one(draws, seed=96100)["delta_N"])
            loss = next(i for i, u in enumerate(frames) if u[3] == 7)
            before, after = frames[loss - 1 : loss + 1]
            assert before[:2] == after[:2] and after[4] == 34 and before[3] == 6
            jump = [q for q in p if abs(float(q["second"]) - after[0]) < 1e-8]
            assert len(jump) == 2
            for fr, row in zip([before, after], jump):
                num(row["force_N"], fr[2])
                num(row["z_mm"], fr[1])
                num(row["loss_id"], fr[4])
                example.append(
                    [
                        a["id"],
                        fr[0],
                        {6: "before", 7: "after"}[fr[3]],
                        "",
                        "",
                        "",
                        "",
                        fr[2],
                        a["peak"],
                        fr[4],
                    ]
                )
            b = json.loads(decode("access96100"))["arms"][1]
            num(b["peak"], a["peak"])
            bp = b["fields"][f[5]][j]
            num(bp[2], patch[2])
            num(bp[3], patch[3])
            num(bp[4], 5.7500965151)
    write("example.csv", example)
    print(
        "PASS 34 payloads, recorded 52-view audit, site 8 at 28802 s, activity 28800 s, equal-time loss 34"
    )


def scatter(draws):
    b = label(10, 24, "Peak difference (N)", 19, ink, bold=700)
    b += (
        point(655, 17, teal, 7)
        + label(671, 24, "Main", 17)
        + point(769, 17, orange, 7)
        + label(785, 24, "Reserve", 17)
    )
    x = lambda v: 396 + v * 31
    y = lambda v: 216 - v * 100
    for i in (-10, -5, 0, 5):
        b += line(x(i), 46, x(i), 400, ink if i == 0 else "#c9d9db", 1.3) + label(
            x(i), 425, i, 16, ink, "middle"
        )
    for i in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5):
        b += line(76, y(i), 635, y(i), ink if i == 0 else "#c9d9db", 1.3) + label(
            61, y(i) + 6, f"{i:.1f}", 16, ink, "end"
        )
    for r in draws:
        u = x(float(r["area_pp"]))
        v = y(float(r["delta_N"]))
        b += point(u, v, teal if int(r["seed"]) < 96200 else orange, 6.6)
        if r["seed"] in ("96113", "96217"):
            b += label(u + 14, v + 4, r["seed"], 17, ink, bold=700)
    for i, (n, desc) in enumerate(
        [
            (64, "more cuts"),
            (20, "higher peaks"),
            (12, "more area"),
            (4, "less area yet higher peak"),
        ]
    ):
        b += label(670, 90 + 81 * i, n, 32, teal, bold=700) + label(
            670, 113 + 81 * i, desc, 17, ink
        )
    b += label(
        357, 453, "Change in connected area (percentage points)", 17, ink, "middle"
    )
    svg("discordance.svg", 470, b)


def run():
    published()
    draws = peaks()
    scatter(draws)
    viewer(draws)
    for file in out.iterdir():
        if (
            file.name
            in (
                "example.csv",
                "motion.csv",
                "curve.csv",
                "motion.svg",
                "curve.svg",
                "discordance.svg",
            )
            and out != D / "example"
        ):
            assert file.read_bytes() == (D / "example" / file.name).read_bytes(), file
    print(
        "PASS deterministic review products in %.3f s" % (time.perf_counter() - start)
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2, "Pass an empty output directory"
    out = Path(sys.argv[1])
    assert out.resolve() != (D / "example").resolve()
    out.mkdir(exist_ok=True, parents=True)
    assert not any(out.iterdir()), "Select an empty output directory"
    run()
