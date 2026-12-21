# Periodontal ligament mechanics study

An independent computational dentistry study using public data. The periodontal ligament, or PDL, is the thin layer of fibers that holds a tooth root in its socket. The study asks whether stretch changes how quickly collagenase G cuts those fibers and whether briefly unloading surviving fibers after a break changes the force needed for a later pull.

## Study progress

| Task | Status | Start here |
| --- | --- | --- |
| 1. Design the comparisons | Complete | [Study protocol](research/study-protocol-v1.0.0.md) |
| 2. Build the public evidence dataset | Complete | [Evidence release](research/evidence/v1.0.0/README.md) |
| 3. Compare cleavage rules | Complete | [Figure 1 and results](research/cleavage-rules/v1.0.0/README.md) |
| 4. Derive load redistribution after a cut | Complete | [Mathematical note and solver benchmark](research/load-sharing/v1.0.0/README.md) · [Handoff](research/task-4-handoff.md) |
| 5. Prepare the 3D anatomical reference | Complete | [FDI 31 geometry and fiber fields](research/anatomy/v1.0.0/README.md) · [Mesh checks](research/anatomy/v1.0.0/quality.md) · [Handoff](research/task-5-handoff.md) |
| 6. Test intact mechanics | Numerical checks passed, validation limited | [Solver and results](research/intact/v1.0.0/README.md) · [Handoff](research/task-6-handoff.md) |
| 7. Couple cleavage to the 3D ligament | Conditional scenarios verified | [Results and figure](research/coupling/v1.0.0/README.md) · [ParaView playback](research/coupling/v1.0.0/results/Task7-ParaView.zip) · [Handoff](research/task-7-handoff.md) |
| 8. Test motor retreat | Conditional benchmark complete | [Matched extractions](research/motor/v1.0.0/README.md) · [Event trace](research/motor/v1.0.0/results/event.png) · [Handoff](research/task-8-handoff.md) |
| 9. Map changes in direction | Conditional sensitivity analysis complete | [Sign map](research/sign-map/v1.0.0/README.md) · [Claims](research/sign-map/v1.0.0/claims.md) · [Handoff](research/task-9-handoff.md) |
| 9B. Test passive conditioning | No resolved motor advantage | [Report and figure](research/conditioning/v1.0.0/README.md) · [Protocol addendum](research/conditioning/v1.0.0/protocol.md) · [Handoff](research/task-9b-handoff.md) |
| 9C. Challenge the explanation and size | No resolved added benefit in 128 reference pairs | [Report and figure](research/independent-checks/v1.0.0/README.md) · [Evidence](research/independent-checks/v1.0.0/evidence.md) · [Claims](research/independent-checks/v1.0.0/claims.md) · [Handoff](research/task-9c-handoff.md) |
| 9D. Test temporary relief | Benefit depends on the biological rule and support loss | [Report and figure](research/relaxation/v1.0.0/README.md) · [Plan](research/relaxation/v1.0.0/plan.md) · [Handoff](research/task-9d-handoff.md) |

**Task 9B** found a small increase in simulated cleavage under assumed stretch protection. Unloading left the same attachments connected in all 64 reference pairs. The later peak change was below numerical resolution. See [why the starting tension matters](research/3d-study-roadmap.md#after-task-9b).

**Next steps** begin with the [Task 9D handoff](research/task-9d-handoff.md). [9E](research/3d-study-prompts.md#task-9e) tests how much relief tooth motion can achieve and [9F](research/3d-study-prompts.md#task-9f) compares the biological explanations before 3D playback and manuscript preparation.

[Research index](research/README.md) · [Full study roadmap](research/3d-study-roadmap.md) · [Remaining prompts](research/README.md#remaining-work)

## Latest findings

[Task 9D](research/relaxation/v1.0.0/README.md) tested hypothetical temporary relief from identical starting states. With 2% peak starting strain and 16 h exposure, complete relief lowered the simulated later peak by 24.5% under assumed stretch protection and by 23.5% on fresh draws. Relief had negligible effect under strain independence and raised the peak under acceleration. Whether any tooth movement can deliver comparable relief remains open.

In [Task 9C](research/independent-checks/v1.0.0/README.md) the simulated motor relaxed some attachments while tightening others. The small increase in cleavage left the same attachments connected in all 128 reference pairs. The effect at higher resting tension depended on how the model represented attachment failures. The [evidence update](research/independent-checks/v1.0.0/evidence.md) found experimental support for residual stretch in ligament specimens. The amount of tension a motor can relieve remains open.

Backing off lowered the simulated peak under some combinations of recovery, fiber angle and cleavage assumptions. No detectable mean advantage came from timing that motion to a break across 160 settings. [Task 9 sign map and uncertainty](research/sign-map/v1.0.0/README.md)

In the guided virtual incisor, backing off briefly unloaded stretched bundles. The later pull required about 0.022% more force in the main comparison. Retiming the same motion made no detectable difference. The model has no validated human extraction prediction. [Task 8 results](research/motor/v1.0.0/README.md)

The 3D model produced the same cleavage and tooth-force histories under two different assumptions. In one, stretch slowed the reaction. In the other, less active enzyme reached stretched tissue. The simulations show why local enzyme access matters when interpreting a stretch experiment. [Task 7 results](research/coupling/v1.0.0/README.md)

The model that best predicted a new load depended on the experiment. A constant rate predicted the Adhikari bead data best. In Camp's bead experiment, a rate that kept slowing with force predicted too many beads remaining at the highest load. The response of native PDL to the dental enzyme remains unresolved. [Figure 1 reading guide](research/cleavage-rules/v1.0.0/README.md#how-to-read-figure-1) · [Camp et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

## Repository guide

| Folder | Contents |
| --- | --- |
| [`research/`](research/) | Study plan, versioned evidence and analyses, and handoffs |
| [`research/background/`](research/background/) | Original wisdom-tooth literature review, exploratory notes, and an early synthetic model |
| [`docs/`](docs/) | Ligament Mechanics Lab browser prototype, which uses synthetic examples |
| [`tests/`](tests/) | Verification for the browser prototype |

[Prototype setup and reproduction](docs/README.md)
