# Computational study · 1.0.0

[Read the illustrated paper](manuscript.pdf) · [Editable body](paper.md) · [Final handoff](../../task-11-handoff.md) · [Study index](../../README.md) · [PDL Atlas](../../../docs/viewer/index.html)

The paper includes three reconstructed figures, nine tables, 19 primary references, an audit of all 15 final claims and 16 original figure plates. The source body ends at page 21. The bibliography, claim appendix, index and plates are assembled from the four TSV files. Table S is a separate machine-readable supplement. There are no new tissue measurements.

## Small offline reproduction

Extract either ZIP into an empty directory. From its root on Linux with CPython 3.12 run the following. Use an empty output location.

```bash
sha256sum -c SHA256SUMS
python3.12 -I -B research/paper/v1.0.0/review.py ../fresh-output
diff -qr ../fresh-output research/paper/v1.0.0/example
```

No libraries, network, Git checkout or running server are needed. Open `docs/viewer/index.html` locally with WebGL 2 and gzip support. The smaller review ZIP contains the paper, viewer, measurements, summaries and paths needed for this review. Cross-references to other stages and the full analysis and typesetting scripts require the study ZIP.

| Output in [example](example/) | Inputs and checks |
|---|---|
| curve.csv and curve.svg, Fig. 1 | Reproject 19 readings using the original calibration for [Adhikari et al., Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2). Recalculate the constant-law prediction using the archived fit and sham. Score 18 post-baseline ordinates in survival fraction with graphical censoring. No new image digitization or fitting in this step. |
| motion.csv and motion.svg, Fig. 2 | Match the original B and C assignments by batch, reference, base resolution and seed. Recompute peak changes, weighted tension ratios, adjustment means, gains and numerical allowances. The small script reads the archived bootstrap quantiles. Run motion/analysis.py to resample. |
| discordance.svg, Fig. 3 | All 64 combined pairs. Inspect individual cuts, connected area in percentage points and peak differences in N. Confirm the outcome-selected maximum, seed 96217. |
| example.csv, Table 9 | Check HTML and all embedded payload hashes, the recorded browser report and sample times. Recalculate site 8 strain, compare the sampled and subsequent axial responses, and check both sides of loss 34 against the original pull. |

Every output must match the supplied reference bytes. Small numerical joins generally allow 10⁻⁸ in the column's native units. See [review.py](review.py) for individual tolerances. The [browser test](../../playback/v1.0.0/verification.md) separately checks the interface and sensor exports. The original HTML is the authority for a byte match. Fresh timings, platform math, archive metadata, font versions, PDF timestamps or solver ties can differ on rebuild.

## Data and code manifest

Each archive root contains `manifest.csv` with every source-controlled file's path, role, bytes, SHA-256, Git blob and release revision. `SHA256SUMS` covers the payload, manifest and quick start. The external checksums cover the two ZIPs and the full standalone manifest. The packaging indexes exclude themselves from their own digests. No source is fetched during packaging.

* [trace.csv](trace.csv) identifies input tables and calculations by manuscript page, plate or Table S. The study inputs are frozen at `a531274bd512fd4bc54a5ed8f8c775e550c92da9`. The figure reconstruction and examples are at `001c05bf47db3f88b39883970a824d202608a8fd`. The rendered manuscript and audit are at `c94a736119addd53eeb2f3b73c593dad7d8f1201`. The manifest identifies the containing release revision.
* [claim-audit.csv](claim-audit.csv) retains the original claim, cited evidence, limits, pages for the quantitative comparison, contextual source IDs and countercheck. Source numbers in [claims.tsv](claims.tsv) index [references.tsv](references.tsv), in evidence-table order followed by the geometry. Experimental context never adds a direct native strain-law score. [audit.py](audit.py) checks joins, preserved inspection status, counts, selected numerical entries, all path references and all 14 history identities. Assessments and cross-study mappings were reviewed manually. A passing join does not establish a mechanism.
* [table-S.csv](table-S.csv) reproduces [all 92 contrasts and baselines](../../biology/v1.0.0/results/contrasts.csv). N means newtons in force column suffixes, n counts paired draws, pct means percent and pp means percentage points. Low and high columns are pointwise sampling limits. The 9F resampling seed 90513 differs from 9D 9509 and 9E 91005. The same point estimates can therefore have slightly different bounds. Tables 5–6 retain the original 9D and 9E intervals and numerical errors. Table 7 uses matched 9F subsets.
* All data paths retain the original layout. Use the [evidence dictionary](../../evidence/v1.0.0/data-dictionary.md), [9C ledger](../../independent-checks/v1.0.0/ledger.csv), [9F evidence](../../biology/v1.0.0/results/evidence.csv), [motion schema](../../motion/v1.0.0/data.md) and [case manifest](../../playback/v1.0.0/cases.json). N h is a tension integral. N mm is torque, or mJ for work. Lengths are mm unless labeled µm. Angles are rad unless labeled otherwise. Exposure clocks are s, with effective dose in active h. Strain and survival are dimensionless, shown as fractions or percent. Missing pulls remain undefined.

### Parameters and randomization

M = measured or source-reported, D = digitized, E = transferred estimate, A = assumption. Numerical outputs are derived. See the input ledgers for each preparation, unit and reading or transfer limit. Unidentified uncertainty has no imputed distribution.

