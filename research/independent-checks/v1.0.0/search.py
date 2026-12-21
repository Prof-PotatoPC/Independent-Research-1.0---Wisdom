"""Optional live refresh. Save separately from the frozen title screen."""

from pathlib import Path
import re, urllib.request, urllib.parse, json, csv, time, sys

here = Path(__file__).resolve().parent
q = dict(
    re.findall(
        r"\| (P\d) \| `([^`]+)`", (here.parents[1] / "evidence/v1.0.0/search-log.md").read_text()
    )
)
del q["P4"]  # P6 exact rather than the retreatment prefix
q.update(
    P8='"periodontal ligament"[Title/Abstract] AND (prestress*[Title/Abstract] OR prestrain*[Title/Abstract] OR "residual strain"[Title/Abstract] OR "residual stress"[Title/Abstract] OR "initial tension"[Title/Abstract])',
    P9='(ColG[Title/Abstract] OR "collagenase G"[Title/Abstract]) AND (tooth[Title/Abstract] OR dental[Title/Abstract] OR ligament[Title/Abstract])',
    P10='"tooth extraction"[Title/Abstract] AND (intermittent[Title/Abstract] OR oscillation[Title/Abstract] OR "force relaxation"[Title/Abstract]) AND (force[Title/Abstract] OR mechanical[Title/Abstract])',
)
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
seen = {}
with (out / "queries.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "Europe PMC", "hits", "returned"])
    for k, s in q.items():
        s = re.sub(r'("[^"]+"|[\w*-]+)\[Title/Abstract\]', r"TITLE_ABS:\1", s)
        url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            dict(query=s, format="json", pageSize=150)
        )
        for it in range(3):
            try:
                j = json.load(urllib.request.urlopen(url, timeout=25))
                break
            except Exception as e:
                print(e)
                time.sleep(1)
        else:
            raise ValueError(k)
        papers = j["resultList"].get("result", [])
        print(k, j["hitCount"], len(papers), flush=True)
        w.writerow([k, s, j["hitCount"], len(papers)])
        for x in papers:
            key = x["source"] + "/" + x["id"]
            if key not in seen:
                seen[key] = [key, x.get("doi", ""), x.get("title", ""), []]
            seen[key][-1].append(k)
        time.sleep(0.45)
with (out / "hits.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "doi", "title", "queries"])
    for key, doi, t, ks in seen.values():
        w.writerow([key, doi, t, " ".join(ks)])
