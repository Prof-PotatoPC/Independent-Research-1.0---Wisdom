# Task 7 model, validity and verification

[Results and data index](README.md) · [Input ledger](inputs.csv) · [Study protocol](../../study-protocol-v1.0.0.md) · [Task 3 fits](../../cleavage-rules/v1.0.0/analysis.md) · [Task 6 solver](../../intact/v1.0.0/README.md)

## What is counted

M means measured or source-reported, D digitized, E transferred from another tissue or preparation and A assumed. All virtual design choices below are A. Dynamic outputs are predictions. Source observations retain their M or D status in the [evidence ledger](../../evidence/v1.0.0/cleavage-observations.csv). The target identity follows [Tohar et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/). Their nominal delivery and long incubation do not determine active concentration inside the ligament.

Define one site as one initially accessible type I collagen unit in native matrix, followed until its first enzyme cut. Each pair starts with the same normalized count 1. Each element gets a share proportional to its undeformed volume. The spatial mask is domain 2, with cervical, middle and apical labels 1, 2, 3. The absolute count, susceptible mass, within-region density, crosslinks, other collagen types, and segmentation error are unknown. The normalization assumes uniform accessibility and that this pool represents the tensile branch. The matrix remains intact.

Let S be the local fraction still chemically intact, C = 1 − S the expected fraction first cleaved and B a separate irreversible mechanical rupture flag. S starts at 1 and B at 0. The pool remains observable after hypothetical mechanical failure. Chemical events and mechanical events can overlap. Adding C and B would double count. For site hazard k in s⁻¹, time step Δt in s and a held activity within the step,

$$
S_{n+1}=S_n\exp(-k_n\Delta t),\qquad
B_{n+1}=B_n\lor [e_n\ge e_{break}],\qquad
m_{n+1}=(1-B_{n+1})S_{n+1}^{p}.
$$

The threshold is disabled in production. A prescribed threshold 0.02 in a two-site test exercises the flag alone. No physical rupture or probabilistic cut event has been calibrated. This is a deterministic expected fraction model. A future trigger experiment needs a separate event and separation law.

## How strain enters chemistry

At a fixed local site let e be signed fiber strain as a fraction. The [Task 6 operator](../../intact/v1.0.0/solver.py) computes it as the projection of the symmetric displacement gradient along the [Task 5 axis](../../anatomy/v1.0.0/README.md). The small-strain approximation corresponds to fractional directional extension to first order. The integrated reaction on the tooth is never divided among molecules.

The unknown relationship between tissue and fibril stretch is bracketed by three mappings. Let u be e clipped to [0, 0.08]. All drives x are dimensionless, equal 1 at 4% strain and at most 2. Nonpositive e is slack under the mechanical reference and retains relaxed chemistry.

| Mapping A | x | Interpretation |
|---|---|---|
| affine | u / 0.04 | Fiber strain directly follows tissue projection. |
| recruited | min(2, max(u − 0.01, 0) / 0.03) | First 1% takes up slack in the chemical mapping only. |
| energy | min(2, (u / 0.04)²) | Normalize undamaged tensile strain energy to its 4% value below the second stiffness branch. |

No public calibration supplies a force per molecule or a count of parallel load-bearing strands. Molecular pN, fibril pN per initial monomer, tendon heel strain and lung kPa therefore remain distinct. Molecular observations inform competing shapes and their failure tests only. Tissue-to-site transfer preserves a fraction α of a source log contrast. No source's absolute rate or phase becomes a PDL rate. [Task 3 transfer analysis](../../cleavage-rules/v1.0.0/transfer-notes.md)

Define relative activity c, relaxed hazard k₀ and dimensionless log contrast L. The model uses

$$
k=k_0 c\exp(\alpha L(x)).
$$

