# Task 9 · When does backing off lower the later pull force?

**No detectable advantage came from timing the retreat to a break.** Backing off sometimes lowered the later peak compared with continuously advancing. But moving the same distance at a different time gave nearly the same average result in every tested setting. This matters for deciding whether a break sensor adds value.

[Sign map](results/sign-map.png) · [All effects](results/effects.csv) · [Identifiable claims](claims.md) · [Methods and sources](methods.md) · [Task 9 handoff](../../task-9-handoff.md)

These are virtual predictions on one guided human incisor geometry. A prescribed partial break triggers a comparison. The biochemical response and the separation law are uncertain. The sign map cannot tell us how often a particular pattern occurs in a person.

## Read the map

![Paired force differences across five strain laws, three orientation shifts, four recovery periods and two weakening models](results/sign-map.png)

Read across one row to see how the time spent resting before the final pull changes the result. Read down a column to change the assumption about how stretch affects cutting. The middle panels use the original fiber directions. In the bottom row, cutting makes the attachments easier to break as well as less stiff. A negative number means a smaller peak after retreat. One millinewton (mN) equals 0.001 N.

- **Short recovery.** At 2 s with stiffness loss alone, all 15 combinations of direction and law raised the mean peak by 3.40–6.04 mN. None of the 30 short-recovery cells, including strength loss, showed a resolved decrease.
- **Longer recovery.** At 60 or 100 s with strength loss, the protective, intermediate-minimum and plateau laws lowered the mean peak for the −12° and original orientations. Acceleration raised it and the flat law left it within resolution. With the +12° shift all ten models were within resolution at each of those times.
- **Dependence on strength.** In the main stiffness-only grid the only resolved decreases occurred after 100 s at −12° with protection or a plateau. A flat law with matched access never produced a resolved decrease in the main grid. [Cross-model agreement](results/agreement.csv)

Of the 120 main cells, 52 were higher, 18 lower, 44 within resolution and 6 overlapped a boundary. These counts describe the chosen grid. The study has no data-based probability for each assumption. No tested combination of angle and recovery gave a decrease across all five kinetic laws and both weakening models.

## Holding everything else fixed

The following comparisons use unmodified fiber directions, 60 s recovery and cleavage-dependent strength. All use the same 155 pairs with a confirmed partial loss. The last column describes precision in the estimated mean. The preceding column describes variation across individual synthetic pairs.

| Effect of stretch on cutting | Mean change, mN | 5th–95th percentiles, mN | 95% Monte Carlo interval, mN |
|---|---:|---:|---:|
| Slows cutting | −1.853 | −2.739 to −0.344 | −1.972 to −1.735 |
| Leaves cutting unchanged | +0.279 | +0.233 to +0.324 | +0.275 to +0.283 |
| Speeds cutting | +2.056 | +0.665 to +3.002 | +1.931 to +2.182 |

Under the original Task 8 protective rule with stiffness loss alone, the 2 s increase was +4.178 mN (95% Monte Carlo interval +4.119 to +4.237). Across all 160 assigned cases it was +4.048 mN. The five missed cases had identical advance and retreat trajectories. The [Task 8 result](../../motor/v1.0.0/README.md) used a different set of 40 challenges, including artifacts and shams. [Regression against those same runs](results/regression.csv) reproduced their peak values within 0.00000001 N.

**Why does rest matter?** The ligament model retains a memory of how it was loaded. In a short rest, that history raises the subsequent reaction in many retreat cases. As the memory fades, small differences in the amount cut can dominate. If stretch protects collagen, relaxing the ligament can allow more cutting. If stretch speeds cutting, the same motion can have the opposite effect.

## What survived closer checks?

1. **Timing.** Across the 120 main and 40 additional scenarios, mean retreat minus equal-motion replay ranged from −0.037 to +0.095 mN. Each 95% Monte Carlo interval lay inside its resolution band. Between 88 and 128 pairs per scenario had equal travel and different retreat times. Individual responses could still go either way. [Timing rows in effects](results/effects.csv)
2. **Numerical uncertainty.** Confirmed mean screens were 1.000–1.196 mN, including an assumed 1 mN sensor increment. Monte Carlo standard errors ranged from 0 to 0.219 mN. One individual mesh change reached 10.55 mN. A stricter test based on maximum individual shifts left just **two** decreases in the main grid, both requiring a protective plateau, a −12° shift, strength loss and 60 or 100 s recovery. Those mean changes were −3.596 and −3.845 mN, about 0.02% of a simulated 19.7 N peak. Their timing contrasts were +0.049 and +0.047 mN. [Strict check](results/strict.csv) · [Resolution runs](results/refinement.csv.gz)
3. **Spatial mechanics.** In those two cases, splitting the failure units from 48 to 96 preserved the mean decreases, about −3.4 and −3.7 mN. One corresponding 3D conditioning challenge gave −2.81 and −3.05 mN after transferring the state to the reduced pull model. At the original angle and 60 s with strength loss, that same realization gave −1.96, +0.28 and +2.27 mN for protection, flat and acceleration. The 3D test covers conditioning. Separation still uses a reduced model. [Spatial runs](results/hybrid.csv) · [Split patches](results/subpatches.csv)
4. **Real-world uncertainty.** The intact reduction previously deviated by up to 11.2 mN from the Task 6 simulation. That mismatch cannot be converted into a bound on paired extraction error. Human variability, large-motion contact and the true separation law remain unmeasured. The model supports conditional signs only. [Task 6 calibration](../../intact/v1.0.0/calibration.md) · [Task 8 intact check](../../motor/v1.0.0/results/intact_check.csv)

## Can other mechanisms give the same force?

Yes. A strain-independent reaction combined with an assumed decrease in local enzyme access reproduced the protective force history, cleavage and final peak exactly. This was a constructed counterexample. With constant access and the same prescribed breaks, flat chemistry reproduced the conditioning trace to 0.021 mN root mean square error. Its absolute final peaks differed by 5.44 mN RMS, while paired effects differed by 0.39 mN RMS. Force alone cannot identify the biochemical mechanism. [Comparison](results/rivals.csv) · [What would distinguish them](claims.md)

## Files and reproduction

The [screen](results/sensitivity.csv) ranked fiber direction, kinetic law and recovery highest by mean absolute effect over the chosen ranges. The [methods](methods.md) explain the design, computational costs, provenance and error budget. The [run script](run.sh) reproduces the release from the repository with the listed dependencies.

- [Screen inputs and responses](results/screen.csv.gz) and [final design](results/cases.csv)
- [Matched runs](results/paired.csv.gz), [effect distributions](results/effects.csv) and [3D histories](results/spatial_history.csv)
- [Held-out bead errors](results/bead_scores.csv) and [withheld scleral radial rates](results/fibrils.csv)
- [Claim register](claims.md) and [handoff](../../task-9-handoff.md)
