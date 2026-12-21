# Task 9F handoff · Biological interpretation

Branch `task-9f-evidence` from `83bb68a`. [Plan at 9d6b965](biology/v1.0.0/plan.md) · [Model comparison](biology/v1.0.0/README.md) · [18-source table](biology/v1.0.0/results/evidence.csv) · [Assay rankings](biology/v1.0.0/assays.md) · [Claim IDs F01–F15](biology/v1.0.0/claims.md)

## Decision for the next tasks

Use **no preferred intrinsic native PDL law**. The [pig enzyme–vehicle endpoint](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) supports a lower descriptive mean peak in that preparation. It cannot establish unloading efficacy. The controlled-strain data in other preparations rank particular readout models only. The [dental audit](evidence/v1.0.0/source-notes/dental.md) leaves 46 visible versus 44 reported pairs and 18 versus 20 above 20% unresolved. No eligible independent donor or study was reserved. Task 9F reanalyzes previously inspected outcomes. Do not multiply evidence by counting curves, digitizations, simulations or reused swine extractions separately.

* **Mechanical relief** was partial for the persistent 9E reference, about 11% under the full-state policy and 10% under encoder feedback. [Bound](motion/v1.0.0/methods.md) and [limits](task-9e-handoff.md) apply only in their stated domain. The assumed initial strain and fixture reactions matter.
* **Cleavage** increased in some regions and fell in others under protection. Flat chemistry removed the change. Acceleration reversed the early regional signs. Moving strain dependence entirely to local activity reproduced the matched observable histories exactly at archived precision. [Local differences](biology/v1.0.0/results/local.csv) · [Matched fields](biology/v1.0.0/results/history_checks.csv)
* **Support and peak** did not follow total cuts monotonically. In 20 of the 64 combined pairs the peak rose despite more cuts and less tension. In four it rose even with less connected area. The full-state and encoder policies failed the assumed 5% force criterion and the reserved numerical direction check. The [9D ideal comparison](task-9d-handoff.md) remains conditional on kinetics, persistence and damage coupling. No blind empirical validation or clinical operating limit follows.
* **Missing measurement.** Compare early parent ColG cleavage normalized to active local enzyme and accessible substrate at measured strain within donor. Include an intermediate strain to check curvature, vehicle-associated damage, time, hydration and support. A separate matched motion outcome is needed for efficacy. [Predictions and decision limits](biology/v1.0.0/README.md#the-most-discriminating-missing-observation)

## Cases to carry forward

The primary examples use the first archived seeds. The two extreme examples were selected by outcome and must carry that label. The comparative tables contain uncertainty, while the dense example traces do not supply it. Use only original time series for playback.

| Source and identifier | Review purpose |
|---|---|
| [Task 3 molecular predictions](cleavage-rules/v1.0.0/results/molecular-predictions.csv), camp4_9p4 and adhi2b_15, primary, full curve | Compare constant, Bell and saturation on the original survival scale. Display observed digitization, modeled survival and the background assumption separately. |
| [9C](task-9c-handoff.md), guided/base/94000 cases 90–92 and soak/base/94000, 94089 | Brief retreat, no action and a mixed survivor response. Preserve 9C's separate short reference for [rival traces](independent-checks/v1.0.0/results/traces.csv). Do not splice into a long soak. |
| [9D](relaxation/v1.0.0/methods.md), protect-20-16 and access-20-16, base 95000, enzyme, r = 0, 0.5, 0.75, 1 | Compare passive, two benchmarks and ideal full offset removal. The access difference is visible during passive exposure. At full relief the assumed rates meet. Use flat-20-16 and accelerate-20-16 for direction changes. |
| [9E](motion/v1.0.0/data.md), ref/base/96100 and 96200, wait/B, joint/C, encoder/C, with corresponding A, D, E, F | Common clock and passive comparison. Match access/base at the same seed and policy. Force traces and cuts coincide, activity may differ. The archived tick wrench is in motions. Dose in patches is the last left endpoint. The 9F regional table contains changes at the first update and endpoints only. |
| 9E fast/base/96100 and soft/base/96100 | Long-hold failure under passive relaxation and weak translation of cuts into peak benefit. Taper was post hoc. Keep ideal 9D and achieved 9E paths separate. |
| [9E selected traces](motion/v1.0.0/results/example_pulls.csv.gz), ref/base/96217 and 96113, wait/B versus joint/C | Largest increase and decrease in the combined series. In 96217 the peak rose 8.998 → 10.225 N despite 0.96 percentage points more cleavage. [9F paired counts](biology/v1.0.0/results/discordance.csv). |
| [9C mixed/94002](task-9c-handoff.md) | Complete early loss. Preserve missing final peaks. No force imputation. |

## Reproduce

Start in the repository root on Linux with Python 3.12 and assertions enabled. Use the checked-in earlier releases. No new search, model fitting, motion optimization or network retrieval is needed after package installation.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/biology/v1.0.0
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 MPLBACKEND=Agg
python -B evidence.py
python -B compare.py
python -B local.py
python -B figure.py
python -B verify.py
```

For the short archive audit run only `python -B verify.py` from that directory. [Annotations](biology/v1.0.0/annotations.tsv) are curated inputs joined to the [9C ledger](independent-checks/v1.0.0/ledger.csv). [Evidence script](biology/v1.0.0/evidence.py) checks original-unit errors and dental pair bounds. [Matched analysis](biology/v1.0.0/compare.py) reads archived runs and histories. [Local replay](biology/v1.0.0/local.py) uses saved poses and unchanged 9E mechanics to recover the passive patch fields. [Figures](biology/v1.0.0/figure.py) reproduce the two panels in the report. The [results directory](biology/v1.0.0/results/) holds derived CSVs and PNGs.

**Checks passed.** Ledger coverage, 26 molecular sensitivity settings, native-unit error agreement, 46 parent–vehicle and 10 selective variant pairs, 92 within-task summaries, 14 equality comparisons and 624 regional records. These records share draws across arms and thirds. **Unresolved or failed.** Empirical identification, donor-resolved validation, the 9E peak criterion, and the [Task 6 independent rate and creep checks](intact/v1.0.0/calibration.md). No 9D/9E pull comparison exists for a nonmonotone law. Preserve that gap. The [remaining prompts](3d-study-prompts.md#task-10) start with Task 10. No viewer or manuscript was produced here.
