# Task 9B · Passive conditioning before extraction

**The motor relieved some local tension, but the later pull was no easier within the resolution of this test.** In the reference simulation, 13 of 64 roots moved enough on the simulated encoder to trigger correction. Each of those 13 gained a little cleavage overall. None lost an additional attachment. In two of the 13, the subsequent force peak actually rose. The other 51 pairs were identical. These are conditional calculations on one human incisor geometry. Whether a resting human ligament has the required tension or responds to ColG this way remains unknown.

[Protocol frozen before runs](protocol.md) · [Model and provenance](methods.md) · [Handoff and reproduction](../../task-9b-handoff.md) · [All paired effects](results/effects.csv)

![Passive and corrected drift, local tension redistribution, paired cleavage and peak changes and motion controls](results/conditioning.png)

The four panels show the first active example, the surviving patches at correction, all 64 paired outcomes and three ways to account for motion. The 51 ties overlap at the origin. Negative peak changes favor unloading. In panel B, gaps include already disconnected patches. The shaded band in D belongs to the primary comparison. It gives context for secondary estimates, which have no separate accuracy guarantee.

## One matched set from start to finish

Seed **93007** was the first active completed case under the selection rule. It illustrates the distinction between relaxing a bundle, removing an attachment and lowering a force peak.

1. **Rest.** The 48 modeled bundles carried a summed 0.18466 N along their own directions. Their axial projections of +0.02531 and −0.02531 N balanced. The guide imposed no progressive pull. [Starting balance](results/balance.csv)
2. **Detection.** At 10 h 30 min the root had drifted −0.08880 µm. The simulated encoder read −0.10 µm, enough to recenter it early. No loss event was required at that instant. The passive twin crossed the true threshold at 15 h 30 min. [Call 456970](results/events.csv.gz) · [Encoder audit](results/sensor_audit.csv)
3. **Correction.** Middle patch 30 carried 3.316 mN at rest. Its tension rose locally from 2.519 to 2.521 mN over the preceding five minutes, still below its starting tension. On recentering, its strain dropped from 0.7566% to 0.7350% and tension to 2.449 mN. Its cut fraction stayed 26.146% through the instantaneous motion. Fourteen survivors relaxed and 27 tightened. The axial reaction **rose** from 0.888 to 7.500 mN. [Survivors](results/survivors.csv) · [Time series](results/example.csv) · [Patch histories](results/example_patches.csv.gz)
4. **Shutoff at 16 h.** B and C each received 8.656 equivalent hours of full local activity. C had 29.2251% cleaved versus B's 29.2234%. Both lost the same nine patches chemically and retained 77.2175% of the initial area. C had slightly lower fiber and failure-energy factors. No mechanical rupture occurred during soaking.
5. **Later pull.** Following a 1 s return and 2 s recovery, each enzyme arm lost the other 39 attachments mechanically. A and D peaked at 19.67617 N. B peaked at 9.25754 N and C at 9.25692 N. The −0.623 mN difference was below even the 1 mN reporting floor. One simulation cannot establish a benefit.

## Reference results

All means below use the same 64 assignments per arm, 16 h with persistent balanced reference strain, assumed stretch protection and discrete chemical disconnection. Cleavage is percent of the **initial accessible pool**. Area counts connected patches by reference area. The energy and stiffness columns are normalized support factors, described in [methods](methods.md). Whole-procedure tensile peak equaled final peak in every reference run. No early releases or censoring occurred here.

| Arm | Cleaved % | Area % | Fiber stiffness factor | Failure energy factor | Peak N | Net work mJ | Positive work mJ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A vehicle | 0 | 100 | 1 | 1 | 19.17713 | 2.710132 | 2.710132 |
| B ColG | 29.10785 | 80.8453 | 0.576670 | 0.411902 | 9.96463 | 1.055507 | 1.055507 |
| C ColG + feedback | 29.10821 | 80.8453 | 0.576667 | 0.411898 | 9.96455 | 1.055435 | 1.055435 |
| D vehicle + feedback | 0 | 100 | 1 | 1 | 19.17713 | 2.710132 | 2.710132 |
| E vehicle following C | 0 | 100 | 1 | 1 | 19.17762 | 2.710261 | 2.710261 |

