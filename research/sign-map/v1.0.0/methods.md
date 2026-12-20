# Task 9 · Methods and uncertainty ledger

[Study protocol](../../study-protocol-v1.0.0.md) · [Task 8 handoff](../../task-8-handoff.md) · [Results](README.md) · [Claims](claims.md)

## Question and scope

For each simulated FDI 31 realization measure the final tensile peak after backing off once minus the peak after continuing the same baseline. Negative favors retreat. Use mN for changes and N for absolute peaks. The main estimand conditions on a confirmed partial loss and a comparable final pull. Also include every assignment in the policy estimate. To isolate timing, exchange schedules between adjacent seed partners and restrict the timing contrast to confirmed retreat versus active, equal-travel replay with a different start. A lower peak against advance alone cannot establish a timing advantage.

[Task 8 mechanics](../../motor/v1.0.0/methods.md) and its units apply except for explicit changes here. A prescribed partial loss tests response to a detectable event. No prediction of spontaneous cuts is required. The earlier load-driven timers changed substantially with step size, so their results are excluded from these estimates. All realizations retain attachments until the pull. The code rejects opening outside this regime. No claim covers early release, rotation, impaction, third molars or clinical motor settings.

## Source and uncertainty ledger

M = measured or reported, D = digitized, E = estimated by transfer, A = assumed. Implementation choices, ranges, grid levels and benchmarks below are A unless explicitly labeled. No donor-level probabilities or primary human extraction measurements were available. [Inherited inputs](../../coupling/v1.0.0/inputs.csv) · [Original evidence ledger](../../evidence/v1.0.0/source-ledger.csv)