| Stage | Input identity and design |
|---|---|
| 1–4 | [Protocol](../../study-protocol-v1.0.0.md), [source ledger](../../evidence/v1.0.0/source-ledger.csv), [fitted curves](../../cleavage-rules/v1.0.0/results/) and [spring benchmarks](../../load-sharing/v1.0.0/benchmarks.md). Observations M/D, extrapolated shape E, observation and actuator assumptions A. |
| 5 | [Provenance](../../anatomy/v1.0.0/provenance.csv) and [frame](../../anatomy/v1.0.0/meshes/frame.json). D31 and L31, mandibular FDI 31. Source M, shell and fiber rules A. Coarse, intermediate and refined VTU meshes use 2,206 / 5,128 / 10,008 attachment triangles. Face IDs are local to each mesh. |
| 6–7 | [Calibration](../../intact/v1.0.0/calibration.md), [coupling inputs](../../coupling/v1.0.0/inputs.csv). Human and swine mechanics M/D transferred as E. Potency, weakening and boundary conditions A. Time and convergence records are in [cases.csv](../../intact/v1.0.0/results/cases.csv). |
| 8–9 | [Motor methods](../../motor/v1.0.0/methods.md), [sensitivity design](../../sign-map/v1.0.0/methods.md). Simulated noise, thresholds, failure and controller A. Sham 8000–8031, matched assignments 31000–31039. Screen generator 903, 128 backgrounds. Grid 92000–92159. |
| 9B–9C | [Addendum](../../conditioning/v1.0.0/protocol.md), [checks](../../independent-checks/v1.0.0/plan.md). Assumed hazard, decay and sensor specifications. Initial 93000–93063 and repeat 94000–94127. |
| 9D | [Plan](../../relaxation/v1.0.0/plan.md) and [methods](../../relaxation/v1.0.0/methods.md). Hypothetical relief A. 95000–95063 and 95100–95163, some sensitivity rows use 32. |
| 9E–10 | [Plan](../../motion/v1.0.0/plan.md), [finite argument](../../motion/v1.0.0/methods.md), [biology plan](../../biology/v1.0.0/plan.md). Constraints and precision A. Training 96000–96007. Reference batches 96100–96131 and 96200–96231. The first eight of each are reused across laws and the first four for joint resolution checks. Playback and mechanism checks reuse existing runs. |

## Rebuild from archived inputs

Use a second, complete study tree because the numerical stages overwrite generated outputs. Keep the delivered tree intact for verification. Use normal assertions. Linux x86-64, CPython 3.12, Node 24, npm and Chromium are required for the whole workflow. Install dependencies once, with network or a populated cache. [Environment](verified-environment.txt) records the initial tested Python environment. The extra FontTools pin below reproduces the exact archived Task 3 PDF font subset. Direct versions are pinned in the Task 9 requirements. JavaScript versions are fixed in the [lockfile](../../playback/v1.0.0/package-lock.json).

```bash
python3.12 -m venv ../study-env
source ../study-env/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
python -m pip install fonttools==4.61.1
(cd research/playback/v1.0.0 && npm ci)
export CHROMIUM=/usr/bin/chromium
bash research/paper/v1.0.0/rebuild.sh
```

[rebuild.sh](rebuild.sh) lists the commands in study order. It starts from the fixed search and digitization records and verified VTUs, runs numerical tasks 2–9F, then captures, builds and tests the viewer. It uses a single BLAS and Numba thread per process. The two motion batches run concurrently. For serial execution see [Task 9E](../../task-9e-handoff.md). The [Task 5 source rebuild](../../anatomy/v1.0.0/README.md#reproduce) separately requires the original Mendeley archive, OpenGL and meshing dependencies. Check hashes and geometry before substituting any newly generated mesh. Prior search results, manual digitizations, references and claim judgments are frozen inputs. No script recreates an independent study.

To rebuild the article on the archived study tree after installing the viewer packages, run the following with Liberation and DejaVu fonts available. The PDF has 42 A4 pages. The generator checks content bounds and loads the plates without an external server.

```bash
cd research/paper/v1.0.0
python -I -B review.py ../review-output
python -B audit.py
python -B publish.py /tmp/pdl-study.html
node print.mjs /tmp/pdl-study.html /tmp/pdl-study.pdf
```

From a clean committed Git checkout, run `python3.12 -I -B research/paper/v1.0.0/release.py ../release` to package the two ZIPs, manifest and outer checksums. The script reads committed files only and checks their blob identities. Neither ZIP includes the Git database, temporary caches, original third-party article images or installed packages.

## Attribution and reuse

The incisor geometry and derived anatomical renderings adapt Cristian Díaz, Carlos Andres Ferro Sanchez and Oscar Campo, *Data of 3D models of human jaw with teeth, ligaments, and bone structures*, Mendeley Data v1 (2024), [DOI](https://doi.org/10.17632/97c3pf8h2h.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include transformation, clipping, remeshing, assignment of modeled fields and coloring. Keep attribution, the license link and an indication of changes.

[Primary reuse notes](../../evidence/v1.0.0/source-ledger.csv) distinguish article, supplemental and numeric-reading terms. Check the named sources before redistributing their material. Bibliographic details were checked against Europe PMC by DOI, PMID or PMCID. Journal volume years 2024 and 2009 for references 8 and 13 differ from the historical IDs GADZELLA2025 and NETWORK2010. The IDs were preserved for joins. The viewer embeds dependency notices for Three.js, Lucide and Inter. The repository contains no blanket license for the original code, text or results. This release does not confer additional rights or assign authorship. Confirm permissions and contributor declarations before public submission.
