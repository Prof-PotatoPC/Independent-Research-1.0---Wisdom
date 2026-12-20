# Task 9 · What the evidence can identify

[Results](README.md) · [Assumptions and design](methods.md) · [Task 3 transfer limits](../../cleavage-rules/v1.0.0/transfer-notes.md)

| Question | Status | Evidence and limits |
|---|---|---|
| Does the modeled withdrawal unload survivors? | Supported within the guided challenge | Each confirmed run reduced the active strain of every originally taut survivor at withdrawal end relative to pre-loss. [Per-seed counts](results/paired.csv.gz) and [Task 8 local tension checks](../../motor/v1.0.0/results/local_forces.csv). Rotation and alternate attachment paths are outside this test. |
| Does backing off reduce the mean final peak? | Conditional | The sign depends on kinetics, fiber orientation, recovery and strength coupling. The central-angle 60 s example changes sign under alternative rate laws. [Map](results/sign-map.png) |
| Is timing to a break advantageous? | No detectable mean benefit in these designs | All 160 equal-travel, different-time comparisons fit within their bands. This says little about timing relative to truly endogenous, repeated rupture or about individual responses. [Effects](results/effects.csv) |
| Does protection explain a measured drop in force? | Mechanism unidentifiable from this output | The detector can see relaxation and mechanical loss. Protection and varying local activity give identical simulated outputs. [Alternative histories](results/rival_example.csv) |
| Can an enzyme with a constant intrinsic rate explain the simulated forces? | Yes with constructed access. Partial match with fixed access and prescribed mechanical loss | For 160 matched assignments in the reference case, flat chemistry and identical mechanical breaks give peak RMSE 5.44 mN and paired-change RMSE 0.39 mN. Vehicle gives 76.76 and 0.39 mN respectively. No parameters were refitted. [Rival table](results/rivals.csv) |
| Is there a most likely native PDL law or a human benefit? | Unresolved | No matched human active enzyme, local cleavage and strain series or independent retreat trial. Repeated synthetic seeds and scaled copies of one incisor cannot estimate donor variance. [Evidence audit](../../evidence/v1.0.0/search-log.md) |

## Why the access ambiguity survives the motor test

For each initially accessible site, survival depends on the integral of k₀ c(t) r(strain). Take matched activity c = 1 and a protective multiplier r. A second model with intrinsic multiplier 1 and local activity equal to r has exactly the same product. Under the same initial state, prescribed loss and noise, every survival update, stiffness, force reading, controller decision and subsequent peak agrees. The reference calculation checked all 200 conditioning samples in both arms for each of 160 cases. The alternative required 9.397 relative activity-seconds on average versus 10.000 in the matched case. This demonstrates non-uniqueness. It does not demonstrate that this access history occurs in PDL. [Code](alternatives.py) · [Results](results/rivals.csv)

## Repeated external comparisons

[holdouts.py](holdouts.py) reruns the [Task 7 scorer](../../coupling/v1.0.0/holdout.py) using the frozen Task 3 fits and original held-out rows. The original high-load data have already been inspected in earlier tasks. This is a reproducibility check, with no new independent test set.

- **Digitized bead survival, fraction.** At 15 pN in [Adhikari et al., Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2), the single-population constant model had time-weighted RMSE 0.037 versus 0.398 for the signed exponential over 18 scored times. At 9.4 pN in [Camp et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4), the corresponding errors were 0.065 and 0.691 across 33 scored times. The short-scale saturating single-population model achieved 0.055 there. The scorer preserves graphical upper bounds and the frozen background treatment. Times are nested observations. [Points](results/beads.csv) · [Scores](results/bead_scores.csv)
- **Reported, source-inferred fibril radial change.** At 23.9 pN per monomer in [Flynn et al., Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/), the withheld mean was +0.0023 nm/s (SD 0.001, n = 3). With the fitted background, the signed exponential predicted +0.0025 versus −0.0291 nm/s for the constant model. The sign here describes net radial change including drift. [Source-scale estimates and intervals](results/fibrils.csv)

Different observables favor different fits. Neither bead survival nor fibril radius supplies a probability for a native human ligament rate law. The [Task 6 swine creep and human rate discrepancies](../../intact/v1.0.0/calibration.md) further limit force transfer.

## Measurement with the most discriminating value

The missing quantity is the **initial fraction of accessible collagen cut per unit of local active enzyme exposure**, paired by donor and region at relaxed and stretched strain in native PDL. An informative public dataset would record synchronized local activity, early cleavage, local fiber strain, vehicle background and independent mechanical loss, with uncertainties and donor IDs. Compare the initial cleavage slope divided by measured local activity before rupture and redistribution. A lower normalized rate at matched access supports intrinsic protection. Equal normalized rates alongside unequal exposure support access as the explanation. A changing force signal without corresponding chemical loss points toward mechanical history or damage. This is a measurement requirement, with no new experimental data collected.

Testing the controller itself additionally requires paired, stage-resolved force and motion histories, including equal-motion replay, identical final pull and independently labeled losses. A biochemical effect alone cannot establish the value of a sensor.
