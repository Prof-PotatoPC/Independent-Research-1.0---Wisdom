"""Reconcile claim register, reference IDs, archived tables and manuscript."""

import csv, re, statistics, json, hashlib
from pathlib import Path

D = Path(__file__).resolve().parent
R = D.parents[1]
INPUT = "a531274bd512fd4bc54a5ed8f8c775e550c92da9"
REVIEW = "001c05bf47db3f88b39883970a824d202608a8fd"


def resolve(tok, code=False):
    if ":" not in tok:
        return R / tok
    t, n = tok.lstrip("@").split(":")
    return (
        R
        / t
        / "v1.0.0"
        / (n if tok.startswith("@") else n + ".py" if code else "results/" + n + ".csv")
    )


def paths(s, code=False):
    result = []
    for tok in s.split():
        p = resolve(tok, code)
        assert p.is_file(), p
        result.append(str(p.relative_to(R.parent)))
    return " | ".join(result)


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if p.suffix == ".tsv" else ","))


def dump(filename, rows):
    with (D / filename).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def tab(n):
    return read(resolve(n))


def tsv(name):
    with (D / name).open() as f:
        return list(csv.reader(f, delimiter="\t"))


def pick(rows, **keys):
    (row,) = [a for a in rows if all(a[k] == v for k, v in keys.items())]
    return row


refs = tsv("references.tsv")
claims = read(D / "claims.tsv")
plates = read(D / "plates.tsv")
pages = (D / "paper.md").read_text().split("\n---\n")


def reconcile():
    assert __debug__
    ev = tab("biology:evidence")
    prior = tab("@independent-checks:ledger.csv")
    assert len(ev) == len(prior) == 18 and len({r["family"] for r in ev}) == 16
    for r, p, b in zip(ev, prior, refs[:18], strict=True):
        assert all(r[k] == p[k] for k in p)
        assert r["source_id"] == b[0] and r["primary_url"] == b[-1]
        assert (
            r["fresh_target_score"] == r["blind_for_9F"] == "no"
            and float(r["direct_target_weight"]) == 0
        )
    reg = {
        a[0]: a[1:]
        for a in (
            [s.strip() for s in l.strip("|").split("|")]
            for l in resolve("@biology:claims.md").read_text().splitlines()
            if re.match(r"^\| F\d\d ", l)
        )
    }
    assert list(reg) == [r["id"] for r in claims] == [f"F{i:02d}" for i in range(1, 16)]
    audit = []
    for c in claims:
        title, evidence, bound = reg[c["id"]]
        indices = (
            []
            if c["source_numbers"] == "none"
            else [int(a) - 1 for a in c["source_numbers"].split()]
        )
        assert all(0 <= i < len(ev) for i in indices)
        audit.append(
            dict(
                id=c["id"],
                register=title,
                assessment=c["assessment"],
                comparison_pages=c["pages"],
                context_sources=" | ".join(ev[i]["source_id"] for i in indices),
                direct_target_weight=0,
                original_evidence=evidence,
                limits=bound,
                test=c["test_that_could_change_it"],
                tables=paths(c["data"]),
                code=paths(c["code"], True),
                source_revision=INPUT,
            )
        )
    dump("claim-audit.csv", audit)
    assert len(plates) == 16 and set(q["file"] for q in plates) == {
        str(p.relative_to(R))
        for p in R.rglob("*.png")
        if "node_modules" not in p.parts and ".cache" not in p.parts
    }
    tr = []

    def add(name, title, data, code):
        tr.append(
            dict(
                item=name,
                scope=title,
                inputs=paths(data),
                code=paths(code, True),
                input_revision=INPUT,
                review_revision=REVIEW if "paper:review" in code else "",
            )
        )

    for row in tsv("sources.tsv"):
        add(*row)
    assert len(tr) == len(pages) == 21
    for i, p in enumerate(plates, 1):
        add("S%02d" % i, p["title"], p["file"] + " " + p["data"], p["code"])
    add("Table S", "All original 9F intervals", "biology:contrasts", "biology:compare")
    dump("trace.csv", tr)
    dental = tab("independent-checks:pig_check")
    r = pick(tab("biology:dental"), source="TOHAR2022", omitted_panel="none")
    assert len(dental) == int(r["n"]) == 46
    for k, v in zip(["PBS", "ColG"], ["control_N", "treated_N"]):
        val = statistics.mean(float(a[k]) for a in dental)
        assert abs(val - float(r[v])) < 1e-7 and f"{val:.2f}" in pages[6]
    assert [
        sum(float(a[k]) > 20 for a in dental)
        for k in ["mean_pct", "low_pct", "high_pct"]
    ] == [18, 17, 19]
    assert sum(float(a["low_pct"]) <= 0 for a in dental) == 1
    hist = tab("biology:history_checks")
    assert len(hist) == 14 and all(float(r["max_abs_change"]) == 0 for r in hist)
    assert max(float(r["max_activity_gap_h"] or 0) for r in hist) > 4
    s = tab("biology:contrasts")
    assert len(s) == 92
    (D / "table-S.csv").write_bytes(resolve("biology:contrasts").read_bytes())
    for batch in ["main", "check"]:
        for level in ["50", "75", "100"]:
            a = pick(
                tab("relaxation:curves"),
                case="protect-20-16",
                batch=batch,
                r=str(int(level) / 100).removesuffix(".0"),
            )
            b = pick(s, case="ref", batch=batch, policy="ideal" + level, task="9D")
            assert abs(float(a["gain_pct"]) - float(b["gain_pct"])) < 1e-6
            for k, places in [
                ("gain_pct", 2),
                ("lo95", 2),
                ("hi95", 2),
                ("time_mae_N", 6),
                ("mesh_mae_N", 4),
            ]:
                assert f"{float(a[k]):.{places}f}" in pages[12], (batch, level, k, a[k])
        for policy in ["joint", "encoder"]:
            a = pick(tab("motion:effects"), case="ref", batch=batch, policy=policy)
            b = pick(s, task="9E", case="ref", batch=batch, policy=policy)
            assert (
                a["n"] == b["n"] == "32"
                and abs(float(a["delta_N"]) - float(b["delta_N"])) < 1e-8
            )
            for k in [
                "relief",
                "relief_lo",
                "relief_hi",
                "delta_N",
                "delta_N_lo",
                "delta_N_hi",
            ]:
                assert (
                    f'{abs(float(a[k])):.{2 if "relief" in k else 3}f}' in pages[15]
                ), (policy, batch, k, a[k])
    for k in ["ref", "flat", "accel", "soft", "fast"]:
        for policy in ["joint", "encoder", "ideal100"]:
            if k == "flat" and policy == "ideal100":
                continue
            v = [
                pick(
                    s,
                    case="ref_matched8" if k == "ref" and policy != "ideal100" else k,
                    batch=b,
                    policy=policy,
                )
                for b in ["main", "check"]
            ]
            pair = " / ".join(f'{float(a["gain_pct"]):.2f}' for a in v).replace(
                "-", "−"
            )
            assert pair in pages[17], (k, policy, pair)
    br = json.loads((D / "browser-repeat.json").read_text())
    assert (
        br["cases"] == 52
        and br["sha256"]
        == hashlib.sha256(
            (R.parent / "docs/viewer/index.html").read_bytes()
        ).hexdigest()
    )
    print(
        "PASS 15 claims, 18 sources, inherited use and overlap, 16 plates, 21 pages, dental counts, Tables 5–7, 14 ties, browser digest"
    )


if __name__ == "__main__":
    reconcile()