| Law | L(x) | Scale and uncertainty |
|---|---|---|
| flat | 0 | Exact independence by assumption. |
| protect | x ln r | r = 0.24895 from low versus slack effective radial loss, correcting both by the same sham drift. E from M bovine sclera. [Flynn §3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) |
| saturate | ln r × (1 − exp(−4x)) / (1 − exp(−4)) | Same r at x = 1. Rapid plateau is a competing shape with assumed scale 0.25. [Camp Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) |
| minimum | Piecewise linear through (0, 0), (1, ln 0.37429), (1.5, ln 0.54039), constant thereafter | E from D static extra probe-force decay in porcine tendon. The heel location at 4% is A. Cyclic loading remains outside this law. [Mansoor et al.](https://doi.org/10.1016/j.actbio.2026.01.056) |
| accelerate | x ln 2.48 | E from D bovine lung. Ratio of fractional modulus losses after 60 min at 600 kPa versus unloaded. [Deng Fig. 4c](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4) |

Values are rounded here. [Exact inputs and source observation IDs](../../cleavage-rules/v1.0.0/results/transfer-proxy-contrasts.csv) and the [implementation](kinetics.py) define the calculations. The assumed scenarios cover 0–8% tensile strain and 0–10 s following onset only. Outputs above the strain range use the cap. The proxy extension beyond x = 1 is exploratory even inside this range. No safe biological range, persistent phase, temperature dependence or dose conversion is established.

**Parameter distribution.** Within each law and strain the sensitivity design is the complete product of discrete uniform weights on k₀ ∈ {0.0005, 0.001, 0.002} s⁻¹, α ∈ {0.1, 0.5, 1}, three mappings and three source corners (low, point, high). The center rate gives about 1% relaxed loss in 10 s for a readable early numerical test. Both tendon ratios take the same corner together. These 81 combinations include repeats for inactive parameters. Equal design weights carry no population probabilities. Source corners reflect descriptive uncertainty, including unspecified lung whiskers. They have no joint coverage guarantee. The law, exposure and mechanics alternatives remain separate. The primary runs use point proxies, α = 0.5, k₀ = 0.001 s⁻¹, affine mapping and p = 1. The p = 2 run tests faster loss of tensile stiffness.

## Exposure, controls and identifiability

c is local active concentration relative to its relaxed reference. The product k₀c assumes linear dependence on relative activity. The reference activity in physical units, temperature, buffer, lot and absolute dose are unknown. Paired arms share these conditions and a common step onset. Integrated c dt has units of reference-equivalent seconds. The matched case fixes c = 1 everywhere and the vehicle has c = 0. The access alternatives change only delivery at fixed external input, with c = 1 ± 0.5 min(x, 1). These are instantaneous access sensitivities. No diffusion coefficient or transport time is inferred.

For the exact mimic, set the intrinsic law flat and c = exp(α x ln r). Its hazard equals the protective law at c = 1 for every local state. Starting from the same state, both runs then have identical integrity, stiffness and equilibrium at the next step, so the equality persists through feedback. Regional activity histories differ. This is a constructed identifiability test. Force and even first-cut counts alone cannot distinguish two equal hazard histories. A local activity measurement would separate these cases.

## Fixed-strain assay and time window

Use identical ideal 1 mm gauges with 1 mm² area, aligned fibers and a stress-free reference at rest. With zero prehistory and displacement, reaction and reference drift are exactly zero. Ramp in 6 s without enzyme to 0, 2, 4 or 8% and latch. The relaxed clone waits 6 s. Each same-strain vehicle has zero first cuts, so the net fraction G equals C. At constant k the analytic solution is G = 1 − exp(−kt), G′(0⁺) = k. With matched c the onset ratio R equals exp(α L). The ratio is defined only for a positive relaxed rate. There is no vehicle-to-vehicle ratio.

The auxiliary 1D reaction uses the aligned Task 6 law below its 0.1005 transition. With length fraction e, area A, E₁ in MPa and t in seconds after the ramp,

$$
F(t)= A E_1 [0.7(e+g\ell(t))+0.3 e m(t)],\qquad
\ell(t)=e(\tau/6)(1-\exp(-6/\tau))\exp(-t/\tau).
$$

Here g = 0.541 and τ = 20.75 s. This scalar aligned approximation gives a reaction in N. The separate socket solve uses the full matrix operator. E₁ and E₂ transfer maxillary data, g and τ transfer swine fits. [Wu et al. Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/#Tab2) · [Gadzella et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/) · [Calibration](../../intact/v1.0.0/calibration.md)

**Window limitation.** A real detection floor q and force resolution remain unknown. The synthetic vehicle cannot supply them. The initial derivative is exact within the assumed law. For a numerical sensitivity only, [windows.py](windows.py) fits a line through zero with at least two positive times. Both arms must exceed the same assumed q (0.0001, 0.0005 or 0.001 fraction), with each loss below 5% (A). It compares the earliest eligible endpoint and the next at 0.5 and 0.25 s sampling. The largest absolute deviation of the window ratio from the exact derivative ratio is 0.00306 rounded up. The uniform test has no internal redistribution, access drift or failure. The spatial test instead records the trajectory obtained by freezing onset strain and activity, plus maximum cellwise cleavage differences. It does not supply the protocol's empirical slope. No native blank, donor series or timing error model is available.

## Spatial update, diagnostics and file conventions

[spatial.py](spatial.py) starts from [Task 6 at commit 26699a2](../../intact/v1.0.0/README.md). It replays the 16-step ramp with tied interfaces and prescribed rigid axial motion. It checks each reaction within 10⁻⁸ N and the intermediate onset strain against the original VTU within 10⁻⁸ absolute. Each branch starts from the same converged displacement and viscoelastic history. The solver updates chemistry using the preceding equilibrium, multiplies the undamaged tensile stress, tangent and stored fiber energy by m, then solves again at fixed root displacement with the original implicit matrix update. Cutting slack fibers changes integrity even when their current stress is zero. Matrix and attachment strength stay unchanged. The operator split lags strain by one step. Mechanical energy removed by reducing m is evaluated at fixed old displacement and subtracted from the original energy gap. It is an accounting term, with no inferred chemical energy cost.

- [Regional CSV](results/regional.csv) stores 18 cases. Exposure time starts at simulation time 6 s. Regional values are reference-volume means, except extrema and labeled whole-system quantities repeated for convenience. Do not sum the repeated reactions. Hazard is the instantaneous site mean at the saved equilibrium. The step uses the preceding row's hazard per cell. Mean hazard times mean integrity generally differs from the mean cleavage rate. The frozen comparator pins each onset strain. The largest cellwise deviation at 10 s in the intermediate protective run was 1.90 × 10⁻⁵ fraction rounded up.
- [Paired changes](results/paired_changes.csv) subtract same-grid vehicle values at 10 s. For protection the intermediate to refined changes were 3.51 × 10⁻⁶ in whole cleaved fraction and 7.05 × 10⁻⁷ N in paired reaction. Halving the intermediate hold step from 1 to 0.5 s changed these by 3.55 × 10⁻⁹ and 1.26 × 10⁻⁹ N. The absolute protective force changed by about 0.00368 N under mesh refinement and 0.00203 N with the smaller step. Common errors can cancel in paired comparisons. These are observed numerical differences on this path, with no measurement error bound.
- Across all saved states, force imbalance stayed below 3 × 10⁻¹⁰ N, moment imbalance below 4.2 × 10⁻¹⁰ N·mm, residual below 2.4 × 10⁻¹⁰ N and minimum deformation determinant above 0.967. The largest absolute corrected energy gap during the sampled hold including onset was below 5.86 × 10⁻⁵ mJ. It exceeds the removed fiber energy for protection. Avoid interpreting that small energy change as a resolved physical dissipation measurement.
- [Checks](verify.py) cover zero exposure and stopping after partial cleavage, nonnegative hazards, monotonic integrity, independent rupture, damaged stress and tangent, balance, identical mimic histories and volume reconstruction from exported tetrahedra. The uniform step solution differs from the analytic result by less than 10⁻¹⁵ absolute. Acceptance is 10⁻¹³. The VTU comparison uses 10⁻¹³ for means, 10⁻¹² for mimic histories and exact array equality on write/read.

## Source-scale validation

[holdout.py](holdout.py) uses frozen calibration rows and Task 3's prespecified background rates. For a single tether, survival equals exp(−(k(f)+b)t), with force f in pN, rates in s⁻¹ and time in s. The load term is constant, log-linear in force difference or an exponential approach to a log-rate plateau. The two-phase fit mixes fast and slow survival. The two-tether alternative uses a matrix exponential for two to one to zero tethers. Normalized origins carry no score, and graphical upper bounds penalize only excess predictions. Time weights cover midpoint intervals of the original curves. [Parameters and sensitivity](../../cleavage-rules/v1.0.0/molecular-notes.md) · [Camp](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

The separate [Flynn check](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) uses signed radial velocity b − a exp(βf), with b and a in nm/s and f in pN per initial monomer. The constant model fixes β = 0. [Fitted parameters and source SD sensitivity](../../cleavage-rules/v1.0.0/results/flynn-parameters.csv). The reassessment reproduces Task 3 bead predictions and scores to 10⁻¹¹ and radial predictions to 10⁻¹² nm/s. This checks numerical agreement with the earlier fits. Observed errors remain in the [results](README.md). The tendon and lung contrasts inform assumptions, so their source observations cannot independently validate the transfer.
