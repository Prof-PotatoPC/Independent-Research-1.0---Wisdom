# Task 5 handoff · FDI 31 anatomy

**Task 5 complete. Task 6 will test intact mechanics.**

## Deliverable

Use the [v1.0.0 anatomy and field guide](anatomy/v1.0.0/README.md), [three VTUs](anatomy/v1.0.0/meshes), [source hashes and frame](anatomy/v1.0.0/meshes/frame.json), [input ledger](anatomy/v1.0.0/provenance.csv) and [mesh-quality report](anatomy/v1.0.0/quality.md). The CC BY 4.0 adaptation covers a human mandibular left central incisor, its modeled ligament and a reconstructed local bone collar. The source created the ligament with a nominal 0.25 mm extrusion. [Díaz et al., v1](https://doi.org/10.17632/97c3pf8h2h.1)

## Checks

- All three grids passed connected-domain and shared-interface tests, positive signed Jacobians, closed skin and CGAL intersection checks. They span 2, 3 and 4 PDL layers. Each root seed reached a bone face with a positive geometric chord. A clean rebuild reproduced all mesh arrays and measurements.
- **Source agreement is partial.** The refined PDL volume is 0.63% below L31. The socket interface has a 95th percentile sampled discrepancy of 0.076 mm. About 2.52% of bone cell centers fall outside by the approximate source sign test. The cancellous source has open edges. The collar merges cortical and cancellous support and ends within 1 mm of the reconstructed socket. [Full measurements](anatomy/v1.0.0/meshes/metrics.json)
- Mechanical convergence, intact calibration, enzyme behavior and final-pull outcomes are pending. [Task 6 prompt](3d-study-prompts.md#task-6) · [Protocol](study-protocol-v1.0.0.md)

## Open decisions and their effects on Task 6

1. **Fixture and support.** Use local mm and +z toward the crown. Define the fixture and allowed rotation about the documented initial reference. Test outer support extent, restraint and separate bone properties where needed. Extending the collar requires returning to the archived jaw. Check sensitivity to the source mismatches before interpreting local strains.
2. **Ligament representation.** Use domains 1/2/3 for solids and 12/23 as surface sets. Shared nodes initially enforce continuity. A separation law requires an explicit interface treatment. Preserve the initial lever arm and use the saved target triangle for oblique attachments. Reverse the stored axis for Task 4’s bone-to-root convention. Decide whether a continuum field or weighted discrete attachments carry load. Avoid double counting and preserve total support across resolutions.
3. **Architecture and reference strain.** The 0°/45°/0° directions, single-axis representation and straight chords are assumptions. Vary the direction, spread, crimp and prestrain. Regional human data support heterogeneity but leave D31 fiber content uncertain. Avoid treating repeated section values as independent donors. [Liu et al.](https://pubmed.ncbi.nlm.nih.gov/39299626/) · [Ledger](anatomy/v1.0.0/provenance.csv)
4. **Verification and calibration.** Run the [Task 4 benchmarks](load-sharing/v1.0.0/benchmarks.md) through the chosen solver. Check force, moment, work, local strain, contact and mesh/time-step sensitivity. Keep the [Task 2 species and validation assignments](evidence/v1.0.0/source-notes/mechanics.md). Human group summaries constrain material behavior. Quantitative swine comparisons require a corresponding swine reference. The later retreat contrast still requires a common final pull.
