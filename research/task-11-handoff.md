# Task 11 · Computational paper and reproducible release

[Illustrated paper](paper/v1.0.0/manuscript.pdf) · [Editable text](paper/v1.0.0/paper.md) · [Full reproduction and terms](paper/v1.0.0/README.md) · [Claim audit](paper/v1.0.0/claim-audit.csv) · [Trace by page and figure](paper/v1.0.0/trace.csv) · [Supplementary Table S](paper/v1.0.0/table-S.csv) · [Offline viewer](../docs/viewer/index.html)

## Bottom line

Moving a tooth changes which fibers pull hardest. In this single, guided incisor model, no allowed rigid pose could shorten every initially loaded attachment together. A separate bound on time-integrated tension excludes both ideal benchmarks under the reference assumptions. The best searched family lowered integrated tension by about 11%. Even with more simulated cleavage, the later peak rose in 20 of 64 full-state comparisons. There is no reliable added peak benefit or special timing advantage in these tests.

[Tohar et al., Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) supports a lower mean force after parent ColG than buffer in excised pig roots. The visible mean change was −36.72 N with a graphical range of −38.87 to −34.57 N. Treat the 46 visible pairs and the reported 44 as unresolved. Missing jaw IDs preclude donor intervals. Neither those forces nor the different variant comparison identify strain-dependent cleavage in native human PDL.

## What the tables mean

| Question | Where to check | Interpretation |
|---|---|---|
| Is stretch protective? | pp. 3–9, 19, claims F01–07 and F14 | Direction depends on assay. All 18 evidence records were previously inspected or ineligible for fresh dental scoring. The protective and matched access simulations have identical cuts and forces across 14 archived checks. |
| Does retreat help? | pp. 10–12, Tables 2–4 | All 919 taut survivors in the confirmed short benchmark unloaded, yet the later peak rose 4.035 mN. A vehicle also rose. In 26 equal-travel pairs triggering versus replay changed peak by +0.016 mN [−0.002, +0.036]. In the repeat soak the correction effect was −0.178 mN against a 1.036 mN margin. Early releases never count as zero peaks. |
| What motivated the extension? | pp. 13–15, Table 5 | The initial 64-pair stress-free versus loaded contrast was −2.187 N with enzyme and +0.304 N in vehicle. Changing the start changes the pull. Uniform temporary offset removal from a common start was a separate counterfactual. Fifty percent relief first cleared the assumed 5% peak test, or 75% under the strict numerical rule. |
| Can motion supply that relief? | pp. 14–18, Figs. 2–3 and Tables 6–7 | On common survivors, the largest base upper bound was 34.78043%, with tested refinements below 35.20%. This discrete bound assumes the stated motion box, persistent offsets, passive histories, rate cap and no mechanical rupture. It cannot bound peak force. The full-state search was local. |
| What remains reliable? | pp. 16–21 and F08–F15 | Full-state mean relief 10.80 / 10.75%, fixed encoder 9.66 / 9.83% in main / reserved batches of 32. Mean full-state peak changes −0.283 / −0.224 N. The two reserved upper limits after numerical allowance are +0.048 N and +0.029 N. Vehicle memory, reversed holds, rapid decay, altered support coupling and opposite kinetics limit interpretation. |

Read pp. 22–23 for primary references, 24–25 for counterchecks and 26–42 for the indexed 16 original plates. [The 9F register](biology/v1.0.0/claims.md) and [9C evidence audit](independent-checks/v1.0.0/evidence.md) remain unchanged. The 9F matched-eight rows reuse the first eight draws per batch. The selected extremes never enter as additional draws.

## Review the archived example

Use [the case index](playback/v1.0.0/cases.json), [browser report](playback/v1.0.0/verification.md), [worked CSV](paper/v1.0.0/example/example.csv) and Table 9. At `ref/base/96100` step to 28,802 s. Site 8 strain is 0.73729%, 0.03795% and −0.05051% for passive B, joint C and encoder C. The last activity sample was at 28,800 s. For joint C, patch 18 had 5.77078 active h under protection or 5.75010 under access alone with the same 24.9867% cleaved. These are local results. At shutoff the joint arm had 29.979% cleaved and 89.023% connected overall. The reduced peak was 10.801925 N versus 10.827870 N passive. At 57,603.8713311 s attachment 34 failed and force fell 8.638166 → 8.280140 N at equal time and displacement. Step rather than interpolate. `ref/base/96217` was selected for the largest adverse change, +1.227 N. The 5.8 s spatial snapshot and the 6.8 s guided example are different runs.

## Clean offline test

Both archives include the paper and viewer. Use the smaller review ZIP for this test. Run from the directory containing the ZIP with CPython 3.12 and Linux utilities. No pip packages or remote services are used.

```bash
D=$(mktemp -d)
python3.12 -m venv --without-pip "$D/env"
unzip -q PDL-review-v1.0.0.zip -d "$D/review"
cd "$D/review"
sha256sum -c SHA256SUMS
time env -i PATH=/usr/bin:/bin "$D/env/bin/python" -I -B research/paper/v1.0.0/review.py "$D/out"
diff -qr "$D/out" research/paper/v1.0.0/example
```

