# Flynn scleral fibril erosion analysis

**Domain claim.** Increasing load was associated with smaller stiffness-inferred radial loss in isolated native bovine scleral type I fibrils exposed to collagenase A under the published loading regimes. [Flynn et al., Results §§3.1.1 and 3.1.3 and Figs. 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

## Observation model and data roles

Use Task 2’s source-reported radial rates (M, source-inferred) for the primary analysis. Fit slack, low load, and enzyme-free background. Reserve the entire high-load condition. Slack and low fibrils had periodic mechanical probes. The high fibrils remained under load without periodic probes. Figure 4 diameter values (D, source-inferred) are repeated measurements of one representative fibril in each displayed condition. Their specimen-to-cohort linkage is unavailable, so keep the representative curves and group summaries in separate analyses. The high cohort has a printed rate based on unavailable underlying observations. Figure 5’s k_C is a secondary transformation of fibril erosion. The model excludes it from fitting and scoring. [Flynn et al., Methods §2.1 and Figs. 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

| Condition | Initial force (pN per monomer) | Signed radial change (nm/s, mean ± SD) | Fibrils and role |
|---|---:|---:|---|
| Enzyme-free slack | 0 | +0.0025 ± 0.0008 | 3, background |
| Enzyme-exposed slack | 0 | −0.116 ± 0.058 | 3, fitting |
| Enzyme-exposed low | 1.8 ± 0.6 | −0.027 ± 0.009 | 3, fitting |
| Enzyme-exposed high | 23.9 ± 2.5 | +0.0023 ± 0.0010 | 3, whole-condition holdout |

All settings and summaries in the table are M. The source gives the ± load spread without identifying its statistic. Applied force is in pN per initial monomer. It can change per surviving monomer as the cross-section erodes under fixed fibril load. It has no direct conversion to bulk human ligament strain. [Flynn et al., Methods §2.1 and Results §§3.1.1, 3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

Model the observed signed radial rate as **v(F) = b − e(F)**. Here **b** is the sham radial drift in nm/s, **e(F) ≥ 0** is effective enzyme-associated radial loss in nm/s, and **F** is initial axial force in pN per monomer. Set **b** from the enzyme-free group before fitting. Common sham drift across loads is A. A separate sensitivity sets high-load drift to zero, since its protocol did not probe periodically. At this scale the parameters describe an erosion proxy. The force sensitivity depends on uptake, access, molecular packing, and the relationship between stiffness and diameter as well as catalytic activity. [Flynn et al., Methods §2.1 and Supplement §§4–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

Compare three response laws (A) using the same signed observation equation.

| Candidate | Equation and fitted quantities |
|---|---|
| Constant | e(F) = a, with a a nonnegative weighted mean of the sham-corrected slack and low rates. |
| Signed exponential | e(F) = a exp(βF), where a is nm/s and β is in inverse (pN per monomer). Its sign is fit from the slack and low rates. |
| Saturating protection | e(F) = L + a exp(βF), with L ≥ 0 and β ≤ 0. The two calibration force levels cannot identify L independently of β. Fix L to 0%, 10%, 50% or 90% of the low-load enzyme-associated rate in separate illustrative profiles. The grid spans negligible through substantial residual activity. For each selected L, solve for a and β from the two rates. The zero-floor profile overlaps the protective signed exponential at the central fit. |

The group means for slack and low give two independent loading levels to identify a signed slope over the observed calibration range. A freely chosen floor or nonmonotone response requires additional levels. The representative late-window curves do not supply new loading levels or independent specimens. The high observation is used only to score the preassigned fit.

## Uncertainty and scores

The main perturbation uses independent Normal draws on the source SD/√3 scale for the four group means, at fixed nominal forces. Compare to Normal draws with the full SD and Student t with two degrees of freedom on the SE scale. These are A sensitivity distributions. The latter reflects the heavy tails possible with three fibrils. Animal clustering and cross-condition covariances are unavailable, so the displayed 2.5th and 97.5th percentiles are conditional sensitivity intervals. A force sensitivity draws uniformly within each published ± range, the stated statistic being unavailable. For Figure 4, perturb timings and diameters within the Task 2 raster reading bounds. The resulting intervals quantify reading sensitivity and do not estimate experimental or biological variation. [Flynn et al., reported rates and sample counts](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Flynn et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/#F4)

For each perturbation, retain common draws with two positive sham-corrected erosion estimates so all response laws have admissible calibration inputs. The table records the retained fraction and the fraction with a protective ordering. On retained draws with reversed ordering, the signed curve may accelerate and the constrained protective profiles collapse to the weighted flat fit. The primary SE analysis retains 99.97% of draws. The SD and t analyses retain about 98.1% and 95.3%. Wide uncertainty about sign can yield a long upper residual tail at the extrapolation force. The error is observed minus predicted in nm/s, also shown relative to the high group’s published SD and conditional SE. Compare the signed residual with its joint measurement-and-fit sensitivity range.

## Results

The cohort sham-corrected estimate was 0.1185 nm/s for slack and 0.0295 nm/s for low load, so the effective erosion ratio was **0.249**. The SE-based sensitivity range was 0.134–0.574. It widened to 0.080–1.616 using source SD and 0.071–1.042 using t. The signed log-slope was **−0.773 (pN per monomer)⁻¹**, with main sensitivity range −1.118 to −0.308. The wider ranges leave the slope sign uncertain. This ratio describes early inferred erosion and has a different observation process from the protocol’s initial cleavage-rate ratio. [Flynn et al., Results §3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

| Rule | High-load prediction (nm/s) | High observed minus predicted (nm/s) | Main sensitivity interval for residual (nm/s) |
|---|---:|---:|---:|
| Constant | −0.02909 | +0.03139 | [0.02118, 0.04148] |
| Signed exponential and zero-floor protection | +0.00250 | −0.00020 | [−0.00164, 0.00138] |
| Saturation with 10% low-rate floor | −0.00045 | +0.00275 | [0.00104, 0.00460] |
| Saturation with 50% low-rate floor | −0.01225 | +0.01455 | [0.00930, 0.01996] |
| Saturation with 90% low-rate floor | −0.02405 | +0.02635 | [0.01707, 0.03562] |

The held-out printed rate was +0.0023 ± 0.0010 nm/s (mean ± SD, n = 3). The constant candidate’s central residual is 31.4 source SDs. Its residual remains incompatible with zero under all group-summary sensitivity choices examined. The zero-floor central predictions have the lowest absolute error. A 10% low-rate floor becomes compatible when the group measurement precision is widened to the SD scale or the t distribution is used. With high-load drift fixed to zero, the signed exponential still has the smallest absolute residual, but leaves +0.0023 nm/s unexplained. The tight numerical agreement depends on assigning the slack sham drift to the loaded protocol. These data favor effective protection over a constant rate under the tested observation models and leave the exact protective shape unresolved. [Flynn et al., Results §3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

**Diameter sensitivity.** Figure 4 provides no 0 s low-load marker. The slack trace drops from about 414 nm to 249 nm by 600 s, beyond the source’s 20%-diameter-loss boundary for early rates. The digitized traces do not identify a shared initial window. As secondary diagnostics, fit common 300–900 s and 300–1,200 s windows using a straight line in diameter and a straight line in log diameter. The first maps to constant signed radial change **r′ = D′/2**. The second models a fractional diameter change and uses **r′(300) = D(300) × [log D]′/2**. Longer windows test sensitivity to damage progression and leverage of the final slack point. The sham-corrected low/slack ratios span 0.111–0.260 across the two windows and observation equations. The constant candidate still has the largest high summary discrepancy. Moderate-floor profiles can appear closer to the high summary because apparent drift of the displayed sham is +0.016 to +0.017 nm/s over these late windows. This shift cannot validate a floor because the comparison uses a single later-window fibril per arm against an early group mean. [Flynn et al., Fig. 4 and Results §3.1.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/#F4)

**Censoring.** All three high-load fibrils remained intact through 14,400 s, with no visible degradation. The source provides neither individual starting diameter nor a calibrated rupture law for these fibers. Therefore the right-censored observation is a qualitative check. For an explicitly conditional illustration under constant effective erosion at the high starting force, material persistence requires diameter at onset greater than **2 × e(F) × 14,400 s**. This threshold is about 910 nm for the flat fit and 0.000033 nm for the signed exponential. It is a nonexhaustion threshold, with a positive modeled residual radius still compatible with rupture. The separate 1,200–1,500 s degradation range after unloading and re-exposure comes from the same fibrils and is contextual. [Flynn et al., Results §3.1.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)

## Reproduce and check

```bash
python flynn.py --data-dir /path/to/research/evidence/v1.0.0 --output-dir results
```

The script requires Python 3.10+ and NumPy. It writes parameters, native-unit predictions and residuals, held-out scores, evaluation curves, and the censoring constraint. Source figure observations retain their matching observation IDs from Task 2. Byte-identical reruns passed. Replacing only the high outcome in a temporary input copy left every fit, prediction, uncertainty band and censoring threshold unchanged. The output labels preserve the published holdout and distinct time, diameter, force, and radial-rate units. No high time course can be checked with the available source. No matched native PDL–dental ColG data identify a target tissue parameter or establish the force-to-strain mapping. [Flynn et al., Results and Figs. 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/)
