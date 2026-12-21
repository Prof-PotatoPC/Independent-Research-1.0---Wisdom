# Task 9E · Can tooth motion deliver the relief assumed in 9D?

**Bounded tooth motion relieved about 11% of integrated tension in the simulated incisor. Neither 9D relief benchmark was reachable within the tested mechanical limits.** The later pull averaged 2–3% less force, but the decrease did not clear the numerical uncertainty test in both batches. The assumed 5% force target failed.

[Plan at 08a9fac](plan.md) · [Mechanical proof](methods.md) · [Inputs and controls](data.md) · [Handoff and reproduction](../../task-9e-handoff.md)

## Matched comparisons

Start both copies at the same **assumed** 2% maximum resting fiber strain. During a 16 h exposure, compare passive waiting with finite motion under the assumed protective law. Stop chemistry before return and the common axial pull. The two batches each contain 32 unused simulated draws on one FDI 31 geometry. They are independent of the eight draws used to set the encoder targets. The human geometry is adapted from [Díaz, Ferro Sanchez and Campo](https://doi.org/10.17632/97c3pf8h2h.1). The [pig experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) supplies an exposure duration, with no motor comparison. None of the force changes here are human measurements.

![Paired relief and force effects with sampling intervals](results/comparison.png)

Each entry below gives main / reserved means. Relief compares time-integrated tension on attachments still connected in both arms using the passive chemical weights. Negative C−B favors motion. The last column is 100 × mean(B−C) / mean B. [Paired estimates and 95% intervals](results/effects.csv) · [Arm means](results/means.csv)

| Motion | Relief, % | Later peak, N | C−B, N | Peak reduction, % |
|---|---:|---:|---:|---:|
| Passive waiting B | 0 / 0 | 10.017 / 9.876 | 0 / 0 | 0 / 0 |
| Axial recentering | 0.0042 / 0.0043 | 10.017 / 9.876 | −0.00007 / −0.00018 | 0.0007 / 0.0018 |
| Translation | 7.10 / 7.13 | 9.945 / 9.860 | −0.073 / −0.016 | 0.72 / 0.16 |
| Rotation around origin | 2.43 / 2.02 | 10.042 / 9.871 | +0.024 / −0.005 | −0.24 / 0.05 |
| Rotation around (0,0,−5) mm | 3.25 / 3.14 | 9.718 / 9.755 | −0.299 / −0.122 | 2.99 / 1.23 |
| **Combined, full information** | **10.80 / 10.75** | **9.734 / 9.652** | **−0.283 / −0.224** | **2.83 / 2.27** |
| Fixed encoder | 9.66 / 9.83 | 9.712 / 9.675 | −0.305 / −0.201 | 3.05 / 2.03 |
| Encoder, 10× error and quantization | 9.64 / 9.82 | 9.699 / 9.672 | −0.318 / −0.204 | 3.18 / 2.06 |
| Combined holds in reverse order | 9.54 / 8.96 | 9.703 / 9.626 | −0.314 / −0.250 | 3.14 / 2.53 |

The combined search minimized tension. Other paths sometimes gave larger peak reductions. Reversing the same closed trip preserved both translation and angular travel. No timing advantage is claimed. Only 6/32 and 10/32 axial controllers latched. The original ideal 9B controller also gave changes smaller than 0.001 N ([main](results/legacy_main.csv), [reserved](results/legacy_check.csv)). It does not satisfy a finite speed limit at a jump.

### What is established about the two targets?

* **Mechanical result.** The actual site directions and lever arms exclude a simultaneous shortening of every initially loaded chord, even for finite poses inside the box. The proof uses all 5,128 intermediate sites and repeats on 10,008 refined sites. A separate, conservative tension bound gives a maximum **upper limit** of 34.79% across the 64 reference draws and below 35.20% across their numerical refinements. Thus even arbitrary bounded motions fall short of 50% and 75% for these discrete passive histories under protection and the no-rupture constraint. This result depends on the box, geometry, initial offsets, support thresholds and law. [Derivation and scope](methods.md) · [Main bounds](results/pairs_main.csv) · [Reserved bounds](results/pairs_check.csv)
* **Search result.** Full-state relief was 10.80% [10.34, 11.27] and 10.75% [10.26, 11.24]. The mean shortfalls were **39.20 / 39.25 percentage points** to 50%, and **64.20 / 64.25** to 75%. Under each arm's own chemical weights the corresponding relief was 9.75 / 9.69%. The search found no global optimum. [9D](../../relaxation/v1.0.0/README.md) imposed uniform relaxation directly. Its 50% and 75% were the first tested levels clearing the assumed 5% peak criterion under two numerical rules. They are not necessary conditions for every spatial pattern.
* **Later peak.** The main C−B interval was −0.479 to −0.094 N and the reserved interval −0.414 to −0.043 N. Peak reductions had 95% intervals of 0.94–4.73% and 0.43–4.17%. After adding the numerical margins, upper C−B limits became −0.039 and **+0.048 N**. The direction therefore failed the joint decision rule. Even the main decrease failed the strict maximum-shift sensitivity. The encoder also failed the two-batch sign check (upper limits −0.101 and +0.029 N). All intervals are pointwise simulation bootstrap results, separate from model or donor uncertainty. [Resolution table](results/resolution.csv)

## What moved and what tightened?

At unit specimen scale, summed initial tension was 0.17544 N. The ligament exerted (0.00749, 0.00588, approximately 0) N and (0.00052, −0.01382, −0.00415) N mm about the Task 5 origin. The support provides the exact opposite wrench. **Free rest equilibrium fails** for the inherited offsets. Guided rest balances all six components. [Balance results](results/balance.csv)

In the main batch, passive versus combined total live tension integrated to 2.179 versus 1.973 N h. Restricting both to common survivors and passive weights gave 2.152 versus 1.921 N h. The reserved values were 2.166 versus 1.959 and 2.135 versus 1.906 N h. Average starting totals were 0.17572 / 0.17549 N. No severed attachment earns relief. In the combined comparison 61.4 / 60.8% of shared patch area-time relaxed and 38.6 / 39.2% tightened. Worst sampled live-site strain was 4.32 / 4.58%, versus a 2% maximum at rest. [Per-run results](results/runs_main.csv) · [Reserved runs](results/runs_check.csv)

![Unwrapped site maps of integrated tension change](results/regions.png)

Positive relief below means a smaller integral. These regional ratios pool common integrals across draws. The largest increase occurred near the apex despite substantial middle-third relief. [Regions](results/regions.csv) · [Individual site changes](results/site_changes.csv) · [Site values](results/sites.csv.gz)

| Third | Combined relief, % | Encoder relief, % | Combined area-time tightening, % |
|---|---:|---:|---:|
| Cervical | 8.31 / 8.07 | 5.83 / 5.97 | 41.4 / 41.2 |
| Middle | 83.27 / 82.95 | 87.46 / 87.48 | 1.3 / 1.7 |
| Apical | −23.43 / −23.16 | −25.64 / −25.45 | 88.3 / 90.0 |

### Three matched examples

Selected after analysis from the 64 combined comparisons to show the extremes. Treat these as illustrations. [Saved poses and forces](results/example_paths.csv.gz) · [Pull traces](results/example_pulls.csv.gz)

| Seed | Selection | Relief | B → C peak | Change in connected area |
|---|---|---:|---:|---:|
| 96221 | Highest relief | 13.77% | 9.500 → 9.400 N | −2.84 percentage points |
| 96113 | Largest peak reduction | 9.58% | 11.220 → 9.590 N | −5.94 percentage points |
| 96217 | Largest peak increase | 10.51% | 8.998 → 10.225 N | +5.12 percentage points |

In seed 96217, cleavage increased by 0.96 percentage points, yet **more** area remained connected. Which patches crossed their thresholds mattered. Across batches the peak fell in 22/32 pairs each and rose in the remaining 10/32. Average cleavage increased by 0.94 / 0.95 percentage points. Connected area fell by 1.73 / 2.23 points. Average net work changed from 1.055 to 0.995 mJ and 1.050 to 0.984 mJ. The final peak was also the whole-procedure axial peak in these reference comparisons.

## Does the advantage survive the controls?

* **Motion without enzyme.** Vehicle motion itself changed the later peak by −0.058 / −0.055 N. Subtracting the vehicle policy effect gave −0.225 / −0.170 N. Subtracting the corresponding vehicle path replays gave −0.224 [−0.420, −0.034] / −0.168 [−0.363, +0.017] N. The reserved interval includes zero. Matrix memory survives the 2 s recovery. A lower peak alone cannot identify extra cleavage.
* **Rapid passive relaxation.** With the starting offset halving every 0.5 h, waiting left just 0.130 / 0.125 N h on common survivors. The four long combined holds increased that by about 0.6%. The persistent-state encoder produced over three times the passive integral. After seeing this failure, we also scaled the first trained target by the exact assumed decay every tick. This exploratory path recovered 12.58 / 12.58% of the small remaining integral, about 0.016 N h. The later peak fell by only 0.055 / 0.010 N and the reserved interval spanned −0.138 to +0.104 N. It assumes known decay. **No robust added peak benefit survived rapid natural relaxation.**
* **Support and time.** With stiffness loss alone, combined relief was 11.68% in each batch, but peak reductions were 0.73 / 0.88%. At 1 h and 4 h in the reference law, reductions were 0.39 / 0.59% and 0.39 / 1.00%. A zero-strain start has no relief denominator. The fixed encoder then increased the later peak by 4.00 / 3.33%. [Sensitivity rows](results/effects.csv) use eight matched draws per batch for each condition.
* **Biological ambiguity.** Flat chemistry gave zero additional cleavage. Its small raw peak change reversed after replay adjustment. Under acceleration, combined motion reduced cleavage and the two peak means changed in opposite directions. The constructed access-only law matched protective mechanics on the same seeds after using identical optimizer tolerances. The [Task 9C audit](../../independent-checks/v1.0.0/claims.md) still provides no independent test of added motor benefit. The [Task 6](../../intact/v1.0.0/calibration.md) human rate and swine creep failures remain.

## Checks and boundaries

The [predeclared limits](plan.md) are synthetic. Across 5,712 assignments the continuous gap lower bound was at least 0.02277 mm above a zero-contact surface, exceeding the 0.020 mm guard. The point and angular speed bounds reached 0.02331 mm/s and 0.00161 rad/s. Continuous force and moment upper bounds stayed below 1.520 N and 6.349 N mm. The worst energy bound was below 18% of the assumed rupture threshold. No production arm released early, was censored or ruptured mechanically during exposure. Forced-stop and truncation fixtures exercise these rules. [Clearance test](results/clearance.csv) · [Archived checks](verify.py)

Four of 13,752 individual optimizer stages did not report success. Every one of the 2,272 selected block solutions had a successful best score. The maximum reference spread between three starts after fine smoothing was below 1.25×10⁻⁸ N in the objective. Reducing the tick from 300 to 75 s changed mean combined relief by less than 0.01 percentage point. Switching meshes changed it by 0.34 / 0.39 points. Mean absolute peak-contrast shifts were 0.00032 / 0.00686 N for time and 0.05416 / 0.08233 N for mesh. Individual peak contrasts shifted by up to 0.629 N after remeshing. The paired results remain sensitive to threshold crossings. [Main search](results/search_main.csv.gz) · [Reserved search](results/search_check.csv.gz) · [Numerical checks](results/resolution.csv)

The detailed site field ends at conditioning. A reduced axial model estimates the later pull. The bounds do not cover other anatomies, unmodeled contact, hardware drift, unknown fiber architecture or a different resting field. Nothing here establishes human extraction efficacy or a clinical operating range.
