# Task 7 · Collagen integrity in the 3D ligament

**Conditional simulation v1.0.0** · [Task 6 handoff](../../task-6-handoff.md) · [Protocol](../../study-protocol-v1.0.0.md) · [Inputs](inputs.csv) · [Model equations](model.md) · [Task 7 handoff](../../task-7-handoff.md)

**The same cleavage pattern can have two causes.** In this model, stretch can slow the reaction itself, or less active enzyme can reach stretched tissue. We constructed one example in which the two give identical regional cleavage and tooth force throughout the hold. A measured change in bulk force alone cannot tell those explanations apart.

The public data leave the direction of the effect in human periodontal ligament (PDL) unresolved. This release makes predictions under five assumptions and checks the source models in the experiments where they were fitted. The target is native PDL with parent dental collagenase G (ColG). The dental study measured extraction force after exposure. Local active concentration and an early human cleavage curve remain missing. [Tohar et al., Methods and Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/) · [Evidence search](../../evidence/v1.0.0/search-log.md)

![Fixed-strain predictions and section through the virtual incisor ligament showing stretch and first cleavage](results/coupling.png)

**Reading the figure.** A shows separate fixed-length tests. Dots are model outputs and segments guide the eye. B shows the ligament alone, sliced at local x = 0 on the Task 5 reference. Red in the first section means lengthening along the modeled fiber axis. Yellow in the second means a larger fraction of initially accessible units was cleaved. The purple/blue tip follows from the assumed protective law. The accelerating law reverses this regional trend. [Figure code](figure.py) · [Task 5 frame](../../anatomy/v1.0.0/README.md)

## Fixed-strain predictions

Each table entry is the **percentage of the initially accessible pool first cleaved in 10 seconds**. The assumed relaxed hazard is 0.001 s⁻¹, the strain mapping is proportional and half the source log contrast transfers. These are virtual outcomes. The same-strain vehicle always gave zero cleavage. The final column compares the initial rate at 4% stretch with the relaxed rate. A finite-time percentage ratio and an onset rate ratio generally differ.

| Assumption | 0% stretch | 2% | 4% | 8% | Initial ratio at 4% |
|---|---:|---:|---:|---:|---:|
| Strain independent | 0.995% | 0.995% | 0.995% | 0.995% | 1.000 |
| Protective | 0.995% | 0.704% | 0.498% | 0.249% | 0.499 |
| Protection plateaus | 0.995% | 0.541% | 0.498% | 0.491% | 0.499 |
| Minimum at 4% | 0.995% | 0.779% | 0.610% | 0.732% | 0.612 |
| Accelerating | 0.995% | 1.247% | 1.562% | 2.450% | 1.575 |

