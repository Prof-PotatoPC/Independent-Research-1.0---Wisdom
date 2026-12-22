# Periodontal ligament mechanics study

This computational study asks whether stretch changes collagen cleavage and whether unloading the ligament makes a later tooth pull easier. It uses public measurements and simulations of a single guided incisor.

**[Read the paper](research/paper/v1.0.0/manuscript.pdf)** · **[Browse tasks](tasks/README.md)** · **[Browse figures](figures/README.md)** · [Download the viewer](docs/viewer/index.html) · [Reproduce the results](research/paper/v1.0.0/README.md)

[![Three matched simulations of the guided incisor in PDL Atlas](figures/10-synchronized-playback.png)](tasks/10-viewer/README.md)

The simulated motion relieved about 11% of integrated tension. Some regions tightened, and the later force benefit remained uncertain. The [evidence review](tasks/09F-biological-evidence/README.md) explains why the strain response in native ligament is still unresolved.

## Browse by task

Open a task to find its report, inputs, code, checks and figures. The [task index](tasks/README.md) also links directly to each handoff.

### Design and evidence

| Task | Research question |
| --- | --- |
| [1 · Study design](tasks/01-study-design/README.md) | Which comparisons can answer the original research questions? |
| [2 · Public evidence](tasks/02-evidence/README.md) | What measurements were available, and how were they recovered? |
| [3 · Cleavage models across assays](tasks/03-assay-comparisons/README.md) | Which model predicts an omitted load in each preparation? |

### Mechanics and anatomy

| Task | Research question |
| --- | --- |
| [4 · Load sharing after a cut](tasks/04-load-sharing/README.md) | When does retreat actually unload the surviving fibers? |
| [5 · Incisor geometry and meshes](tasks/05-anatomy/README.md) | How was the FDI 31 tooth and socket reconstructed? |
| [6 · Intact ligament mechanics](tasks/06-intact-mechanics/README.md) | How well does the intact model reproduce the mechanical measurements? |
| [7 · Spatial cleavage and weakening](tasks/07-spatial-cleavage/README.md) | How do fixed strain and a fixed root pose differ? |

### Motion and sensitivity

| Task | Research question |
| --- | --- |
| [8 · Event-triggered motor retreat](tasks/08-motor-retreat/README.md) | Does retreat after a loss change the later pull compared with a pause, continued advance or replay? |
| [9 · Sensitivity and sign changes](tasks/09-sensitivity/README.md) | Which assumptions can reverse the effect of retreat? |

### Prolonged exposure and biological interpretation

| Task | Research question |
| --- | --- |
| [9B · Prolonged conditioning](tasks/09B-conditioning/README.md) | Does a brief axial correction during exposure add to passive waiting? |
| [9C · Independent checks](tasks/09C-independent-checks/README.md) | Do new virtual draws or independent measurements change the interpretation? |
| [9D · Starting strain and ideal relief](tasks/09D-ideal-relief/README.md) | How does starting relaxed differ from relieving tension after a common start? |
| [9E · Feasible tooth motion](tasks/09E-motion/README.md) | How much integrated tension can a bounded rigid motion relieve? |
| [9F · Biological explanations](tasks/09F-biological-evidence/README.md) | Can the evidence distinguish intrinsic protection, restricted access and damage? |

### Viewer and paper

| Task | Research question |
| --- | --- |
| [10 · Synchronized 3D viewer](tasks/10-viewer/README.md) | How can a reader inspect the recorded poses, local fields and later peaks? |
| [11 · Computational paper and release](tasks/11-paper/README.md) | What did the study establish, and how can a reader reproduce it? |

## Study records

[Final handoff](research/task-11-handoff.md) · [Claim audit](research/paper/v1.0.0/claim-audit.csv) · [Data and figure sources](research/paper/v1.0.0/trace.csv) · [Study roadmap](research/3d-study-roadmap.md) · [Original prompts](research/3d-study-prompts.md)

<details>
<summary>Findings by stage</summary>

[Task 9F](research/biology/v1.0.0/README.md) found that lower intrinsic cleavage and less active enzyme reaching strained collagen could give the same simulated cuts and forces. The [reviewed evidence](research/biology/v1.0.0/results/evidence.csv) cannot distinguish them in native PDL. More simulated cuts also did not guarantee a lower peak. [Matched cases](research/biology/v1.0.0/results/discordance.csv)

[Task 9E](research/motion/v1.0.0/README.md) found about 11% integrated tension relief under the assumed protective law. Bounded movement unloaded the middle third and tightened the apical third. Neither 9D relief benchmark was reachable in the reference simulations. Mean later peak force fell by 2.83% and 2.27%, but the change did not clear numerical uncertainty in both batches. [Matched results](research/motion/v1.0.0/results/effects.csv) · [Numerical checks](research/motion/v1.0.0/results/resolution.csv)

[Task 9D](research/relaxation/v1.0.0/README.md) tested hypothetical temporary relief from identical starting states. With 2% peak starting strain and 16 h exposure, complete relief lowered the simulated later peak by 24.5% under assumed stretch protection and by 23.5% on fresh draws. Relief had negligible effect under strain independence and raised the peak under acceleration.

In [Task 9C](research/independent-checks/v1.0.0/README.md) the simulated motor relaxed some attachments while tightening others. The small increase in cleavage left the same attachments connected in all 128 reference pairs. The effect at higher resting tension depended on how the model represented attachment failures. The [evidence update](research/independent-checks/v1.0.0/evidence.md) found experimental support for residual stretch in ligament specimens.

Backing off lowered the simulated peak under some combinations of recovery, fiber angle and cleavage assumptions. No detectable mean advantage came from timing that motion to a break across 160 settings. [Task 9 sign map and uncertainty](research/sign-map/v1.0.0/README.md)

In the guided virtual incisor, backing off briefly unloaded stretched bundles. The later pull required about 0.022% more force in the main comparison. Retiming the same motion made no detectable difference. The model has no validated human extraction prediction. [Task 8 results](research/motor/v1.0.0/README.md)

The 3D model produced the same cleavage and tooth-force histories under two different assumptions. In one, stretch slowed the reaction. In the other, less active enzyme reached stretched tissue. The simulations show why local enzyme access matters when interpreting a stretch experiment. [Task 7 results](research/coupling/v1.0.0/README.md)

The model that best predicted a new load depended on the experiment. A constant rate predicted the Adhikari bead data best. In Camp's bead experiment, a rate that kept slowing with force predicted too many beads remaining at the highest load. The response of native PDL to the dental enzyme remains unresolved. [Figure 1 reading guide](research/cleavage-rules/v1.0.0/README.md#how-to-read-figure-1) · [Camp et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

</details>

## Repository guide

| Folder | Contents |
| --- | --- |
| [tasks](tasks/) | Numbered study sections with links to results, data, checks and handoffs |
| [figures](figures/) | Main graphs, supplementary figures and viewer screenshots |
| [research](research/) | Versioned source data, analyses, geometry, model code and release materials |
| [docs/viewer](docs/viewer/) | PDL Atlas, the standalone browser viewer for archived cases |
| [research/background](research/background/) | Literature review and early conceptual work |
| [docs](docs/README.md) and [tests](tests/) | Earlier synthetic browser prototype and its tests |
