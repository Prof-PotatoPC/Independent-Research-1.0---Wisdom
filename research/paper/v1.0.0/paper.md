# Ligament strain, collagen cleavage and the force required for a later tooth pull

> A computational study of enzyme exposure and timed unloading in a guided human incisor

## Abstract

**Objective.** Stretch could alter how quickly an external collagenase cuts collagen. If so, briefly relaxing a ligament might change the force required to detach it later. We asked whether the available measurements identify that response in native periodontal ligament (PDL), whether unloading adds to passive exposure, and whether synchronizing motion with a break matters.

**Methods.** We audited 18 source records, compared predictions on their original assay scales and simulated paired histories on one reconstructed mandibular incisor. The original simulations compared fixed strain and event-triggered retreat. Later analyses tested a 16 h passive soak, hypothetical uniform relief and bounded rigid motion. We retained chemical damage and mechanical memory through a separate axial pull.

**Results.** No reviewed native PDL comparison isolated the strain response of externally supplied parent collagenase G (ColG). The mean pig root peak was lower after ColG than after vehicle, but strain was uncontrolled [6]. In the first guided benchmark, retreat unloaded taut survivors yet raised the later peak by 4.03 mN in 31 confirmed pairs. Equal-travel replay showed no resolved timing benefit. In two batches of 32 virtual pairs, the best searched family for integrated relief reduced tension by 10.80% and 10.75%. Later peak differences were −0.283 and −0.224 N. The reserved 95% upper limit reached +0.048 N after numerical allowance. Twenty of 64 peaks rose despite greater cleavage and less integrated tension.

**Conclusion.** This model establishes a limit on simultaneous unloading within specified mechanical constraints. It does not establish a reliable force advantage. Matching strain-dependent chemistry and local enzyme access reproduced the same cuts and forces. The most informative missing measurement is early native cleavage per active local enzyme and accessible substrate at measured strain.

### Scope of the study

Public data and computational experiments only. Intervals for simulated means describe variation across assumed input draws on one geometry. They do not estimate uncertainty across patients. The article includes a claim audit and all 16 archived figures. The accompanying release contains the simulation records and interactive viewer.

---

# Three questions require three comparisons

The periodontal ligament transmits load from the root to its socket. When a loaded attachment fails, a force sensor can register a drop while surviving attachments stretch further. A reduction in the external force, a decrease in internal tension and cleavage of collagen therefore require separate observations.

Experiments in excised pig jaws provide a motivation. Parent ColG treatment preceded a lower mean extraction peak than buffer [6]. That comparison does not reveal whether stretching native collagen changes its susceptibility to cleavage or whether motion adds anything to waiting. Other assays measure the persistence of tethers [1,2], changes in fibril stiffness [3], relaxation of tendon [4] or loss of lung fiber modulus [5]. Each can respond to processes other than first cleavage.

## Study questions and estimands

| Question | Matched contrast | Outcome and direction |
|---|---|---|
| Does stretch change cleavage? | Stretched versus relaxed native PDL at equal local active exposure, each corrected by vehicle | Ratio R of early fractional rates. Below one indicates slower cleavage |
| Does unloading add to exposure? | Enzyme plus unloading C versus passive enzyme B, checked against vehicle motion | Later peak C − B in N. Negative favors motion |
| Does timing matter? | Retreat triggered by a break versus a differently timed retreat of equal travel | Paired peak difference in mN. Negative favors triggering |

The original protocol specified the fixed-strain question and a short retreat during advance. It also required a continued-advance comparator. After those results, a dated addendum introduced the passive-soak question. The starting-state pattern seen in those runs motivated the later common-start, motion and mechanism studies. We kept these extensions exploratory even when their computational criteria were fixed before generating new draws. None was externally preregistered.

## What counts as evidence

An experimental result applies to its preparation and observable. A held-out simulation tests numerical or predictive consistency under its assumptions. A mechanical inequality can exclude a motion in its stated domain. These three kinds of result have different implications for biological inference.

The analysis follows the original protocol and addendum in the release. The early conceptual model and synthetic browser prototype are retained for provenance. Their assumed force scales and effect estimates do not enter any pooled result.

---

# Evidence selection and comparison

## Reconstruction of the observations

We used the archived evidence search and its update. The update recorded 47 Europe PMC hits across nine queries, 40 distinct index records, and 101 ranked web results across 15 queries including duplicates. Title dispositions, source checks and exclusions remain available. This bounded search cannot prove that no other evidence exists. The 18 retained source IDs have 16 family labels. A label tracks possible overlap and does not establish an independent cohort.

**Input provenance.** M denotes measured or source-reported values, including explicitly identified source inferences. D denotes digitization from primary figures. E denotes an estimate transferred across preparations or tissues. A denotes an assumption. All simulated trajectories, computed contrasts and bounds are derived. Unknown precision remains unknown. Graph reading ranges, experimental dispersion, sampling intervals and numerical margins are reported separately.

For molecular curves we retained original graph calibrations, repeat readings, background controls and one-sided limits near the graphical floor. We estimated bead survival under constant, exponential and saturating response families with the original calibration assignments. Single-phase, phase-mixture and tether models changed the observation process. We scored omitted loads on the survival-fraction scale using root mean squared error (RMSE), weighting by the time span around each observation. We also inspected equal weights and scaled residuals. Censored points penalized predictions only above the graphical bound.

For fibrils we compared signed source-inferred radial drift in nm/s. We omitted one static tendon or constant-stress lung condition at a time. Cyclic and static loading were kept separate. A fitted force-decay rate and a normalized modulus are distinct endpoints. Neither became a chemical rate by unit conversion.

