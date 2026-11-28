# Task 2 handoff · Build the evidence dataset

**November 28, 2026 · Handoff prepared after Task 1**

Task 2 is complete. See the [evidence dataset](evidence/v1.0.0/README.md) and the [Task 3 handoff](task-3-handoff.md).

Use the [Task 1 protocol v1.0.0](study-protocol-v1.0.0.md) as the source of record for both virtual experiments, decision rules, and fitting and holdout assignments. The [Task 2 prompt](3d-study-prompts.md#task-2) defines the evidence-building deliverables. The [research inventory](simulation-research.md) is a starting point for retrieval.

## Work in order

1. **Check for direct evidence.** Search for native human and animal periodontal ligament (PDL) exposed to the parent dental ColG construct under controlled loading. Separately check for paired retreat-versus-continue data with a common final pull. Log databases, exact queries, dates, primary citations, and why each near match qualifies or falls short. A matching target dataset first enters as an external check. [Dental ColG identity and endpoint](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/)
2. **Recover original observations.** Look for downloadable observations and supplements before using plots. Start with the sources below. If a figure is the best available source, check reuse terms, record the panel, calibrate the axes and transformations, and repeat representative readings to estimate digitization uncertainty. Link restricted material at the source.
3. **Deliver a source ledger, a data dictionary, and versioned observation tables.** Keep cleavage and degradation proxies separate from tooth-force observations. Record persistent source, preparation, condition, replicate or curve, and observation IDs. Document exclusions, source overlap, variability, and missing fields. Freeze data roles before any fitting.

| Priority source | What to recover and preserve |
|---|---|
| Camp Fig. 4 | Nominal-zero and 3.6 pN fitting curves, available background controls, and the complete 9.4 pN holdout. Preserve timing and bead-detachment phase information. Flag absent load-matched blanks. [Primary source](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) |
| Adhikari Fig. 2b | Crude bacterial collagenase curves at 0.25 and 5.2 pN for fitting and 15 pN for the whole-condition holdout. Keep assay controls and distinct enzyme preparations identifiable. [Primary source](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2) |
| Flynn and Mansoor | Recover Flynn's bovine **scleral** fibril stiffness and inferred radial erosion in nm/s, with high load held out. Recover the tendon force traces and controls as external proxy checks and preserve each loading mode. The lung data are a separate external modulus check. [Flynn et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Mansoor et al.](https://doi.org/10.1016/j.actbio.2026.01.056) · [Bovine lung fiber experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/) |
| Dental and intact mechanics | Keep force in N and match root position and jaw if identifiable. Reconcile 2022 Methods and Results denominators. Keep the 2023 variant–parent comparator distinct. For human tensile and swine mechanical data, apply the protocol's donor and loading-block assignments and audit reused specimens. [Tohar et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) · [Ansbacher et al., Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10353231/#Fig3) · [Human tensile experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/) · [Gadzella et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/) |

## Row-level acceptance check

- Give every value a source location, native unit, uncertainty or an explicit missing reason, and a provenance label (**M** measured or source-reported, **D** digitized, **E** estimated from another tissue, **A** assumed). Flag source-inferred readouts separately.
- Record species, tissue and collagen type, preparation, enzyme construct or product, concentration and activity units where available, exposure time, temperature, load mode and units, observable, replicate count, and variability type. Preserve transformations and observation timing.
- Keep all points from a trace under the same curve or aggregate ID. Preserve donor, animal, jaw, root and region nesting where reported. Leave unavailable IDs and sample counts missing.
- Record public availability and reuse terms. Keep synthetic prototype outputs in software verification.

## Open decisions and their effect on Task 3

| Open item | Effect if unresolved |
|---|---|
| Matched native PDL–ColG observations or independent retreat data | Assay-specific fits and conditional virtual predictions are possible. The target cleavage and retreat claims remain empirically unresolved. |
| Eligible early signal, exposure timing, or matched background | Report a supported detection bound or a descriptive trace. A common initial-rate comparison may be unavailable. |
| Missing original traces, specimen IDs, or unreadable held-out condition | Restrict inference to the recoverable observations and their actual replication level. Record unavailable validation explicitly. |
| Dental pair denominator and intact mechanics metadata | Unresolved pairing limits matched peak summaries. Missing geometry, rate, or force calibration limits later socket comparisons to compatible datasets or a declared virtual scale. |
