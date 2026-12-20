# Task 9B handoff · Prolonged conditioning

**Completed as a conditional simulation, v1.0.0.** The [dated protocol](conditioning/v1.0.0/protocol.md) was committed at `c11369c` after the [Task 9 handoff](task-9-handoff.md) and before simulation. See the [full report](conditioning/v1.0.0/README.md), [figure](conditioning/v1.0.0/results/conditioning.png), [methods and data guide](conditioning/v1.0.0/methods.md), [paired estimates](conditioning/v1.0.0/results/effects.csv) and [regional histories](conditioning/v1.0.0/results/regions.csv.gz).

## What carries forward

One guided 48-patch FDI 31 model, 40 designs and 64 shared draws per design, with A passive vehicle, B passive ColG, C feedback ColG, D feedback vehicle and E vehicle on C's path. No progressive pull occurred during the 1, 4 or 16 h exposure. Enzyme action stopped before return, recovery and the separate pull. Model results describe a hypothetical encoder that recenters once and holds. It senses drift, with no direct measurement of a break or fiber force.

In the 16 h reference, 13/64 C arms acted, 12 below the true threshold. Corrections relaxed 172 survivors and tightened 361. Mean extra cleavage was +0.000360 percentage points, with 95% synthetic interval +0.000169 to +0.000584. No B/C pair differed in surviving patches. Peak C−B was −0.084 mN (−0.155 to −0.019), unresolved against ±1.019 mN. D−A was zero. Seed 93007, event 456970, traces all phases in the [example](conditioning/v1.0.0/results/example.csv) and [patch fields](conditioning/v1.0.0/results/example_patches.csv.gz). Seed 93055 was the only primary call meeting the physical drift threshold.

**Passed.** The [fixtures](conditioning/v1.0.0/results/fixtures.csv) ran before production. Arm-specific stopping, truncated observation, contact and time gates, zero exposure, balanced rest, stress-free analytic survival, irreversibility, replay equality, event counts and playback checks passed. All 276 early releases among 12,800 assignments have missing final peaks. No production pull was censored. Mixed release left 54/64 eligible B/C pairs. The two highest-rate designs left none.

**Failed or unresolved.** The encoder missed most local rises despite missing no true threshold crossings during monitoring. The distinction matters. A small mean cleavage gain clears the mean-based numerical rule only under the reference assumptions. The peak does not. A flat intrinsic rate with variable access exactly mimics protection. Uniform flat kinetics can give almost the same force shift with zero extra cutting. The nominal enzyme-only reduction (48%) greatly exceeds the roughly 19% digitized from [Tohar et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004), a pig comparison without motor unloading. Preserve the [46/44 discrepancy](evidence/v1.0.0/source-notes/dental.md), [intact validation failures](intact/v1.0.0/calibration.md) and uncertainty in native PDL transfer. No clinical or timing advantage is established.

**Exploratory additions after inspection.** F replayed the passive ColG drift on vehicle. Matching both actual paths changed the adjusted mean peak difference from −0.571 to +0.281 mN. The extra-loss result in the fragile variant vanished with refined geometry. See [path contrasts](conditioning/v1.0.0/results/path_effects.csv), [sensor diagnostics](conditioning/v1.0.0/results/sensor_audit.csv) and [refinement repeats](conditioning/v1.0.0/results/threshold_check.csv). These are sensitivity checks on the original seeds.

## Reproduction

From the repository root, use a fresh Python 3.12 environment and the pinned [Task 9 dependencies](sign-map/v1.0.0/requirements.txt). The scripts read sibling releases, so retain the full checkout. Use normal assertions. The following regenerates the versioned results in place. To verify archived results alone, run just the last command in the version directory after installation.

```sh
python3.12 -m venv work/conditioning-env
. work/conditioning-env/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/conditioning/v1.0.0
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python -B run.py
python -B analysis.py
python -B diagnostics.py
python -B challenge.py
python -B figure.py
python -B verify.py
```

## For Task 9C

Keep **94000–94999**, new primary observations, new literature and raw-data recovery reserved. Previously inspected pig data, Task 3 holdouts and reused draws are not fresh confirmations. Start from the [9C prompt](3d-study-prompts.md#task-9c). Determine what independent observations constrain resting tension over hours, local active enzyme exposure versus strain, and the conversion of cuts to lost connections. The most discriminating evidence would pair local activity, strain, cleavage and remaining support in the same tissue with a later force measurement. Without it, preserve the alternative explanations. Carry the separate identifiability and accuracy limitations into playback and any paper. Do not label these histories as newly solved volumetric finite elements.
