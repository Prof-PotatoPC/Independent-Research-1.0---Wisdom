# Evidence data dictionary v1.0.0

All CSVs are UTF-8 with header rows. Numeric entries retain the indicated units. IDs are strings and carry no information about biological ordering beyond what is stated in the source. The two observation tables share a schema and remain separate because their outcomes support different models.

## Joins and replication

`source-ledger.source_id → conditions.source_id → observations.condition_id` uses a source-to-many-conditions relationship followed by a condition-to-many-observations relationship. Join the second step on `conditions.condition_id = observations.condition_id`. Each `observation_id` is unique across both tables. A digitized row identifies its reading file and row or key in `reading_file` and `reading_id`. Source notes describe positional keys for reading files with more than one coordinate per observation.

`series_id` identifies the sampled or reported series. `specimen_id` is populated only where one particular specimen is identifiable, including an anonymous single representative trace scoped to its panel where appropriate. `cluster_id` and `pair_id` represent observable grouping only. When a plot links a pair but supplies no cross-panel jaw identity, the pair key is local to that source and panel. Time points, bins, alternative figure renderings, and replot readings do not add independent replicates.

## Source ledger

| Field | Meaning |
|---|---|
| `source_id`, `citation`, `primary_url` | Stable source key, short bibliographic reference, and canonical primary source |
| `data_locations` | Relevant supplement, figure, table, section, or downloadable asset |
| `access_checked`, `original_data_status` | Date and result of public source or supplement retrieval |
| `reuse_terms` | Reported license or rights notice and handling of source assets |
| `study_role`, `coverage_limit` | Scope in this study and boundary of recoverable or comparable evidence |

## Conditions

| Fields | Meaning |
|---|---|
| `condition_id`, `source_id`, `source_locator` | Stable condition key, parent source and source location for setup |
| `role`, `assay` | Locked comparison role and assay type. See roles below. |
| `species`, `tissue`, `preparation`, `collagen_type` | Sample hierarchy and preparation stated by the primary source |
| `enzyme_preparation`, `concentration_value`, `concentration_unit` | Enzyme identity or no-enzyme vehicle and nominal assay exposure setting in source units. Site-level active exposure is unknown for the dental benchmark. |
| `temperature_c`, `exposure_value`, `exposure_unit` | Reported numeric temperature and condition duration if known. A qualitative temperature or condition-specific horizon can appear in notes. |
| `loading_mode`, `load_value`, `load_low`, `load_high`, `load_unit` | Controlled loading mode and numerical level or range as stated. Force in pN, stress in kPa, strain in %, and strain in % of a specimen-specific heel point are distinct. |
| `load_uncertainty`, `load_uncertainty_type` | Source-reported load spread or precision with its stated interpretation |
| `n_reported`, `n_unit` | Source count and counted unit for the condition. Counts may describe enrolled or analyzed groups as stated in the notes. They do not define a row-specific denominator. |
| `provenance`, `notes` | Provenance for the reported condition metadata and important limitations |

## Observations

| Fields | Meaning |
|---|---|
| `observation_id`, `condition_id`, `series_id`, `series_level` | Row, parent condition, and common series identifiers. The level identifies an individual trace or marker, pair contribution, pooled curve, group summary, or unlinked group. |
| `analysis_role` | Role for this row. A condition assigned to fitting or holdout can include linked contextual summaries and repeated stroke reads. Context rows remain outside the primary comparison. |
| `specimen_id`, `cluster_id`, `pair_id`, `site` | Traceable specimen, higher-order cluster, matched pair, and named position or region where available |
| `source_locator` | Exact primary figure, panel, table, or section within the ledger source |
| `x_variable`, `x_value`, `x_unit` | Independent axis of the record, such as time in s/min/h, force, or displacement. Blank for scalar summaries. |
| `y_variable`, `y_value`, `y_unit` | Recorded or reported quantity, numeric value and unit. `1` is dimensionless. Signs follow the source convention. |
| `provenance`, `measurement_status`, `estimator` | How the dataset acquired the value, how the source generated it, and what statistic/readout it represents |
| `n_reported`, `n_unit` | Source-stated denominator and its unit for the particular summary. Blank retains uncertainty of denominator. |
| `source_uncertainty_type`, `source_uncertainty_value`, `source_ci_low`, `source_ci_high` | SD, SE, stated confidence interval, or source bounds as named. When type is unspecified, bounds preserve the plotted bar. Interval and range endpoints share the y unit. Fit quality measures do not enter these fields as uncertainty. |
| `reading_uncertainty_x`, `reading_uncertainty_y`, `reading_uncertainty_type` | Pixel calibration and repeat-reading error in the corresponding axis units. These estimates concern reading reproducibility. |
| `limit_type` | Censoring or bound type where an endpoint remains unobserved or an axis truncates a mark |
| `reading_file`, `reading_id`, `notes` | Relative reading record and lookup key, and further interpretation or missingness |

### Provenance and source status

| Code | Definition |
|---|---|
| M | Measured data or a value stated directly in a primary paper, table, or raw data file. A stated source fit still carries `source_inferred`. |
| D | Numeric reading from a figure, with calibration and separate reading uncertainty. |
| E | Estimated from another tissue or preparation as a target-model input. No proxy was transferred to a target-model input in this evidence-building task. |
| A | Assumed model or study input. Prototype values and assumed thresholds are in the protocol and are excluded from empirical rows. |

`measured_readout` is a source observation or summary of the stated instrument/assay readout. `source_inferred` identifies an author fit, transformation, model-dependent stiffness-to-diameter estimate, or a stated quantity inferred from measured data. `observed_bound` marks an observed limit or interval. Bead survival is a tether-assay readout. Radial erosion in nm/s, tendon force in N, and normalized lung modulus are separate proxy outcomes.

`normalized_boundary` identifies a normalized origin. `within_segment_rescan_only` identifies a reading on a connecting stroke between visible times. Neither supplies a new independent observation. A `graphical_left_censored` row preserves the pixel estimate near the axis, which may be slightly negative. Use its graphical uncertainty to bound the value on the physical scale.

### Data roles

| Role | Use |
|---|---|
| `fit`, `background`, `holdout` | Within-assay calibration, designated background strata, or reserved whole condition |
| `mechanics_fit`, `mechanics_holdout` | Intact mechanics reference tasks with the protocol's specimen and loading-block restrictions |
| `external_proxy` | Cross-system challenge in the original measurement scale |
| `external_dental` | Independent extraction endpoint or separate variant comparator |
| `context`, `plausibility` | Reference facts or auxiliary outcomes without a primary fitting or validation role |
