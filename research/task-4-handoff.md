# Task 4 handoff · Load redistribution after a cut

**Task 4 complete · Task 5 anatomy pending**

## Deliverable

- [Mathematical note v1.0.0](load-sharing/v1.0.0/README.md) derives fixed tooth displacement, fixed total force, and finite actuator stiffness equilibria.
- [Benchmark specification](load-sharing/v1.0.0/benchmarks.md) gives axial, slack/recruitment, oblique projection and rotational cases with units and acceptance tolerances. [Reference audit](load-sharing/v1.0.0/verify.py)
- [Task 3 results](cleavage-rules/v1.0.0/analysis.md) and the [incoming handoff](task-3-handoff.md) establish the assay-specific cleavage evidence. The cut in Task 4 is a prescribed removal. All fixture inputs are A (assumed).

For identical parallel fibers that survive one cut, a quasi-static retreat with a finite linear actuator puts survivor tension strictly below pre-cut tension when $d>uk/(K+Nk)$. Here $d$ and the pre-cut command $u$ use mm, $k$ and $K$ use N/mm, and $N$ is the initial fiber count. At zero retreat the actuator force drops while every survivor gains tension. The inequality applies to the stated axial model. The geometry benchmarks show why a socket requires regional survivor histories. [Roadmap](3d-study-roadmap.md#question-2--derive-when-a-retreat-actually-unloads-surviving-fibers) · [Protocol](study-protocol-v1.0.0.md#experiment-2--event-triggered-retreat-in-a-virtual-socket)

## Checks

- **Passed.** The reference audit ran six test groups spanning the analytic equilibria, threshold and brackets, zero retreat, the stiff-actuator limit, slack onset, oblique reaction, and rotational equilibrium. The finite-stiffness threshold agrees with the roadmap with the same notation and explicit assumptions. All eight existing synthetic prototype tests also passed.
- **Pending.** The future socket solver must reproduce the reference states at its own boundary interfaces. Empirical unloading and a change in the later peak remain separate outcomes. Use the protocol's matched final pull and record early release, work, and whole-procedure peak. The primary porcine dental ColG comparison varied enzyme treatment. [Tohar et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004)

## Open decisions and effects on the next task

| Decision | Effect on Task 5 and downstream work |
| --- | --- |
| Select a licensed human single-rooted tooth and document the coordinate frame, pull axis, root reference, regional interfaces, and attachment lever arms. | These determine the projections and moments the future solver must resolve. Task 5 should identify the FDI tooth and keep modeled thickness distinguishable from imaged anatomy. [Task 5 prompt](3d-study-prompts.md#task-5) · [Candidate geometry and license](https://doi.org/10.17632/97c3pf8h2h.1) |
| Resolve regional fiber directions, dispersion, and slack/reference-length distributions where evidence permits. | Track uncertainty and provenance in Task 5. Geometry alone leaves the taut set and regional sign of unloading undetermined. Carry the unresolved inputs into Task 6 sensitivities. [Primary human PDL architecture study](https://pubmed.ncbi.nlm.nih.gov/39299626/) |
| Determine fixture restraint, actuator stiffness, travel, sensor timing and retreat envelope. | Document boundaries and pose conventions during geometry preparation. Task 6 needs these for mechanical verification and Task 8 needs them for a calibrated trigger and command. A toy threshold in mm supplies no physical setting for those tasks. [Protocol, Experiment 2](study-protocol-v1.0.0.md#experiment-2--event-triggered-retreat-in-a-virtual-socket) |
| Identify a native PDL–parent ColG load–cleavage law and an external matched retreat comparison. | Task 5 can proceed. Later coupling and final-pull predictions remain conditional on the chosen kinetic scenarios and mechanical calibration. [Task 2 evidence search](evidence/v1.0.0/search-log.md) · [Task 3 synthesis](cleavage-rules/v1.0.0/analysis.md) |