## Independence and model selection

The high-load conditions had already been inspected in earlier tasks. Their omission tests extrapolation, without blind confirmation. Pooled curves lack the raw run identifiers needed for donor holdout. Repeated readings, alternative models, time points and regions do not count as additional independent datasets.

We assigned no direct dental likelihood weight to a mismatch of enzyme, substrate, loading or endpoint. No comparable target observations or defensible transfer likelihoods supported a pooled Bayes factor. We therefore report within-assay prediction errors and directional constraints, plus sensitivity to proxy weights and priors. Claim IDs F01–F15 link each conclusion to its evidence and to a result that could change it.

---

# From first cleavage to connected support

## The target quantity

For a fixed region, define C(t) as the fraction of the initially accessible type I collagen pool first cleaved by time t. Subtract the same-strain vehicle change to obtain G(t). The target is R = mean G′stretch(0⁺) / mean G′relaxed(0⁺), in matched preparations. Each rate has units s⁻¹. Time starts at local exposure onset. The denominator must be positive and resolved. The common window must clear blank drift and measurement error before redistribution, depletion, changing access or failure can materially affect the signal.

The provisional equivalence band was 0.80–1.25 (A), with reciprocal 1.10-fold and 1.50-fold alternatives. A paired donor interval must lie wholly inside a band to support equivalence at that precision. No eligible target interval was available. The slow phase of an optical tether curve cannot supply the initial slope on its own.

## Conditional chemistry

For each attachment i, let S be the uncut fraction, a the local relative activity and g the strain multiplier. The assumed survival law is

> Sᵢ(t) = exp[−∫₀ᵗ k₀ aᵢ(u) g(εᵢ(u)) du]    and    Cᵢ(t) = 1 − Sᵢ(t).

Fixed-length simulations used k₀ = 0.001 s⁻¹ (A), local tensile strain clipped to 0–8% and a 4% reference (A). Half of the log contrasts from bovine scleral erosion and lung modulus loss transferred to the reference strain (E combined with A) [3,5]. Plateau and minimum functions tested alternative curvature [4]. The prolonged model used a separate hourly hazard. Its absolute potency was uncalibrated.

If a protective multiplier g is moved entirely into activity, setting a* = ag and g* = 1, the integrand is unchanged. With identical initial states, thresholds and no other effect of activity on mechanics, the same first update gives the same survival and force. Repeating this argument yields identical sampled histories. The local activities can differ. This identity applies to the constructed pair of models and can fail if access independently changes mechanics.

Cut fraction averages over the original area, including disconnected patches. Connected area counts the surviving attachments. An attachment may soften before it disconnects, and the loss of a single large patch can outweigh small changes spread across many others.

---

# Geometry and mechanical model

## Load redistribution after loss

For N equal taut springs of stiffness k, losing one at fixed extension leaves survivor tension unchanged. At fixed total force, each remaining spring carries N/(N−1) times its previous tension. With a finite series actuator K and command u, initial root displacement is x₀ = Ku/(K + Nk). Following a loss and motor retreat d, x₁ = K(u − d)/(K + (N−1)k). For survivors to fall below their pre-loss tension requires d > kx₀/K. This derivation assumes unchanged spring properties, static axial balance and no contact. A sensor drop alone cannot establish unloading.

## One incisor and three spatial resolutions

We adapted a public human mandibular left central incisor, FDI 31, and its local socket [19]. The source surface is M. The origin is the tooth volume centroid. Positive z follows its principal long axis toward the crown. The mm scale, reconstructed ligament near 0.25 mm, orientation field, truncated support and rigid guide are A. Three conforming meshes used two, three and four ligament layers (65,799, 222,500 and 583,965 tetrahedra). Cervical and apical chords follow local radial directions. The middle field tilts 45° toward the crown (A). At refinement, the modeled ligament volume was 0.63% below the source and the socket surface discrepancy at the 95th percentile was 0.076 mm. Open cancellous edges limit interpretation of the local wall.

The small-motion finite-element model used a relaxing matrix and tensile reinforcement. The intermediate model reached 1.910 N at 0.024 mm after a 6 s ramp. The refined calculation reached 1.908 N and relaxed to 1.353 N after 60 s. Benchmarks checked rigid motion, element deformation, balance and energy. A prescribed opening test checks the separation calculation only. It does not validate a complete extraction.

The guided attachment model groups the root into 48 patches by third, height and azimuth. With patch length L, axial direction cosine v, displacement z and residual offset p, signed strain equals √[1 + (z/L)² − 2v(z/L)] − 1 + p. Only positive strain carries tensile load. Force projects these tensions onto the pull axis and adds the matrix response. Its memory aₘ obeys daₘ/dt = (z − aₘ)/τ.

For multidirectional conditioning the model evaluates 5,128 individual chords, or 10,008 after refinement. Chemistry and failure remain patch variables. Return and extraction switch to a 48-patch axial approximation carrying survival, residual offset, disconnection and axial memory. Neither surface colors nor a reduced peak constitute a three-dimensional fracture solution.

---

# Paired protocols and numerical decisions

## Mechanical inputs and controls

Human summaries at 1 and 3 N/min informed the material fit [9]. The transferred slopes were 0.40454 and 2.84686 MPa with a strain transition at 0.1005 (E). Thirty percent of the first slope supplied the initial fiber term (A). The reference matrix scale was 52.533 N/mm. Two swine fits supplied a memory multiplier of 0.541 and a 20.75 s time constant (E, ranges 0.520–0.562 and 19.6–21.9 s) [8]. Draws shared scale b uniform on 0.9–1.1 and opening thresholds based on 0.014–0.026 N/mm (A) across matched arms.

