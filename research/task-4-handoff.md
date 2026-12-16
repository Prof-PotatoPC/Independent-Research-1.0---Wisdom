# Task 4 handoff · Load redistribution after a cut

**Task 3 complete · Task 4 pending**

Start with the [Task 4 prompt](3d-study-prompts.md#task-4), the [roadmap derivation](3d-study-roadmap.md#question-2--derive-when-a-retreat-actually-unloads-surviving-fibers), and the [Task 1 protocol](study-protocol-v1.0.0.md). The [Task 3 analysis](cleavage-rules/v1.0.0/README.md) describes public cleavage and tissue proxy evidence in each assay's own units.

## What Task 4 needs to deliver

1. Write the before- and after-cut equilibrium for identical, initially taut fibers under fixed tooth displacement, fixed total force, and displacement through an actuator of finite stiffness. Declare positive directions, the force or displacement held fixed, and the instant at which each quantity is compared.
2. Derive the retreat threshold for surviving fibers to carry less tension than before the cut. Use the same notation as the roadmap so the result can be checked directly. Work one numerical example with explicitly assumed spring stiffnesses in N/mm and displacements in mm. Check the zero-retreat and stiff-actuator limits.
3. Explain how recruitment of slack fibers, oblique directions, and root rotation could change the sign of individual fiber loads. Define a future solver benchmark with input values, exact outcomes where available, and a tolerance tied to solver precision.
4. Keep the externally measured force drop, the change in each surviving fiber's tension, and the peak of a later extraction as distinct observables.

## Inputs and limits carried forward

| Item | Effect on Task 4 and later work |
|---|---|
| **Cleavage law in native PDL** | The target law remains unidentified. Treat the cut as a specified mechanical event for the equilibrium calculation. The molecular studies use pN and the tendon study uses strain relative to its heel point. A validated target load-sharing and observation model would be required to relate them. [Task 2 search](evidence/v1.0.0/search-log.md) · [Task 3 report](cleavage-rules/v1.0.0/analysis.md) |
| **Model parameters** | Mark illustrative stiffnesses, actuator compliance, initial displacement, and the rest lengths as assumed. Preserve species and setup for any measured force benchmarks. Existing prototype values are synthetic. [Protocol](study-protocol-v1.0.0.md) |
| **Retreat comparison** | The literature recheck found no paired experiment with an event-triggered retreat and a common final pull. Task 4 can verify the mechanical unloading conditions and specify benchmark cases. Extraction-force validation remains a separate later step. [Evidence search](evidence/v1.0.0/search-log.md) |
