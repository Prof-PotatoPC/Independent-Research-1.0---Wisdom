"""Typeset the release without a network connection."""

import re, base64, sys
from html import escape
from audit import D, R, pages, plates, claims, refs, paths, reconcile

reconcile()
html = [
    '<!doctype html><html lang="en"><meta charset="utf-8"><title>Ligament strain, collagen cleavage and the force required for a later tooth pull</title><style>',
    (D / "journal.css").read_text(),
    "</style><body>",
]


def fmt(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(s))


def block(s):
    s = s.strip()
    if s.startswith("#"):
        h = len(s.split(" ")[0])
        return f"<h{h}>{fmt(s[h+1:])}</h{h}>"
    if s.startswith("!["):
        return (D / s.split("(")[1][:-1]).read_text()
    if s.startswith("|"):
        rows = []
        for j, row in enumerate(s.splitlines()):
            if j == 1:
                continue
            tag = "td" if j else "th"
            rows.append(
                "<tr>"
                + "".join(
                    f"<{tag}>{fmt(v.strip())}</{tag}>"
                    for v in row.strip("|").split("|")
                )
                + "</tr>"
            )
        return "<table>" + "".join(rows) + "</table>"
    if s.startswith(">"):
        return "<aside>" + fmt(s[2:]) + "</aside>"
    if s.startswith("*") and not s.startswith("**"):
        return (
            '<p class="caption">'
            + re.sub(r"^((?:Figure|Table) \d+\.)", r"<b>\1</b>", fmt(s[1:-1]))
            + "</p>"
        )
    return "<p>" + fmt(s) + "</p>"


num = 0


def page(body, section, style=""):
    global num
    num += 1
    html.append(
        f"""<section id="p{num}" class="{style}">
    <header><b>PDL &nbsp; / &nbsp; COMPUTATIONAL STUDY</b><span>{section}</span></header>
    <div class="area"><main>{body}</main></div>
    <footer><span>PERIODONTAL MECHANICS &nbsp; · &nbsp; RESEARCH REPORT &nbsp; / &nbsp; 1.0.0</span><strong>{num:02}</strong></footer></section>"""
    )


for j, s in enumerate(pages):
    part = (
        "Article"
        if not j
        else (
            "Study design"
            if j < 2
            else (
                "Methods"
                if j < 6
                else (
                    "Results"
                    if j < 18
                    else "Interpretation" if j < 20 else "Reproducibility"
                )
            )
        )
    )
    page(
        "".join(block(t) for t in re.split(r"\n\s*\n", s.strip()) if t.strip()),
        part,
        "first" if j == 0 else "",
    )
for lo, hi in [(0, 9), (9, 19)]:
    b = "<h1>References</h1>"
    for j in range(lo, hi):
        sid, authors, title, journal, doi, url = refs[j]
        b += f'<article><a class="ref" href="{url}">[{j+1}]</a><b>{escape(authors)}</b> {escape(title)} <em>{escape(journal)}</em>. <a href="https://doi.org/{doi}">doi.org/{doi}</a></article>'
    if lo == 0:
        b += "<aside>Numbers identify publications. Multiple papers from the same experimental series do not supply independent replications. Source IDs retain their original labels even where the journal volume year differs.</aside>"
    else:
        b += '<aside>Adaptations of [19] include remeshing, trimming, orientation and coloring. <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0</a>.</aside>'
    page(b, "Primary sources", "refs")
for lo, hi in [(0, 8), (8, 15)]:
    b = "<h1>Claim audit</h1><p>Page links lead to the comparator, units, sample and uncertainty. Source numbers indicate experimental context. None directly measures the target strain response in native PDL.</p>"
    for c in claims[lo:hi]:
        ps = " · ".join(f'<a href="#p{p}">{p}</a>' for p in c["pages"].split())
        src = c["source_numbers"]
        if src == "none":
            src = "model only"
        b += f"""<div class="claim"><b>{c["id"]}</b> &nbsp; <span>Pages {ps} &nbsp; / &nbsp; Sources {src}</span><p>{c["assessment"]} <em>{c["test_that_could_change_it"]}</em></p></div>"""
    page(b, "Evidence and counterchecks", "audit")
b = "<h1>Supplementary figures</h1><p>The plates follow the order of the study. Select a title for the original figure and its interpretation. The release includes the full resolution originals and the underlying simulation tables.</p>"
for j, p in enumerate(plates, 1):
    b += f'<a class="toc" href="#p{26+j}"><b>S{j:02}</b><span>{p["title"]}</span><b>{26+j}</b></a>'
b += "<aside><b>Supplementary Table S</b> &nbsp; The file table-S.csv contains 92 matched contrasts and baselines, including paired intervals from the mechanism comparison. Figures 1–3 and Tables 5–6 use the original analyses. Resampling the same draws again in the mechanism analysis gives slightly different interval endpoints.</aside>"
page(b, "Figure index")
for i, p in enumerate(plates, 1):
    png = base64.b64encode((R / p["file"]).read_bytes()).decode()
    b = f"""<h1>{escape(p['title'])}</h1><img src="data:image/png;base64,{png}" alt="{escape(p['title'])}"><p class="caption"><b>Figure S{i:02}.</b> {escape(p['caption'])}</p>"""
    b += (
        '<div class="trace">'
        + "".join(
            f'<p><b>{l}</b> &nbsp; {t.replace("research/","")}</p>'
            for l, t in [
                ("Figure", p["file"]),
                ("Inputs", paths(p["data"])),
                ("Code", paths(p["code"], True)),
                ("Revision", "a531274 · paths relative to the research directory"),
            ]
        )
        + "</div>"
    )
    page(b, f"Figure S{i:02} &nbsp; / &nbsp; Supplement", "plate")
html.append("</body></html>")
assert num == 42
from pathlib import Path

Path(sys.argv[1]).write_text("".join(html))
