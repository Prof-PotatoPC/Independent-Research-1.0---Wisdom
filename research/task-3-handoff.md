# Task 3 handoff · Compare cleavage rules

**Prepared after Task 2**

Task 3 is complete. See the [analysis and research figure](cleavage-rules/v1.0.0/README.md) and the [Task 4 handoff](task-4-handoff.md).

Start with the [evidence release v1.0.0](evidence/v1.0.0/README.md), the [Task 1 protocol](study-protocol-v1.0.0.md), and the [Task 3 prompt](3d-study-prompts.md#task-3). The inputs are public observations at their original assay scales. No model fitting was performed in Task 2.

| Dataset and frozen role | What Task 3 can use |
|---|---|
| **Camp** · Fit nominal-zero and 3.6 pN. Reserve the whole 9.4 pN condition. | Use the published bead-survival aggregate and available high-load sham for sensitivity. Treat the nominal-zero axis-overlap points as bounds. The first distinct post-origin relaxed marker is at 30 s, after the reported ∼10 s phase change at 3.6 pN. Reads on connecting strokes within 0–10 s supply no additional early measurements. A matched initial ratio may remain unidentified. Label the published slow phase distinctly from the initial overall slope. [Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Reading notes](evidence/v1.0.0/source-notes/molecular.md) |
| **Adhikari** · Fit 0.25 and 5.2 pN at 0.9 U/mL. Reserve the whole 15 pN condition. | Analyze separately from Camp. The exact no-enzyme match is at 0.25 pN. Keep the other shams as sensitivity references. S10 repeats the same data on a log scale. Preserve graphical censoring and check the two cross-read disagreement flags. S7 is a different enzyme concentration. [Fig. 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2) · [Supplement](https://doi.org/10.1021/ja212170b.s001) |
| **Flynn** · Fit slack and low load with the background. Reserve high load. | Use a distinct diameter or radial-erosion observation model. Divide a diameter slope in nm/s by two to compare with the signed radial rate in nm/s. Use the published group summary for variability. High-load validation is limited to its published summary and right-censored nonfailure, with the rechallenge linked to the same fibrils. [Figs. 3–5 and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Reading notes](evidence/v1.0.0/source-notes/flynn.md) |
| **Mansoor and Deng** · External proxy challenges. | Assess whether predicted trends agree with a source-fitted tendon force proxy or lung modulus. Keep static and cyclic tendon conditions identifiable. Absolute tendon points are a readable subset with unresolved specimen linkage. Lung ratio whiskers have unspecified type and exact analyzed n. [Tendon study](https://doi.org/10.1016/j.actbio.2026.01.056) · [Lung study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4) |
| **Dental and intact mechanics** · Separate force endpoints and mechanical references. | Keep these out of cleavage-law fitting. The Tohar Results denominator and the Ansbacher full pairing remain unresolved. The swine force-hold traces have limited coverage and unknown per-trace target forces for the intact subset. Human tensile summaries lack donor-linked traces. [Dental audit](evidence/v1.0.0/source-notes/dental.md) · [Mechanics audit](evidence/v1.0.0/source-notes/mechanics.md) |

## Checks required before drawing a conclusion

1. Join on `condition_id` and keep the entire designated holdout conditions reserved. Use `analysis_role` to exclude contextual rates, rescan-only points, and readout checks from the primary fits. Keep the normalized origins as boundary information.
2. Keep within-curve dependence, source variability, graphical reading uncertainty, and missingness distinct. Label curve-level fits to pooled published data and avoid specimen-level confidence claims from plotted time points.
3. Check the protocol's common early window and observation model before estimating a ratio. Where these fail, give a bound or report the comparison as unresolved. A single signed force slope and a freely parameterized saturation law have different data requirements. Keep saturation exploratory if the calibration loads alone leave it underidentified.
4. Report fit and held-out prediction error in each assay's native outcome, phase-specific diagnostics where identifiable, and sensitivity to alternative readouts and uncertainty. The Task 1 equivalence band applies to a comparable initial-rate ratio.

The November 28 search found no eligible public matched native PDL–parent ColG data or direct event-triggered retreat comparison. An assay-specific fit can proceed, while the target rate law and empirical retreat effect remain unresolved. [Exact queries, primary near matches, and coverage](evidence/v1.0.0/search-log.md)
