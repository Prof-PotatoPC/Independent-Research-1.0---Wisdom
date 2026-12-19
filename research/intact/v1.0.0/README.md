# Task 6 · Intact socket mechanics v1.0.0

**Numerical verification passed for a small prescribed motion. Empirical validation failed for sustained creep and the common high-rate human material fit.** The human model supports conditional comparisons of small, intact motions. A claim about clinical extraction force or the effect of retreat remains unresolved.

[3D displacement and strain file](results/intact.vtu) · [Calibration and held-out comparison](calibration.md) · [Case table](results/cases.csv) · [Force and strain histories](results/history.csv) · [Handoff](../../task-6-handoff.md)

![Simulated reaction, loading and short dwell fits, and failure of the swine creep prediction](results/comparison.png)

Top left shows the finest FDI 31 simulation. Top right shows a separate swine reference fitted to midpoints of visible experimental force envelopes (shading). Bottom left shows the fit to one swine dwell with digitization allowances. Bottom right shows four held-out intact traces and two model predictions that overlap at this scale. [Gadzella et al., Figs. 10–11](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#F10)

## Open the model

In ParaView open [intact.vtu](results/intact.vtu), click Apply, and select **Warp By Vector** with `u_mm_6s` or `u_mm_66s`. Scale factor 1 is physical. The imposed motion is only 24 µm. Use a slice through the origin and threshold `domain` to 2 for the ligament. Color by the corresponding `fiber_strain_6s` or `fiber_strain_66s` in fractional strain. Outside the ligament these cell values are zero placeholders. Domains 1 and 3 are tooth and local bone. The file contains the intermediate mesh at the 16-step ramp resolution, with both states on reference coordinates. Its forces reproduce the intermediate run. The fine-grid estimates below use the larger meshes and tighter time steps. [Task 5 anatomy, attribution and CC BY 4.0 terms](../../anatomy/v1.0.0/README.md)

## Solver and constitutive assumptions

[Offline implementation](solver.py) · [Case definitions](study.py) · [Task 4 benchmarks](../../load-sharing/v1.0.0/benchmarks.md) · [Incoming handoff](../../task-5-handoff.md)

The published swine FEBio model includes large-strain elasticity, quasi-linear relaxation and energy-density-dependent damage. Its rate-specific inverse fits inform the time scenarios. For the available two-core machine I used a Python/SciPy finite-element solver with a piecewise nonlinear fiber law, exact constant-strain tetrahedral integration and implicit matrix relaxation. Its small-strain formulation limits the scope to the intact ramp. No FEBio executable was available in this environment. [Gadzella et al., numerical model, Eqs. 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/)

Use N, mm, s, MPa = N/mm², radians, and N·mm = mJ. The source assignments M, D and E are given in the [calibration report](calibration.md). All numerical design choices and sensitivity ranges below are **A (assumed)**, with no empirical probability assigned. Geometry, axis convention, modeled thickness and orientation follow [Task 5](../../anatomy/v1.0.0/provenance.csv).

- **Fixture.** In the primary case prescribe rigid tooth translation from 0 to +0.024 mm along local z in 6 s, then hold to 66 s. This displacement is about one tenth of nominal PDL width. Restrain all other rigid modes and fix the outer PDL face. A self-aligning sensitivity uses the same axial motion at the Task 5 origin and solves for two lateral translations and three small rotations from zero generalized lateral force and moment. Rigid motion is translation plus rotation vector crossed with the reference position. Elastic variants use actual tooth and/or bone tetrahedra with isotropic E = 18,000 and 1,000 MPa respectively, Poisson ratio 0.30. A deformable tooth is driven at nodes z ≥ 6 mm. A deformable bone collar is fixed on its last layer. The short case fixes the first of three coarse bone layers and omits the rest.
- **Ligament.** For linear shape gradients and displacement **u**, use ε = sym ∇**u**, axial strain e = **a**ᵀ ε **a** with the Task 5 unit field **a**. Let C be isotropic elasticity with E = m E₁ and ν = 0.35. Default m = 0.70, E₁ = 0.40454 MPa, E₂ = 2.84686 MPa. The matrix carries compression and shear. The fiber contribution to stress is s(e) **a**⊗**a**, with s(e) = f(e+p) − f(p), f(x) = (1−m)E₁ max(x,0) + (E₂−E₁) max(x−0.1005,0). Baseline p = 0. The ±0.02 cases shift recruitment with an initial balancing stress, a reference prestrain sensitivity at fixed geometry. Incremental stress can fall below its reference during unloading. The model assigns one fiber family per element with no separate discrete springs.
- **Time integration.** Matrix stress is Cε + g C(ε−α). Starting from zero history, update α by backward Euler, αₙ = (τ αₙ₋₁ + Δt εₙ)/(τ+Δt). The implementation tracks equivalent nodal history because strain is linear in displacement. The transferred g = 0.541 and τ = 20.75 s are uncertain. Commit history after equilibrium converges. Quasistatic balance excludes inertia. Use semismooth Newton, a line search and preconditioned conjugate gradients (relative target 10⁻⁸). The maximum free residual target is 10⁻⁹ N for translations or N·mm for rotations. The tighter run uses 10⁻¹⁰. Compare axial reaction from the imposed displacement mode with boundary force and moment sums about the reference origin.
- **Attachment and contact.** Shared nodes tie intact interfaces. Remaining exposed lateral surfaces are traction-free. The intact calculation has no slip, detachment, hard-surface contact or fracture. It ends within this tied regime. The separate opening test below exercises irreversible adhesion and compression on the root triangulation. A moving, detached root requires explicit contact, sliding, mixed-mode separation and clearance before using this model for extraction.

## Numerical accuracy

| Mesh | Ramp / hold steps | Peak N | End N | Work mJ | Wall s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coarse | 16 / 32 | 1.91885 | 1.36406 | 0.023350 | 1.27 |
| Intermediate | 16 / 32 | 1.91014 | 1.35748 | 0.023251 | 6.90 |
| Refined | 16 / 32 | 1.90600 | 1.35449 | 0.023203 | 28.12 |
| Refined | 32 / 64 | 1.90828 | 1.35248 | 0.023234 | 54.31 |

On the coarse mesh, 4, 8, 16 and 32 ramp steps gave 1.90562, 1.91435, 1.91885 and 1.92114 N. Hold steps are twice the ramp count. The finest ramp and hold steps are 0.1875 and 0.9375 s. At equal time resolution, changing the mesh alters both discretization and the independently reconstructed surfaces. These are observed differences. A formal asymptotic order is unavailable.

**Resolution screen.** Add absolute intermediate-to-refined changes at 16 steps, refined 16-to-32 changes and, where available, the coarse tolerance change. This yields 0.00642 N for the ramp peak, 0.00501 N for the hold endpoint (mesh and time only) and 0.000080 mJ for work, rounded up. The 1% peak-change and energy-gap checks are engineering screens for this test. They clear the observed differences. For paired effects, recompute errors on each actual loading path and the paired contrast, including contact and measurement resolution. A sign inside the resulting envelope stays unresolved. [Resolution by quantity](results/resolution.csv)

At peak, volume-weighted mean strains along the assumed axes are +0.325% cervical, −4.319% middle and +3.211% apical. The middle obliquity points toward the crown, so these fibers shorten and contribute no tensile stress where e ≤ 0. Mean-strain screens are 0.0052, 0.0056 and 0.0034 percentage points. The apical elementwise 95th percentile is 7.55% with a larger 0.19 percentage-point screen. These regional signs depend on assumed orientation and pose.

**Balance and energy.** Boundary force and moment imbalances stay below 10⁻⁷ N and 10⁻⁷ N·mm. The finest run's minimum deformation determinant is 0.968. The maximum displacement-gradient norm reaches 0.179, so finite-strain sensitivity remains open. Integrate input work by trapezoids. Stored energy sums the quadratic elastic and Maxwell energies and the integral of s(e). Viscous loss accumulates Δt g/τ times the volume integral of (ε−α):C:(ε−α) at each endpoint. At 66 s, 0.023234 mJ input partitions into 0.015827 mJ stored, 0.007300 mJ dissipated and 0.000106 mJ numerical gap (0.46%). Dissipation never decreases. The refined maximum gap falls from 0.000622 to 0.000204 to 0.000106 mJ for 4, 16 and 32 ramp steps. [Histories](results/history.csv)

## Sensitivities and failure test

All peak changes below use the coarse 4-step rigid reference (1.90562 N). The reference is deliberately common across these comparisons. Effects below the resolution screen need finer runs before assigning a sign.

| Scenario | Peak change | Interpretation |
| --- | ---: | --- |
| Elastic tooth / elastic collar / both | −0.42% / −0.12% / −0.53% | Conditional on the chosen moduli and grip |
| Short collar | −0.047% | +0.071% relative to the full elastic collar, below resolution |
| Free lateral motion and rotation | −0.60% | At peak, x = −0.00025 mm, y = 0.00228 mm, largest rotation magnitude by component 0.00050 rad |
| Prestrain +2% / slack offset −2% | +4.19% / −1.35% | Reference recruitment matters |
| All radial | +0.24% | Global peak insensitive at this resolution |
| Matrix fraction 0.40 / 0.95 | −38.61% / +32.18% | Partition strongly affects shear support |
| τ halved / doubled | −4.35% / +2.64% | Transferred time scale matters |
| No viscous branch | −30.37% | Purely elastic control |

The short and full collars explore only the Task 5 local support. Their agreement leaves the influence of the omitted jaw unresolved. [Geometry limitations](../../anatomy/v1.0.0/quality.md)

**Cohesive law.** Place one mode-I integration point per root face, weighted by area. Traction rises to 0.5 MPa at 0.005 mm opening, then falls linearly to zero at 0.080 mm. Use maximum previous opening for irreversible secant unloading and reloading, with compression penalty 100 N/mm³. Fracture work per area is 0.020 N/mm independent of element size. Impose a progressive local opening u times a factor increasing linearly from 0.5 to 1 over the ligament z span, u from 0 to 0.16 mm. Integrate generalized force (traction × face area × local factor, summed) against u. This verifies surface regularization under prescribed separation. Physical strength, mixed-mode evolution and coupled crack propagation remain uncalibrated.

At 640 increments the work is 2.03890, 2.04478 and 2.04591 mJ across meshes. The last two differ by 0.056%. On the refined mesh the integration error against area × fracture energy falls from 0.496% to 0.0258% to 0.00156% with 40, 160 and 640 increments. The first implementation exceeded the initial elastic slope below onset. Capping the secant at 100 N/mm³ corrected that error. The rerun passes the 0.1% quadrature and 0.5% mesh-change checks. [Separation table](results/cohesive.csv)

**Verification.** Task 4 A1–A9, G1 and G2 use the same tension-only calculation and equilibrium routine for free unknowns. The stiff-actuator case solves relative to the motor command to avoid cancellation. Both tolerance settings pass 252 scalar checks in total. The affine elastic, rigid-motion, unloading and compression checks pass. [Checks](checks.py) · [Errors and tolerances](results/benchmarks.csv)

## Reproduce offline

From this folder with the repository's Task 2 CSV and Task 5 meshes present, install [dependencies](requirements.txt) in a Python 3.12 environment. After setup, all input data are local. Run in order with assertions enabled. Each command refreshes the corresponding tables.

```bash
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python -B study.py
OPENBLAS_NUM_THREADS=1 python -B swine.py
OPENBLAS_NUM_THREADS=1 python -B checks.py
OPENBLAS_NUM_THREADS=1 python -B report.py
OPENBLAS_NUM_THREADS=1 python -B fields.py
```

Measured on shared Linux x86-64, Intel Xeon Platinum 8573C, two CPU quota and 8 GiB memory limit, single BLAS thread, CPU only. Timings include loading the mesh, assembly and solving each case. The setup approximates a modest computing budget. Student laptop performance depends on memory bandwidth, processor and sparse libraries. [Recorded timings](results/cases.csv)