In the 10 s guided experiment the 120 N/mm actuator used force samples during command holds. A drift-corrected drop had to exceed a sham-calibrated threshold and persist. The controller saw measured force with simulated noise, never the hidden failure labels. A 0.006 mm retreat was followed by dwell and return over a 2 s maneuver. Controls continued, paused or replayed another draw’s schedule. We compared the same survivors across each change.

During prolonged exposure there was no progressive advance. The reference used a balanced 2% maximum offset, k₀ = 0.05 h⁻¹ and an 8 h activity half-life for 16 h (A except the duration motivated by [6]). Stiffness scaled with S. In the main weakening law the opening threshold scaled with max(0.2,S)² and a patch disconnected chemically when its cut fraction crossed a uniform 0.15–0.85 threshold. These are assumptions. Mechanical rupture was logged separately.

## Outcomes and uncertainty

After shutoff we returned retained roots to zero over 1 s, recovered for 2 s unless varied, then pulled at 0.1 mm/s. Release required detachment and 0.1 s free of contact. Early release and truncation have no final peak. The prolonged displacement limit was 0.60 mm. We retained both sides of equal-time ruptures and distinguished final peak, whole-procedure peak and work.

We resampled matched draws or replay-exchange blocks, typically 5,000 times. Brackets report pointwise paired 95% intervals unless marked otherwise. Decisions also consider a 1 mN reporting floor and separate changes under finer time and mesh resolution. Strict checks use maximum individual changes. Scenario frequencies carry no probability weights.

---

# What the dental studies establish

## Evidence in dental preparations

In excised pig premolar roots exposed for 16 h, mean peak forces read from the paired graph were 160.37 N with parent ColG and 197.08 N with phosphate-buffered saline [6]. The paired mean difference was −36.72 N, with adverse reading limits of −38.87 to −34.57 N (D). The reduction was 18.63% by arm means or 19.04% by averaging pair percentages. Omission of one entire root-position panel at a time gave 17.73–19.64% by arm means. These are graphical and influence checks. None estimates uncertainty between jaws.

Methods and plots imply 46 pairs across four panels (11, 11, 12, 12). Results report 44 pairs and 20 reductions above 20%. We read 18 above that threshold, with 17–19 allowed by graphical error. Twelve jaws were recruited. Panel-local labels, exclusions after breakage and missing cross-panel identities prevent recovering a unique set of 44 or a donor-level interval. The smallest plotted reduction, 0.035%, can change sign within reading error. We retained all 46.

A variant study compared a different construct against parent ColG [7]. Its reported overall contrast was 11% (M). Ten selectively readable connections gave −13.49 N [−14.45, −12.53] by reading limits (D). No T2 connection was recoverable in that subset. Jaw overlap is unresolved. These observations cannot enlarge the parent-versus-vehicle series.

## Why other ligament evidence cannot fill the gap

A swine specimen stretch ratio of 1.45 (M) depends on the released reference and bath [17]. It cannot calibrate the modeled additive 2% fiber offset or its 16 h persistence. Human PDL cells changed collagen remodeling after gel detachment [11]. This involves endogenous enzymes and a different time scale. In rat molar sections, bacterial pretreatment preceded 1.37-fold greater relaxation over 600 s, with seven specimens per mechanical group [12]. The order of interventions differs from changing strain during exposure.

Clinical extraction series and equine oscillation experiments supply mechanical context [10,18]. Neither compared a timed controller with matched enzyme exposure and a common later pull. A reported p value of 0.8 for the equine comparison cannot establish equivalence. The reviewed evidence leaves the native strain response unresolved.

---

# The ranking depends on what was measured

![Survival of collagen tethers under load](example/curve.svg)

*Figure 1. Bead survival at 15 pN, reconstructed from primary Figure 2b [2]. D points use the calibrated image axis. Vertical marks denote graphical allowance. Triangles replace floor-censored readings. The fitted constant model uses the two lower loads and an assumed neighboring sham. The weighted error uses 18 post-baseline points. No native ligament rate is inferred.*

The crude clostridial collagenase assays used recombinant human collagen tethers [1,2]. Neither established a common early window for the target ColG rate. In Adhikari’s omitted 15 pN curve, a single-phase constant model achieved fraction RMSE 0.0371 versus 0.0644 for rapid saturation and 0.3977 for an exponential force dependence. Constant won all 12 archived settings. For Camp’s omitted 9.4 pN curve, rapid saturation gave 0.0546, constant 0.0649 and the exponential 0.6909. A phase mixture reversed the first two. Constant won nine of 14 fraction-error settings. Repeated settings reuse the same data.

## Discordant scales

At 23.9 pN per monomer, bovine scleral fibrils showed inferred radial drift +0.0023 nm/s (SD 0.0010, three fibrils) [3]. The protective prediction missed by 0.00020 nm/s and the constant by 0.03139 nm/s. Load-specific background drift remains uncertain. A strained network also persisted longer optically, 1,113 ± 260 versus 654 ± 149 s (SE) [13]. Imaging ColG engagement without a strain contrast cannot rank these laws [14].

A minimum described the four porcine tendon force-decay rates, but omitted-group RMSE was 0.0991 h⁻¹ versus 0.0507 monotone and 0.0517 constant [4]. Lung fibers lost more modulus under higher stress. Log-linear and constant predictions gave omitted-group errors of 0.0728 and 0.3039 in remaining modulus fraction [5]. A stress-matched mechanical control could change that interpretation. These rankings cannot be pooled across endpoints.

