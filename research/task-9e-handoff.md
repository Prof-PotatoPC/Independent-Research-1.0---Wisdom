# Task 9E handoff · Motion during conditioning and the separate pull

Branch `task-9e-motion` from `68d5ac7`. [Report and figures](motion/v1.0.0/README.md) · [Plan frozen at 08a9fac](motion/v1.0.0/plan.md) · [95% sampling intervals](motion/v1.0.0/results/effects.csv) · [Numerical decisions](motion/v1.0.0/results/resolution.csv)

## Decision

In one guided virtual FDI 31, the combined full-information motion gave **10.80% and 10.75%** mean integrated relief at passive chemical weights on common survivors, starting from 2% assumed maximum strain under 16 h of assumed protection. The fixed delayed encoder achieved **9.66% and 9.83%**. The combined search fell about 39 and 64 percentage points short of the respective [9D benchmarks](task-9d-handoff.md). A [separate bound](motion/v1.0.0/methods.md) rules both out for every reference draw inside the declared box. It does not rule out a force change or bound all possible anatomies.

The combined later peak fell by 0.283 N and 0.224 N on average, or 2.83% and 2.27%. Neither batch met the assumed 5% target. A positive direction failed the two-batch numerical test because the reserved upper limit for C−B reached +0.048 N. Vehicle-replay adjustment also left the reserved sign unresolved. Do not present these changes as an extraction benefit demonstrated in tissue. The stiffness-only reduction stayed below 1%. When natural tension decayed rapidly, long holds lost their advantage over waiting.

## Checks, adaptations and limits

* Passed the opposing-fiber fixture, six-axis closure test, force balance **with fixture reactions**, complete surface clearance, motion and energy guards, 9B five-arm regression, stopped-arm and censoring fixtures, common-survivor integrals, matched path and dose controls, axial pull peaks and independent site replay. All 5,712 production assignments completed. [Audit code](motion/v1.0.0/verify.py)
* Failed free rest balance, both ideal relief targets, the primary peak target and a robust direction after numerical margins. Four optimizer stages reported failure. Every chosen block had a successful solution from the multistart search. The finite proof and numerical optimizer answer distinct questions. The analytical upper bound applies to fixed-weight relief with protected chemistry and no mechanical rupture.
* A conservative torque screen initially stopped the 4% sensitivity. Recomputed the continuous bounds with individual site radii and interpolation errors, preserving every original ceiling. Two access-only cases initially used different final smoothing from the matching protection cases. Repeated the access comparison at the same settings. The matching peak differences are now zero. After the fast-decay failure, added a clearly exploratory `taper` replay assuming the exact decay law. Keep it separate from prospective results. [Implementation notes](motion/v1.0.0/data.md)
* The [anatomy](anatomy/v1.0.0/README.md) uses assumed orientations and a constructed shell. [Task 6](intact/v1.0.0/calibration.md) validation failures remain. The sensor precision, latency, trajectory limits and fixture are assumptions. Six-axis site conditioning passes damage and axial memory to a reduced pull. The simulated strains and force histories are not donor measurements.

## Playback IDs

Use case/test/seed/policy/arm. Join only within a seed, numerical test and case. [Pose and pull data guide](motion/v1.0.0/data.md#how-to-read-the-archive)

| IDs | Purpose |
|---|---|
| ref/base/96100 and 96200 | Unselected first draws. Use wait A, B and F, then joint or encoder C, D and E. Compare the same seed for axial, shift, spin, pivot, reverse and noisy. Use the [site map](motion/v1.0.0/results/regions.png) only for 96100. |
| ref/base/96221/joint/C | Largest combined relief, 13.77%. Peak 9.500 → 9.400 N relative to wait/B. |
| ref/base/96217/joint/C | Largest peak increase despite 10.51% relief. Peak 8.998 → 10.225 N. |
| ref/base/96113/joint/C | Largest peak decrease, 11.220 → 9.590 N. These three extremes were selected by outcome. [Path records](motion/v1.0.0/results/example_paths.csv.gz) · [Pull records](motion/v1.0.0/results/example_pulls.csv.gz) |
| fast/base/96100 | Show waiting, long holds, encoder and exploratory taper. The baseline tension integral is small. |
| soft, flat, accel, access and p0 / base / 96100 | Stiffness-only support, no chemical dependence, competing sign, access mimic and undefined relief. Do not fill a blank ratio. |

## What remains for 9F

Read the [9C claims](independent-checks/v1.0.0/claims.md), [9D handoff](task-9d-handoff.md) and [updated prompt](3d-study-prompts.md#task-9f). Ask separately whether independent evidence supports residual tension, strain-dependent native PDL cleavage, strain-dependent local access, and the mapping from cut sites to attachment failure. The mechanically allowed motion redistributes strain. A middle-third reduction coexists with apical tightening. Matching force and loss records under two laws leave their biological interpretation unresolved. A matched strain, local active ColG and early cleavage measurement remains missing. The [pig endpoint](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) cannot identify motion efficacy. No new biological ranking or viewer was attempted.

## Reproduce from the repository root

Use Linux and Python 3.12 with assertions enabled. The scripts expect the original repository tree and read the Task 5 VTUs and archived comparison tables in place. No network is required after installing the pinned [Task 9 dependencies](sign-map/v1.0.0/requirements.txt). The full run refreshes 9E results in place. Use a separate checkout if retaining a clean comparison.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/motion/v1.0.0
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 MPLBACKEND=Agg
python -B clearance.py
python -B mechanics.py
python -B optimize.py
bash execute.sh
python -B analysis.py
python -B spatial.py
python -B examples.py
python -B figure.py
python -B verify.py
```

For a short check after installation, use just the environment exports, `python -B regression.py` and `python -B verify.py` in that directory. The second reads archived data and replays six representative paths. The full driver runs regression before the two batches. On a single core use `python -B regression.py`, `python -B run.py main`, then `python -B run.py check` in place of the shell driver. Keep both result sets for analysis. A different numerical library can resolve close objective ties differently. Compare the unsmoothed scores, matched effects and decisions before comparing pose coordinates.

[Methods and finite bounds](motion/v1.0.0/methods.md) · [Input sources and data dictionary](motion/v1.0.0/data.md) · [Remaining prompts](3d-study-prompts.md#task-9f)
