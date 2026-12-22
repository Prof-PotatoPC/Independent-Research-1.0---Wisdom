# Execution prompts for the 3D periodontal ligament study

Use one prompt at a time. Tasks 1–9, [9B · Prolonged conditioning](task-9b-handoff.md), [9C · Independent checks](task-9c-handoff.md), [9D · Temporary relaxation](task-9d-handoff.md), [9E · Mechanical feasibility](task-9e-handoff.md), [9F · Biological evidence](task-9f-handoff.md) and [10 · Playback](task-10-handoff.md) have [archived outputs and handoffs](README.md). [Task 11](#task-11) is complete. See the [illustrated paper](paper/v1.0.0/manuscript.pdf) and [final handoff](task-11-handoff.md). Keep the [original protocol](study-protocol-v1.0.0.md), [9B addendum](conditioning/v1.0.0/protocol.md) and completed results intact. [Why the plan changed](3d-study-roadmap.md#after-task-9b)

| Order | Question to answer |
|---|---|
| [10 · 3D playback](#task-10) | Can a reviewer inspect matched cases and verify the values? |
| [11 · Paper and release](#task-11) | What can we conclude and reproduce? |

**Paste this context with each prompt.**

> I am a college student doing a computational study with public data and no wet lab. My questions are whether stretch changes cleavage by the dental collagenase G in native periodontal ligament (PDL), and whether briefly unloading surviving fibers after a cut changes the peak of a later tooth pull. The supplemental question is how residual ligament tension affects degradation during a prolonged enzyme soak and how much of any benefit mechanical unloading can achieve before a separate extraction. Use the study roadmap and completed task outputs in this repository. Carry out only the numbered task I provide. Cite primary sources at the claim, record units and uncertainty, and mark each input as measured, digitized, estimated from another tissue, or assumed. Existing prototype outputs are synthetic. End with the deliverable, checks passed or failed, unresolved decisions and their effect on the next task.

### Task 1

**Write the study protocol.** Use the roadmap and existing research inventory. Deliver a versioned protocol.

> Define two virtual experiments. For the cleavage assay, match enzyme identity, concentration, exposure time, collagen type and preparation, temperature, and accessible substrate. Define “relaxed” operationally, distinguish imposed strain from force held constant, and state which quantity will be recorded locally. Define the initial rate ratio and an early window based on the smallest resolvable cleavage signal before load redistribution matters. Predeclare how to handle multiple kinetic phases. For the socket, define the event detector, conditioning arms, common final pull, signed peak-force difference, whole-procedure peak and work, and early release. List plausible alternative explanations. Assign datasets to fitting and validation before examining fit quality. Use a table with predictions for each rival mechanism. Include what result would leave each question unresolved.

**Review check.** A reader can identify the independent variable, comparator, primary measurement, and unit of replication for each question. Any proposed numerical cutoff carries a rationale and a planned sensitivity check.

### Task 2

**Build the evidence dataset.** Use Task 1 and the source table in the roadmap. Deliver a source ledger, data dictionary and versioned observation tables.

> Recheck the search for native human or animal PDL strained during exposure to the same dental ColG. Record exact search strings, date, databases, relevant citations, and why near matches fall short. Prioritize the original time-course data behind Camp Figure 4 and Adhikari Figure 2b, then Flynn's fibril erosion and the tendon study. Look for downloadable data and supporting information first. If only graphs are public, digitize allowed figures with calibrated axes, record figure/panel and transformations, repeat representative points to estimate digitization error, and preserve provenance. For each record capture species, tissue hierarchy, collagen type, enzyme preparation, loading mode and units, observable, replicate count, variability measure, and whether the value was measured or inferred. Track tooth-force datasets in a separate table. Record reuse terms and link to restricted assets at the source.

**Review check.** Another researcher can trace each value to its figure, table or file. Missing replicate counts remain missing. Repeated plotted time points retain their common specimen or aggregate identifier.

### Task 3

**Compare cleavage rules and make the first research figure.** Use Tasks 1–2. Deliver parameter table, observed-versus-predicted curves, residuals and a statement of which biological system each result covers.

> Fit ratios within comparable assays. For molecular cutting, compare a constant-rate baseline with a signed Bell-type force response and a saturating protective response where the data support the parameters. Include the no-enzyme background and examine whether multiple tethers or kinetic phases can explain early behavior. For tissue data, specify a separate observation equation for radial erosion or modulus loss before interpreting it as cleavage. Where multiple static strains exist, challenge the monotone models with a curve that has an intermediate minimum. Report parameter units, uncertainty and a predeclared equivalence band. Hold out an entire loading condition or specimen; avoid randomly splitting time points from the same curve. Use uncertainty-aware predictive scores or residuals suited to the available measurements. With only published aggregates, disclose the limits on inferential precision. Test whether rankings change with plausible observation models and assumptions about transfer between tissues. Report an assay-specific winner or an unresolved comparison as supported by the data.

**Review check.** Include both bacterial-enzyme molecular studies, show the roadmap's Camp two-load extrapolation, and distinguish molecular force in pN from ligament strain. A PDL-specific ranking requires a justified link to target data. Give the biological claim and its domain in one sentence.

### Task 4

**Establish exactly what a cut and a retreat do to tension.** Use protocol and roadmap derivation. Deliver a short mathematical note and a benchmark specification.

> Derive equilibrium before and after one loaded fiber breaks in three settings covering fixed tooth displacement, fixed total force, and displacement through an actuator of finite stiffness. For initially identical taut fibers, derive the retreat distance needed to put surviving fibers below their pre-cut tension. Work a numerical example with declared spring constants and consistent units, and verify the limiting cases of a very stiff actuator and zero retreat. Then explain how slack, oblique fiber directions and tooth rotation could unload one region while loading another. Specify test cases and tolerances for a future solver. Distinguish a drop in measured actuator force from a drop in each surviving fiber's tension.

**Review check.** The finite-stiffness calculation reproduces the inequality in the roadmap, and its domain of validity is explicit. A lower final extraction force is a separate outcome still to be tested.

### Task 5

**Prepare a research-grade anatomical reference.** Use protocol, licensed jaw geometry and human PDL architecture evidence. Deliver versioned geometry, orientation fields, provenance ledger and mesh-quality report.

> Select one named single-rooted human tooth and matching bone and PDL from a licensed dataset. Record the FDI tooth number, species, source version, scale, coordinate axes, transforms and reuse terms. Label cervical, middle and apical regions plus root–ligament and ligament–bone interfaces. Distinguish modeled ligament thickness from imaged anatomy. Describe how regional fiber orientation, dispersion, crimp and density are constrained by measurements, and mark the uncertain values. Build coarse, intermediate and refined volume meshes, check connected interfaces, positive element Jacobians, reference lengths and the number of elements through the ligament. Compare geometric quantities with the source. Report what additional anatomy would be needed for an erupted or impacted third molar.

**Review check.** A second person can locate the original tooth, recreate the coordinate system, identify the approximations, and reproduce the mesh measurements. [Jaw dataset](https://doi.org/10.17632/97c3pf8h2h.1) · [Regional human PDL evidence](https://pubmed.ncbi.nlm.nih.gov/39299626/)

### Task 6

**Validate the intact mechanics before adding collagenase.** Use Tasks 2, 4 and 5. Deliver an offline solver model, calibration report, held-out comparison and convergence results.

> Evaluate FEBio or an equivalent nonlinear finite element solver. Document constraints, units, constitutive laws, time integration and contact. Start with an anisotropic fiber-reinforced, time-dependent ligament and explicit attachment/failure assumptions. Include tooth translation and rotation where permitted by the test fixture. Quantify the effect of assuming rigid tooth or bone, the chosen boundary extent and uncertainty in reference prestrain. Fit intact loading and relaxation data; reserve independent rates, regions or specimens for validation. Use porcine geometries or a clearly separate porcine reference case for quantitative comparisons with porcine experiments. Choose a fracture-energy regularization or cohesive-interface law for localized failure and check that the predicted work of separation converges with mesh refinement. Compare with compatible human measurements before interpreting newtons as human predictions. Report force–displacement and force–time agreement, force balance, energy behavior, mesh/time-step sensitivity, parameter identifiability and runtime on student-accessible hardware.

**Review check.** Accuracy and numerical uncertainty are reported on the quantities the study will use. A signed extraction effect smaller than these errors stays unresolved. A failed test produces a documented change or a narrower supported claim. [Human tensile data](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/) · [Swine numerical and experimental study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/)

### Task 7

**Couple biochemical weakening to a spatially resolved ligament.** Use retained kinetic hypotheses from Task 3 and the verified mechanics. Deliver a documented coupling model and fixed-strain assay results.

> Define which model quantity represents local collagen integrity and how it changes strength or stiffness. Track enzyme-mediated cleavage and mechanical rupture separately. Implement the supported or competing rate laws, with units, validity range and parameter distributions. Start with matched local enzyme exposure, then test whether uncertain tissue access or transport could mimic a strain effect. Document how force or strain is passed between molecular, fibril and tissue scales; carry several plausible mappings if data leave that step unresolved. Verify the homogeneous fixed-strain assay against the analytic survival or erosion solution appropriate to the observable. Compare prediction with held-out measurements at their original scale. Verify nonnegative rates, irreversible damage under the chosen model, and zero-exposure behavior. Save regional time series for later playback.

**Review check.** The outputs show early fraction cleaved or another explicitly calibrated observable at each imposed loading condition. The files distinguish a prediction from a measured quantity and make any transfer from other tissues visible.

### Task 8

**Test the motor idea with matched virtual extractions.** Use Tasks 4, 6 and 7. Deliver paired protocol runs, event logs and an extraction analysis table.

> Clone each geometry, material realization, initial condition, enzyme exposure and random seed across treatment arms. Compare continuous advance with event-triggered retreat during the same conditioning duration. Define sensing threshold, delay, retreat distance, duration, return speed and retrigger behavior. Trigger the motor from a measurable force-drop signal; retain true simulated break events separately to measure missed and false triggers. Include an enzyme-free comparison and an open-loop control that replays a retreat schedule from a different matched run, so average motion can be compared with event timing. Where feasible add a pause-only arm. At exposure end, stop simulated enzyme action, return both fixtures to the same reference position, use the same recovery interval and final pull speed, and retain all accumulated damage and viscoelastic history. Handle teeth released during conditioning using the predeclared rule. Compare the paired final peak, total work, whole-procedure peak, time to release and regional damage.

**Review check.** Show an event-aligned trace of local survivor strain, motor position, force and cleavage. Confirm whether the motor actually unloaded the relevant fibers. Report whether any benefit survives comparison with an equal-motion replay and whether it persists under the no-effect cleavage law.

### Task 9

**Map where the conclusion changes sign.** Use Tasks 3, 6–8. Deliver uncertainty and sensitivity analysis plus a record of identifiable claims.

> Vary kinetic law and parameters, local enzyme access, fiber orientation and slack, baseline viscoelasticity, socket geometry, rupture thresholds and controller timing. Keep matched draws across arms. Screen the uncertain inputs before running the expensive 3D cases and justify the final design from sensitivity and compute cost. Report paired effect distributions, numerical error, and Monte Carlo precision separately from donor variability and model-form uncertainty. Give the parameter regions in which retreat lowers, raises or barely changes peak force. Check whether a strain-independent enzyme with mechanical damage or transport can reproduce the same force data. Repeat a held-out or cross-study comparison where feasible and specify the measurement that best separates competing explanations.

**Review check.** At least one figure shows where the direction is robust or uncertain, with the tested domain and uncertainty sources stated. If the choice of a kinetics law controls the answer, the conclusion names that dependency.

### Task 9B

**Test prolonged enzymatic conditioning before a separate extraction.** Start with the [Task 9 handoff](task-9-handoff.md), Tasks 3–9 and the [dental evidence audit](evidence/v1.0.0/source-notes/dental.md). Use the [post-Task 9 comparison rules](3d-study-roadmap.md#after-task-9). Deliver a versioned protocol addendum, matched virtual runs, regional histories, effect tables and a Task 9B handoff.

> Does relieving tension during a passive soak let externally supplied collagenase G (ColG) cut more ligament collagen and lower the peak of a later pull? Before running, record the comparisons, exposure windows, uncertainty rules, stopping criteria and any data reserved for Task 9C in a dated addendum. During conditioning, apply no progressive extraction pull. Compare four clones of each realization with matched starting state, duration, fixture and seed. Assign **A** to passive vehicle, **B** to passive ColG, **C** to ColG with unloading and **D** to vehicle with the same unloading policy. Match external exposure in B and C.
>
> First establish whether resting fibers carry any tension that can be relieved. Compare a stress-free control with mechanically balanced residual tension. Show how the motor senses and relieves a local increase without assuming a detectable break. Record actual survivor strain, tension, force, motion, missed events and inactive cases. Keep prescribed breaks as separate tests. Include equal-motion replay for any timing claim. If feedback changes motion between C and D, also compare identical commands with and without ColG.
>
> Use the [16-hour pig-jaw comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/) as an external endpoint. Bound long-duration rates, enzyme persistence, access, depletion and relaxation independently of the 10-second example. Track chemical cuts, surviving load-bearing area, stiffness, strength and mechanical failure separately. Test protection as the motivating hypothesis alongside strain independence, acceleration and an access-only rival. Vary residual tension and the assumed link between cleavage and loss of support. Check whether more cuts actually remove load-bearing connections.
>
> Stop enzyme action before a common return, recovery and final pull. Preserve accumulated damage and mechanical history. Compare C−B for cleavage and later peak, B−A for enzyme alone, D−A for motion alone and (C−B)−(D−A) for interaction. Report paired uncertainty, whole-procedure peak, work and early release. Test per-arm stopping and censoring before allowing release during soaking. Never assign a zero peak to a pull that did not occur. Save time series and event IDs for playback. Write `research/task-9b-handoff.md` with reproduction commands and unresolved questions.

**Review check.** Trace one matched set from initial tension through exposure to the final pull. Show whether unloading, additional cleavage, loss of support and easier extraction each occurred. Include the no-tension and no-enzyme limits. A null or unresolved result is a valid outcome.

### Task 9C

**Challenge the explanation and the size of the effect.** Use the [Task 9B handoff](task-9b-handoff.md), the [Task 9 claim register](sign-map/v1.0.0/claims.md) and the [Task 6 validation failures](intact/v1.0.0/calibration.md). Deliver an updated evidence ledger, independent checks, a claim-by-claim assessment and a Task 9C handoff.

> Refresh the public evidence search and record exclusions, overlap with prior fits and which outcomes were already inspected. Separate living-cell remodeling, externally added ColG and proxy assays. Freeze predictions and tolerances before scoring any genuinely new data. Compare compatible measurements at their original scale. Keep the pig ColG–vehicle endpoint separate from motor efficacy and preserve unresolved sample counts.
>
> Independently check a limiting case and reproduce representative positive, near-zero and negative contrasts where available using fresh matched seeds from the 94000–94999 range reserved for 9C. Record the seeds used. Flag the [9B starting-strain comparison](3d-study-roadmap.md#after-task-9b) as already inspected. Test whether conclusions survive changes in resting tension, enzyme access and persistence, failure law, sensor timing, time step, mesh and attachment size. Separate numerical error, Monte Carlo precision, model disagreement and donor variability. Challenge the same force traces with flat chemistry, mechanical damage and altered access. Identify the measurement that would best distinguish the surviving explanations.
>
> Classify each proposed paper claim as observed, analytical, conditional, contradicted or unresolved. Record the evidence and failure conditions. Select representative cases, including nulls and failures where present, by a disclosed rule. In `research/task-9c-handoff.md`, record their IDs, limitations, reproduction commands, defensible parameter ranges for 9D–9E and which observations, if any, remain untouched for 9F. Separate independent measurements from new simulation draws.

**Review check.** A reader can tell which predictions received independent empirical tests, which only passed computational checks and which remain untestable with available data. If there is no independent dataset, document the gap and narrow the claims.

### Task 9D

**Estimate the maximum benefit of relaxing the ligament under each assumed law.** Use the Task 9C handoff, the [9B runs](conditioning/v1.0.0/results/runs.csv), [model](conditioning/v1.0.0/methods.md) and [comparison rules](3d-study-roadmap.md#after-task-9). Deliver a dated analysis plan, matched runs, a figure of cleavage, remaining support and later peak versus relaxation, and a Task 9D handoff.

> Before new runs, define how to measure residual tension and the fraction relieved over time. Specify a meaningful force reduction, its rationale, numerical resolution and paired uncertainty rule. If no empirical threshold exists, show a range of assumed targets. Reserve separate seeds for checking the results.
>
> First reproduce the exploratory comparison of **different starting states**. Compare the archived peak initial fiber strains of 0%, 1%, 2% and 4%, then add 0.5% and 3%. Include higher levels only with a stated rationale. Balance internal forces under the fixture, report local tensions and compare passive ColG with vehicle at every level. Check the original 0% versus 2% result by seed and show how much of the change also occurs with vehicle.
>
> Then ask what happens when **identical starting states** receive different amounts of relief. Clone each loaded equilibrium and compare passive relaxation with partial and ideal complete relief during 1, 4 and 16 h soaks. Define when relief starts, how it is imposed, how long it lasts and what happens at shutoff. Track the work or energy change. Label ideal interventions as hypothetical. Apply no progressive pull during the soak. Stop enzyme action before a common return, recovery and separate pull. Preserve mechanical history and damage. Use passive vehicle (A), passive ColG (B), ColG with relief (C) and vehicle with relief (D). Match external exposure in B and C. If paths differ, replay both ColG trajectories in vehicle. Report C−B, B−A, D−A and (C−B)−(D−A). Keep early releases and missing pulls visible.
>
> Test protection, strain independence and acceleration at matched local exposure, then test strain-dependent access alone. Vary enzyme persistence, natural stress relaxation and how cuts affect stiffness, strength and connected area. Find the least relief meeting each target, or report where no tested level succeeds. Check for reversals and saturation. Call a result an upper bound only if justified over the stated domain. Report the best tested value otherwise. Archive regional histories and paired uncertainty. Write `research/task-9d-handoff.md` with paths, case IDs, reproduction commands and targets for 9E.

**Review check.** Show the no-enzyme, zero-tension and zero-added-relief limits. Trace whether extra cuts removed support and lowered the peak. A reader can distinguish a different starting condition from an intervention applied to the same tooth.

### Task 9E

**Test whether tooth motion can achieve the required relaxation.** Use the [Task 9D handoff](task-9d-handoff.md), [Task 4 mechanics](load-sharing/v1.0.0/README.md), [Task 5 anatomy](anatomy/v1.0.0/README.md), [Task 6 limits](intact/v1.0.0/calibration.md) and [9B controller](conditioning/v1.0.0/methods.md). Deliver a mechanical feasibility analysis, reproducible motion search, regional maps, matched pull results and a Task 9E handoff.

> Start with opposing taut fibers. Derive which translations or rotations can shorten every loaded attachment at once. Distinguish a local small-motion result from a bound on a finite path. Check the derivation against a simple geometry where the answer is known. For FDI 31, use the actual attachment coordinates and orientations. Verify force and moment balance at rest. Recheck socket clearance, contact and nonpenetration throughout each path. The guided axial clearance check alone cannot certify lateral motion or rotation.
>
> Compare passive waiting, the 9B axial controller, multidirectional translation, rotation about specified centers and combined motion. Use the same starting states, exposure windows and relaxation measure as 9D. Compare the 16 h reference with [50% and 75% relief benchmarks](3d-study-roadmap.md#after-task-9d) on common survivors using passive survival weights. Recheck rapid natural relaxation and stiffness-only weakening. Predeclare credible bounds on displacement, angle, speed, force and torque. Minimize time-integrated tension on intact attachments. Prevent the search from counting disconnection or rupture as successful relief. Follow the same survivors across each correction. Report total tension, how much tissue relaxes, which regions tighten and the worst local strain. Exclude progressive extraction during the soak.
>
> Compare the best path found using full knowledge of simulated states with a controller limited to measurable signals, realistic noise and delay. Test multiple starting points for the search, check numerical convergence and re-evaluate fixed policies on unused realizations. Carry viable paths through the 9B vehicle, enzyme and replay controls, common final pull and early-release rules. For timing claims include a differently timed equal-motion replay. Archive paths, constraints, sensor readings, work, losses and playback IDs. Write `research/task-9e-handoff.md` with reproduction commands and any gap to the 9D targets.

**Review check.** Demonstrate the best feasible case and one failure or limiting case. Separate a proven mechanical limit from a search that found no solution. State whether relief survives comparison with passive relaxation and whether it changes the later peak.

### Task 9F

**Determine which biological explanations the evidence can distinguish.** Use the Task 9C evidence ledger and handoff, the [9D](task-9d-handoff.md) and [9E](task-9e-handoff.md) handoffs, the [Task 3 assay comparisons](cleavage-rules/v1.0.0/analysis.md) and [dental audit](evidence/v1.0.0/source-notes/dental.md). Deliver a model comparison, evidence table, updated claim register and Task 9F handoff.

> Compare protection, strain independence, acceleration, altered local access and mechanical damage. Include nonmonotone responses where data support them. For each source record enzyme identity, species, tissue, loading history, observable, units, uncertainty, donor dependence and prior use. Distinguish cell-mediated remodeling from externally supplied ColG. State which findings directly test native PDL and which depend on transfer from other preparations.
>
> Before scoring untouched measurements, specify predictions, a comparison metric and how tissue, enzyme and assay similarity affect transfer. Compare observations at their original scale. Where possible hold out whole donors or studies. Use Bayesian model comparison when the data support defensible likelihoods and priors. Otherwise report predictive errors or qualitative constraints and explain the limitation. Show sensitivity to priors, transfer assumptions, evidence weights and influential studies. Count each experimental dataset once. Keep analyses using previously inspected outcomes explicitly exploratory. Simulations under an assumed law cannot independently validate that law.
>
> Use the [9E matched results](motion/v1.0.0/README.md) to distinguish three questions. Can motion reduce integrated tension, does lower tension change local cleavage, and does the change in support lower the later peak? Compare passive waiting, ideal uniform relief, full-state motion and the fixed encoder separately. Treat matching access-only and protective predictions as one observational equivalence where appropriate. Include the rapid-relaxation and stiffness-only challenges. The simulated mechanical bound supplies no independent evidence for a biological law.
>
> Check whether competing mechanisms predict indistinguishable cuts or force histories. Report any ranking separately for each assay and for the dental question, including ties or insufficient evidence. Identify the most informative missing measurement and show how the surviving models would differ on it. Record which 9D and 9E conclusions survive across plausible laws. Write `research/task-9f-handoff.md` with reproduction commands, claim limits and representative case IDs for Tasks 10 and 11.

**Review check.** A reviewer can trace each preference to independent evidence and see what would reverse it. If rival explanations remain indistinguishable, state the strongest conditional conclusion and the evidence needed to separate them.

### Task 10

**Build a synchronized 3D viewer of the verified records.** Use Tasks 5–9F, the [Task 9 playback notes](task-9-handoff.md#implications-for-task-10) and the [representative cases from the Task 9F handoff](task-9f-handoff.md#cases-to-carry-forward). Deliver a browser viewer, versioned reference cases, a playback verification report and a Task 10 handoff.

> Inventory the archived fields and export missing fields from reproducible offline runs where feasible. Keep the fixed-strain assay, guided advance, passive soak and final pull identifiable by case, seed, arm, stage and physical clock. Show separate labels for 3D finite elements, reduced attachment models, measured traces and interpolation. Where only regional values exist, display regional summaries. Never join unrelated runs or invent fracture frames.
>
> Give separate views to the 9D starting-state comparison, ideal relief from a common start and the 9E feasible motion search. Label the starting strain, achieved relief, regions that tighten, remaining connected area and later peak. Show the relevant 9F evidence limits. Use plots for hypothetical targets without spatial records.
>
> Follow the [9E archive guide](motion/v1.0.0/data.md#how-to-read-the-archive). Start with ref/base/96100 and show passive B, joint C and encoder C at the same clock. Compare the fast case separately. Keep the ideal 9B jumps separate from the sampled controller. Show the coordinate origin, rotation center, lag, signed tightening and surviving mask. Verify a held pose, a correction and the separate reduced pull. Use site values only where available. Label the clearance lower bound and any interpolation explicitly.
>
> Use the [9F equality checks](biology/v1.0.0/results/history_checks.csv) to demonstrate the protective and access-only tie. In ref/base/96100 and access/base/96100 use the same policy, seed and recorded clock. Distinguish local activity, cuts, connected support and the subsequent peak. Label the time of each actual activity readout. Do not animate a continuous local history from endpoint summaries. Include the outcome-selected 96217 counterexample. Use the nonmonotone curve only as an assumed response where no matched pull exists.
>
> Compare matched arms with a shared camera, anatomical cutaway, section plane and probe. Show fiber direction, strain, local exposure, cleavage and mechanical loss where available. Synchronize force–time and force–displacement plots with sensor calls, true simulated losses, unloading, enzyme shutoff, recovery and release or censoring. Distinguish assumed laws, uncertainty bands and units. Use common color limits, label exaggerated motion and show missing fields explicitly. Provide real-time and accelerated playback, frame stepping, keyboard navigation and CSV export. Measure laptop performance and loading cost. Document archive paths, units and verification tolerances in `research/task-10-handoff.md`.

**Review check.** Reproduce an event and a no-action case from the archive. Verify that an ideal relaxation target cannot be mistaken for an achieved motor trajectory. Check timestamps, probe values, both sides of a jump, the peak and the paired difference against source data within stated tolerances. A reviewer can distinguish a 3D conditioning field from a reduced pull estimate.

### Task 11

**Write the computational paper and assemble a reproducible release.** Use the original protocol, Task 9B addendum, Task 9C evidence audit, Task 9D and 9E comparisons, [Task 9F claim register](biology/v1.0.0/claims.md) and [Task 10 handoff](task-10-handoff.md). Deliver a manuscript, figures, limitations, data and code manifest, archived example and final handoff.

> Organize the paper around whether stretch affects cleavage, whether unloading during conditioning adds to passive enzyme exposure, and whether timing adds to equal motion. Distinguish the original questions from later exploratory analyses. For every principal claim identify the comparator, units, sample or virtual ensemble, source, uncertainty, validation status and analysis that could overturn it. Include discordant studies, failed rate and creep checks, null controls, early releases, sensitivity to model choice and the limits of a single guided incisor. Explain which results apply to the measured tissues and which are conditional predictions. Address clinical relevance only where supported.
>
> Report the effect of starting tension separately from relief imposed after a common start. Compare ideal relief, mechanically attainable relief and passive waiting. Explain which differences persist with vehicle and which depend on the assumed biological law. Identify the exploratory comparison that motivated 9D–9F. Keep independent validation and simulation reproducibility separate. State the domain of the [finite-motion bound](motion/v1.0.0/methods.md) and report the best searched path separately. Include the fixture reactions, assumed controller precision, the coordinate limits, and the change from site-resolved conditioning to a reduced axial pull. Report the 50% and 75% ideal relief benchmarks separately from the 5% peak criterion. Show paired sampling intervals alongside time and mesh changes for both held-out batches.
>
> Audit the [9F claim IDs](biology/v1.0.0/claims.md) against the [evidence table](biology/v1.0.0/results/evidence.csv). Separate assay rankings from the unresolved native PDL law. Report the protective/access tie, donor and swine-series overlap, the unresolved pig denominator and the opposite-direction pairs. Use the full reference batches for the motion claim. Identify matched subsets, outcome-selected examples and exploratory comparisons. Explain why force alone cannot identify intrinsic cleavage and which measurement could separate it from access.
>
> Include the [versioned playback cases](playback/v1.0.0/cases.json) and [browser checks](playback/v1.0.0/verification.md) in the small release audit. Compare ref/base/96100 at 28,802 s with its activity timestamp of 28,800 s and verify one equal-time loss. Label ref/base/96217 as outcome-selected. Identify surface-cell snapshots, site calculations and reduced peaks in captions. Test the offline viewer on a physical laptop if available and report hardware separately from the Cloud software renderer.
>
> Trace each figure and headline number to data, code and a revision. Include reuse terms, geometry and mesh identifiers, parameter provenance, seeds, dependency versions, checksums, hardware and runtime. Provide a small offline reproduction and full run instructions. Test the small run in a clean environment and record the commands and results in `research/task-11-handoff.md`. State which missing measurement would reduce uncertainty most. Keep new formulations and clinical recommendations outside the study.

**Review check.** Reproduce one published curve, one matched conditioning comparison and one principal paper figure from the release. Reconcile manuscript values with the archived tables and viewer. A reader can identify the strongest supported claim even if the motor shows no detectable advantage.