---

# Mechanical calibration and fixed holds

## Two failures constrain the interpretation

Human maxillary tensile data covered 18 slices from six teeth in three donors [9]. Rates and maximum loads changed together. At the omitted 5 N/min condition, the central second slope was 5.59 ± 1.23 MPa (M, SD) against a predicted apparent 2.897 MPa. Slope RMSE was 1.64 MPa across the held-out summaries. Repeated cycles lack the identifiers for independent donor validation. The apparent ramp slopes also differ from the constitutive inputs used to model relaxation.

In a separate swine creep test, four visible intact increments over 300–600 s spanned 0.16–0.42 mm (D, reading allowance ±0.12 mm) [8]. The fitted single-time model predicted only 0.000471 mm at 175 N. Uncertain force assignments and extrapolation beyond the fit limit weaken absolute comparisons. The discrepancy still exceeds reading error. The 49-case series reuses 25 earlier extractions [15]. We grouped the ten-test inverse analysis [16] with this series because overlap could not be excluded.

The mechanical tests therefore support checking internally matched differences. They do not justify calibrated human pull forces, long-time creep or clinical operating limits.

## Strain held fixed versus root held fixed

| Assumed response | First cut at 0% | At 4% | At 8% | Initial ratio at 4% |
|---|---|---|---|---|
| Strain independent | 0.995% | 0.995% | 0.995% | 1.000 |
| Protective | 0.995% | 0.498% | 0.249% | 0.499 |
| Protective plateau | 0.995% | 0.498% | 0.491% | 0.499 |
| Interior minimum | 0.995% | 0.610% | 0.732% | 0.612 |
| Accelerating | 0.995% | 1.562% | 2.450% | 1.575 |

*Table 1. Virtual first cleavage after 10 s on the initial accessible pool. The last column concerns onset. The same-strain vehicle gave zero cuts. These deterministic outputs use transferred shapes [3–5] and assumptions about access. No sampling intervals apply.*

Holding the root at 0.024 mm allowed local strain to redistribute. In the vehicle, axial reaction relaxed from 1.91014 to 1.68877 N. Protection gave 1.68854 N after 10 s, only 0.000233 N below vehicle. Most of the observed decay arose without cleavage. Supplement S05 shows the spatial calculation.

---

# A brief retreat unloaded taut survivors

## The original motor test

Forty matched virtual assignments per design included missed, late and false calls. Each second the command advanced 0.003 mm over 0.6 s, then held for 0.4 s. At 10 Hz the detector used 0.001 N quantization and uniform ±0.00025 N jitter (A). Two consecutive drift-corrected readings had to exceed the threshold. Among 44 primary loss groups the audit found three misses and two false calls. Thirty-one assignments met the confirmed partial-loss and paired-pull criteria. All 40 completed both pulls.

In seed 31000 the loss at 6.8 s dropped the external reaction from 0.980 to 0.972 N while mean apical survivor strain increased from 1.748% to 1.758%. Withdrawal started at 7.0 s. At 7.2 s reaction reached 0.681 N and strain 1.248%. The playback and Supplement S06 preserve both sides. Across the confirmed cases, all 919 initially taut cervical or apical survivors had lower strain and tension at withdrawal end than immediately after loss. These observations are nested within 31 cases.

| Retreat minus comparator | Pairs | Later peak change in mN [95%] |
|---|---|---|
| Continue, confirmed | 31 | +4.035 [3.909, 4.173] |
| Continue, all assignments | 40 | +3.341 [2.638, 3.914] |
| Pause, confirmed | 31 | +2.849 [2.760, 2.946] |
| Replay, equal travel and different time | 26 | +0.016 [−0.002, 0.036] |
| Continue, flat chemistry | 31 | +4.417 [4.272, 4.582] |
| Continue, vehicle | 31 | +4.417 [4.272, 4.582] |

*Table 2. Conditional protective reference except where varied. Resampling preserved the 20 schedule-exchange blocks. Positive change requires greater force. Replay exchanged motion schedules between adjacent assignments. Cases with equal timing do not enter the 26-pair timing comparison.*

The confirmed mean peaks were 18.2121 and 18.2162 N. The whole-procedure change equaled the final change. Net work increased by 0.001056 mJ [0.001034, 0.001077]. Mean time to confirmed release was unchanged at 16.2529 s. The increase persisted without enzyme, consistent with a mechanical contribution. There were no early releases in these pairs. These data cannot estimate that risk in tissue.

---

# Timing and the assumed cleavage law

## Sensitivity to recovery and orientation

A 19-factor screen prioritized fiber orientation, kinetics and recovery. A subsequent grid varied angle, law, recovery and strength in 120 core settings. Forty additional settings challenged transfer, slack and other model choices. Each reused 160 simulated draws. Eighteen core settings had lower confirmed peaks after retreat, 52 higher, 44 small and six overlapping the decision boundary. Counts describe a designed grid, with no population weighting.

Only two exploratory cases retained a decrease under the strict individual-error rule. Both used a protective plateau, a −12° axis shift, strength loss and prolonged recovery. Across 160 settings the mean equal-motion timing contrasts ranged from −0.037 to +0.095 mN. Every 95% interval lay within its resolution band. A separate load-dependent failure timer changed the mean from +189.5 to +134.7 mN on halving the step and reversed its timing sign. We excluded that unstable estimate from the primary comparison.

## Repeat on new draws

