# Task 9C handoff · Independent checks

**Completed 21 December 2026 UTC on task-9c-independent-checks.** The [frozen plan](independent-checks/v1.0.0/plan.md) at 1b4fbfe follows the [9B handoff](task-9b-handoff.md), [9 claim register](sign-map/v1.0.0/claims.md) and [6 calibration failures](intact/v1.0.0/calibration.md). [Report and figure](independent-checks/v1.0.0/README.md) · [Ledger](independent-checks/v1.0.0/ledger.csv) · [Search and empirical scores](independent-checks/v1.0.0/evidence.md) · [Paper claims](independent-checks/v1.0.0/claims.md)

## Findings to carry forward

1. In 128 fresh 16 h reference pairs the correction added 0.000455 percentage points of cleavage, removed no additional connected area and changed the peak by −0.178 mN (95% simulated mean interval −0.260 to −0.098, numerical and reporting band ±1.036). The small positive cleavage difference clears the mean numerical check only. The [two-path vehicle adjustment](independent-checks/v1.0.0/results/path_summary.csv) is +0.388 mN inside ±1.048. An intervention that changes the starting state or relieves tension more fully is a separate question.
2. [Independent stress-free check](independent-checks/v1.0.0/results/analytic_errors.csv) passed all 640 comparisons at absolute 10⁻¹⁰. The original 9B engine matched 15 full arm summaries and confirmed survivor identities in all 128 B/C pairs. The [short test](independent-checks/v1.0.0/results/resolution.csv) reproduced lower, near-zero and higher classes under the primary screen only. Timing, stricter error bands and [alternative access](independent-checks/v1.0.0/results/rivals.csv) prevent a stronger claim.
3. Mechanical transfer still fails on swine creep and the high-rate human central slope. The [pig parent ColG–vehicle contrast](independent-checks/v1.0.0/results/pig_check.csv) is a separate descriptive endpoint. Preserve 46 plotted versus 44 reported and 18 versus 20 above 20%. No independent motor or native matched active-enzyme test qualified. No evidence-based ranking follows from the simulations.

## Reproduction and case IDs

Use the full checkout with Python 3.12 and normal assertions. From the repository root run the commands below. They regenerate numerical outputs in place. The static search snapshots remain fixed. To check the archive alone after installing requirements, run verify.py in the version directory.

```bash
python3.12 -m venv work/checks-env
source work/checks-env/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/independent-checks/v1.0.0
export NUMBA_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python -B adapt.py
python -B experiments.py
python -B followup.py
python -B paths.py
python -B summarize.py
python -B observations.py
python -B independent.py
python -B figure.py
python -B verify.py
```

Optional live Europe PMC rerun from the same directory uses `python -B search.py ../../../work/9c-refresh`. The [web queries and ranked leads](independent-checks/v1.0.0/screen/firecrawl.csv) include duplicates. Search results can change.

**Seed register.** 94000–94127 inclusive, same seed matched within each design. 9477 is the bootstrap stream. In separate-threshold splits only, daughter quantiles use auxiliary streams 494000–494127. Follow-ups reuse the same sets. 94128–94999 are untouched synthetic IDs. Keep them segregated and predeclare separate future batches. They confer no new empirical independence.

[Selected examples](independent-checks/v1.0.0/results/examples.csv) use the lowest qualifying seed in each planned category. Short categories use a single-run descriptive ±1 mN screen. Use the ensemble bands for decisions. Case IDs combine study, test, seed and arm.

| ID | What to inspect |
|---|---|
| guided / base / 90, 91, 92 / 94000 | Confirmed changes −1.554, +0.238, +1.526 mN respectively. [Rows](independent-checks/v1.0.0/results/guided.csv). [Rival traces](independent-checks/v1.0.0/results/traces.csv) use the separate short-recovery reference, arm 0 advance and 1 retreat. |
| soak / base / 94000 | First inactive pair. All stress_free pairs are exact nulls for C−B. |
| soak / base / 94001 | Below-threshold call, actual −0.0847 µm read as −0.10 µm. |
| soak / base / 94089 | Only true call, 13 survivors relaxed and 27 tightened. [Local counts](independent-checks/v1.0.0/results/calls.csv). |
| soak / mixed / 94002 | First early pair. No final peaks. All exhaust pairs lack pulls. [Assigned trajectories](independent-checks/v1.0.0/results/soak.csv). |
| higher, fragile, persistent and mixed | [Post-inspection challenges](independent-checks/v1.0.0/results/followup_summary.csv). Selected for threshold sensitivity, changed area or early release. Both 4% area switches on the original grid were 94017 (+1.260 percentage points, +3.571 mN) and 94065 (−2.187 percentage points, −247.806 mN). The mixed peak is conditional on surviving. |

## Boundaries for 9D and 9E

- **Starting state.** The [9B 0 vs 2% difference](3d-study-roadmap.md#after-task-9b) was already inspected and motivated the new tasks. Separate vehicle and ColG differences across states from intervention contrasts within a cloned state. Use the planned 0, 0.5, 1, 2, 3 and 4% maximum initial fiber strain grid as assumed sensitivity levels. The [reported 1.45 specimen ratio](https://link.springer.com/article/10.1007/s10237-021-01493-x/tables/1) supports considering residual stress. It provides no calibrated human fiber range. Test persistent and decaying prestress (0.5 and 8 h half-lives), with swelling and bath assumptions explicit.
- **Chemical scenarios.** Carry [9B's assumed grid](conditioning/v1.0.0/methods.md) of 1, 4 and 16 h, 0 activity vehicle, 0.001–0.5 h⁻¹ exposed hazard with 0.05 reference, half-life 0.5 h, 8 h or persistent. Keep the 0.145 and 0.5 persistent release cases. Test uniform and regional 0.2–1 access, 0.25 uniform attenuation, intrinsic protection, flat, acceleration and the access mimic. Flag compression and the 8% cap. No dose extrapolation from the 10 s case.
- **Support.** Retain stiffness only, strength coupling and disconnection, reference energy 0.014–0.026 N/mm, threshold intervals [0.05, 0.55], [0.15, 0.85] and [0.40, 0.95]. Test 48 versus 96 shared and separate thresholds. Report total tension and relaxation among common survivors so disconnected patches cannot look relaxed. Challenge 2 and 60 s recovery, matrix time scales 5, 20.75 and 3600 s and repeat finest time and geometry on any purported benefit. Recompute resolution for every new estimand. The 1 mN floor has no clinical interpretation.
- **Movement.** The baseline 10 N/mm fixture, 0.10 µm drift threshold, ±0.01 µm noise, 0.02 µm rounding and 300–1200 s intervals are assumptions. The 9B axial guard |z| ≤ 0.015 mm applies during soaking only. No validated lateral, rotation, force, torque, speed or detector delay bounds exist here. Reconstruct actual attachment coordinates and moment balance, recompute clearance/contact and state new bounds before searching. The [9D and 9E prompts](3d-study-prompts.md#task-9d) specify separate ideal and mechanically attainable relief tests.
- **9F.** No eligible untouched measurement is reserved. The new swine residual-stretch and equine abstracts and visible outcomes are already inspected. Old high-load assays, Fig. 11B, Wu, pig plots and the 9B starting-state comparison stay labeled seen. Reuse only for transparent comparison. Freeze predictions before inspecting any new compatible donor series. Prioritize [early local cleavage normalized by active enzyme at measured strain](independent-checks/v1.0.0/claims.md#most-discriminating-observation). A motor claim additionally requires a matched motor experiment.

Task 9C ends here. No 9D–9F interventions were run.
