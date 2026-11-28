# Task 2 · Evidence dataset v1.0.0

**November 28, 2026 · Public observations for the computational PDL study**

This release implements the assignments in [Task 1 protocol v1.0.0](../../study-protocol-v1.0.0.md) at repository baseline `97cc1b72dc3c7dd0cfd7716cae189652182110af`. It contains public source values and digitized readings with their original outcomes and units. The browser prototype and simulated supplement results supply no empirical observations.

| File | Use |
|---|---|
| [Source ledger](source-ledger.csv) | Primary article, exact data locations, retrieval findings, reuse terms, eligibility, and coverage limits |
| [Search log](search-log.md) | Exact executed queries, databases, dates, screening results, and reasons near matches fall short |
| [Data dictionary](data-dictionary.md) | File and field definitions, joins, uncertainty conventions, and replication |
| [Conditions](conditions.csv) | Provenance and loading, substrate, and enzyme metadata. Use `condition_id` to join either observation table. |
| [Cleavage and proxy observations](cleavage-observations.csv) | Molecular bead survival, fibril erosion and mechanics, and tendon/lung mechanical proxies |
| [Tooth-force and intact-mechanics observations](tooth-force-observations.csv) | Dental comparisons, intact human PDL mechanics, swine extraction and human force summaries |
| [Digitization records](digitization/) | Calibrations, repeat readings, and reproducibility assets. Source images and supplements are linked in place. |
| [Source notes](source-notes/) | Source-specific recovery and digitization decisions |
| [Validation check](validate.py) | Run with Python 3 to check identifiers, joins, numeric fields, reading provenance, and the frozen comparison roles |
| [Task 3 handoff](../../task-3-handoff.md) | What can be fitted, which data are reserved, and what limits the next task |

## Reading the data

1. Select conditions by source, assay, and prespecified role. Read the source note before combining any traces.
2. Preserve `series_id` and identifiable cluster, specimen, and pair IDs. A plotted point is an observation. Additional time points from the same series contribute within-series information.
3. Use `measurement_status` and `estimator` to distinguish readouts, author-inferred quantities, and bounds. Calculate an assay-specific relationship only when the outcome and comparison are compatible.
4. Use digitization uncertainty for image-reading error and source uncertainty for the stated variability of the experimental or fitted estimate. Blank fields mean unavailable or inapplicable. Interpret each blank using the dictionary and source notes.

The evidence search did not identify a public controlled-loading cleavage experiment in native PDL with the parent dental ColG, or paired retreat-versus-continue data with a common final pull. The study can assess each proxy in its own assay, and the target-system results remain unresolved. See the [search log](search-log.md).

**Release checks passed.** The tables contain 824 normalized rows across 78 conditions and 10 numerical primary sources. A row may be a readout, source summary, or bound. Checks covered traceability, separate source and reading uncertainty, stable series IDs, dental pair linkage, and the prespecified whole-condition holdouts. The handoff lists gaps in early timing, replicate IDs, and public trace availability and their effect on Task 3. [Validation check](validate.py) · [Task 3 handoff](../../task-3-handoff.md)
