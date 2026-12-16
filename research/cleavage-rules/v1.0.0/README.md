# Task 3 · Compare cleavage rules v1.0.0

**Evidence baseline `0ae0b9a0e939674395a6f79bafafa71b0041ce17`**

This analysis uses [Task 1 protocol v1.0.0](../../study-protocol-v1.0.0.md) and the [Task 2 evidence release](../../evidence/v1.0.0/README.md). The molecular comparisons preserve the frozen high-force conditions. Tissue proxy analyses preserve their original outcomes and units.

![Figure 1. Held-out predictions and residuals for molecular bead survival, radial erosion, and tendon force proxies.](results/figure-1.png)

**Figure 1.** Panels A–B show observed bead fractions at calibration and holdout forces, with predictions from single-phase rules at the held-out force. Triangles mark graphical upper bounds. Selected error bars show the scales used in the descriptive score. Panel shading spans predictions across the assumed saturation scales. Panels C–D show observed minus predicted residuals at the holdout force, with zero penalty for predictions inside a graphical bound. Panel E separates stiffness-inferred radial change from molecular bead loss. Points are source means with SDs. Curves use the fitted rates and assumed floors. Panel F shows each omitted static tendon condition with its source 95% interval and its three out-of-condition predictions, horizontally offset to keep them visible. [Camp](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2) · [Flynn](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Mansoor](https://doi.org/10.1016/j.actbio.2026.01.056)

| Deliverable | Files |
|---|---|
| Scientific report | [Methods, parameter estimates, comparisons, and domain of inference](analysis.md) |
| Publication figure | [Print PDF](results/figure-1.pdf) · [PNG](results/figure-1.png) |
| Molecular | [Parameters](results/molecular-parameters.csv) · [Predictions and residuals](results/molecular-predictions.csv) · [Scores](results/molecular-scores.csv) · [Methods and data limits](molecular-notes.md) |
| Flynn fibril data | [Parameters](results/flynn-parameters.csv) · [Predictions and residuals](results/flynn-predictions-residuals.csv) · [Held-out scores](results/flynn-heldout-scores.csv) · [Methods and data limits](flynn-methods-results.md) |
| Tendon and lung proxies | [Parameters](results/tissue-parameters.csv) · [Predictions and residuals](results/tissue-predictions.csv) · [Scores](results/tissue-scores.csv) · [Methods and data limits](tissue-notes.md) |
| Force-law extrapolation and transfer | [Camp two-load check](results/camp-roadmap-check.csv) · [Proxy contrasts](results/transfer-proxy-contrasts.csv) · [Transfer scenarios](results/transfer-scenarios.csv) |
| Next task | [Task 4 handoff](../../task-4-handoff.md) |

## How to read Figure 1

- **A–B show what happened and what the models predicted.** The dots are published measurements of how many beads stayed attached as the enzyme acted on collagen. We fitted the models at the lower forces and saved the highest force in each study to test the predictions. The lines and purple band show those predictions. The band spans several assumed saturation scales. In Camp, the signed Bell line stays high and predicts too many attached beads. In Adhikari, the constant-rate line follows the highest-force observations most closely. [Camp et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)
- **C–D show the prediction errors.** Near zero means the prediction is close to the observation or within its plotted upper bound. Negative values mean the model predicted too many beads remaining. Camp's constant and rapid-saturation models change rank with the scoring method and observation model. The full [analysis](analysis.md) reports that uncertainty.
- **E–F show different measurements on fibers and tendon.** In E, loaded bovine scleral fibrils showed less inferred erosion than relaxed fibrils. In F, the reported tendon degradation proxy was lowest near the strain where the tendon begins to stiffen more rapidly. The model with that minimum fit the observed points well and struggled when asked to predict an omitted condition. [Flynn et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Mansoor et al.](https://doi.org/10.1016/j.actbio.2026.01.056)

The experiments help narrow the models within each assay. How native tooth ligament responds to stretch during exposure to the dental enzyme remains open. [Evidence search](../../evidence/v1.0.0/search-log.md)

## Reproduction

Use Python 3.12 and install [the numerical dependencies](requirements.txt). Run `python run.py` from this directory to rebuild the CSVs and figure. The runner also accepts `--data-dir` and `--output-dir` for alternate input and output directories. Run `python verify.py` to check the released residuals, frozen holdouts, and predictions after perturbing held-out outcomes in a temporary copy of the evidence. [Verification script](verify.py)
