# Research index

[Browse by task](../tasks/README.md) · [Open figure gallery](../figures/README.md) · [Read the paper](paper/v1.0.0/manuscript.pdf) · [Study home](../README.md)

The study uses public data to investigate collagen cleavage and load redistribution in the periodontal ligament. The [roadmap](3d-study-roadmap.md) sets out the sequence of experiments and checks. The [task prompts](3d-study-prompts.md) specify each deliverable.

## Completed work

| Task | Main output | Supporting material |
| --- | --- | --- |
| 1. Study design | [Protocol v1.0.0](study-protocol-v1.0.0.md) | [Handoff to evidence collection](task-2-handoff.md) |
| 2. Evidence dataset | [Evidence v1.0.0](evidence/v1.0.0/README.md) | [Source ledger](evidence/v1.0.0/source-ledger.csv) · [Search log](evidence/v1.0.0/search-log.md) · [Data dictionary](evidence/v1.0.0/data-dictionary.md) |
| 3. Cleavage-rule analysis | [Figure 1 and results v1.0.0](cleavage-rules/v1.0.0/README.md) | [Analysis](cleavage-rules/v1.0.0/analysis.md) · [Figure PDF](cleavage-rules/v1.0.0/results/figure-1.pdf) · [Handoff into fitting](task-3-handoff.md) |
| 4. Load redistribution | [Mathematical note v1.0.0](load-sharing/v1.0.0/README.md) | [Solver benchmark](load-sharing/v1.0.0/benchmarks.md) · [Task 4 handoff](task-4-handoff.md) |
| 5. Anatomical reference | [FDI 31 meshes and orientation fields v1.0.0](anatomy/v1.0.0/README.md) | [Provenance](anatomy/v1.0.0/provenance.csv) · [Quality report](anatomy/v1.0.0/quality.md) · [Task 5 handoff](task-5-handoff.md) |
| 6. Intact mechanics | [Offline FEM and convergence](intact/v1.0.0/README.md) | [Calibration and validation failures](intact/v1.0.0/calibration.md) · [Task 6 handoff](task-6-handoff.md) |
| 7. Spatial cleavage and weakening | [Coupling and fixed-strain assays](coupling/v1.0.0/README.md) | [Time series](coupling/v1.0.0/results/regional.csv) · [ParaView](coupling/v1.0.0/results/Task7-ParaView.zip) · [Task 7 handoff](task-7-handoff.md) |
| 8. Matched virtual extractions | [Motor benchmark and figures](motor/v1.0.0/README.md) | [Extraction analysis](motor/v1.0.0/results/analysis.csv) · [Methods](motor/v1.0.0/methods.md) · [Task 8 handoff](task-8-handoff.md) |
| 9. Sensitivity and identifiable claims | [Sign map and uncertainty](sign-map/v1.0.0/README.md) | [Claim register](sign-map/v1.0.0/claims.md) · [Effects](sign-map/v1.0.0/results/effects.csv) · [Task 9 handoff](task-9-handoff.md) |
| 9B. Prolonged enzymatic conditioning | [Report and figure](conditioning/v1.0.0/README.md) | [Addendum](conditioning/v1.0.0/protocol.md) · [Paired effects](conditioning/v1.0.0/results/effects.csv) · [Handoff](task-9b-handoff.md) |
| 9C. Independent checks | [Report and figure](independent-checks/v1.0.0/README.md) | [Evidence](independent-checks/v1.0.0/evidence.md) · [Claims](independent-checks/v1.0.0/claims.md) · [Handoff](task-9c-handoff.md) |
| 9D. Temporary relaxation | [Report and figure](relaxation/v1.0.0/README.md) | [Dated plan](relaxation/v1.0.0/plan.md) · [Targets](relaxation/v1.0.0/results/targets.csv) · [Handoff](task-9d-handoff.md) |
| 9E. Mechanical feasibility | [Motion search and maps](motion/v1.0.0/README.md) | [Finite bounds](motion/v1.0.0/methods.md) · [Paired simulations](motion/v1.0.0/results/effects.csv) · [Handoff](task-9e-handoff.md) |
| 9F. Biological evidence | [Model comparison](biology/v1.0.0/README.md) | [Evidence](biology/v1.0.0/results/evidence.csv) · [Claims](biology/v1.0.0/claims.md) · [Handoff](task-9f-handoff.md) |
| 10. Synchronized playback | [Viewer](../docs/viewer/index.html) | [Versioned cases](playback/v1.0.0/cases.json) · [Checks](playback/v1.0.0/verification.md) · [Handoff](task-10-handoff.md) |
| 11. Computational paper | [Illustrated paper and appendices](paper/v1.0.0/manuscript.pdf) | [Release instructions](paper/v1.0.0/README.md) · [Data and code trace](paper/v1.0.0/trace.csv) · [Final handoff](task-11-handoff.md) |

## Final result

On the modeled incisor, bounded motion could unload some fibers while tightening others. Neither the later force benefit nor a timing advantage was reliable. [Reproduce the comparisons](task-11-handoff.md) and see [what evidence could change the conclusion](paper/v1.0.0/claim-audit.csv).

## Background and prototype

- [Background notes](background/README.md) contain the original literature review, patent context, and early synthetic release model.
- The [simulation research notes](simulation-research.md) and [prototype manuscript](manuscript.md) describe the assumptions behind the synthetic socket. The browser controls and reproduction commands are in the [prototype guide](../docs/README.md).