| Kinetics | Retreat − advance [95%] | Margin | Retreat − replay [95%] |
|---|---|---|---|
| Protection | −1.704 [−1.852, −1.552] | 1.116 | −0.019 [−0.048, 0.008] |
| Flat | +0.277 [0.272, 0.283] | 1.001 | +0.002 [0.002, 0.003] |
| Acceleration | +1.982 [1.812, 2.155] | 1.086 | +0.021 [0.002, 0.039] |

*Table 3. All columns in mN. Cases 90–92 used identical geometry, one imposed loss of one to four patches, squared strength coupling and 60 s recovery. Each law had 128 confirmed pairs and 92 pairs with equal travel and different timing. Margins apply to retreat versus advance. All timing contrasts were smaller than the reporting floor.*

The signs under protection and acceleration cleared the mean-based check and failed the worst-shift check. Splitting the bundles into 96 units gave −1.636, +0.279 and +1.906 mN, respectively. These calculations explain how the direction can change with the law or recovery even when local unloading succeeds. They do not demonstrate that timing a retreat to a spontaneous break is useful.

A separate 3D check prescribed a single loss at 5.8 s in seed 92002 and passed equilibrium and positive-Jacobian checks. Only surface-cell snapshots enter playback. Survival and axial history pass to a reduced pull. It is a numerical comparison within one geometry.

---

# Passive exposure and axial correction

The addendum removed progressive extraction from the soak. Passive vehicle A and passive enzyme B shared a 10 N/mm centered guide. Arm C applied feedback during enzyme exposure, D applied the policy in vehicle, and E replayed the realized C trajectory in vehicle. A later diagnostic replayed B in vehicle as F. The policy interaction is (C − B) − (D − A). Matching both paths gives (C − E) − (B − F).

An ideal guide read axial drift every 300 s before shutoff, with a 0.10 µm threshold, ±0.01 µm error and 0.02 µm rounding (A). It recentered once and latched with frozen memory. This instantaneous jump is separate from the later finite-speed controller.

| Paired result | Initial 64 draws | Repeat 128 draws |
|---|---|---|
| Active corrections | 13 | 42 |
| Added cleavage, percentage points | +0.000360 | +0.000455 |
| Extra disconnections | 0 | 0 |
| C − B peak, mN [95%] | −0.084 [−0.155, −0.019] | −0.178 [−0.260, −0.098] |
| Numerical margin, mN | ±1.019 | ±1.036 |
| B − A peak, N [95%] | −9.213 [−9.453, −8.961] | −9.300 [−9.458, −9.142] |

*Table 4. Protective law, 2% peak offset and 16 h. The large B − A prediction depends on assumed potency and support degradation. It cannot calibrate the pig contrast. Both controller effects remain within their numerical margins.*

The repeat comprised 24 designs and 15,360 assignments across five arms. In the reference, 86 C histories were inactive, 41 calls occurred below the true threshold and one was a genuine crossing. In that case 13 surviving patches relaxed and 27 tightened. The extra cleavage interval was +0.000315 to +0.000611 percentage points. The stricter numerical band reached ±0.002819 points. No vehicle policy call occurred. Replaying both paths yielded +0.388 mN [0.268, 0.520], within ±1.048 mN.

## Missing peaks are outcomes

With persistent hazard 0.145 h⁻¹, 23 of 128 roots released early in each enzyme arm with zero discordance. The remaining 105 paired peaks differed by +2.652 mN [0.342, 5.803], overlapping the numerical band. At persistent 0.5 h⁻¹ all released before pulling. We left absent peaks undefined. Splitting support thresholds changed eligibility, so the surviving sample cannot stand for all assignments.

---

# Starting strain and temporary relief

## The exploratory observation

Among 64 previously inspected paired draws, starting the enzyme soak stress free instead of at 2% peak fiber offset changed the mean later peak from 9.965 to 7.778 N. The difference was −2.187 N [−2.335, −2.051]. In vehicle the difference was +0.304 N [0.285, 0.321]. The interaction was −2.491 N [−2.640, −2.354]. Across 0–4% starting offsets, the sum of starting tensions ranged from zero to 0.350 N.

This contrast motivated the exploratory extensions. Both the initial state and the state carried into the pull differed. It cannot estimate what a motor would accomplish after starting from the same tooth.

## Common starting state

We instead imposed removal of 0, 25, 50, 75 or 100% of each initial offset during exposure. We restored only the removed component after shutoff, preserving natural decay, damage and memory. The primary protective series used 64 pairs in each of two new batches. This counterfactual assumes control over individual fibers.

| Offset removed | Batch | Peak gain % [95%] | Time change N | Mesh change N |
|---|---|---|---|---|
| 50% | Main | 12.25 [11.16, 13.35] | 0.000015 | 0.0739 |
| 50% | Reserve | 11.61 [10.64, 12.59] | 0.000016 | 0.0683 |
| 75% | Main | 18.46 [17.14, 19.92] | 0.000019 | 0.0856 |
| 75% | Reserve | 17.53 [16.43, 18.72] | 0.000011 | 0.0906 |
| 100% | Main | 24.53 [23.25, 25.86] | 0.000016 | 0.0888 |
| 100% | Reserve | 23.49 [22.31, 24.68] | 0.000012 | 0.0861 |

*Table 5. Positive gain is 100 × mean(B − C) / mean B on complete pairs. Intervals are pointwise. Changes are mean absolute changes in the paired force difference after time or mesh refinement. No primary arm released early.*

Full relief increased main-batch cleavage by 6.03 percentage points [6.00, 6.05], reduced connected area by 9.69 points [8.58, 10.83] and changed peak by −2.460 N [−2.609, −2.320]. Vehicle policy change was zero. After matching both vehicle paths, the contrast was −2.459 N [−2.609, −2.319]. The corresponding reserved values were −2.269 N before and −2.268 N after adjustment.

