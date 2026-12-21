# Task 9D · How much could temporary relaxation help?

[Plan frozen at 731f7c4](plan.md) · [Model, input sources and data guide](methods.md) · [All targets](results/targets.csv) · [Handoff and reproduction](../../task-9d-handoff.md)

**In a virtual incisor starting at 2% peak fiber strain, temporarily removing all resting strain during a 16 h soak reduced the later peak by 24.5% if stretch protected collagen. A fresh batch gave 23.5%.** The enzyme had stopped and we had restored the strain offset before the pull. Both copies began in the same state. Changing the assumed biology reversed the result. The intervention requires hypothetical control of every attachment. Whether moving a tooth can deliver the necessary relief is the question for Task 9E.

![Simulated cleavage, area and peak versus temporary relief. At 16 h full relief lowers the peak under protection, has little effect at a flat rate and raises it under acceleration.](results/relief.png)

The horizontal axis gives the fraction of each attachment's resting strain removed for the entire soak. Positive reduction means an easier later pull. The vertical scales differ across durations. All curves meet at complete relief because the laws share a relaxed rate. The access-only curve lies exactly under protection by construction. The reported newtons apply only to the [guided model](methods.md), given the [Task 6 validation failures](../../intact/v1.0.0/calibration.md).

## 1 · Different starting conditions