[Arm summaries](results/arms.csv) · [Individual trajectories and terminal outcomes](results/runs.csv) · [Primary paired estimates](results/primary.csv). The average elapsed time from shutoff through confirmed release was 6.2445 s in A and D, 5.23957 s in B and 5.23947 s in C. The mean net work difference C−B was −0.00007185 mJ (95% paired interval approximately −0.000107 to −0.000038 mJ). This includes movement during conditioning and the later pull.

| Paired contrast | Extra cleavage, percentage points | Mean peak change, mN | 95% paired interval, mN |
|---|---:|---:|---:|
| C−B, additional motor policy | +0.000360 | −0.0844 | −0.1546 to −0.0191 |
| B−A, passive enzyme | +29.10785 | −9212.5 | −9453.1 to −8961.3 |
| D−A, vehicle policy | 0 | 0 | 0 to 0 |
| (C−B)−(D−A), policy interaction | +0.000360 | −0.0844 | −0.1546 to −0.0191 |
| E−A, impose C motion on vehicle | 0 | +0.4863 | +0.343 to +0.637 |
| (C−B)−(E−A), planned replay adjustment | +0.000360 | −0.5707 | −0.714 to −0.420 |
| (C−E)−(B−F), both paths matched, exploratory | +0.000360 | +0.2810 | +0.137 to +0.445 |

D never responded, so its contrast with A controls the policy but contains no motion. E follows C exactly through conditioning. A and B are both passive yet only B drifts. **After the screen** we added F, vehicle forced to follow B, to match both actual paths. C−E and B−F were −9.21307 and −9.21335 N respectively. The sign of the small residual changed. All adjustments are small compared with the primary resolution band. These controls isolate path differences without testing superiority of timing. [Matched paths](results/paths.csv) · [Effects](results/path_effects.csv)

### How much could the motor sense?

- In the reference setting, initial mean summed bundle tension was 0.17505 N with opposing mean projections of ±0.02399 N. In C, the sum fell to 0.15430 N at 4 h and 0.10503 N at 16 h. Half-lives of 8 h and 0.5 h for residual prestrain left 0.02401 N and effectively zero respectively. Neither decay scenario triggered the motor. [Tension over time](results/tension.csv)
- Only **one of 13 calls** met the true 0.10 µm threshold at the call. Seed 93055 reached −0.10487 µm at 12.25 h. Ten recently rising tensions fell on correction. Three other passive twins crossed later and nine never did. No true crossing was missed while C was still monitoring. All 51 inactive C arms nevertheless lost attachments chemically. With the finer time step, 13 called and all 13 were below threshold. A detector based on drift alone is unreliable here.
- More broadly, 399 monitored C samples showed at least one survivor increasing in tension from the previous sample. Only four coincided with a call, relieving 43 such increases. The 395 unanswered samples include arbitrarily small rises above a numerical tolerance. They are distinct from missed encoder crossings. Across corrections, 172 survivors relaxed and 361 tightened. Relative to passive ColG, mean extra cleavage was +0.002282 percentage points in the middle, −0.001951 apically and −0.000182 cervically. [Local audit](results/sensor_audit.csv) · [Regional endpoints](results/terminal.csv)

### Can the small differences be resolved?

The paired cleavage interval was **+0.000169 to +0.000584 percentage points**. The mean clears the planned numerical comparison including the full interval (±0.0000403 points). It fails the conservative largest-individual-shift check (±0.001118 points). There is no measured accuracy floor for this virtual observable. The added cutting is detectable in the model mean under these assumptions only.

The mean peak difference fails the ±1.0193 mN check even though the 95% interval excludes zero. The 99% interval includes zero. Mean absolute changes were 0.00139 mN with finer time and 0.01793 mN with refined geometry. The strict band was ±1.5948 mN. Eligibility did not change. Paired SD and Monte Carlo SE were 0.2822 and 0.0350 mN for peak, 0.000870 and 0.000108 percentage points for cleavage. These numbers describe synthetic draws. Biological variability, measurement uncertainty and model error remain separate. [Resolution](results/resolution.csv) · [Individual differences](results/pairs.csv)

## When the answer changes

Exploratory changes below use the same seeds. No model probabilities were assigned. All have 64 complete pairs except the release challenges described below.