---

# How much unloading could motion supply?

The engineering criterion was a 5% reduction in later peak, an assumption without a validated clinical threshold. Both batches had to clear it after simultaneous 95% bands over five offset levels and numerical allowances. At 16 h, 50% offset removal was the first tested level to pass. Under maximum-shift allowances, the reserved lower limit at 50% was 4.81%, so 75% was the first passing level. At 1 h no level passed the ordinary criterion. At 4 h only full relief passed. The 50% and 75% benchmarks refer to uniform relief. A spatially selective policy can have a different relation between tension and peak.

## The fixture and local geometry

The initial offset field balanced the axial component only. On the intermediate mesh at unit specimen scale, summed tension was 0.17544 N. The ligament exerted (0.00749, 0.00588, approximately 0) N and (0.00052, −0.01382, −0.00415) N mm about the local origin. Lateral supports and clamps supplied the opposite wrench. These results concern a restrained incisor.

For a chord with root point r, unit direction n toward its socket endpoint and center c, the first-order shortening under translation u and rotation ω is n · u + [(r − c) × n] · ω. Strictly shortening all taut chords requires a motion with positive product against every row of this linear map. Nonnegative weights giving zero resultant rule it out by summation. Conversely, a separating plane supplies a solution if zero lies outside the row convex hull. Two opposite collinear fibers cannot both shorten by translation. Parallel fibers can.

## A finite certificate has a narrower scope

The assumed translations are at most 4 µm per component and rotation-vector components at most 0.6 mrad. Using numerical coordinates in mm and rad, write m for the maximum absolute component. On both meshes the convex hull reaches at least 0.593 along each signed coordinate axis. The supporting plane of the length norm and a second-order rotation remainder at radii below 10 mm give at least one original chord with

> change in length ≥ 0.592 m − 15 m² > 0 for 0 < m ≤ 0.004.

A path within this box cannot put every initially loaded chord below its original length at once. The lengthening chord may change. The conclusion need not hold after losses remove opposing attachments. A different argument is needed to bound integrated tension.

---

# A bound and a searched trajectory

## Integrated relief on common survivors

At each tick we took the intersection of the passive and moving live masks. Let D be passive tension integrated on these sites, and N the moving tension on the same sites with the same passive chemical weights, in N h. Relief is 100(1 − N/D) when D > 0. We averaged within-draw ratios. No relief percentage is defined for the zero-tension denominator. The search retained every passive survivor in its objective, including sites lost by the moving arm. It minimized tension independently of the later peak.

To bound this quantity under protection, we retained patches guaranteed to survive each quarter even at the maximum relaxed cleavage rate. Minimum passive weights and offsets give conservative contributions. A supporting plane to each displaced chord norm, a bound on rotation curvature and the positive tensile hinge give affine lower estimates. Summing those estimates before minimizing over the box yields a lower bound L on the moving integral. Since the entire passive integral D₀ bounds D above, relief cannot exceed 100(1 − L/D₀).

The largest base-case upper limit was 34.7804%, below 34.79% across all 64 draws. All tested refinements remained below 35.20%. This conditional numerical certificate allows arbitrary bounded poses, including instantaneous changes, under the given discrete passive histories, persistent offsets, capped protective rates, full observation and no mechanical rupture. It does not bound extraction force, other anatomy, accelerating kinetics or a larger motion box.

## Feasible paths and sensing

We compared passive waiting, finite axial correction, translation, rotation about the origin or (0, 0, −5) mm, combined motion and reverse-order holds. The full-state search knew the paired future passive history. It optimized four holds with three initial guesses per block. The encoder learned fixed targets from eight separate draws. Every 300 s tick allowed 1 s readback delay and a 1 s ramp. The encoder corrected at quarter boundaries. The translation sensor assumed 0.02 µm rounding and uniform ±0.01 µm error. A 10 mm assumed lever gave 0.002 mrad rounding and uniform ±0.001 mrad error.

The point-speed, angular-speed, force and torque ceilings were 0.04 mm/s, 0.0022 rad/s, 2 N and 12 N mm. Subtracting translation norm plus 10 mm times rotation norm from the 0.040 mm clearance certificate covered lateral motion, rotation and return. Across 5,712 assignments the lower bound stayed at least 0.02277 mm, above the 0.020 mm guard. None ruptured mechanically during exposure, released early or was censored. The guard excludes contact within this geometry. It does not model neighboring teeth or deformable bone.

---

# Partial relief did not secure a lower peak

![Paired motion estimates](example/motion.svg)

*Figure 2. Site-resolved conditioning and reduced axial peaks for all 32 paired draws per batch. Panel A uses the common mask and passive weights. Panel B compares motion C with passive B. Color shows paired sampling uncertainty. The wider gray span adds the mean absolute time and mesh changes plus 0.001 N to each end. Both reserved spans reach zero.*

| Policy and batch | Relief % [95%] | C − B in N [95%] | Time N | Mesh N | Upper N |
|---|---|---|---|---|---|
| Full state, main | 10.80 [10.34, 11.27] | −0.283 [−0.479, −0.094] | 0.00032 | 0.05416 | −0.039 |
| Full state, reserve | 10.75 [10.26, 11.24] | −0.224 [−0.414, −0.043] | 0.00686 | 0.08233 | +0.048 |
| Encoder, main | 9.66 [9.31, 10.00] | −0.305 [−0.447, −0.166] | 0.00002 | 0.06373 | −0.101 |
| Encoder, reserve | 9.83 [9.39, 10.28] | −0.201 [−0.340, −0.047] | 0.00003 | 0.07493 | +0.029 |

