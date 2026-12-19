# Calibration and external checks · v1.0.0

The human model is a conditional test of intact mechanics. The swine reference fails to reproduce sustained movement under constant force. Consequently neither case establishes an extraction-force prediction for a person. [Protocol and frozen assignments](../../study-protocol-v1.0.0.md#fixed-fitting-and-validation-assignments) · [Task 2 mechanics audit](../../evidence/v1.0.0/source-notes/mechanics.md)

## Human material fit

**M** denotes a directly reported value including a source-inferred parameter, **D** a digitization, **E** an estimate transferred from another preparation, **A** an assumption. All fitted values and computed errors below are derived. Mean ± SD describes source variation. Graph-reading tolerances and numerical changes measure separate sources of uncertainty.

Wu et al. tested human maxillary incisors from three donors. For 1, 3 and 5 N/min, the corresponding maximum loads were 1, 3 and 5 N and all ramps lasted 60 s. The 18 slices, repeated cycles and regional summaries lack the IDs for a donor split. Use the Task 2 M bilinear slopes (MPa), SDs and dimensionless breakpoints. Fit the 1 and 3 N/min groups for both tooth types. Reserve both 5 N/min groups from this fit as an **exploratory rate challenge**. The summaries were already public and read, and their Task 2 role remains calibration. Rate and maximum load vary together. [Wu et al., Tables 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/#Tab2) · [Row-level comparisons](results/human.csv)

For each slope minimize squared deviations from a common mean divided by reported variance. This weights by spread, without any assumed effective sample count. Average the four transitions equally because their SDs are unavailable. The resulting apparent slopes are **0.455 and 2.897 MPa** and transition **0.1005**. Pooled slope RMSE is 0.667 MPa in calibration and 1.642 MPa on the reserved rate. The model underpredicts all four high-rate slopes. The central second slope misses by 2.19 reported SDs. This rules out treating the common slopes as an accurate high-rate law.

| 5 N/min group | First slope, MPa | Second slope, MPa | Transition strain |
| --- | ---: | ---: | ---: |
| Central, M | 1.82 ± 1.07 | 5.59 ± 1.23 | 0.110 |
| Lateral, M | 0.81 ± 0.36 | 4.14 ± 1.31 | 0.167 |
| Common fit | 0.455 | 2.897 | 0.1005 |

**Mapping to FEM (A/E).** Approximate the first slope by the secant of a free-sided, aligned, constant-strain-rate tensile ramp ending at recruitment after 60 s. For matrix fraction m = 0.70 (A), the normalized Maxwell contribution is m g τ (1−exp(−60/τ))/60. Divide the apparent first slope by one plus this contribution for equilibrium E₁ = 0.40454 MPa. Add the observed slope contrast (2.44232 MPa) for E₂ = 2.84686 MPa. This approximates both slopes with a common viscous offset. Actual force control, prior cycles and unknown orientations limit that approximation. Applying maxillary group properties to FDI 31 is E. The material fit concerns reported slopes, without specimen strain histories or force–travel pairs for this tooth. [Fitted inputs](results/material.json)

**Time dependence (M → E).** Gadzella et al. report inverse-fit exponential coefficients (g, τ in s) of (0.562, 21.9) and (0.520, 19.6) in the two continuous swine ramps. Take the arithmetic means 0.541 and 20.75 s, excluding intermittent and held-out data. Their spread is between fitted load cases. Uncertainty in transferring these parameters to a human matrix branch is unknown. [Gadzella et al., Eq. 3 and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#T1)

An additional human screen checks whether this branch could explain reported cyclic loss. Wu et al. used 3 N sinusoidal loading of human maxillary incisor sections at 0.5, 1, 2, 5 and 10 Hz. Table 3 gives six sample-region mean loss tangents of 0.078–0.184 (M, individual SDs 0.007–0.061). The model's matrix-only harmonic ratio gωτ/[1+(1+g)(ωτ)²] peaks below 0.0055 on that grid. Parallel elastic reinforcement further reduces linearized loss. The discrepancy indicates missing fast relaxation in this approximation. Finite experimental amplitude and the small-signal calculation limit direct comparison. A donor-independent test is unavailable. [Wu et al., Methods and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8117702/#i0003-3219-89-3-480-t03) · [Dynamic comparison](results/human_dynamic.csv)

**Identifiability.** Three apparent quantities cannot identify the equilibrium moduli, fiber/matrix partition, recruitment, g and τ together. For each positive pair g, τ and chosen partition the mapping above gives another fit. Poisson ratio, reference strain and regional stiffness remain unmeasured. The socket sensitivity runs vary one parameter at a time with others fixed. Neither a donor interval nor parameter uniqueness follows from this fit.

## Separate swine reference

Use a one-dimensional standard linear solid for the whole juvenile swine partial-incisor complex and apparatus. This reduction fits axial crosshead observations only. Its stiffness has units N/mm. It contains no D31 geometry. Task 2 assigns continuous displacement ramps to calibration, the intermittent group to context and the intact and damaged force holds to testing. Earlier gray traces are reused in the primary article. Count each source block once and keep Figure 5 peaks, Figure 10 curve summaries and fitted literature parameters linked as dependent views. [Gadzella et al., Methods and Figs. 3, 5, 10–12](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/) · [Original Task 2 observations](../../evidence/v1.0.0/tooth-force-observations.csv)

**Supplementary D readings.** Figure 10 shows the rising branches in black, with colored numerical solutions superimposed. On the 931 × 1655 publisher raster, use pixel centers from the upper left, positive down. At five readable columns in each continuous panel take the midpoint between the upper and lower black experimental strokes. They form a visible envelope, with potentially different specimens defining each edge. Fit the midpoints as a descriptive curve. Avoid inferring specimen means, independent repeats or precision from the count of columns. In panel C read one isolated upper descending black segment near 140–149 s. [Publisher raster, CC BY 4.0](https://www.frontiersin.org/files/Articles/1491834/xml-images/fbioe-12-1491834-g010.webp) · [Pixel readings](figure10.csv)

| Panel | Pixel x → seconds | Pixel y → N | Reread crop origin and zoom |
| --- | --- | --- | --- |
| A | 136 → 400, 714 → 700 | 460 → 50, 34 → 250 | (70,10), 1.5× |
| B | 79 → 120, 700 → 180 | 1022 → 50, 634 → 300 | (70,580), 1.5× |
| C | 106 → 100, 640 → 200 | 1569 → 50, 1194 → 300 | (305,1315), 8× |

Linearly interpolate each axis. Reread y with the listed crop origin and scale, subtracting 3.5 enlarged pixels in C for center alignment. Use the larger of the reread difference and two native pixels vertically, and two pixels horizontally for a local graphical allowance (A). These floors span the line thickness. They omit specimen differences, uncertain alignment and occlusion. The same image underlies both reads. [Ramps](results/swine_ramps.csv) · [Dwell](results/swine_dwell.csv)

**Fit and score.** At the first displayed 50 N take t₀ = 375 s and 123 s in A and B respectively (D, approximate). Treat the 50 N reference as relaxed (A). Travel x = v(t−t₀) uses v = 0.2/60 and 2/60 mm/s (M). Fit nonnegative K and Kg by least squares for F = 50 + Kx + Kg vτ[1−exp(−x/(vτ))], fixing τ = 20.75 s as above. Time and travel index the same measurements. Force RMSE across the ten midpoints is 6.25 N, with 2.28 N at the slow rate and 8.54 N at the high rate. K = 126.21 N/mm and g = 0.625. At fixed τ, fitting the lower and upper edges changes K to 102.43–150.00 N/mm and g to 0.187–0.925. A τ profile from 2–320 s shows compensation, including a zero equilibrium-stiffness boundary fit with undefined g on the upper edge. [Parameter profiles](results/swine_profiles.csv)

Fit a common additional displacement to peak using the Task 2 readable successful markers (D, ±1.5 N reading allowance). At 1.062 mm beyond the reference, predictions are 189.50 and 226.88 N versus observed means 174.03 and 267.78 N, respectively. RMSE is 40.62 N over nine slow markers and 50.39 N over three fast markers. Selection, overlap, unknown root areas and excluded ambiguous or fractured cases limit these comparisons. This endpoint fit sets an applicability flag for the hold test. [Fig. 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#F5) · [Marker errors](results/swine_peaks.csv)

**Relaxation fit.** Fit the separate context-only dwell with F∞ + A exp(−t/τ), time reset at the first reading. The short segment gives F∞ = 184.64 N, A = 25.33 N, τ = 8.71 s and 0.18 N RMSE. The reread gives τ = 8.97 s. The plateau is an extrapolation from 9.36 s. This window cannot establish a slow spectrum. These coefficients enter neither hold predictions nor the human calculation. [Figure 10C](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#F10) · [Fit outputs](results/swine_parameters.json)

## Held-out result · failed

For load P, ramp rate r = 100/60 N/s and hold age h = t−P/r, the post-50 N travel is

$$
x=\frac{r}{K}\left[D-g\tau(1-e^{-D/T})e^{-h/T}\right],\quad
D=(P-50)/r,\quad T=(1+g)\tau.
$$

Assume 1 mm initial travel at 50 N (A). A 0.5 mm shift changes absolute errors one-for-one, while the increment comparison cancels this offset. The 4 mm apical intervention and approximate 15 mm preparation are M. Scaling stiffness by 11/15 for that case assumes complete local loss with uniform support per length (A). The four intact traces lack individual target labels, so score all at each possible load. Keep the two damaged traces at 175 N. Fracture X marks lack trace linkage and a root-fracture law. Exclude them from the displacement score. [Gadzella et al., Figs. 11–12](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#F11) · [All predictions and flags](results/swine_holdout.csv)

| Block | Time window | Observed increase | Predicted increase | Absolute-position RMSE |
| --- | --- | ---: | ---: | ---: |
| Intact, 175 N | 300–600 s | 0.16–0.42 mm | 0.00047 mm | 1.545 mm |
| Same traces, 200 N | 300–600 s | 0.16–0.42 mm | 0.00077 mm | 1.379 mm |
| Apical damage, 175 N | 200–600 s | 0.42–0.51 mm | 0.01246 mm | 1.004 mm |

The intact 175 N discrepancy exceeds even the conservative sum of endpoint reading allowances (0.12 mm). The 200 N and damaged extrapolations cross the fitted peak-travel boundary and fail the applicability check. Endpoint reading allowance for the damaged increment is 0.04 mm. The incomplete trace subset and unknown jaw clustering preclude population intervals. Restrict the swine model to descriptive ramp fits. A longer relaxation spectrum, fixture compliance or progressive damage would need independent discrimination before another validation attempt. Preserve these exposed traces as diagnostics in any refit.
