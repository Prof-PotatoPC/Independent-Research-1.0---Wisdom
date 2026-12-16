# Solver benchmark specification · Load sharing v1.0.0

Use static equilibrium with discrete removal of the named fiber. Run intact → cut at unchanged control → retreat and re-equilibrate. Each retreat variant starts from the same cut equilibrium. Disable inertia, damping, viscoelasticity, contact, enzyme kinetics, sensor delay, and spontaneous failure. Keep stable fiber IDs and give the cut fiber zero tension at every subsequent state. Resolve the event explicitly and converge each equilibrium before comparison with the reference. [Mathematical note](README.md) · [Protocol event and comparison definitions](../../study-protocol-v1.0.0.md#experiment-2--event-triggered-retreat-in-a-virtual-socket)

**Provenance and uncertainty.** All fixture geometry, constraints, spring laws, stiffnesses, loads, commands, cut identities, and acceptance settings below are A (assumed). Decimal inputs denote exact fixture settings. The tabulated outputs are analytic references, with no sampling uncertainty. Their numerical acceptance bands are given below. Physical parameter uncertainty is unquantified. M (measured), D (digitized), and E (estimated from another tissue) inputs are unused. The prototype remains synthetic.

## Axial cases

Shared fixture: $N=3$, $k=2$ N/mm, parallel tension-only springs with the same zero-extension tooth position, and a cut of fiber 3. With displacement control use $x_0=0.300$ mm. With force control use $P=1.800$ N. With finite stiffness use $u=0.600$ mm, $K=6$ N/mm, and a bilateral actuator. All three start at $(x,T,F)=(0.300,0.600,1.800)$ in mm, N, N. After the cut check tension in **each** survivor and check $F=T_1+T_2$ where the subscripts here identify fibers.

| Case | Boundary or retreat input (mm unless stated) | Post-cut $x$ (mm) | Each survivor $T$ (N) | Axial $F$ (N) | Survivor comparison with pre-cut |
| --- | --- | ---: | ---: | ---: | --- |
| A1 | Fix tooth at 0.300 | 0.300 | 0.600 | 1.200 | Equal |
| A2 | Fix axial load at 1.800 N | 0.450 | 0.900 | 1.800 | Higher |
| A3 | Finite stiffness, $d=0$ | 0.360 | 0.720 | 1.440 | Higher |
| A4 | Finite stiffness, $d=0.050$ | 0.330 | 0.660 | 1.320 | Higher |
| A5 | Finite stiffness, $d=0.100$ | 0.300 | 0.600 | 1.200 | Equal |
| A6 | Finite stiffness, $d=0.150$ | 0.270 | 0.540 | 1.080 | Lower |
| A7a | Finite stiffness, $d=0.600$ | 0 | 0 | 0 | Lower, at slack boundary |
| A7b | Finite stiffness, $d=0.650$ | −0.050 | 0 | 0 | Lower, slack |

**A8, bracket the threshold.** For $d=0.100\mp0.00001$ mm, expect $x-x_0=\pm0.000006$ mm, $T-T_0=\pm0.000012$ N, and $F=1.200\pm0.000024$ N. Require both signs. For A3–A8 the reported reaction must fall below its pre-cut value.

**A9, stiff actuator.** Repeat at fixed $u=0.600$ mm for $K=6\times10^6$ N/mm. For intact and post-cut states at zero retreat use exact references $x_0=600000/1000001$ mm and $x_1=900000/1500001$ mm, with $T=2x$ N and $F=2nx$ N using the active count $n=3$ or $2$ and $x$ in mm. Require $0<x_1-x_0<2.01\times10^{-7}$ mm and $T_1>T_0$. The analytic threshold is $1/5000005$ mm. At $d=0.050$ mm, use $x=825000/1500001$ mm and $n=2$. Also check the limiting fixed-$u$ references $(x,T,F)$ of $(0.600,1.200,3.600)$ before cut, $(0.600,1.200,2.400)$ after cut, and $(0.550,1.100,2.200)$ after retreat. Require agreement within $10^{-6}$ mm and $4\times10^{-6}$ N with these limiting values, in addition to the ordinary acceptance bands for the finite-$K$ values.

## G1 · Prescribed pose with oblique and slack elements

Use a planar rigid tooth in $(s,z)$ with $+z$ the pull axis, initial translation $(0,0)$, and initial rotation equal to identity. At fixed initial pose cut fiber C. Then impose translation $(0,-0.100)$ mm and the rotation matrix with first row $(24/25,-7/25)$ and second row $(7/25,24/25)$. The fixture supplies the reactions holding the pose. Use a stiffness of 1 N/mm for all four fibers and retain exact direction changes.

| Fiber | Tooth attachment in reference pose (mm) | Bone anchor (mm) | Rest length (mm) | Tension pre-cut (N) | Tension post-cut at initial pose (N) | Tension at retreated pose (N) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| L | $(−1,0)$ | $(−1,−1)$ | 0.900 | 0.100 | 0.100 | 0, slack |
| R | $(1,0)$ | $(1,−1)$ | 0.900 | 0.100 | 0.100 | $\sqrt{3485}/50-0.9$, higher |
| O | $(1,0)$ | $(0.25,−1)$ | 1.300 | 0 | 0 | $\sqrt{18965}/100-1.3$, recruited |
| C | $(0,0)$ | $(0,−1)$ | 0.800 | 0.200 | 0 | 0, cut |

At the retreated pose L has length $\sqrt{965}/50$ mm. The root-to-anchor direction convention is the one in the [note](README.md#slack-directions-and-rotation), with $\boldsymbol\ell_i=\mathbf p_i-\mathbf b_i$. The fixture force in N is $(0,0.400)$ before the cut, $(0,0.200)$ just after the cut, and
$$
\mathbf F_{\mathrm{fixture}}
=T_R\frac{(-2,59)}{\sqrt{3485}}+T_O\frac{(71,118)}{\sqrt{18965}}
$$
at the retreated pose. The fixture moment about the translated tooth reference is zero in the first two stages. At retreat it is $(24F_{\mathrm{fixture},z}-7F_{\mathrm{fixture},s})/25$ N·mm using the numerical force components in N and a 1 mm reference lever arm. Use the positive planar moment convention $r_sF_z-r_zF_s$. Require the L and R survivor changes to differ in sign and O to be recruited.

## G2 · Equilibrated translation and rotation in a linearized fixture

Use a rigid tooth with two axial fibers at each of the signed transverse lever arms $\pm a$, where $a=1$ mm. Constrain lateral translation. Let $q$ (mm) be axial translation from the intact equilibrium and $\theta$ (rad) be positive planar rotation. Each fiber has initial extension 0.200 mm and $k=1$ N/mm. On the taut branch use $T_L=k(0.200\ \mathrm{mm}+q-a\theta)$ and $T_R=k(0.200\ \mathrm{mm}+q+a\theta)$, with angles in radians. Use an axial actuator through the reference point at $K=2$ N/mm with initial command $v=0.400$ mm, and a torsional spring of $C_\theta=2$ N·mm/rad with reference angle zero. Remove the second right fiber (R2), briefly hold $v$, then retreat the command by 0.075 mm. This fixture uses first-order kinematics as its exact benchmark model.

With counts $n_L,n_R$, enforce $F=K(v-q)=n_LT_L+n_RT_R$ and $C_\theta\theta+a(n_RT_R-n_LT_L)=0$. All surviving fibers are taut in these stages. Compare attachment moment and actuator reaction as independent balance checks.

| Stage | $(n_L,n_R)$ | $q$ (mm) | $\theta$ (rad) | Each $T_L$ (N) | Each $T_R$ (N) | Axial $F$ (N) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Intact | (2, 2) | 0 | 0 | 0.200 | 0.200 | 0.800 |
| Cut, hold | (2, 1) | 0.050 | 0.050 | 0.200 | 0.300 | 0.700 |
| Cut, retreat | (2, 1) | 0.01875 | 0.04375 | 0.1750 | 0.2625 | 0.6125 |

Between the intact and retreated states, both left fibers unload, the remaining right fiber loads further, and the sensor reaction drops. Relative to the cut-and-hold state, both sides reduce tension.

## Outputs and acceptance

- Log case/stage, commanded and actual axial displacement (mm), pose and angle (rad), axial actuator reaction (N), force and moment residuals (N and N·mm), and per-fiber ID, state (taut, slack, or cut), strain (dimensionless when a positive rest length is specified), and tension (N). Use signed extension in the axial fixtures with a shared zero-extension position. Record the cut separately from the force signal. Retain full precision and report the maximum error with its case and observable.
- For double precision with the stated mm and N scale, compare each scalar or component with $\mathrm{abs\_error}\le A+10^{-9}|\mathrm{reference}|$. Use $A=10^{-9}$ mm for displacement/length, $10^{-9}$ rad for angle, $10^{-8}$ N for forces/tensions, $10^{-8}$ N·mm for moments, and $10^{-9}$ for dimensionless strain where evaluated. At zero residual these are absolute limits. Check force and moment balance directly with the computed reactions and tensions, including the stiff spring's constitutive equation. These allowances cover roundoff amplified by the stiff actuator and are smaller than the nonzero comparison margins.
- Compare tension sign changes with a tie band equal to the sum of the two stage tension tolerances. Check the cut/slack states separately from tension equality. At a zero-extension boundary either active-set convention is acceptable if the absolute residuals and zero tension pass. An absent expected sign or a residual outside tolerance fails the case. Repeat at a tenfold tighter iterative convergence target to check stability of verdicts and report arithmetic precision and settings. Use more precision if needed to resolve the prescribed margins.
- Run the reference audit from the repo root with **python3 research/load-sharing/v1.0.0/verify.py**. Its checks verify the stated targets independently of the future socket solver. A solver must still reproduce all stages and acceptance checks at its own boundary interfaces.