First we repeated the previously inspected [Task 9B comparison](../../3d-study-roadmap.md#after-task-9b) before adding two intermediate levels. All 512 archived A/B rows agreed within 3.6×10⁻¹⁵ absolute. [64 matched seeds per level](results/starts.csv) · [Patch tensions](results/local.csv.gz) · [Starting intervals](results/starting_summary.csv)

| Peak strain | Sum of initial patch tensions, N | Passive vehicle peak, N | Passive enzyme peak, N | Cleaved pool, % | Connected area, % |
|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 19.481 | 7.778 | 35.13 | 72.16 |
| 0.5% added | 0.044 | 19.409 | 8.280 | 33.57 | 74.25 |
| 1% | 0.088 | 19.335 | 8.835 | 32.05 | 76.38 |
| 2% | 0.175 | 19.177 | 9.965 | 29.11 | 80.85 |
| 3% added | 0.263 | 19.009 | 10.957 | 26.37 | 84.26 |
| 4% | 0.350 | 18.831 | 11.854 | 23.84 | 87.09 |

Tensions sum magnitudes. Axial projections balanced within 10⁻¹¹ N. For [0 minus 2% by seed](results/start_differences.csv), the enzyme change was −2.187 N [−2.335, −2.051], or 21.94% lower. Vehicle moved in the opposite direction, +0.304 N [0.285, 0.321]. The interaction was −2.491 N [−2.640, −2.354]. These are 95% intervals for simulated means. The teeth also entered extraction with different offsets. This comparison alone cannot estimate the effect of transient relief.

## 2 · Identical starting conditions

The primary comparison starts all arms at 2% peak prestrain. Relief scales the offset only during exposure. A is passive vehicle, B passive ColG, C ColG with relief, D vehicle with relief. After enzyme shutoff, restore the remaining natural offset, return to zero over 1 s, recover for 2 s and pull at 0.1 mm/s. All damage and viscoelastic memory carry forward. There is no extraction advance during exposure.

| Assumption at 16 h | Full relief vs B, main mean reduction [95%] | Reserved check [95%] | Best tested setting |
|---|---:|---:|---|
| Stretch slows cleavage | 24.53% [23.25, 25.86] | 23.49% [22.31, 24.68] | Complete relief |
| Stretch changes access alone | 24.53% [23.25, 25.86] | 23.49% [22.31, 24.68] | Complete relief |
| Strain-independent cleavage | Within 0.001% of zero | Within 0.001% of zero | No resolved advantage |
| Stretch speeds cleavage | −24.25% [−26.10, −22.51] | −22.70% [−24.49, −21.05] | No relief |

[All means and uncertainty](results/curves.csv) · [Paired effects in original units](results/paired.csv). These are the best tested levels in each reference curve. Neither the finite grid nor the assumed hazards establish a global maximum. Under protection at 16 h, the main full-relief gains for 0, 0.5, 1, 2, 3 and 4% starts were 0, 7.58, 14.46, 24.53, 33.23 and 39.89%. The check gave 0, 7.70, 13.79, 23.49, 31.93 and 37.98%. Other levels used 32 draws per batch. The 2% reference used 64.

### Did extra cuts matter?

| Main 16 h protective case | Passive B | Full relief C | Paired change [95%] |
|---|---:|---:|---:|
| Initially accessible sites cleaved | 29.10% | 35.13% | +6.03 percentage points [6.00, 6.05] |
| Connected area | 80.77% | 71.08% | −9.69 percentage points [−10.83, −8.58] |
| Later peak | 10.027 N | 7.568 N | −2.460 N [−2.609, −2.320] |

All 64 main and 63 of 64 check pairs showed extra cuts, less connected area **and** a lower peak. All 128 had lower peaks. The main stiffness and separation-energy proxies fell by 11.49 and 11.22 percentage points. Whole-procedure peak also fell by 2.460 N, net root work by 0.276 mJ and time to release by 0.114 s. At 1 h the gain was 2.15% (2.16% check), with no additional area loss. Weaker surviving connections can change the peak before any patch detaches.

**Controls.** Main B−A was −9.278 N [−9.511, −9.054] under assumed potency. D−A was zero. The policy interaction equaled C−B. Replaying both actual trajectories on vehicle gave −2.459 N [−2.609, −2.319] for the adjusted contrast. The check gave −2.269 N unadjusted and −2.268 N adjusted. The simulated effect persists after accounting for root drift. A response to local enzyme access alone gives the same mechanics. Force cannot decide between those explanations.

**One matched case.** In protect-20-16, seed 95000, the initial tension sum was 0.1674 N. Full relief took it to zero through shutoff. Cleavage rose from 29.33% to 35.13%, chemical losses from 16 to 19 of 48 and connected area fell from 67.17% to 61.84%. Restoration brought summed tension to 0.0731 N. The peak fell from 7.826 to 6.352 N. Fiber energy changed by −0.000377 mJ on imposition and +0.000170 mJ on restoration. Both arms received 8.656 equivalent active hours. With only 25% commanded relief, the same seed showed more cleavage but no extra disconnections. [Regional steps](results/events_main.csv.gz) · [Subsequent pulls](results/pulls_main.csv.gz)

## 3 · How much relief would matter?

The primary 5% reduction is an assumed engineering test. There is no validated clinical threshold. Use 100 × mean(B−C) / mean(B) on matched pulls. [Targets](results/targets.csv) require both batches to clear the threshold after simultaneous 95% uncertainty over the five levels **and** numerical margins. Values below are the smallest levels tested that passed under protection or the equivalent access model at 2% peak strain. A dash means no tested level qualified.

| Duration | 1% target | 5% target | 10% target | 20% target |
|---|---:|---:|---:|---:|
| 1 h | 75% | — | — | — |
| 4 h | 25% | 100% | — | — |
| 16 h | 25% | 50% | 75% | 100% |
| 16 h, strict worst numerical shifts | 50% | 75% | 75% | — |

No positive target passed under the flat or accelerating law. At 16 h, 25% commanded relief appeared sufficient for 5% on raw means (6.32% and 5.74%). The adjusted lower limits were only 4.45% and 4.30%. At **50% relief** the gains were **12.25% and 11.61%**, with adjusted lower limits of 10.03% and 9.58%. This supports the 5% target. At 75%, they reached 18.46% and 17.53%. The [adjacent gains](results/increments.csv) under protection at 16 h were all positive beyond the combined margins. No plateau or sign reversal was resolved along that curve. Flat increments stayed within resolution. Acceleration reversed the direction of benefit.

For 9E compare integrated tension on the **same surviving attachments** with and without movement, using common chemical weights to avoid crediting tissue loss. The 50% command yielded 50.01% relief by that metric and 51.39% using each arm's actual surviving tension. Equal global relief can conceal different spatial patterns. Recompute cleavage, support and the final pull for each feasible path.

## 4 · Where this result fails

- **Support mapping.** Keeping only fiber softening gave a best reduction of 4.20% / 4.19%. Also reducing strength gave 14.43% / 14.43%. Allowing disconnection raised the reference response. Fragile versus resistant thresholds gave 33.56% versus 14.43% in the main screen. With 96 patches, paired and separate thresholds yielded 24.54% and 23.50%. These are structural assumptions.
- **Persistence and access.** With an enzyme half-life of 0.5 h the best main gain was 1.64%. With prestress halving every 0.5 h it was 2.05%. Favoring cervical versus apical access gave 12.03% versus 4.87%. Long persistence gave 36.18%. These sensitivity screens at 2% used 32 draws per batch. The uniform-access reference is one possibility.
- **Early release.** No early release occurred in the primary curves. In mixed, 5 main and 0 check B teeth released early. At 25% relief the corresponding C counts were 15 and 11. At 50% and above all 32 C teeth in each batch released before pulling. In exhaust every enzyme arm released. In high, full relief left only 27 and 31 pairs. Partial-pull means are selected and cannot earn target claims. [Counts and common-subset estimates](results/curves.csv) retain missing peaks. No final pull was censored.
- **Numerical error.** Main full-relief peak SD across simulated differences was 0.601 N and Monte Carlo SE was 0.074 N. The numerical band was ±0.090 N including the 0.001 N floor. Time contributed 0.000016 N and geometry 0.08884 N. The strict margin was ±0.564 N. A post-grid [joint time and mesh refinement](results/joint.csv) gave 23.93% and 22.86% reduction. The main direction survived, while the 20% target depends on the margin rule.
- **Evidence boundary.** These draws share one anatomy. No independent donor variability was estimated. [Measured ligament stretch](https://link.springer.com/article/10.1007/s10237-021-01493-x/tables/1) does not establish the simulated 2% fiber state. The [pig study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) compared enzyme with vehicle. It cannot validate a motor benefit. The [9C evidence gap](../../independent-checks/v1.0.0/claims.md) remains.

**Roadmap recommendation.** Keep the planned feasibility and biology checks separate. Give 9E explicit 50% and 75% integrated relief benchmarks and test the fast-decay and stiffness-only failures alongside the motivating case. Keep 9F even if the movement succeeds. The direction of the biological effect is still open.