| Change from reference | C−B cleavage, percentage points | C−B peak, mN | Interpretation |
|---|---:|---:|---|
| Stress-free, vehicle-only comparison, 1 or 4 h, or 1 µm sensor | 0 | 0 | No correction in these controls |
| Protection with only fiber softening or added energy weakening, no chemical disconnection | 0 | 0 | Drift stayed below the call threshold |
| 4% peak initial prestrain | +0.00546 | −0.887 | 60 motor calls, no added disconnection |
| 0.02 µm threshold | +0.00262 | +0.094 | All 64 calls below the true threshold |
| Strain-independent, uniform access | 0 | −0.085 | Mechanical history alone can give a similar mean force change |
| Strain-independent with protective access | +0.000360 | −0.084 | Exact mimic of intrinsic protection |
| Stretch accelerates cleavage | +0.000729 | +0.264 | Local changes of both signs contribute |
| Greater access at the apex | −0.000144 | +0.095 | Cleavage sign reverses |
| Recovery prolonged to 60 s | +0.000360 | +0.174 | Peak sign reverses without changing cuts |
| Easier chemical disconnection | +0.00111 | −4.432 | One extra loss dominates |
| Persistent activity | +0.00117 | +2.050 | One spared attachment dominates |

In the stress-free control, B and C both cleaved 35.1315% with zero drift. Vehicle alone had zero cleavage throughout. The access-only rival used 6.895 equivalent local hours in C versus 8.656 with intrinsic protection. Identical cuts and forces cannot identify which law produced them.

**Threshold sensitivity.** The apparent −4.432 mN effect (95% interval −13.817 to +0.398) depended on seed 93058 losing patch 18. The other 63 averaged +0.174 mN. In an exploratory repeat of all 64 with finer time and geometry this loss disappeared and the mean was +0.230 mN. With persistent activity, seed 93020 spared patch 35 despite more cuts overall. Refinement also introduced a loss in 93033, reducing the mean to +0.659 mN. These results do not support a stable direction. [Refinement cases](results/threshold_check.csv)

### Depletion and missing pulls

At 0.001 h⁻¹ with the reference half-life C cleaved 0.679% and never triggered. Constant full activity at 0.5 h⁻¹ would cleave 99.966% of a relaxed accessible pool over 16 h if continued. In fact all enzyme roots released early under both 0.5 h⁻¹ scenarios. Treatment stopped at release onset. No B or C final peaks exist in either case. Apparent convergence from near-exhaustion cannot be assessed using a nonexistent pull.

| Scenario | Early B / C out of 64 each | Paired pulls | Whole peak B / C, N | Mean net work B / C, mJ |
|---|---:|---:|---|---|
| Mixed, 0.145 h⁻¹ persistent | 10 / 10 | 54 | 0.12552 / 0.12770 | 0.003635 / 0.003669 |
| 0.5 h⁻¹, 8 h half-life | 64 / 64 | 0 | 0.00115 / 0.00403 | ≈0 / 1.85 × 10⁻⁷ |
| 0.5 h⁻¹ persistent | 64 / 64 | 0 | 0.00114 / 0.00409 | ≈0 / 1.91 × 10⁻⁷ |

No B/C early discordance occurred. B/A discordance was 10, 64 and 64 respectively. A, D and E always completed. No production case was censored. In the mixed case, C−B peak was +1.956 mN (−0.014 to +5.290) on the same 54 complete pairs and four-arm sets. The whole-procedure contrast over all 64 was +2.180 mN. Selection limits any claim about the later pull. [Disposition](results/disposition.csv) · [Positive work and release times](results/arms.csv)

## External endpoint

[Tohar et al., 2022, Methods and Fig. 4A](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) measured split pig premolars after 16 h, with vehicle or parent ColG and a 10 mm/min crosshead. The [digitized comparison](results/pig_endpoint.csv) gives mean PBS 197.08 N and ColG 160.37 N. Mean paired reduction was 19.04% (18.01–20.05% reading bounds), or 18.63% by ratio of means. The plot has 46 visible pairs, the text reports 44, and cross-panel jaw identities remain uncertain. No jaw-level confidence interval is inferred. [Dental audit](../../evidence/v1.0.0/source-notes/dental.md)

The simulation's B versus A reduction of **48.02%** is substantially larger. Its guided human incisor reference, assumed weakening, 6 mm/min root speed and different fixture preclude a quantitative species transfer. This was a descriptive comparison without fitting. The pig study did not test a motor. Neither human extraction force nor native PDL cleavage has been validated here.