*Table 6. Time and mesh columns give mean absolute changes in the paired contrast. Upper is the sampling upper limit plus the numerical allowance. Time refinement changed the 300 s tick to 75 s and pull spacing from 0.002 to 0.0005 mm. Mesh refinement increased surface sampling while retaining 48 chemical patches.*

Passive means were 10.017 and 9.876 N. Full-state means were 9.734 and 9.652 N, gains of 2.83% [0.94, 4.73] and 2.27% [0.43, 4.17]. The encoder gained 3.05% and 2.03%. Neither cleared the 5% criterion. Strict allowances also removed the main-batch directional claim. Remeshing shifted one individual contrast by 0.629 N.

Combined motion produced the largest mean relief among the tested families. Translation gave 7.10% and 7.13%, rotation about the origin 2.43% and 2.02%, and off-center rotation 3.25% and 3.14%. The highest individual combined relief was 13.77% in seed 96221, selected after inspection. Four optimizer stages failed among 13,752 attempts. Every selected block had a successful best score. No global optimum was established.

---

# Which attachments remain matters

![Area and peak changes for the full matched series](example/discordance.svg)

*Figure 3. Each point represents one full-state versus passive comparison. Positive horizontal change means more connected area at shutoff. Positive vertical change means a higher reduced peak. Every pair had more cuts and positive integrated relief. Labeled extremes were selected after observing the outcome.*

The mean integral on common survivors using passive weights in the main batch fell from 2.152 to 1.921 N h. On each arm’s own live set and weights it fell from 2.179 to 1.973 N h. Across shared patch area and time, 38.6% tightened in the main batch and 39.2% in reserve. Pooled middle-third relief reached 83.27% and 82.95%, while apical tension increased by 23.43% and 23.16%. Maximum sampled live strain reached 4.32% and 4.58%, from a 2% peak start. The middle and apical changes therefore had opposite signs.

Every combined pair had greater total cleavage. Twelve retained more area. Twenty had higher later peaks, ten in each batch, including four with less connected area. The outcome-selected case ref/base/96217, the largest increase, had 10.51% relief, 0.96 percentage points more cuts and 5.12 points more connected area. Peak rose from 8.998 to 10.225 N. Seed 96113, the largest decrease, fell from 11.220 to 9.590 N. These extremes illustrate how thresholds can change which patches carry load.

In the main batch mean net work fell from 1.055 to 0.995 mJ. In reserve it fell from 1.050 to 0.984 mJ. The whole-procedure tensile maximum was the final peak in these comparisons. A descriptive work decrease does not identify the process that changed support.

---

# What survives the controls

## Motion alone and temporal order

Vehicle policy D versus passive vehicle A changed the later peak by −0.058 and −0.055 N. Subtraction left policy interactions of −0.225 and −0.170 N. Matching both realized paths in vehicle gave −0.224 N [−0.420, −0.034] and −0.168 N [−0.363, +0.017]. The second interval includes zero before numerical allowances. Memory can survive the 2 s recovery without rupture during conditioning.

Reversing the order of the four combined holds preserved translation and angular travel. Peak changes versus waiting were −0.314 and −0.250 N, compared with −0.283 and −0.224 N in the original order. The comparison changes dwell history as well as timing. No unique timing advantage follows. Finite axial recentering relieved about 0.004% in each batch. Increasing encoder error and quantization tenfold gave 9.64% and 9.82% relief. These tests cannot establish real instrument stability over 16 h.

## Changing the biological and support assumptions

| Assumptions | Ideal complete | Full-state motion | Fixed encoder |
|---|---|---|---|
| Protection or matched access | 24.53 / 23.49 | 2.98 / 5.47 | 2.91 / 4.08 |
| Flat chemistry | Within 0.001 of zero | 0.49 / 0.49 | 0.72 / 0.67 |
| Acceleration | −24.25 / −22.70 | −0.74 / 0.48 | 0.82 / 1.71 |
| Stiffness loss alone | 4.20 / 4.19 | 0.73 / 0.88 | 0.63 / 0.77 |
| Residual half-life 0.5 h | 2.05 / 2.64 | 0.29 / −0.56 | −1.84 / −0.51 |

*Table 7. Peak reduction in percent versus each policy’s own passive control, main / reserve. Ideal uses 64 pairs per batch for the first three rows and 32 for the last two. Motion columns use only eight common draws per batch for matched law comparisons. The 5.47% matched subset estimate cannot replace the full 32-pair reserved estimate of 2.27%. Table S in the release records paired intervals for each row.*

With rapid natural relaxation, the encoder produced more than triple the remaining passive tension integral. An exploratory taper using exact decay restored about 12.58% relief on a small denominator, with reserved peak change −0.010 N [−0.138, +0.104]. With flat chemistry, cuts did not increase and the small peak change reversed after replay adjustment. There is no matched prolonged pull for the assumed nonmonotone law.

---

# What force cannot identify

Protection and access alone matched all 14 grouped history checks at archived precision. In a separate short reference the damage-only rival missed protective peaks by 76.40 mN RMS. The constant-access flat rival missed by 5.19 mN. Access matched exactly. This distinguishes particular simulated alternatives. It does not establish which mechanism acted in pig roots.

For the constructed tie, identical noise models and matched nuisance parameters give a likelihood ratio of one on cuts and forces. Prior shares of 10%, 50% or 90% remain unchanged. A prior over different response functions could change those odds. A second sensitivity calculation forced unlike assays onto one scale. At full transfer the fibril-only ratio was 0.249 and lung-only 2.480. Equal log weights gave 0.786 with sensitivity corners 0.360–2.847. Substituting log modulus loss for linear loss gave 1.019. These corners have no confidence coverage. Dependence on an arbitrary transfer rule prevents a native ranking.

