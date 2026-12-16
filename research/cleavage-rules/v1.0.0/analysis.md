# Task 3 · Cleavage-rule comparisons

**Biological claim.** In isolated bovine scleral type I fibrils exposed to bacterial collagenase A, greater initial load was associated with less stiffness-inferred radial erosion, and the load response of native periodontal ligament (PDL) exposed to the dental ColG remains unidentified. [Flynn et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Target-evidence search](../../evidence/v1.0.0/search-log.md)

At the reserved molecular forces, the constant rule predicted Adhikari's bead-survival aggregate best among the tested candidates. Camp's signed one-slope Bell model extrapolated poorly. Camp's constant and rapid-saturation predictions changed rank with the observation equation, scoring scale, and time window. A protective erosion response predicted Flynn's high-load radial summary better than a constant response, with its shape unresolved. [Figure 1 and output tables](README.md)

## Molecular model and observation equation

Fit each assay separately. Camp used recombinant human type I collagen tethers exposed to crude bacterial collagenase. Adhikari et al. used full-length recombinant human heterotrimeric type I tethers with crude clostridial collagenase C1639 at 0.9 U/mL. Camp trained on nominal 0 and 3.6 pN and reserved 9.4 pN. Adhikari trained on 0.25 and 5.2 pN and reserved 15 pN. The 0.25 pN reference already carries force. Each condition supplies one pooled published trajectory. [Camp et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari et al., Fig. 2b and SI](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

For molecular force $F$ in pN and reference force $F_0$, the assumed rate rules are

| Rule | Rate $k(F)$ in s⁻¹ | Parameters |
|---|---|---|
| Constant | $k_0$ | $k_0$ in s⁻¹ |
| Signed Bell | $k_0 \exp[\beta(F-F_0)]$ | $\beta$ in pN⁻¹ with either sign |
| Saturating protection | $k_0 \exp\{-A[1-\exp(-\max(F-F_0,0)/F_c)]\}$ | $A ≥ 0$ is dimensionless. $F_c$ in pN is held fixed in a profile. |

At two calibration forces, one observed change in log rate leaves $A$ and $F_c$ confounded. The assumed $F_c$ grid is 0.25, 1, and 4 times the calibration-force span, which spans a response that is already leveling off through a response that remains close to linear in log rate. Each profile was carried forward without fitting or selecting its scale on the excluded force. [Parameter and sensitivity tables](README.md)

The single-phase observation equation is $S(t,F)=e^{-bt}e^{-k(F)t}$ for the primary time origin. Fit background $b$ to the no-enzyme trajectory before fitting enzyme data. Camp's available background is a high-load sham. Adhikari's 0.25 pN sham matches exactly. The primary adjustment uses the nearest available shams at 6.2 and 16.8 pN for the other forces. A common reference sham and a zero-background case test sensitivity to the correction, since the source already adjusts for nonspecific attachment. [Camp Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari supplement](https://doi.org/10.1021/ja212170b.s001) · [Background estimates](results/molecular-background.csv)

The phase alternative uses a shared fast fraction $w$ and multiplier $m ≥ 1$, so $S=e^{-bt}[(1-w)e^{-kt}+we^{-mkt}]$. The excess initial loss in this model is $k[(1-w)+wm]$. The Camp tether diagnostic allows a fraction of beads to start with two tethers that share the load. A bead is released after its last tether is cut. The fitted double fraction is near zero in the primary fits under these assumptions. The two-component mixture improves the Camp force-dependent calibration fits, although alternative tether populations and multistep reactions remain possible. Phase fractions are uncertain, and the Adhikari signed-force mixture reaches its allowed fast-to-slow multiplier bound. [Camp phase interpretation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Molecular details](molecular-notes.md)

### Estimates and uncertainty

Selected parameters below use the primary observation models. The molecular ranges show sensitivity across background, graphical reads and weighting, timing, and applicable load perturbations. Flynn uses its conditional source-SE-scale perturbation. Tendon ranges use separate source-interval corners. Lung ranges use the digitization envelope. These ranges describe the stated uncertainty assumptions. Independent assay-level confidence intervals remain unavailable from the pooled molecular curves. M and D preserve the measured/source-reported and digitized input classes. The fitted rules, phase equations, and perturbation settings are assumptions. [Complete parameter tables](README.md)

| Assay and model | Parameter with unit | Estimate | Sensitivity range |
|---|---|---:|---:|
| Camp, single-phase Bell | Reference rate (s⁻¹) | 0.0612 | 0.0529–0.0745 |
| Camp, single-phase Bell | Signed slope (pN⁻¹) | −0.615 | −0.886 to −0.471 |
| Camp, single-phase Bell | $k(3.6)/k(0)$, dimensionless | 0.109 | 0.085–0.133 |
| Adhikari, single-phase Bell | Reference rate (s⁻¹) | 0.0107 | 0.00930–0.0128 |
| Adhikari, single-phase Bell | Signed slope (pN⁻¹) | −0.146 | −0.177 to −0.114 |
| Adhikari, single-phase Bell | $k(5.2)/k(0.25)$, dimensionless | 0.485 | 0.416–0.567 |
| Flynn, signed erosion model | Sham drift (nm/s) | +0.00250 | 0.00158–0.00341 |
| Flynn, signed erosion model | Low-to-slack effective erosion ratio | 0.249 | 0.134–0.574 |
| Flynn, signed erosion model | Signed slope ((pN per monomer)⁻¹) | −0.773 | −1.118 to −0.308 |
| Mansoor, heel-point minimum | Proxy rate at heel point (h⁻¹) | 0.0743 | 0.0580–0.0987 |
| Mansoor, heel-point minimum | Curvature per squared normalized strain | 0.912 | 0.462–1.379 |
| Deng, exponential modulus response | Remaining modulus at zero stress, dimensionless | 0.654 | 0.628–0.681 |
| Deng, exponential modulus response | Log slope per 300 kPa | −0.623 | −0.668 to −0.581 |

The protocol's predeclared equivalence band is **0.80–1.25**, with reciprocal fold sensitivities of 1.10 and 1.50. It applies to a comparable initial-rate ratio. Camp's earliest shared post-origin time is 30 s, after the approximate 10 s transition at 3.6 pN. Adhikari's first 30 s interval has no verified linear initial window, including a rebound in the low-force aggregate between 30 and 60 s. The 0–30 s background-adjusted loss ratios, 0.387 for Camp and 0.343 for Adhikari, summarize finite-window bead loss. Adhikari's 0–60 s estimate rises to 0.626. Those values and the fitted model ratios leave the initial cleavage-rate comparison unresolved in both assays. [Early-window audit](results/molecular-early-window.csv) · [Finite-window ratios](results/molecular-observation-ratios.csv) · [Camp Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

### Predictions at the omitted molecular forces

Primary fits use descriptive scales that combine visible source bars and raster-reading allowances, including the timing allowance on the response scale. Give each calibration curve the same total weight and weight points within it by their time coverage. The normalized origin and repeated reads along connecting strokes carry no fitting or score weight. A graphical upper bound contributes zero error when the prediction is at or below the bound. These scores assess the published curves without treating plotted times as experimental replicates. [Scores and sensitivity cases](results/molecular-scores.csv)

| Assay | Single-phase constant RMSE | Single-phase signed Bell RMSE | Single-phase shortest-scale saturation RMSE | Two-phase constant RMSE |
|---|---:|---:|---:|---:|
| Camp, 9.4 pN | 0.0649 | 0.6909 | 0.0546 | 0.0541 |
| Adhikari, 15 pN | 0.0371 | 0.3977 | 0.0644 | 0.0300 |

RMSE is time-weighted and reported in absolute bead fraction. In Camp, the constant mixture misses the calibration curves substantially more than the rapid-saturation mixture (0.302 versus 0.0155 pooled calibration RMSE), while their holdout RMSE values differ by about 0.0012. The uncertainty-scaled holdout favors the rapid-saturation mixture, with RMSE 4.62 versus 4.97 for the constant mixture. Changing fit weighting, graphical allowance, timing, or load changes which of these families has the smallest error. In Adhikari, the constant family has the smallest full-holdout native RMSE across the tested sensitivities. This is a descriptive prediction comparison for the 15 pN bead curve. The 100 s Camp and 300 s Adhikari early scores are diagnostic horizons. The matched initial windows remain unidentified. [Molecular predictions](results/molecular-predictions.csv) · [Held-out scores](results/molecular-scores.csv)

**Roadmap two-load check.** The rounded Camp reference rate is 0.050 s⁻¹ and the 3.6 pN slow-phase rate is 0.005 s⁻¹. The one-slope relation gives $\beta=\ln(0.10)/3.6=-0.640$ pN⁻¹ and extrapolates $R(9.4)=0.10^{9.4/3.6}=0.002448$, or 0.000122 s⁻¹. The reported high-load slow rate is about 0.005 s⁻¹, roughly 41 times the prediction. This diagnostic compares an unloaded aggregate estimate with a loaded slow component. [Camp Fig. 4 and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Calculation and force sensitivity](results/camp-roadmap-check.csv)

## Tissue observation models

- **Flynn, native bovine scleral type I fibrils with collagenase A.** Fit the source-reported signed radial change $v(F)=b-e(F)$ in nm/s from slack and low-load means, with the sham establishing $b$. At the held-out 23.9 pN per initial monomer, the observed mean is +0.0023 nm/s (SD 0.0010, three fibrils). The constant predicts −0.0291 nm/s and the protective signed exponential predicts +0.00250 nm/s. The latter's agreement depends on using the common sham drift. Setting high-load drift to zero or switching between late-window diameter and log-diameter interpretations still favors a protective response over the constant in the comparisons tested. The best protective floor changes with the readout assumption. Divide a diameter slope by two for a radial slope and keep representative traces outside the group-mean fit. The three fibrils surviving past 14,400 s supply a censoring bound. A rupture model and initial diameters are needed for a time-to-failure prediction. [Flynn et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Full fibril analysis](flynn-methods-results.md)
- **Mansoor, decellularized porcine patellar tendon.** The source estimates $r_D$ in h⁻¹ from $F(t)/F_0=f_{\mathrm{vehicle}}(t)e^{-r_Dt}$. The rate measures extra probe-force decay conditional on the relaxation fit. Across four static conditions, compare a constant, a signed monotone log-rate rule, and a quadratic log-rate rule with its minimum fixed at the independently defined heel-point strain. Full-fit RMSE is 0.0414, 0.0235, and 0.0093 h⁻¹ respectively. Exploratory leave-one-condition-out RMSE is 0.0517, 0.0507, and 0.0991 h⁻¹. The minimum describes the observed points closely and extrapolates poorly to omitted slack. Constant versus monotone changes rank between RMSE and MAE. The predictive ranking is unresolved. Keep cyclic ranges separate from static strain. [Mansoor et al., Figs. 5–7](https://doi.org/10.1016/j.actbio.2026.01.056) · [Full proxy analysis](tissue-notes.md)
- **Deng, isolated bovine lung fibers at common nominal enzyme exposure.** Write the endpoint modulus ratio as $M_T/M_0=A(\sigma,T)g(d)$, where $A$ accounts for residual mechanics and $d$ is enzyme-associated change. With $g(d)=e^{-d}$, stress can enter either factor and produce the same fitted log slope. Across three stress conditions, exploratory leave-one-condition-out RMSE is 0.304 for constant at common exposure, 0.073 for exponential remaining modulus, and 0.176 for linear remaining modulus. The exponential leads by this score under both equal and whisker-width weighting. Plot whisker type is unspecified and the intermittent sham only matches the intermittent regimen. The comparison supports a stress-dependent modulus proxy with unresolved mechanism. [Deng et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4) · [Full proxy analysis](tissue-notes.md)

## Transfer sensitivity and decision

Molecular force in **pN**, initial load in **pN per monomer**, bulk stress in **kPa**, and ligament strain as a **length fraction** represent distinct inputs. There is no measured mapping from these assay loads to local native PDL strain in the available evidence. The transfer scenarios use dimensionless source contrasts only, with off-target estimates labeled E and transfer assumptions labeled A. Full log-contrast transfer of the Flynn and Deng proxies gives opposite target directions. If 10% of each log contrast transfers, the values are 0.870 and 1.095 using linear modulus loss, both inside the point equivalence band. Sign-only transfer and the no-link case leave equivalence unresolved. This sensitivity shows how proxy choice and assumed transfer strength can change the inferred direction or practical magnitude. A PDL-specific ranking remains unidentified. [Transfer analysis](transfer-notes.md) · [Target-evidence search](../../evidence/v1.0.0/search-log.md)

**Deliverables and checks.** Figure 1, parameter tables, native-unit predictions and residuals, and score and sensitivity tables are indexed in the [release](README.md). The [Task 4 handoff](../../task-4-handoff.md) carries forward the unidentified target law and the separate mechanical observables for the cut-and-retreat analysis.