[1, 5 and 10 s results](results/endpoints.csv) · [All samples, vehicle, exposure and reaction](results/fixed.csv) · [1,620 sensitivity rows](results/sensitivity.csv) · [Window checks](results/windows.csv). CSV strain and cleavage are **fractions**. Multiply by 100 for percent. The [transfer ledger](../../cleavage-rules/v1.0.0/results/transfer-proxy-contrasts.csv) identifies the source readouts. The protection scale uses bovine sclera, the minimum uses porcine tendon and acceleration uses bovine lung. [Flynn](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Mansoor](https://doi.org/10.1016/j.actbio.2026.01.056) · [Deng](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4)

**How uncertain is this?** At 4%, varying source corners and transfer strength gives initial ratios of 0.112–0.957 for protection, 0.242–0.945 for the minimum, and 1.014–12.64 for acceleration. These are design ranges. The extreme lung corner is a stress test sensitive to a small denominator. Some extreme cases substantially deplete the pool by 10 s. Read their analytic onset rates separately. Each range includes points inside the protocol's 0.80–1.25 equivalence band. No target cluster interval or empirical decision at 90%, 95% or 99% is available. Changing the fold margin to 1.10 or 1.50 cannot resolve that absence. [Task 3 uncertainty analysis](../../cleavage-rules/v1.0.0/transfer-notes.md)

**Access check.** Holding intrinsic chemistry constant, half or 1.5 times the relaxed local activity at 4% stretch gave 0.499% or 1.489% cleaved. A specially chosen access curve reproduced the protective result of 0.498% exactly. External exposure was unchanged. This demonstrates a possible ambiguity. Determining whether it occurs in PDL would require independent information on local activity or access.

## What happened in the 3D socket

We moved the human lower left central incisor (FDI 31) 0.024 mm over 6 s and held its position for 10 s of virtual exposure. The 6 s starting state matches the intermediate Task 6 model. Local strain can change during this hold. The socket experiment differs from the aligned specimen above.

| Predicted first cleavage at 10 s | Cervical | Middle | Apical | Whole PDL |
|---|---:|---:|---:|---:|
| Strain independent | 0.995% | 0.995% | 0.995% | 0.995% |
| Protective | 0.932% | 0.995% | 0.603% | 0.870% |
| Protection plateaus | 0.825% | 0.995% | 0.535% | 0.816% |
| Intermediate minimum | 0.950% | 0.995% | 0.742% | 0.913% |
| Accelerating | 1.040% | 0.995% | 1.459% | 1.133% |

The middle fibers shorten along the assumed axis, so the tension-only mapping gives them the relaxed rate. Under protection the whole result changes from 0.870% to 0.903% with delayed recruitment or 0.904% with the energy mapping. About 1.10% of the volume exceeds 8% tensile strain at onset and uses a capped response. No rupture is allowed in these comparisons. [Regional histories](results/regional.csv) · [Orientation assumptions](../../anatomy/v1.0.0/provenance.csv)

**Force interpretation.** In the vehicle, reaction fell from 1.91014 to 1.68877 N through relaxation alone. Protection gave 1.68854 N at 10 s, a paired change of −0.000233 N. Squaring the integrity multiplier roughly doubled that small change. A change of this size depends on the assumed stiffness law. It is smaller than the change in absolute reaction under mesh refinement. These numbers refer only to a guided hold. They provide no extraction peak, retreat effect or clinical force estimate. [Paired active minus vehicle changes](results/paired_changes.csv) · [Task 6 validation failures](../../intact/v1.0.0/calibration.md)

## How well did the source models predict withheld observations?

We recomputed predictions from the frozen Task 3 fits at the original withheld loads. These repeat the existing holdouts and supply no new independent validation. Errors below are time-weighted root mean square errors in **fraction of beads remaining**. Each curve is an aggregate. Time points cannot supply an independent specimen count.

| Withheld curve | Constant | Signed exponential | Rapid plateau | Constant two-phase |
|---|---:|---:|---:|---:|
| [Camp Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4), 9.4 pN | 0.0649 | 0.6909 | 0.0546 | 0.0541 |
| [Adhikari Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2), 15 pN | 0.0371 | 0.3977 | 0.0644 | 0.0300 |

The single signed exponential extrapolated poorly in both assays. Different background and phase choices limit model ranking. For [Flynn's bovine scleral fibrils, §3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/), the withheld mean signed radial change was +0.0023 nm/s (SD 0.0010, three fibrils, 23.9 pN per initial monomer). Constant erosion predicted −0.02909 and the signed exponential +0.00250 nm/s including sham drift. The positive value is compatible with little erosion plus drift. No radius loss was converted to a count of cuts.

[Bead observations, bounds and predictions](results/beads.csv) · [All 25 scores](results/bead_scores.csv) · [Radial observations, predictions and sensitivity](results/fibrils.csv) · [Independent recalculation](holdout.py) · [Task 3 phase and proxy limitations](../../cleavage-rules/v1.0.0/analysis.md)

## Open and reproduce

1. Download [Task7-ParaView.zip](results/Task7-ParaView.zip), unzip it, keep all files together and open **ligament.pvd** in ParaView. Click **Apply**, color by **cleaved_percent**, set a fixed range of 0–1 and press Play. Read exposure time at 0, 1, 2, 5 and 10 s. The snapshot spacing varies. The mesh stays at reference coordinates. Only the fields change.
2. For strain select **fiber_strain_percent** and a range of −11 to 11. Use Slice, X Normal, origin (0, 0, 0) for the figure view. The standalone [protect.vtu](results/protect.vtu) stores the same snapshots as separate fraction arrays. Only the PDL is included. This is the illustrative protective scenario.
3. In a checkout of this branch use Python 3.12 and the [Task 6 dependencies](../../intact/v1.0.0/requirements.txt). From this directory run the commands below. With the dependencies installed the rebuild is offline. The last command rechecks holdout leakage in a temporary copy of Task 2.

```sh
python -m pip install -r ../../intact/v1.0.0/requirements.txt
python -B run.py
python playback.py results/Task7-ParaView.zip
python -B verify.py
python -B ../../cleavage-rules/v1.0.0/verify.py
```

With ParaView installed, you can also run `pvpython check_playback.py` in this directory. ParaView 5.13 loaded all five times.

[Verification details and limitations](model.md) · [Solver](spatial.py) · [Kinetics](kinetics.py) · [Window audit](windows.py) · [Playback export](playback.py)

Geometry and sections adapt Cristian Díaz, Carlos Andres Ferro Sanchez and Oscar Campo (2024), *Data of 3D models of human jaw with teeth, ligaments, and bone structures*, [Mendeley Data v1](https://doi.org/10.17632/97c3pf8h2h.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include Task 5 remeshing and coordinate transformation, isolating the ligament and adding simulated fields.