| Input | Origin and uncertainty |
|---|---|
| Geometry | M reconstructed human incisor surface, A modeled ligament near 0.25 mm and fiber field. Segmentation error unknown. [Task 5 provenance](../../anatomy/v1.0.0/provenance.csv) |
| Elasticity | E Task 6 human maxillary 1 and 3 N/min transfer from [Wu et al., Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/#Tab2). E1 = 0.404537 MPa, E2 = 2.846855 MPa, breakpoint 0.1005. A low-strain fiber share 0.30 and matrix scale fitted to Task 6 intact ramp. [Calibration and failed rate test](../../intact/v1.0.0/calibration.md) |
| Matrix memory | E g = 0.541, τ = 20.75 s, averaged from two inverse fits (0.520–0.562, 19.6–21.9 s) in [Gadzella et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#T1). A broader screen includes elastic behavior. Sustained creep remains poorly represented. |
| Collagenase and tissue | M target parent construct in [Tohar et al., Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/). A normalized access, exposure and rates. Human local active dose, strain-dependent cleavage and irreversible failure law unknown. |
| Protective or saturating law | E ratio 0.249 from M background-adjusted bovine scleral radial rates [Flynn et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/). Source mean ± SD corners yield a descriptive 0.112–0.641 range. |
| Intermediate minimum | E ratios 0.374 and 0.540 from D porcine tendon fitted force-loss rates at the heel and 1.5 times heel [Mansoor et al., Fig. 5](https://doi.org/10.1016/j.actbio.2026.01.056). |
| Accelerating law | E ratio 2.480 from D lung modulus loss at 60 min [Deng et al., Fig. 4c](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4). Endpoint transformation is uncertain. A logarithmic transformation gives 4.172. |
| Controller, rupture and perturbations | A Task 8 engineering assumptions and the following stress tests. The endpoints cover scenarios, with no frequency interpretation. |

The last three kinetic rows use central [Task 3 proxy values](../../cleavage-rules/v1.0.0/results/transfer-proxy-contrasts.csv) and the [Task 7 mappings](../../coupling/v1.0.0/kinetics.py). Transfer uncertainty includes the choice of observable, α and functional form. We do not sample measurement errors as independent biological variation.

Geometry credit under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) goes to Cristian Díaz, Carlos Andres Ferro Sanchez and Oscar Campo (2024), [Mendeley Data v1](https://doi.org/10.17632/97c3pf8h2h.1). This work uses Task 5 remeshing and Task 8 patch aggregation, with additional scaling, axis tilting and subdivision. Retain attribution and note changes when reusing.

## Screen before spatial solves

[screen.py](screen.py) generates 128 Latin hypercube backgrounds (seed 903). Each of 19 factors is moved to its endpoints with all remaining inputs and the same realization held fixed. For the law contrast use protection versus acceleration. Background laws span all five. Binary factors are balanced by splitting the hypercube coordinate in half. Other coordinates are linear in the following ranges. The 4,864 paired evaluations share seeds 90000–90127. Rank by mean absolute change in policy ΔF. Also report median, 90th percentile, signed mean, action changes and mean absolute change on the subset confirmed at both ends. This is an endpoint screen. A wide range or an interaction can drive a high rank. It is not a variance decomposition.

| A factor | Low to high | Interpretation |
|---|---|---|
| law, k, α | protective to accelerating, 0.0005–0.002 s⁻¹, 0.1–1 | separate factors for shape, relaxed hazard and transfer of log contrast |
| access | −0.5 to +0.5 | local relative activity 1 + access × min(x,1) |
| angle and slack | −12° to +12°, 0–0.01 strain | elevation shift and recruitment offset |
| g and τ | 0–0.65, 10–35 s | matrix relaxation amplitude and time |
| size | 0.9–1.1 | homothetic socket and root scaling, one underlying anatomy |
| gc and strength | 0.7–1.3, exponent 0 or 2 | multiplier on threshold and chemical coupling of threshold |
| power | 1 or 2 | chemical exponent of fiber stiffness |
| depth, duration, delay | 0.003–0.009 mm, 2 or 3 s, 0 or 0.15 s | delay shortens dwell, catch-up distance includes missed advance |
| recovery | 2–100 s | zero root displacement after 1 s return |
| K and threshold | 60–240 N/mm, 2–5 mN | actuator compliance and detection sensitivity |
| speed | 0.05–0.20 mm/s | final guided pull |

## Matched simulation

[core.py](core.py) implements a compiled version of the earlier reduced equations. For each seed draw the same stiffness b ~ U(0.9,1.1), 48 independent reference energy thresholds U(0.014,0.026) N/mm, initial geometry and noise tape across arms. Each new seed receives one prescribed 1–4-patch loss during a sampling hold at 2.7–7.8 s. Use the Task 8 partial-event generator without its second loss, ramp/sham cases or artifacts. These new seeds estimate a conditional challenge distribution. Compare separately to [Task 8's broader detector audit](../../motor/v1.0.0/results/detector_audit.csv). No scheduling information reaches the detector.

Scale areas by size², lengths and fitted axial matrix stiffness by size. The Task 8 guaranteed gap scales from >0.04 mm to >0.036 mm at the smallest size, still noncontact under a 0.02 mm tolerance. Tilt each reference direction by adding the angle to arcsin(v) where v is the axial direction cosine. Use y = sqrt(1 + (z/L)² − 2vz/L) − 1 − slack for active strain and [y]₊ for the tensile energy and stress. Normalize x = clip(y/0.04, 0, 2). Exposure is 10 s, using S ← S exp(−k c r Δt) for the initial accessible pool. S starts at one, c is relative activity and r is the Task 7 law multiplier with the selected α. Flat r = 1. Vehicle sets k = 0 with zero active dose. Access-only sets r = 1 and c equal to the protective multiplier. That constructed identity tests identifiability. It supplies no measured transport model.

Tensile stiffness scales by S to the power p. At exposure end the brittle threshold is G × gc × S to the strength exponent. The driving energy is the unweakened Task 8 energy evaluated with the shifted strain. Matrix support and tensile support disappear on mechanical loss. Bisection locates each threshold crossing. Conditioning z stays below 0.04 mm and the solver checks all failure openings are above 0.04 mm. All subsequent pulls separate within 0.6 mm. The terminal unloaded interval cannot raise the peak.

The nominal motor advances 0.003 mm per second with 0.4 s sampling holds. Sample every 0.1 s with paired uniform ±0.25 mN jitter and 1 mN quantization. Freeze the original drift predictor and 2.632 mN sham threshold even for altered materials. Two consecutive excess drops latch the first call. Act only at the next hold end at or after 3 s if the full maneuver fits. Back off 0.006 mm over 0.2 s, dwell 0.8 s, catch up over 0.6 s then hold 0.4 s. Stop chemistry, return to common z = 0 in 1 s, recover and pull at 0.1 mm/s. Carry all loss and memory states. No time stretching or erasing residual stress. [Exact baseline rules](../../motor/v1.0.0/methods.md)

## Conditional grid, precision and decisions

[grid.py](grid.py) deliberately crosses the top three screening factors. The 120 core cells span three angles, five laws, four recovery times and two strength assumptions. The 40 extra slices test doubled hazard together with full log transfer, slack, elastic behavior, longer maneuver, access gradients, access-only mimicry and vehicle. [Every parameter value](results/cases.csv) is saved. Outside the listed changes the Task 8 reference applies. Each cell uses all 160 independent new seeds 92000–92159 and 80 disjoint replay exchange blocks. This gives 25,600 matched triplets per resolution. Reusing seeds across cells prevents interpreting cell counts as independent support or prevalence.

- **Dispersion** describes synthetic paired changes in mN. Report SD, quantiles, range and counts relative to ±1 mN. Cases with no action stay in the policy mean.
- **Monte Carlo precision** applies to the estimate of a mean under the specified random generator. For n eligible observations in G = 80 independent exchange blocks, let rⱼ be the sum of eligible deviations from that mean in block j. MCSE = sqrt(G Σrⱼ²/(G−1))/n. Use pointwise t intervals with 79 degrees of freedom at 90%, 95% and 99%. The first and second halves check stability. No simultaneous coverage or donor uncertainty is implied.
- **Discretization** uses paired changes on the Task 5 refined surface at the nominal step, and separately on the intermediate surface with steps halved from 0.05 s and 0.002 mm. For each axis take the larger of mean absolute per-seed change on the reference subset and absolute mean shift with eligibility re-evaluated. Report maximum absolute changes and changed eligibility too. Add the two contributions to 1 mN assumed resolution to form the cell's band. This is a sensitivity screen, without guaranteed error coverage.
- **Direction** is lower or higher only when the whole Monte Carlo interval clears that band. Small means the entire interval fits inside the band. Partial overlap is uncertain. Labels describe the mean in that specific model. [report.py](report.py) also reports an all-model agreement test on the core grid.
- **Model form** includes the chosen transfer, constitutive law, assumed failure units, geometry and hybrid approximation. Treat their contrasts separately. No new donors are simulated or observed. Real donor variability, bias of human peak prediction and genuine strain-dependent chemical rates are unidentified.

## Higher-cost checks

[spatial_check.py](spatial_check.py) selects seed 92002, the first single apical loss in the grid sequence, patch 47 at 5.8 s. Use the guided 3D tetrahedral PDL from Tasks 6 and 7. Append an axial grip degree of freedom to the interior map and add spring energy K(z−u)²/2. Solve at each step with the Task 6 nonlinear equilibrium routine, backward Euler matrix memory, local Task 7 reaction and the same force detector. On loss, suppress the patch's tensile response and retain 5% of its matrix stiffness as a numerical residual, holding memory fixed during redistribution. This residual and the centroid assignment differ from the reduced case. Check free residual ≤1.01×10⁻⁹ N, positive element Jacobians, identical trajectories to command onset and trigger at 6 s.

At 10 s transfer volume-mean survival per patch, axial displacement and axial memory to the Task 8 pull, using the same failure thresholds. This hybrid tests the effect of spatial conditioning. The tied small-strain mesh cannot simulate separation. The hybrid discards interior residual fields in the pull. We cannot infer full 3D fracture accuracy from this check.

The coarse grid uses three angles and the protective, flat and accelerating laws at 0.1 s. Reuse conditioning for 2 and 60 s recovery and both strength exponents. Repeat reference protection on the intermediate mesh and at 0.05 s separately. A single 3D pair has 202 equilibrium solves at 0.1 s including loss jumps. The nine combinations cover both extremes and the center of the most sensitive factors. Refining two checks limits the total to 11 pairs. [granularity.py](granularity.py) separately splits each patch at its triangle median azimuth into two children, recomputes area, chord and direction, retains the parent loss and tries both shared and ±5% child thresholds. This tests the choice of failure unit without conflating it with finer triangulation.

## Reproduction and files

Use Python 3.12 with [dependencies](requirements.txt) and the complete repository at Task 8 revision `a8b6399` plus this directory. Run `sh run.sh` here. No network is required after installation. Compiling the first Numba kernel adds startup time. The scripts regenerate the CSV and PNG outputs in place. [Regression checks](results/regression.csv) compare Task 8 directly before screening.

CSV fractions use 0–1. Times are seconds. Numerical and interval columns in [effects](results/effects.csv) are mN. Join [paired](results/paired.csv.gz) and [refinement](results/refinement.csv.gz) on case and seed. The screen includes factor and endpoint. The timing comparison uses retreat minus replay. An action of −1 indicates inactivity. [3D history](results/spatial_history.csv) and [rival example](results/rival_example.csv) encode advance as 0 and retreat as 1. Repeated loss times are before and after the jump.

### Compute budget and follow-up

With two CPU cores available, the compiled screen took about 7 s after compilation. The 25,600-triplet batches took about 66 s at reference resolution, 204 s with smaller steps and 61 s on refined geometry. The coarse spatial pairs took roughly 10–16 s each while the grid was also running, versus 67 s for the intermediate reference. These are observed wall times under shared load. Even 4 s per pair applied to the entire primary grid would take over 28 hours. The 3D subset tests structural sensitivity without attempting population precision.

After the initial 11 spatial comparisons, an exploratory stricter test replaced average numerical shifts with the sum of the worst individual paired changes on each axis plus 1 mN. This deliberately conservative criterion tests sensitivity to rare large shifts. Its result for an individual is not a confidence bound. Only cases 74 and 79 remained lower among the 120 main cells. [followup.py](followup.py) adds a twelfth spatial pair for the −12° plateau law with 100 s as an extra recovery, and [granularity.py](granularity.py) includes both selected cases alongside the original six. These selected checks are exploratory and share the same geometry. [Strict table](results/strict.csv) · [Hybrid comparisons](results/hybrid.csv)
