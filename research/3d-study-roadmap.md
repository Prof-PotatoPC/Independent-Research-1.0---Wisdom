# Does unloading a tooth ligament change collagen cleavage and extraction force?

**Study roadmap · November 26, 2026 · Planning document**

**Question 1.** With the same collagenase G (ColG), collagen substrate, and local enzyme exposure, does stretching periodontal ligament collagen change how quickly it is cut?

**Question 2.** After an attachment gives way, does briefly moving the tooth back toward the socket reduce the peak force required in a later, standardized pull?

**Supplemental question after Task 9B.** How does residual tension in the periodontal ligament affect collagen degradation and the force needed for a later pull? How much of any benefit can mechanical unloading achieve during a passive soak? [Rationale and comparisons](#after-task-9b)

For a first hypothesis, test whether **moderate, sustained stretch protects an intact collagen fibril**. Give the tension-independent hypothesis equal scrutiny. A tooth ligament contains fibers at different stretches and orientations, and a motor retreat changes the loading history. Experiments on other tissues suggest the direction could change with loading regime. This makes the 3D spatial prediction scientifically interesting even if the dental cleavage law remains unresolved.

**How to use this plan.** Tasks 1–9, [9B](task-9b-handoff.md), [9C](task-9c-handoff.md), [9D](task-9d-handoff.md), [9E](task-9e-handoff.md), [9F](task-9f-handoff.md), [10](task-10-handoff.md) and [11](task-11-handoff.md) have [archived results](README.md). Read the [comparison rules](#after-task-9), [new questions](#after-task-9b), [mechanical limits](#after-task-9e), [biological limits](#after-task-9f) and [playback limits](task-10-handoff.md) alongside the [final paper](paper/v1.0.0/manuscript.pdf). Use the [execution prompts](3d-study-prompts.md) one at a time. The browser prototype illustrates assumptions and supplies no empirical observations. [Earlier resource inventory](simulation-research.md)

In this plan, **strain** is fractional change in length, **tension** is pulling force, and **cleavage** is an enzyme cutting collagen. The target ligament is the thin tissue connecting a tooth root to the socket wall.

## Which rule has experimental support?

| Evidence | What was actually compared | Implication for the proposed study |
| --- | --- | --- |
| **Dental enzyme in a tooth socket.** Tohar et al. | In paired porcine premolar roots, peak extraction force fell about 20% on average after ColG treatment and by up to about 50% in some comparisons. The authors varied treatment and measured the pull after incubation. | This anchors the dental endpoint. A peak force measured after exposure cannot tell us the early cleavage rate at a specified fiber strain. [Article and Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) |
| **Stretch slowed molecular cleavage.** Camp et al. | With recombinant human type I collagen and bacterial collagenase, fitted rates were about 0.05 s⁻¹ unloaded and 0.005 s⁻¹ for the slow component at both 3.6 and 9.4 pN. Loaded curves also had an initial fast component. | Supports protection in that assay. Comparing the slow component with the initial slope of a different assay would mix observables. [Results and Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) |
| **Stretch had little measurable effect on molecular cleavage.** Adhikari, Glassey and Dunn | With full-length heterotrimeric type I collagen and crude clostridial collagenase, the cleavage curves changed little from roughly 0.25 to 15 pN. The same paper found strong force sensitivity with human MMP-1. | The bacterial-enzyme result makes the no-effect model a serious alternative. Enzyme preparation, substrate, and the lowest tested load matter when comparing it with Camp. [Article, Figure 2b and bacterial collagenase results](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/) |
| **Stretch protected native fibrils.** Flynn, Tilburey and Ruberti | In bovine type I fibrils with bacterial collagenase A, estimated early radial erosion magnitudes were 0.116 nm/s unloaded and 0.027 nm/s at low load. The rates were inferred from stiffness measurements, with three fibrils per loading group. | A loaded-to-unloaded ratio of about 0.23 makes protection a plausible fibril-scale starting hypothesis. Erosion has different units and a different relationship to cleavage than a molecular cutting rate. [Fibril measurements and analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) |
| **Tissue response depended on the test.** Mansoor et al. and the bovine lung fiber study | An intermediate static strain gave greatest apparent protection in decellularized pig tendons. Cyclic stretch accelerated degradation relative to comparable static loading. Bacterial collagenase produced greater modulus loss in loaded bovine lung fibers than in unloaded fibers. | Include a nonmonotone alternative when several static strains are available. Analyze cyclic conditions separately. Changes in stiffness can include mechanical damage and fluid or enzyme transport. [Tendon study](https://doi.org/10.1016/j.actbio.2026.01.056) · [Lung fiber study](https://doi.org/10.1038/s41598-024-77704-z) |
| **Closest studies on the relevant biology.** Human PDL cells, rat PDL, purified ColG on fibrils | Human PDL cells resorbed their collagen matrix more readily after tension was released. Rat ligament responded differently to mechanical testing after collagenase treatment. Imaging showed ColG moving along and degrading fibrils. | These establish distinct parts of the proposed mechanism. None measures external ColG cleavage in native human PDL under a matched series of imposed strains. The two PDL records here were checked at abstract level. [Human cell study](https://pubmed.ncbi.nlm.nih.gov/12941067/) · [Rat tissue study](https://pubmed.ncbi.nlm.nih.gov/17266965/) · [ColG imaging](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931465/) |

**Search scope.** Firecrawl web and paper-index searches covered native PDL under load during digestion, dental ColG extraction experiments, clostridial collagenase at controlled force, strain-dependent degradation models, dental extraction with release-triggered retreat, and human fiber architecture. The searches returned adjacent studies and the porcine extraction papers. I did not locate a direct native human PDL/ColG comparison or a dental experiment comparing release-triggered retreat with continued advance during ColG exposure followed by a matched pull. This is a targeted literature finding. Unpublished or unindexed data could change it.

## What mathematics can establish now

### Question 1 · Use published measurements to challenge the rate law

Let **R** be the early cutting rate in the stretched sample divided by the rate in its matched relaxed sample. R below 1 favors protection, R near 1 favors little change, and R above 1 favors acceleration. Estimate R within each comparable assay. Define “near 1” by a predeclared, scientifically meaningful equivalence range and the measurement precision. A noisy estimate that spans 1 can leave all three possibilities open.

The Bell relation links a change in the pulling force on a molecule to a change in its effective cutting rate.

$$
\frac{k(f_2)}{k(f_1)}=\exp\!\left(\frac{(f_2-f_1)\Delta x^\ddagger}{k_B T}\right).
$$

Here molecular force is in pN, the signed distance parameter in nm, and thermal energy in pN·nm. The sign of the distance parameter comes from fitting data over a stated range. The equation alone permits all three signs. For constant effective cleavage rate, a simple single-event survival model gives an intact fraction of $S(t)=\exp(-kt)$. A no-enzyme control estimates spontaneous loss of the signal. [Published force-dependent analysis and controls](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/)

**A check you can do on paper.** Fit a constant log-slope through Camp's approximate unloaded rate and the 3.6 pN slow-component rate. Their ratio is 0.10. At 9.4 pN that fit predicts $R=0.10^{9.4/3.6}\approx0.00245$. The reported slow-component ratio is still about 0.10. The discrepancy is large enough to justify testing a response that levels off. This hand calculation uses rounded published estimates from one assay. It identifies a weakness in a one-slope model. Independent validation and transfer to a tooth are still open. [Camp et al., results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/)

**At the tissue scale**, a useful published model treats strain energy as increasing the barrier to degradation. One candidate is $k(W)=k_0\exp(-W/W_c)$, where local fiber strain energy density $W$ and the characteristic energy density $W_c$ have the same units. Protection is built into this expression. Compare it with a constant-rate law and an accelerating alternative over the observed range. Estimate a nonmonotone law only with enough loading levels. Keep a distinct observation model for molecular survival, fibril radius, and bulk mechanical response. Converting percentage ligament strain into force per collagen molecule requires an independently justified load-sharing model. [Micromechanical model](https://doi.org/10.1016/j.bpj.2015.10.051) · [Strain-controlled tendon measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC2766525/)

### Question 2 · Derive when a retreat actually unloads surviving fibers

Consider $N\ge2$ identical parallel fibers, each a taut linear spring of stiffness $k$, connected in series to an actuator spring of stiffness $K$. The initial motor displacement is $u>0$ and equilibrium gives the fiber extension $x=Ku/(K+Nk)$. Immediately after one fiber breaks, hold the motor command fixed. The extension of each survivor rises to $Ku/[K+(N-1)k]$. If the motor retreats by distance $d$, survivor extension falls **below its pre-cut value** exactly when

$$
d>\frac{uk}{K+Nk}.
$$

This is a conditional mathematical result under the stated geometry and quasi-static assumptions. It gives an exact test for the future solver and illustrates why sensing a force drop does not by itself establish unloading. Whether unloading causes extra cleavage, which regions unload when the tooth rotates, and whether the final pull becomes easier are separate predictions.

For the socket question, define the primary outcome for each matched pair as $\Delta F_{\rm peak}=F_{\rm peak,retreat}-F_{\rm peak,continue}$ during the common final pull. Negative values favor retreat on this endpoint. Also report total mechanical work, the highest force across **both** stages, and any teeth already released during conditioning. Pairing the full procedure with these outcomes prevents a lower final peak from concealing work or failure that happened earlier.

## Task list for a 3D study

| Order | Task | Deliverable and decision |
| --- | --- | --- |
| [1](3d-study-prompts.md#task-1) | Specify both experiments in plain language | Complete. [Study protocol v1.0.0](study-protocol-v1.0.0.md) |
| [2](3d-study-prompts.md#task-2) | Assemble primary measurements | Complete. [Evidence dataset v1.0.0](evidence/v1.0.0/README.md) |
| [3](3d-study-prompts.md#task-3) | Estimate and compare cleavage laws | Complete. [Cleavage-rule comparisons and Figure 1](cleavage-rules/v1.0.0/README.md) |
| [4](3d-study-prompts.md#task-4) | Test load sharing on paper | Complete. [Equilibrium derivation](load-sharing/v1.0.0/README.md) · [Solver benchmark](load-sharing/v1.0.0/benchmarks.md) · [Task 4 handoff](task-4-handoff.md) |
| [5](3d-study-prompts.md#task-5) | Build a traceable anatomical reference | Complete. [FDI 31 reference](anatomy/v1.0.0/README.md) · [Mesh-quality report](anatomy/v1.0.0/quality.md) · [Task 5 handoff](task-5-handoff.md) |
| [6](3d-study-prompts.md#task-6) | Establish intact socket mechanics | [3D intact solver and convergence](intact/v1.0.0/README.md) · [Failed sustained-creep check and calibration limits](intact/v1.0.0/calibration.md) · [Task 6 handoff](task-6-handoff.md) |
| [7](3d-study-prompts.md#task-7) | Couple cleavage, fiber damage and loading | [Conditional coupling and fixed-strain results](coupling/v1.0.0/README.md) · [3D playback](coupling/v1.0.0/results/Task7-ParaView.zip) · [Task 7 handoff](task-7-handoff.md) |
| [8](3d-study-prompts.md#task-8) | Compare continuing and backing off | [Matched extractions and control comparisons](motor/v1.0.0/README.md) · [Event trace](motor/v1.0.0/results/event.png) · [Task 8 handoff](task-8-handoff.md) |
| [9](3d-study-prompts.md#task-9) | Quantify robustness and external agreement | [Sign map and uncertainty](sign-map/v1.0.0/README.md) · [Claims](sign-map/v1.0.0/claims.md) · [Task 9 handoff](task-9-handoff.md) |
| [9B](3d-study-prompts.md#task-9b) | Test unloading during prolonged enzymatic conditioning | [Matched runs, support and final pulls](conditioning/v1.0.0/README.md) · [Handoff](task-9b-handoff.md) |
| [9C](3d-study-prompts.md#task-9c) | Challenge the explanation and effect size | [Evidence update](independent-checks/v1.0.0/evidence.md) · [Checks](independent-checks/v1.0.0/README.md) · [Claims](independent-checks/v1.0.0/claims.md) · [Handoff](task-9c-handoff.md) |
| [9D](3d-study-prompts.md#task-9d) | Estimate how much relaxation would matter | [Results](relaxation/v1.0.0/README.md) · [Targets](relaxation/v1.0.0/results/targets.csv) · [Handoff](task-9d-handoff.md) |
| [9E](3d-study-prompts.md#task-9e) | Test what motion can achieve | [Motion search and maps](motion/v1.0.0/README.md) · [Mechanical bounds](motion/v1.0.0/methods.md) · [Handoff](task-9e-handoff.md) |
| [9F](3d-study-prompts.md#task-9f) | Weigh competing biological explanations | [Assays](biology/v1.0.0/assays.md) · [Claims](biology/v1.0.0/claims.md) · [Handoff](task-9f-handoff.md) |
| [10](3d-study-prompts.md#task-10) | Build and verify 3D playback | [Viewer](../docs/viewer/index.html) · [Verification](playback/v1.0.0/verification.md) · [Handoff](task-10-handoff.md) |
| [11](3d-study-prompts.md#task-11) | Prepare the paper and release | [Paper](paper/v1.0.0/manuscript.pdf) · [Reproduction](paper/v1.0.0/README.md) · [Final handoff](task-11-handoff.md) |

## After Task 9

**Why add a comparison?** [Task 8](motor/v1.0.0/README.md) used ten seconds of gradual advance with sensing holds. [Task 9](sign-map/v1.0.0/README.md) found no detectable mean benefit from timing a retreat to a loss over equal travel in those scenarios. Neither comparison answers whether unloading during a long, otherwise passive exposure increases cleavage over soaking alone. Tasks 9B and 9C were added after seeing those results. Preserve the [original protocol](study-protocol-v1.0.0.md) and distinguish the added hypotheses in the paper.

**Start with the resting tooth.** Zero external force can coexist with balanced internal tension. Demonstrate any assumed residual tension in equilibrium and quantify how much remains over time. If every accessible fiber already has zero tensile strain and the rate is maximal there, further unloading cannot increase that rate at matched exposure. Treat compression as a separate assumption. In a resting fixture a break may produce no detectable force drop. Keep those cases in the comparison.

**Respect the time scale.** [Tohar et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/) compared ColG with vehicle in pig premolar roots after 16 hours. The study did not vary motor unloading. In the [Task 7 illustration](coupling/v1.0.0/model.md), extending a constant relaxed hazard of 0.001 s⁻¹ across 57,600 s would give survival exp(−57.6), effectively exhausting the accessible pool. That arithmetic is a warning about extrapolation. Where evidence cannot constrain long-duration activity, report scenario bounds and the exposure at which predictions become indistinguishable. Keep [dental endpoint uncertainties](evidence/v1.0.0/source-notes/dental.md) visible.

**Separate mechanism from outcome.** Use a fixed initial accessible pool for cumulative cleavage and a separate measure of remaining load-bearing support. For final peak force, negative C−B favors unloading during ColG exposure. Subtracting the corresponding vehicle contrast D−A estimates the interaction on the force scale. If feedback produces different motions in C and D, replay the same command history with and without enzyme to isolate motion. Even a negative interaction can arise through access or mechanics. Check local exposure, cuts and losses before attributing a mechanism.

**Protect the comparison.** Task 8's production loop excluded complete loss during conditioning. Before widening the domain, verify per-arm stopping, contact retention and censoring with [the earlier fixtures](motor/v1.0.0/results/edge_cases.csv). Omit nonexistent final peaks and report early-release counts, discordance, total work and procedure peaks for all assignments. Use a common eligible set for four-arm peak interactions and report selection sensitivity.

**What the viewer and paper can show.** [Task 9 spatial records](task-9-handoff.md#implications-for-task-10) summarize 3D conditioning followed by a reduced pull. The [Task 6 calibration](intact/v1.0.0/calibration.md) documents failed validation checks. Require traceable fields in Task 10 and explicit limits on each claim in Task 11. A reproducible account of which mechanisms can produce the same observations remains useful even when no treatment advantage is resolved.

**Scope for the anatomy.** Start with a human single-rooted tooth to isolate the mechanism. A public CC BY 4.0 mandibular dataset includes teeth 37–47 and ligament shells generated by 0.25 mm radial extrusion. It omits the third molars. Human anterior-tooth measurements support regional variation in ligament fiber content and strength. A wisdom-tooth extension would need a verified third-molar root and matching socket geometry, with eruption or impaction status specified. [Mandibular geometry and license](https://doi.org/10.17632/97c3pf8h2h.1) · [Human PDL architecture study, abstract](https://pubmed.ncbi.nlm.nih.gov/39299626/) · [Human incisor PDL tensile data](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/)

**What earns a claim in the eventual paper.** Published cleavage curves can support an assay-specific rate law. A verified, mechanically validated socket can predict how retreat affects extraction under that law. Agreement with independent cleavage measurements in the target PDL/ColG system would support transferring the biological conclusion to that tissue. The practical outcome with today's public evidence may be a bounded dental prediction plus a precise description of what measurement would distinguish the remaining possibilities. [Swine extraction and force-hold validation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/) · [Human vertical extraction measurements, abstract](https://pubmed.ncbi.nlm.nih.gov/32279853/)

## After Task 9B

**Why look at starting tension?** An exploratory comparison of the [archived 16 h runs](conditioning/v1.0.0/results/runs.csv) motivated Tasks 9D–9F. Under the [assumed protective law](conditioning/v1.0.0/methods.md), the simulated mean peak after passive ColG exposure was 7.78 N when the ligament started stress-free and 9.96 N at 2% maximum initial fiber strain. The difference was about 22% of the latter mean. With vehicle the corresponding peaks were 19.48 N and 19.18 N. These are different initial states on one incisor geometry. In the [actual simulated motor comparison](conditioning/v1.0.0/README.md), both arms began at the same 2% setting and the added motor effect was below numerical resolution.

To check the exploratory numbers, pair seeds 93000–93063 within arms A and B across `p_0.0` and `primary` in [the design grid](conditioning/v1.0.0/results/designs.csv). Average `final_N` separately by design and arm. All 64 pairs completed each comparison. Keep this analysis separate from the [prespecified 9B endpoints](conditioning/v1.0.0/protocol.md). The new questions arose after inspecting the results.

| Comparison | What it can establish |
|---|---|
| Different balanced starting strains, passive soak with ColG and vehicle | Sensitivity to assumed resting tension and whether its effect differs by medium. |
| Same starting state, passive waiting versus imposed relief | How much relief would matter under each modeled law, even if the ideal change requires an external constraint. |
| Same starting state, passive waiting versus feasible movement | What translation, rotation or a controller can achieve within verified limits, including any regions that tighten. |
| Independent observations versus competing predictions | Which laws the measured system can distinguish and what uncertainty remains for native PDL. |

[9C](task-9c-handoff.md) found no independent test of added motor benefit and documented sensitivity to attachment failure. [9D](task-9d-handoff.md) defined conditional targets and [9E](3d-study-prompts.md#task-9e) checks whether motion can reach them. [9F](3d-study-prompts.md#task-9f) assesses biological support. Carry nulls, reversals, failed checks and indistinguishable mechanisms into [playback](3d-study-prompts.md#task-10) and [the paper](3d-study-prompts.md#task-11).

## After Task 9D

Keep the [mechanical feasibility](3d-study-prompts.md#task-9e) and [biological evidence](3d-study-prompts.md#task-9f) questions separate. In the [16 h reference simulation](relaxation/v1.0.0/README.md), an ideal uniform reduction of 50% was the first tested level to meet the assumed 5% lower-peak target in both batches under stretch protection. A stricter numerical check required 75%. These levels give 9E benchmarks for integrated relief on common survivors. A matching average can hide opposite changes across regions. Compute the later peak directly for each path, including rapid natural relaxation and stiffness-only weakening. Neither benchmark is a prescribed clinical setting. Retain the flat, acceleration and altered-access controls even if movement proves feasible.

## After Task 9E

[Bounded motion](motion/v1.0.0/README.md) gave about 11% integrated relief under reference protection. The [finite bound](motion/v1.0.0/methods.md) excludes 50% and 75% within this box for these passive histories. The later peak did not meet the 5% criterion. Keep the unresolved direction after numerical margins, regional tightening and fast natural relaxation visible. [9F](3d-study-prompts.md#task-9f) assesses biological evidence independently of these synthetic predictions. [Playback IDs and limits](task-9e-handoff.md)

## After Task 9F

The [comparison](biology/v1.0.0/README.md) found no independent native PDL strain-law test in the reviewed corpus. The protective and access-only models produced identical observed simulation histories for cuts and forces at different local activities. [Task 10](task-10-handoff.md) displays this ambiguity and shows a counterexample to a guaranteed peak reduction. Use the [case IDs](task-9f-handoff.md#cases-to-carry-forward) and [claim limits](biology/v1.0.0/claims.md) for playback and writing.
