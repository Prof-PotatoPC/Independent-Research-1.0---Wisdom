# Task 10 handoff · Synchronized 3D playback

[PDL Atlas 1.0.0](../docs/viewer/index.html) · [Verification and walkthrough](playback/v1.0.0/verification.md) · [Reference cases and source hashes](playback/v1.0.0/cases.json) · [Next prompt](3d-study-prompts.md#task-11)

**Start with the three matched arms.** Download the HTML or serve it locally. The viewer opens on `ref/base/96100` just after a correction at 28,802 seconds. Drag to rotate, scroll to zoom and click the colored surface to probe all arms together. The section slider clips along local Y. The cutaway removes the front of the bone. All poses are true scale. Use Space, ← / →, Home / End, [ / ], R and P for play, stepping, stage limits, probe selection, reset and switching stages. The stage switch opens the reduced pull near a recorded peak. Use Home to inspect the return. CSV includes all stages of the displayed comparison.

## What the first case means

| Arm | Integrated relief | Cut at shutoff | Connected area at shutoff | Later peak | Difference from B |
|---|---:|---:|---:|---:|---:|
| wait/B | Reference | 28.968% | 87.822% | 10.827870 N | — |
| joint/C | 11.839% | 29.979% | 89.023% | 10.801925 N | −0.025945 N |
| encoder/C | 11.463% | 29.963% | 87.568% | 10.629185 N | −0.198685 N |

[9E run records](motion/v1.0.0/results/runs_main.csv) · [Matched contrasts](motion/v1.0.0/results/pairs_main.csv) · [Mechanical definition](motion/v1.0.0/data.md#update-controls-and-endpoints)

These are individual simulated draws. The full-state path uses future information. The encoder follows fixed targets with simulated readout error and lag. Relief integrates tension on common surviving patches with passive chemical weights. A positive correction ΔT marks a tighter patch. A lower integrated tension need not make every patch relax. The whole area fraction counts connected attachments, while cuts describe chemical loss. Neither quantity alone determines the order of rupture.

The [reference batches](motion/v1.0.0/results/effects.csv) have 32 matched draws each. Mean joint relief was 10.80% and 10.75%, with mean peak differences −0.283 N [−0.479, −0.094] and −0.224 N [−0.414, −0.043]. These are pointwise paired 95% bootstrap intervals for simulated sampling. The [9E numerical checks](task-9e-handoff.md) leave the direction unresolved in the reserved batch. The 5% peak criterion failed. The [finite bound](motion/v1.0.0/methods.md) applies within the specified box and passive histories only. The 9D 50% and 75% offset benchmarks are hypothetical interventions.

**A useful counterexample** is `ref/base/96217`, selected for the largest increase. The [matched pair](motion/v1.0.0/results/pairs_check.csv) shows 10.508% relief and 0.959 percentage points more cleavage, yet the peak rose from 8.998 to 10.225 N. Seed 96113 is the selected opposite extreme. Do not use either as a representative effect. In [9F](biology/v1.0.0/results/discordance.csv), 20 of 64 joint pairs had a higher peak despite more cuts and less tension.

## Archive inventory

Paths below are relative to `research/`. Every task directory uses `v1.0.0/`. See the [manifest](playback/v1.0.0/cases.json) for individual input paths and SHA-256 hashes. The single HTML embeds the versioned cases. Case names in the selector map to exact IDs in Source records. The [exporter](playback/v1.0.0/export.py) and [UI](playback/v1.0.0/atlas.js) define the record layout and selection. No prototype values enter the viewer.

| Source | Included | Granularity and limits |
|---|---|---|
| [Task 3](cleavage-rules/v1.0.0/results/molecular-predictions.csv) | camp4_9p4 and adhi2b_15 primary single-phase survival, Bell, constant and three saturation scales | D observed graph fractions, reading allowances, seconds and pN. Separate A nearest-sham background. [Camp Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) and [Adhikari Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2). No measured dental trajectory |
| [5 anatomy](anatomy/v1.0.0/meshes/intermediate.vtu) and [6 mechanics](intact/v1.0.0/calibration.md) | FDI 31 tooth and socket skins, 5,128 actual intermediate root triangles, directions and chord lengths | M source geometry adapted to local axes. A scale, reconstructed shell, oblique directions and patch assignment. Task 6 supplies operators and transferred material choices. Its independent intact tests remain separate |
| [7 fixed](coupling/v1.0.0/results/fixed.csv) and [hold](coupling/v1.0.0/results/protect.vtu) | Matched 4% fixed-strain assay, plus a separate fixed-displacement FE hold | Whole-assay force and exposure, or adjacent outer tetrahedron strain, cuts and rupture at 0, 1, 2, 5 and 10 s after the 6 s ramp. Other FE fields blank |
| [8 motor](motor/v1.0.0/results/) | Seed 31000 continue, retreat, pause and partner-timed replay. Aligned rows plus detections, losses and extraction summaries | Survivor-third summaries, signed motor and root displacements, original pre-loss rows and detector readings. The reported peak is a summary |
| [9 sign map](sign-map/v1.0.0/results/) | Paired cases 20, 30, 74, 79 and 90–92. Spatial seed 92002, intermediate, 0°, protection, 0.1 s grid, arms 0/1 | [Capture](playback/v1.0.0/capture.py) observes six solves per arm including both sides of 5.8 s. FE cell fields on reference faces only. A separate reduced peak uses 2 s recovery and strength exponent 0. No full 3D fracture history |
| [9B engine](conditioning/v1.0.0/engine.py) and [9C checks](independent-checks/v1.0.0/results/) | 93000, 94000, 94089 and mixed 94002 B/C replays. Guided 94000 cases 90–92 and separate short rivals | Exact 48-patch histories, instantaneous guide jumps, sensors and reduced pulls for the soak. Guided summaries and short traces retain separate laws and clocks |
| [9D relaxation](relaxation/v1.0.0/results/) | starts B/93000 and enzyme 95000, protect/access/flat/accelerate-20-16, offset fractions 0, 0.50, 0.75, 1 | Different starting states have plots only. From the common 2% start the imposed offsets have regional events, guide response, summary plot and reduced pulls. No motor poses. Offset restored after exposure |
| [9E motion](motion/v1.0.0/data.md#how-to-read-the-archive) | ref and access, base 96100/96200 B/C plus A, D, E, F vehicle and replay controls. Sampled axial, translation, rotation, pivot and reverse on ref. Separate fast, soft, flat and accel 96100. Selected extremes use example paths and pulls | [Offline replay](motion/v1.0.0/motion_trial.py) of absolute targets recovers passive and active patch fields. Archived readings remain separate. Site strain during conditioning, patch dose, cleavage and loss, then a distinct 48-patch return, recovery and pull |
| [9F biology](biology/v1.0.0/results/history_checks.csv) | Both batches, same seed, arm, policy and clock across protection and access. [Assumed curves](biology/v1.0.0/results/predictions.csv) | The raw histories tie while activity can differ. No continuous reconstruction from regional endpoints. The nonmonotone curve has no matched extraction |

## Reading the data

* **Coordinates and units.** Task 5 origin (0, 0, 0) mm, +Z toward the crown. The rotation vector in radians acts about the origin. Pivot holds include the compensating translation for center (0, 0, −5) mm. Site numbers start at 1 and patch numbers at 0. The FE probe reports a zero-based adjacent tetrahedron. The section plane is visual only. Reference chords point from root to socket. The camera never changes a sampled value. The clearance label rounds the certified lower bound down to 0.1 µm and covers conditioning through return only.
* **Clock.** Seconds from each experiment’s own origin. In 9E a 300 s tick starts with the recorded state and readout if present. A 1 s delay precedes a 1 s ramp. Pre, post and held reactions use the archived wrench. The left reaction is recomputed from the old pose and memory. The held row precedes the chemical update. The next same-time row uses updated weights. Activity in h and cut fraction use the left tick, including 57,300 s for the last hold. A separately reproduced last update at 57,600 s agrees with the overall dose. During the pull the exposure clock is frozen. Task 7 relative dose uses seconds. CSV gives the actual exposure read time.
* **Events.** Shared records are the ordered union of physical times with a same-time index. Earlier samples stay visible until replaced, with their own time in the table. Ended arms retain their terminal row. Chart segments are visual interpolation only. There are no interpolated cell fields. Amber ticks include losses and corrections. Use the event menu for exact sides. Play uses elapsed wall time times the selected speed. At normal speed a long hold can look stationary. The scrubber indexes records, while the plots use physical time or displacement.
* **Pull.** The 9E model switches to reduced axial kinematics at return. Recovery follows the 1 s return, then the prescribed pull starts after 2 s. Displayed patch strain uses the signed chord relation from the [9B engine](conditioning/v1.0.0/engine.py) with retained offsets and survival. Lost patches are masked. Source stages 4–9 mean return, recovery, pull, rupture, confirmed release and censoring. No selected trajectory was censored. Missing peaks remain missing. Work is signed approximate root-boundary work in mJ where available.
* **Export.** The browser exports selected arms and probe, full stages, ID, seconds, same-time order, signed force N, displacement mm, pose mm/rad, work mJ, strain and fractional cuts, activity h, masks, losses and paired summaries. For 9E, the sensor string gives tick s followed by translations µm and rotations mrad. For the ideal guide it gives time s, true and measured µm, threshold truth and call. Task 8 gives hold end s, readings N and hit. Missing entries are blank. Repeated endpoint columns are arm summaries.
* **Numerical checks.** Exact integer ticks, sides, IDs and releases where prescribed. Absolute tolerance 10⁻⁷ in native units against archived replay coefficients and long printed clocks. Browser CSV comparisons use 10⁻⁸ for force, time, strain, fraction and displacement against the archived rows and 10⁻¹² for 9E pose components. See the [verification results](playback/v1.0.0/verification.md).

## Input provenance and inference

M denotes measured or reported, D digitized, E estimated from a different preparation and A assumed. Viewer calculations are derived. M [Díaz, Ferro Sanchez & Campo](https://doi.org/10.17632/97c3pf8h2h.1) geometry is adapted by remeshing, extraction of surface triangles, clipping and coloring under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A coordinates use mm and an assumed ligament shell. E material and memory inputs transfer [human tensile measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/#Tab2) and [swine tests](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#T1). Rate and creep validation failed. E strain-response proxies transfer [scleral erosion](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) and [lung modulus loss](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4). A offsets, hazards, controller accuracy, damage laws and observation rules follow the [9E ledger](motion/v1.0.0/data.md#input-ledger). Unknown transfer errors are outside the displayed bands.

The M [pig tooth comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) does not control native PDL strain. The [9F claims](biology/v1.0.0/claims.md) separate external enzyme from cell-mediated remodeling. The missing discriminator is early cleavage normalized by active local enzyme and accessible substrate at known strain within donors. The observations do not establish clinical efficacy.

## Reproduction

For a quick review from the repository root, serve the already built HTML with `python -m http.server 3000 --directory docs/viewer`. Use a current browser with WebGL 2 and gzip DecompressionStream. All rendering assets are embedded. The original synthetic page under `docs/` is unchanged.

For a full rebuild on Linux use Python 3.12, Node 24, npm and Chromium. Run with assertions enabled and with earlier releases in place. The tested Chromium path is `/usr/bin/chromium`. Set `CHROMIUM` to override it.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/playback/v1.0.0
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 MPLBACKEND=Agg
npm ci
python -B capture.py
python -B export.py
npm run build
npm test
```

The capture observes the unchanged Task 9 solver through an in-memory recording hook. The exporter writes temporary files in `.cache/` and hashes to `cases.json`. Build embeds them and the dependency licenses in `docs/viewer/index.html`. Tests serve the file on a temporary loopback port and write downloads and screenshots under `.cache/`. The timing record `browser.json` changes with hardware and load. Test results are described in the [report](playback/v1.0.0/verification.md#loading-and-rendering).

**Next decision.** Proceed to [Task 11](3d-study-prompts.md#task-11). No additional numbered task is needed. The release audit should include the paired export, equal-time jump and hardware disclosure. A physical laptop was unavailable for this step. Use the tested Cloud timings only as a software-rendering baseline. The unresolved biology and numerical direction limit manuscript claims, while the matched records are ready for reproduction.
