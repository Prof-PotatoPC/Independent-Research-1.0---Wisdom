# Task 9C · Can the motor effect be distinguished?

[Plan frozen before the refresh](plan.md) · [Evidence and exclusions](evidence.md) · [Claim register](claims.md) · [Handoff and reproduction](../../task-9c-handoff.md)

**The reference motor redistributed tension and left the same attachments connected in all 128 pairs.** Under assumed protection it added 0.000455 percentage points of cleavage on average during a 16 h soak. The mean peak of the later pull fell by 0.178 mN against a reporting and numerical margin of 1.036 mN. This supports a narrow conclusion about this simulated controller. An intervention that relieves more of the tension remains an open question.

![Simulated mean differences with 95% simulation intervals and numerical bands. Direction changes with the rate law in a short imposed-loss test. The reference passive response is inside the band.](results/checks.png)

The two panels have different scales and different interventions. The left panel asks what happens after an imposed break during advance. The right panel asks what happens during a passive soak. All runs use a **reduced, axially guided** representation of the [FDI 31 anatomy](../../anatomy/v1.0.0/README.md), a lower central incisor. The tissue geometry derives from [Díaz, Ferro Sanchez and Campo, v1](https://doi.org/10.17632/97c3pf8h2h.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), transformed and reduced to effective attachments. These results have no calibrated human extraction scale.

## What was tested

The [plan](plan.md) fixes the comparisons, directions, tolerances and selection rule. The [Task 9](../../sign-map/v1.0.0/methods.md) and [9B](../../conditioning/v1.0.0/methods.md) methods supply equations, units, provenance, stopping and transferred parameters. M means measured or reported, D digitized, E estimated by transfer, A assumed. All new design settings, noise models, thresholds, uncertainty rules and numerical margins are A. All run outputs are synthetic. The proxy shapes are E from [fibril radial change](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) and [lung modulus loss](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4). The mechanics inherit [Task 6's empirical failures](evidence.md). No new fit or model weights.

[Experiment driver](experiments.py) uses 94000–94127 inclusive across all designs. Reuse each seed's geometry, scale factor, failure energies, noise, chemical thresholds where applicable and initial conditions across arms. Different experiments reuse seed numbers and cannot be pooled as independent samples. A single geometry and 128 draws limit cost and precision, especially for rare switches. [Adapter](adapt.py) checks the original engine hash, generalizes patch count and permits longer sampling intervals using the original absolute-time noise tape. [Regression](verify.py) compares 15 reference arm summaries to the original code.

### Passive soak

[24 designs](results/designs.csv) × 128 seeds × 5 arms = [15,360 assigned trajectories](results/soak.csv). A and B are passive vehicle and passive ColG. C and D apply the same recentering rule with ColG and vehicle respectively. E replays C's actual path on vehicle. No progressive extraction, prescribed break or mechanical rupture during soaking. Stop simulated enzyme activity, return over 1 s, hold 2 s and pull at 0.1 mm/s with the retained state. The controller reads tooth drift every 300 s until its first call at an absolute reading of 0.10 µm, recenters once and holds. Error is uniform ±0.01 µm with 0.02 µm rounding. The 10 N/mm fixture balances axial reaction. Zero net initial force permits opposing internal tensions.

In the reference, peak balanced prestrain p = 0.02, nominal hazard 0.05 per active hour, activity half-life 8 h, uniform access, persistent resting strain, matrix time constant 20.75 s. See [9B definitions](../../conditioning/v1.0.0/methods.md) for codes. Half-life 0 means constant. Law 0 protects, 1 is flat, 2 accelerates and 5 changes access alone. All links reduce fiber stiffness with intact fraction S. Links 1 and 2 reduce energy thresholds with max(0.2,S) squared. Link 2 also disconnects patches at random cleaved fractions in [0.15, 0.85]. Cleavage counts sites in the initially accessible pool, including disconnected material. Area counts connections. These outcomes can diverge.

| Reference contrast | Mean | 95% interval for simulated mean | Interpretation |
|---|---:|---:|---|
| C−B cleavage, percentage points | +0.000455 | +0.000315 to +0.000611 | Above mean numerical band 0.000062, inside strict 0.002819 |
| C−B connected area, percentage points | 0 | 0 to 0 | No extra disconnections observed |
| C−B final peak, mN | −0.178 | −0.260 to −0.098 | Within ±1.036 mN |
| B−A final peak, N | −9.300 | −9.458 to −9.142 | Enzyme alone under assumed potency and failure law |
| D−A final peak, mN | 0 | 0 to 0 | No vehicle calls |
| (C−B)−(D−A), mN | −0.178 | −0.260 to −0.098 | Policy interaction |
| C−B net work, mJ | −0.000111 | −0.000141 to −0.000083 | Descriptive boundary work |

[Paired differences](results/pairs.csv) · [Intervals](results/soak_summary.csv) · [Counts](results/disposition.csv). Mean final peaks B and C were 9.835231 and 9.835052 N. Whole-procedure peak change matched final peak change. Zero-correction and small-effect draws drive the median to 0. Duplicating C's path in vehicle gives (C−B)−(E−A) = −0.540 mN. An exploratory [second replay F](paths.py) also duplicates B's drift on vehicle. [Both paths matched](results/paths.csv) give (C−E)−(B−F) = +0.388 mN [0.268, 0.520], inside the [±1.048 mN band](results/path_summary.csv). Path matching matters. Neither comparison establishes an advantage of triggering at a specific moment.

**Sensing.** There were 86 inactive C runs, 41 calls below the noiseless threshold and one genuine crossing. No missed crossing at monitored ticks. Events between readings and after latching are unknown. [Calls](results/calls.csv) count local tension decreases and increases across the jump. At 94089 at 51,300 s true drift was −0.10134 µm, displayed −0.10. Of 40 surviving attachments, 13 relaxed and 27 tightened. B and C each lost eight chemically, retained 79.29% area and reached 9.58023 and 9.57893 N. A sensor crossing cannot establish uniform unloading.

### Which changes matter?

All numbers below are **C−B mean mN**. Secondary variants explore assumptions, with no common empirical distribution. [Full grid](results/soak_summary.csv) and [post-screen refinement](results/followup_summary.csv) report spread and intervals.

| Change from reference | Result | Interpretation |
|---|---|---|
| Zero prestrain, or 8 h prestrain half-life | 0, 0 | No correction |
| Cervical or apical access favored 1 to 0.2 | −0.271, +0.088 | Direction changes at small scale |
| Enzyme half-life 0.5 h or persistent | 0, +0.331 | Persistent becomes −1.135 on refined geometry |
| No disconnection, links 0 or 1, or resistant thresholds 0.40–0.95 | All 0 | Controller inactive |
| Fragile thresholds 0.05–0.55 | −1.089 [−4.159, +0.556] | Two pairs changed area, mean unresolved |
| Sensor every 600 or 1200 s | −0.181, −0.172 | 41 or 36 calls |
| Recovery 60 s | +0.226 | Small direction reversal |
| Flat, accelerating, protective access mimic | −0.072, +0.347, −0.178 | No robust direction across assumptions |
| 96 patches, shared or separate chemical thresholds | −0.192, −0.074 | Representing independent sites changes sensing |
| 4% peak prestrain | −2.590 [−6.583, −0.502] | Inside ±13.441 mN numerical band |

**Failure of size stability.** At 4% only 2 pairs had unequal connected area. Refined geometry gave 5 and −10.992 mN. Finer time alone gave −2.581 mN. Changing the chemical threshold of one daughter per patch gave 6 and −10.138 mN. The estimate is sensitive to a handful of discrete failures. [Follow-up](followup.py) repeated B/C for higher strain, fragile thresholds, continuous exposure and mixed release with five resolution variants (5,120 additional trajectories, same seeds). These and F are post-inspection diagnostics.

**Early release.** Persistent 0.145 h⁻¹ gave 23 early releases in each enzyme arm, no discordance, 105 paired pulls and +2.652 mN [0.342, 5.803], unresolved at ±1.415 mN. Refined geometry changed one eligibility and separate daughter thresholds left only four early releases per arm. At 0.5 h⁻¹ persistent exposure all enzyme arms released before pulling. All missing peaks stay blank. Each arm stops independently. No other final pulls were censored. Work and whole peak cover the observed duration, final force comparisons require paired pulls and scheduled cleavage requires both to reach shutoff. A conditional mean among remaining teeth can change with the population that survives.

### Short advance and prescribed partial loss

[Cases 90–92](../../sign-map/v1.0.0/grid.py) have original directions, 60 s recovery, squared strength coupling, 10 s conditioning and one imposed loss of 1–4 patches. The [guided model](../../sign-map/v1.0.0/core.py) uses a 120 N/mm actuator, 0.006 mm retreat and force-drop detection. The [runs](results/guided.csv) confirm all 128 losses per case and lower strain in all originally taut survivors at withdrawal end. All-assignment means equal confirmed means.

| Assumed kinetics | Retreat minus advance, mN [95%] | Band, mN | Versus equal-travel replay, mN |
|---|---:|---:|---:|
| Protection | −1.704 [−1.852, −1.552] | ±1.116 | −0.019 |
| Flat | +0.277 [0.272, 0.283] | ±1.001 | +0.002 |
| Acceleration | +1.982 [1.812, 2.155] | ±1.086 | +0.021 |

[Mean-based check](results/resolution.csv) reproduced lower, within and higher. All three are inside the worst-shift bands. The 96-patch means were −1.636, +0.279 and +1.906 mN. [Replay](results/guided_summary.csv) exchanges adjacent seeds' schedules, retaining 92 different-time pairs per law. All replay contrasts lie inside their bands. The prespecified loss cannot test spontaneous break detection in a passive soak.

## Independent calculation and alternative explanations

[Independent implementation](independent.py) imports no solver code. With stress-free start, zero drift and tension persist even after disconnections. For active enzyme, integrating the exponential activity gives S = exp[−0.05 × 8 × (1−2⁻²)/ln 2] = 0.648685. Vehicle has S = 1. Sum areas with thresholds above 1−S and divide by total area to obtain W. Normalized stiffness and strength are WS and WS² for this case. For the common pull solve each live patch's opening-energy equation independently by Brent's method. Evaluate the simultaneous surviving bundle immediately before each loss with analytic memory lag vτ(1−exp(−t/τ)) at speed v. Taut chord force and matrix reaction increase between losses in this limit. Take the maximum. [640 comparisons](results/analytic_errors.csv) agreed within 1.23×10⁻¹⁵ in fractions and 1.11×10⁻¹² N in peak, passing 10⁻¹⁰ absolute. This checks implementation with shared inputs.

**Can force reveal the mechanism?** Use the [separate Task 9 reference](../../sign-map/v1.0.0/core.py) with 2 s recovery and stiffness-only coupling. Compare all 200 force samples in each of two arms per seed, holding mechanical loss fixed. [Example traces](results/traces.csv) · [Per-arm errors](results/errors.csv) · [Pooled RMSE](results/rivals.csv).

| Rival to protection | Trace RMSE, mN | Largest point error, mN | Final peak RMSE, mN | Paired change RMSE, mN |
|---|---:|---:|---:|---:|
| Flat intrinsic rate with constructed access | 0 | 0 | 0 | 0 |
| Flat rate with fixed access and same loss | 0.021 | 0.063 | 5.195 | 0.379 |
| Mechanical loss alone | 0.083 | 0.207 | 76.401 | 0.378 |

No action times changed. Survival depends on the integral of intrinsic rate × local activity. Moving the entire protective multiplier into activity preserves the product and each subsequent mechanical state. The mimic used 9.397 equivalent active seconds versus 10. The 16 h mimic also matched B/C mechanical logs and pull traces within 10⁻¹⁰. This constructed identity shows ambiguity. The two other rivals miss absolute peaks, and no noise likelihood or fit to measured motor traces was available.

## Reading uncertainty

[Summary code](summarize.py) uses 5,000 bootstrap draws with generator 9477, resampling complete seeds, or 64 adjacent seed blocks together for the short experiments. Recompute each eligible mean per draw. Columns p5–p95, p2.5–p97.5 and p0.5–p99.5 are 90%, 95% and 99% intervals for simulated means. SD is spread across cases. Bootstrap SD estimates Monte Carlo SE (reference peak 0.041 mN, case SD 0.470 mN). No multiplicity correction. Donor variation is unknown. Variation across model assumptions has no probability weighting.

[Resolution](results/resolution.csv) sums the larger of mean absolute within-pair shift and absolute eligible mean shift over time and mesh, plus an assumed 1 mN reporting floor for peaks. Strict replaces each contribution by its maximum absolute common-pair shift. Eligibility switches are counted separately. An entire 95% interval beyond either side, inside, or crossing a boundary gives lower or higher, within, or unresolved. The floor is a reporting choice with no clinical calibration. The reference time and mesh contributions are 0.0023 and 0.0334 mN. A result inside a band cannot prove equivalence.

Soak steps 300→75 s also refine pull steps 0.002→0.0005 mm. Guided steps 0.05→0.025 s also refine pull integration. Mesh changes intermediate to refined source geometry at 48 attachments. [Angular splitting](../../sign-map/v1.0.0/granularity.py) halves each parent by median angle, conserves area, inherits mechanical thresholds and preserves prescribed losses. Separate-threshold sensitivity redraws only the second daughter's chemical quantile with seed + 400000. This changes the physical failure model, so it stays outside the numerical band. The checks do not establish continuum convergence or resolve unmeasured anatomy.