## The observation that would change the conclusion

The most informative missing measurement is the **within-donor early rate of specific type I collagen cleavage per unit of active local parent ColG and accessible substrate at measured native PDL fiber strain**. The comparison needs a slack reference, an intermediate and a higher strain, contemporaneous vehicle damage, hydration and time. An independent measure of support loss is needed to interpret a subsequent peak.

| Assumed response at 4% | Local activity ratio | Cleavage per activity | Raw ratio |
|---|---|---|---|
| Protection | 1.000 | 0.499 | 0.499 |
| Restricted access | 0.499 | 1.000 | 0.499 |
| Strain independent | 1.000 | 1.000 | 1.000 |
| Acceleration | 1.000 | 1.575 | 1.575 |
| Illustrative minimum | 1.000 | 0.612 | 0.612 |

*Table 8. Conditional initial ratios relative to slack. The assumed minimum rises to 0.735 at 8%. Equal exposure in the bath need not imply equal local activity. The table describes the discriminating signal and does not assert that 4% or 8% is safe in tissue.*

A lower rate that persists after normalization favors an intrinsic response. A lower raw rate that disappears after normalization favors an access explanation. Stable normalized rates alongside loss in vehicle would shift attention to mechanical damage. An independent motor comparison would still be needed to establish an added effect on the later pull.

---

# Limitations and conclusions

## Limits on inference

**Transfer across preparations.** The reviewed molecular assays used crude preparations and tethered substrates. Their observables can include background loss, multiple tethers and unresolved early phases. Ligament cell remodeling is a distinct process. A lower average force after exposure in pig tissue cannot identify a native human strain law. No donor-resolved target likelihood or incidence of clinically relevant events is available.

**Geometry and mechanics.** The single incisor has a constructed ligament, assumed straight chords and guided rigid boundaries. Bone deformation, neighboring anatomy, multiple roots, changing contact, long-term hydration and load-dependent injury are incompletely represented or absent. The high-rate and creep challenges failed. The reduced pull relies on assumed opening thresholds and irreversible patch loss. Time and mesh refinement cannot quantify these model errors. No result predicts the force for a particular tooth or supports a wisdom-tooth recommendation.

**Design and selection.** Repeated virtual seeds limit Monte Carlo error comparisons to a specific design. Examining many laws, ranges, controllers and endpoints creates opportunities to select favorable results. We retain the prespecified batches, describe the extreme seeds as outcome-selected and separate early releases. In the ideal mixed-release challenge, at 50% relief and above all 32 intervention arms in each batch released before the pull. An effect among survivors would be undefined. No blank peak was assigned zero.

**Reproducibility.** A separate analytical implementation agreed within 1.11 × 10⁻¹² N in 640 stress-free comparisons. Browser playback reproduces archived poses, force jumps and representative fields. These checks address calculation and display. They cannot repair the failed empirical checks or supply a missing experiment.

## Conclusion

The strongest result is mechanical. Under the tested constraints the guided incisor cannot shorten its entire initial loaded set together. Motion redistributes strain and can lower the integrated tension on common survivors. The size and direction of the later peak change depend on which regions remain connected, their mechanical memory and the assumed strain response.

Neither brief triggering nor prolonged feedback showed a reliable additional advantage over its matched controls. The biological question remains open even with perfect force playback. Resolving local activity and specific cleavage in the same native preparation would reduce more uncertainty than further ranking controllers under an unverified law.

---

# Data availability and playback audit

## Reconstructing one comparison

In the offline viewer, select the protective reference, base resolution and seed 96100. At 28,802 s the recorded pose follows the 28,800 s sample, 1 s delay and 1 s ramp. For site 8 the viewer reconstructs strain geometrically. Cleavage and effective activity belong to patch 18. Activity is cumulative in active hours at the last sample. Neither activity nor a new cut measurement was acquired during the ramp.

| Path | Strain % | Cleaved % | Active h | Axial N | Later peak N |
|---|---|---|---|---|---|
| Passive B | 0.73729 | 22.4213 | 5.77078 | 0.00014 | 10.82787 |
| Full state C | 0.03795 | 24.9867 | 5.77078 | 0.22950 | 10.80192 |
| Encoder C | −0.05051 | 24.9862 | 5.77078 | 0.21956 | 10.62918 |

*Table 9. Site calculations during conditioning and separate reduced pull peaks. Negative strain is slack in the tensile law. The matching access-only full-state case gives 5.75010 active hours at 28,800 s and the same patch cleavage, connection and peak. This example is a playback check.*

The full-state peak difference is −0.025945 N. During that pull at 57,603.8713311 s the recorded reaction changed from 8.638166 to 8.280140 N at fixed displacement when attachment 34 failed. The archive retains both rows in order. Interpolating across the jump would hide the loss.

## Release materials

The release includes the study protocol, addendum, source ledger, parameters, mesh and coordinate files, model code, seeds, outputs, viewer, case index, checks and calculation scripts. The offline review reconstructs Figure 1 from digitized coordinates and archived fit parameters and recomputes Figures 2–3 from paired results. The detailed handoff gives commands, checksums and hardware. The run used Cloud software rendering. No physical laptop was available.

The following references identify primary observations and geometry. The claim audit gives the page of each quantitative comparison and the test that could change its interpretation. Plates S01–S16 retain all original study graphics, including the conceptual example. The release trace lists source tables and code for each page or plate.
