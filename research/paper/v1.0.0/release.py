"""Package a committed tree and a smaller offline review subset.

Run in a Git checkout. Refuse dirty tracked changes. No network is used.
"""

import csv, hashlib, io, subprocess, sys, zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[3]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=root)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def small(p):
    if p in (
        "docs/viewer/index.html",
        "research/task-11-handoff.md",
        "research/study-protocol-v1.0.0.md",
    ):
        return True
    stage, sep, name = p.removeprefix("research/").partition("/v1.0.0/")
    if not sep:
        return False
    if stage == "paper":
        return True
    if stage == "playback":
        return name in [
            "browser.json",
            "cases.json",
            "verification.md",
            "verify.mjs",
            "verify.py",
            "preview.png",
            "package.json",
            "package-lock.json",
        ]
    if stage == "motion":
        return name in [
            "results/" + f
            for f in [
                "motions_main.csv.gz",
                "pulls_main.csv.gz",
                "pairs_main.csv",
                "pairs_check.csv",
                "runs_main.csv",
                "runs_check.csv",
                "effects.csv",
                "resolution.csv",
            ]
        ] or name in ["methods.md", "data.md"]
    return name in {
        "evidence": [
            "source-ledger.csv",
            "data-dictionary.md",
            "digitization/molecular-timecourses.csv",
            "digitization/molecular-axis-calibrations.csv",
        ],
        "cleavage-rules": [
            "results/molecular-predictions.csv",
            "results/molecular-parameters.csv",
            "molecular-notes.md",
        ],
        "biology": [
            "results/history_checks.csv",
            "results/evidence.csv",
            "results/dental.csv",
            "claims.md",
        ],
        "conditioning": ["protocol.md"],
        "independent-checks": ["ledger.csv"],
        "anatomy": ["provenance.csv", "README.md", "meshes/frame.json"],
    }.get(stage, [])


def role(p):
    if p == "docs/viewer/index.html":
        return "offline viewer with embedded data and licenses"
    if p.startswith(("docs/", "research/background/", "research/manuscript.md")):
        return "background or synthetic prototype"
    if p.endswith((".py", ".js", ".mjs", ".sh", ".css", ".html")):
        return "code"
    if p.endswith((".pdf", ".svg", ".png")):
        return "paper or figure"
    if p.endswith(".md"):
        return "documentation"
    if p.endswith((".txt", "package.json", "package-lock.json")):
        return "environment or dependency record"
    if "/evidence/" in p or p.endswith(("evidence.csv", "ledger.csv")):
        return "evidence, source and reading records"
    if "/anatomy/" in p:
        return "geometry and provenance"
    if "/results/" in p or "/example/" in p:
        return "derived output"
    return "input or supporting record"


def pack(dest, mini, rev, entries):
    kind = "review" if mini else "study"
    path = dest / ("PDL-" + kind + "-v1.0.0.zip")
    rows = []
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:

        def add(p, b, mode=0o100644):
            info = zipfile.ZipInfo(p)
            info.create_system = 3
            info.external_attr = mode << 16
            z.writestr(info, b, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)

        for p, mode, blob in entries:
            if mini and not small(p):
                continue
            data = (root / p).read_bytes()
            assert (
                hashlib.sha1(
                    b"blob " + str(len(data)).encode() + b"\0" + data
                ).hexdigest()
                == blob
            ), p
            add(p, data, int(mode, 8))
            rows.append([p, role(p), len(data), sha(data), blob, rev])
        f = io.StringIO()
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["path", "role", "bytes", "sha256", "git_blob", "release_revision"])
        w.writerows(rows)
        manifest = f.getvalue().encode()
        add("manifest.csv", manifest)
        if not mini:
            (dest / "manifest.csv").write_bytes(manifest)
        intro = f"""PDL {kind} 1.0.0   |   Git {rev}

Read research/paper/v1.0.0/manuscript.pdf and research/task-11-handoff.md.
Open docs/viewer/index.html in a WebGL 2 browser. No installation required.
Run these commands from this extracted directory on Linux.

sha256sum -c SHA256SUMS
python3.12 -I -B research/paper/v1.0.0/review.py ../fresh-output

Use an empty output directory. See research/paper/v1.0.0/README.md for
terms, full rebuild commands and provenance. The review ZIP only supports
the small audit. Use the study ZIP for other tasks and internal links.
"""
        add("START.txt", intro.encode())
        checks = (
            "".join(f"{r[3]}  {r[0]}\n" for r in rows)
            + f"{sha(manifest)}  manifest.csv\n{sha(intro.encode())}  START.txt\n"
        )
        add("SHA256SUMS", checks.encode())
    print(path, len(rows), "tracked files", path.stat().st_size, "bytes", flush=True)
    return path


if __name__ == "__main__":
    assert __debug__ and len(sys.argv) == 2
    dest = Path(sys.argv[1]).resolve()
    assert not dest.is_relative_to(root)
    dest.mkdir(parents=True, exist_ok=True)
    rev = git("rev-parse", "HEAD").decode().strip()
    assert not git("status", "--porcelain", "-uno"), "Commit all tracked changes first"
    entries = []
    for e in git("ls-tree", "-rz", rev).decode().split("\0"):
        if not e:
            continue
        desc, p = e.split("\t", 1)
        mode, typ, blob = desc.split()
        assert typ == "blob" and mode in ("100644", "100755")
        entries.append((p, mode, blob))
    archives = [pack(dest, mini, rev, entries) for mini in (True, False)]
    (dest / "SHA256SUMS").write_text(
        "".join(
            f"{sha(p.read_bytes())}  {p.name}\n"
            for p in archives + [dest / "manifest.csv"]
        )
    )
