# Task 4 · What a cut and a retreat do to fiber tension

Version 1.0.0 · [Benchmark specification](benchmarks.md) · [Protocol, Experiment 2](../../study-protocol-v1.0.0.md#experiment-2--event-triggered-retreat-in-a-virtual-socket) · [Roadmap derivation](../../3d-study-roadmap.md#question-2--derive-when-a-retreat-actually-unloads-surviving-fibers) · [Incoming handoff](../../task-3-handoff.md)

## Three boundary conditions

Take the extraction direction as positive. Let $x$ be tooth displacement from the common zero-extension position, $u$ the motor position from that same reference, and $d\ge0$ the commanded retreat ($u\mapsto u-d$), all in mm. Let $N\ge2$ be the initial fiber count and $m=N-1$ the survivor count. All fibers are initially taut, parallel to the pull, and identical tension-only linear springs of stiffness $k>0$ in N/mm. A prescribed cut removes one loaded spring. Subscripts 0 and 1 denote the equilibria before the cut and after the cut at the same control setting. Denote survivor tension by $T$ and axial pulling reaction by $F$, both in N. On the taut branch, $T=kx$.

| Boundary condition | Before cut | After cut at the same control setting |
| --- | --- | --- |
| **Fixed tooth displacement** $x=x_0>0$ | Force balance gives $F_0=Nkx_0$. Each fiber carries $T_0=kx_0$. | The holder keeps $x_1=x_0$. Then $F_1=mkx_0$ and $T_1=T_0$. The reaction falls by $T_0$. A subsequent actual tooth retreat of $d_x>0$ gives $T=k\max(x_0-d_x,0)<T_0$. |
| **Fixed total force** $F=P>0$ | $Nkx_0=P$, so $x_0=P/(Nk)$ and $T_0=P/N$. | $mkx_1=P$, so $x_1=P/(mk)$ and $T_1=P/m>T_0$. A commanded displacement retreat requires a switch to displacement control. Under force control, reducing the setpoint to $0\le P'<mP/N$ unloads every survivor below $T_0$. |
| **Finite actuator stiffness** $K>0$ in N/mm, motor held at $u>0$ | $K(u-x_0)=Nkx_0$, so $x_0=Ku/(K+Nk)$, $T_0=kx_0$ and $F_0=Nkx_0$. | $K(u-x_1)=mkx_1$, so $x_1=Ku/(K+mk)$, $T_1=kx_1$ and $F_1=mkx_1$. |

For finite $K$, $x_1-x_0=kx_0/(K+mk)>0$, so every survivor gains tension. The actuator spring extension falls. Its force change is $F_1-F_0=-K(x_1-x_0)<0$. Thus the measured axial force drop and the rise in every survivor's tension coexist in a single equilibrium comparison.

## Retreat threshold

With the motor now at $u-d$, as long as the survivors stay taut,
$$
K(u-d-x_d)=mkx_d,\qquad
x_d-x_0=\frac{kx_0-Kd}{K+mk}.
$$

Multiplying the last expression by $k>0$ gives the tension difference. Therefore
$$
T_d<T_0
\quad\Longleftrightarrow\quad
d>d_*=\frac{kx_0}{K}=\frac{uk}{K+Nk}.
$$

This reproduces the roadmap inequality. Equality restores pre-cut tension. A retreat $0<d<d_*$ lowers tension relative to the post-cut state while leaving it above pre-cut tension. The taut formula applies for $0\le d<u$, and $0<d_*<u$. At $d=u$ the survivors reach zero tension. For $d>u$ with a bilateral actuator and free travel, $x_d=u-d$, $F_d=T_d=0$, and the strict comparison still holds.

The threshold assumes a single prescribed cut, unchanged survivor stiffnesses and rest lengths, a linear actuator, common axial motion, static balance, and available retreat. It excludes rotation, competing load paths, contact, inertia, relaxation and further damage. The transient minimum, detector timing and dwell duration require their own model.

For $d=0$, the solution recovers $x_1$, with higher survivor tension and lower actuator force. As $K\to\infty$ at fixed $u$, $x_0,x_1\to u$, $x_d\to u-d$ on the taut branch, and $d_*\to0$. From the bundle balance, $F_0\to Nku$ and $F_1\to mku$. The actuator force stays finite as spring deflection approaches zero. At an ideal fixed tooth position, zero retreat leaves survivor tension unchanged.

## Worked example

All numeric inputs are **A (assumed)** and exact for verification. Set $N=3$, $k=2$ N/mm, $K=6$ N/mm and $u=0.600$ mm. Common zero-extension geometry and a complete cut are also A. This gives $x_0=0.300$ mm, $T_0=0.600$ N and $F_0=1.800$ N. Thus $d_*=(2/6)(0.300)=0.100$ mm.

| Equilibrium | $x$ (mm) | Each surviving $T$ (N) | $F$ (N) |
| --- | ---: | ---: | ---: |
| Pre-cut, all controls matched | 0.300 | 0.600 | 1.800 |
| Fixed tooth displacement after cut | 0.300 | 0.600 | 1.200 |
| Fixed total force after cut | 0.450 | 0.900 | 1.800 |
| Finite actuator, no retreat | 0.360 | 0.720 | 1.440 |
| Finite actuator, $d=0.050$ mm | 0.330 | 0.660 | 1.320 |
| Finite actuator, $d=0.100$ mm | 0.300 | 0.600 | 1.200 |
| Finite actuator, $d=0.150$ mm | 0.270 | 0.540 | 1.080 |

At zero retreat, the reaction drops by $0.360$ N while each survivor gains $0.120$ N. The [very stiff actuator test](benchmarks.md#axial-cases) quantifies convergence toward fixed displacement. These calculated values carry the benchmark's numerical comparison tolerances. Physical parameter uncertainty is unquantified. Measured, digitized, and cross-tissue inputs are absent.

## Slack, directions and rotation

Let $\mathbf p_i$ be the root attachment, $\mathbf b_i$ its fixed bone anchor, and $L_i$ its rest length (mm). Write $\boldsymbol\ell_i=\mathbf p_i-\mathbf b_i$, $\ell_i=\lVert\boldsymbol\ell_i\rVert$, and $\mathbf n_i=\boldsymbol\ell_i/\ell_i$. The tension-only law is $T_i=k_i[\ell_i-L_i]_+$, with $[v]_+=\max(v,0)$. The force on the root is $-T_i\mathbf n_i$. For small root translation $\delta\mathbf t$ (mm) and rotation $\delta\boldsymbol\theta$ (rad), the first-order change for an attachment with lever arm $\mathbf r_i$ (mm) is
$$
\delta\ell_i=\mathbf n_i\cdot(\delta\mathbf t+\delta\boldsymbol\theta\times\mathbf r_i).
$$

An oblique direction gives an axial projection and makes lateral motion relevant. Rotation can lengthen attachments on one side and shorten those on the other. Slack fibers begin carrying tension once their gap closes, and shortening taut fibers can go slack. Even during axial retreat, the changed force and moment balances can produce different signs of $\Delta T_i$. With fibers as the sole resistance, the axial reaction measures the projected sum $\sum_i T_i(\mathbf n_i\cdot\mathbf e_{\mathrm{pull}})$. A socket can add contact and other load paths. The benchmarks check prescribed geometry and equilibrated rotation in a reduced model.

Human incisor PDL tensile measurements provide region- and rate-specific mechanical context. Juvenile swine incisor extraction experiments include distinct damage and force-hold conditions. These primary data have separate roles in the protocol. [Wu et al., Fig. 5 and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/) · [Gadzella et al., Figs. 11–12 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/)

## Observables for later work

Log the reaction change, the tension and strain of each original survivor, and the identity of subsequent breaks. Compare the local quantities with the pre-loss equilibrium, the post-loss pre-retreat equilibrium, and the corresponding time in the continued arm. Preserve regional distributions and separate true-event and sensor-event logs. The protocol compares the later paired peak $\Delta F_{\mathrm{peak}}=F_{\mathrm{peak,retreat}}-F_{\mathrm{peak,continue}}$ in N under the common final pull and also tracks early release, whole-procedure peak and work. The dental ColG study compared enzyme with vehicle in porcine jaws. The retreat effect on the later peak remains to be tested. [Tohar et al., Methods and Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) · [Protocol, common final pull](../../study-protocol-v1.0.0.md#common-final-pull-and-outcomes)