**Passed.** Test extraction at c94a736 took 1.503 s wall time for the Python command. All six outputs matched. The [published curve](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2) was reconstructed from the calibrated D readings, 19 ordinates and 18 scored, time-weighted RMSE 0.037104097 in survival fraction. The script verified both 64-pair policy series, the numerical bounds, opposite-direction counts, 34 embedded payloads, the stored 52-view check and the ordered loss. It rebuilt all three SVG figures. The article audit in the extracted study ZIP passed and its regenerated files preserved all digests. The final ZIPs also include the handoff and index updates.

## Independent checkout and extended checks

Cloud Linux x86-64 kernel 6.18.64, AMD EPYC 9V74, quota two CPUs and 8 GiB RAM. CPython 3.12.14, [versions](paper/v1.0.0/verified-environment.txt), Node 24.22.3, npm 11.19.1 and [locked packages](playback/v1.0.0/package-lock.json). The original task-specific hardware and timings remain in each stage report. No physical laptop was accessible.

From a clean source tree at `a531274bd512fd4bc54a5ed8f8c775e550c92da9` the following rebuilt the viewer and exercised a real browser using local data. npm used an already populated cache. On a new machine use `npm ci` during setup.

```bash
python3.12 -m venv ../recheck-env
source ../recheck-env/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 MPLBACKEND=Agg
cd research/playback/v1.0.0
npm ci --offline
time (python -B capture.py && python -B export.py && npm run build && npm test)
```

**Passed in 75.327 s.** All 52 views and 1,728 sampled poses, strain and force comparisons, paired peaks, activity tie, event/no-action histories, FE snapshots and ordered jumps passed. The 14,773,737-byte HTML matched SHA-256 `21d1c3667af8c78c20215c9a308cf2a215bad9f0883506e8e510ca8e6aa7ecd7`. [Repeat measurements](paper/v1.0.0/browser-repeat.json) used Chromium 156.0.8078.79, 1366 × 768 and ANGLE SwiftShader software rendering. Ready at 1,367 ms, first screenshot at 1,501 ms and mean step callback 63.3 ms across 20 steps. These are Cloud timings. No laptop or sustained hardware frame-rate claim follows.

The archived check scripts also passed in that environment. Run from the research directory with the same exports.

```bash
(cd evidence/v1.0.0 && python -B validate.py)
(cd intact/v1.0.0 && python -B checks.py)
for stage in cleavage-rules load-sharing coupling motor sign-map conditioning independent-checks relaxation motion biology
do
  (cd "$stage/v1.0.0" && python -B verify.py) || exit 1
done
```

For a stronger reproduction, from the research directory of a **second extracted study ZIP** with the same numerical environment run the following. These commands overwrite derived results in that copy.

```bash
set -e
(cd cleavage-rules/v1.0.0 && python -B run.py && python -B verify.py)
(cd motion/v1.0.0 && python -B analysis.py && python -B verify.py)
(cd biology/v1.0.0 && for p in evidence compare local figure verify; do python -B "$p.py"; done)
(cd paper/v1.0.0 && python -B audit.py && python -I -B review.py "$(mktemp -d)")
```

The extended run took 50.171 s. The assay refits, paired resampling, six re-simulated motion paths including work and peak checks, 5,712 assignments, 1,512 comparisons, 97,286 pull samples, 92 mechanism rows and 624 regional records passed. The only byte mismatch was the older Task 3 PDF with FontTools 4.69.1. Its extracted text and 180 dpi rendering were identical. Using `python -m pip install --no-deps --target /tmp/pdl-fonts fonttools==4.61.1` and rerendering from `cleavage-rules/v1.0.0` with `PYTHONPATH=/tmp/pdl-fonts python -B figure.py --output-dir results` restored the exact original hash. Every file in that extraction then passed `sha256sum -c SHA256SUMS`. The full [rebuild instructions](paper/v1.0.0/README.md) include the additional pin.

## Boundaries and next decisions

* **Numerically reproduced.** Archived comparisons, selected independent reruns, viewer and paper graphics. The release preserves archived meshes and simulations. We did not regenerate the original source geometry or rerun every grid and optimizer from scratch for Task 11.
* **Empirical checks failed.** The fitted mechanics missed both the high-rate human slopes and late swine creep. The finite proof and numerical reproducibility cannot establish a calibrated clinical force, a native mechanism or a benefit in multi-rooted teeth.
* **Most informative missing evidence.** Resolve early type I cleavage, local active parent ColG, accessible substrate and measured strain in the same donor-matched native PDL with vehicle and independent mechanical integrity readouts. Force alone cannot distinguish lower intrinsic cleavage from reduced access. A separate matched motor versus passive and equal-travel replay test would still be needed.
* **Release status.** This completes the computational roadmap. No extra numbered analysis is needed to report a conditional result. Authorship, disclosures and a license for original work remain with the contributors. The [reuse notes](paper/v1.0.0/README.md#attribution-and-reuse) preserve third-party terms. No clinical recommendation follows.
