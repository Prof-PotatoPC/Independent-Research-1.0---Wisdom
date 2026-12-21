# Task 10 playback verification · 1.0.0

[Viewer](../../../docs/viewer/index.html) · [Case manifest and maximum errors](cases.json) · [Browser measurements](browser.json) · [Rebuild](../../task-10-handoff.md#reproduction)

**Passed for this release.** The comparisons below check fidelity to existing records and reproducibility of derived values. They provide no new biological validation. The source revision is `0dbca7a` on `task-9f-evidence`. The release embeds 34 compressed payloads including geometry and summaries, 113 arm records and 52 selectable views. Repeated use of an arm in different views does not add observations.

![Three matched FDI 31 cases, with linked plots and probe](preview.png)

The reference view shows a sampled correction at 28,802 s. Anatomy adapted by remeshing and clipping [Díaz, Ferro Sanchez & Campo, 2024](https://doi.org/10.17632/97c3pf8h2h.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Colors are calculated strains. The white marker is the common probe.

## Acceptance checks

The [offline export](export.py) checks source arrays before formatting. [Chromium tests](verify.mjs) exercise actual controls and download CSVs. [Independent checks](verify.py) read those downloads, compare them with upstream tables and reconstruct geometry with SciPy. Use absolute tolerances with zero relative tolerance. Screen labels are rounded for reading. Use CSV for numerical checks.

| Test | Acceptance limit | Result |
|---|---|---|
| Archived and replayed 9E tick clocks | Exact integer seconds | Pass, all selected paths |
| Pose, wrench, exposure, area, cuts, work and pull arrays | 10⁻⁷ in each original unit | Pass. Largest motion row error 5.25 × 10⁻¹² or less. Largest pull row error 5.00 × 10⁻⁸ or less, including large clocks printed to 12 significant digits |
| Browser pose and field probes | 10⁻¹² mm or rad for motion components, 10⁻⁸ N and unitless strain | Pass, 1,728 pre-move, post-move and held comparisons for site 8 across three arms, including the live mask |
| Browser reduced pulls | 10⁻⁸ s, mm, N and mJ against printed source, loss IDs exact | Pass, full reference arms including both sides of rupture. Paired peak error below 10⁻⁸ N |
| 9F matched histories | 10⁻⁸ original units, activity gap over 0.01 h at some sample | Pass for downloaded joint pair, plus all 14 rows of the [9F source audit](../../biology/v1.0.0/results/history_checks.csv) have zero reported discrepancy in the matched observables |
| Task 9 finite elements | Source summaries and hybrid peak error ≤10⁻⁷ in native units, surface probe ≤10⁻⁸ fraction | Pass, maximum history error 2.23 × 10⁻¹⁶, maximum peak error 7.11 × 10⁻¹⁵ N. Twelve surface captures across two arms. No field returned for intervening rows |
| Task 8 and 9C | 10⁻⁸ for downloaded middle-third Task 8 histories and 9C axial histories, exact side ordering and action times | Pass, four guided arms, latch and no-action pair. 9C early loss has no pull button |
| Separation and interaction | Browser assertions | Pass, ideal view hides 3D, reduced pull labeled separately, selected extreme labeled, frame controls, cursor changes, camera, probe click, export, all 52 options without uncaught errors, phone layout fits at 390 × 844 |

## Reproduce a correction, a hold and a jump

1. Start at **Reference motion · 96100**, site 8, middle, patch 18. Step left once and right twice. The joint axial reaction is 0.22386778247 N at 28,801 s, 0.22949634351 N at 28,802 s and 0.22779782730 N at the held endpoint 29,100 s. The last two poses are identical. The next record also reads 29,100 s and has newly updated chemical weights. [Motions](../../motion/v1.0.0/results/motions_main.csv.gz)
2. The site strain falls from 0.0005602824 to 0.0003795025. Patch 18 simultaneously **tightens** by 0.008202 mN. These quantities refer to a single chord and a patch sum respectively. The reference geometry and endpoint directions come from the [site archive](../../motion/v1.0.0/results/sites.csv.gz). Offline replay freezes the mask and chemical weights across each move. The browser check uses the rotation vector and both endpoints independently.
3. Select **Final pull** and the first full-state rupture from **Go to event**. Step left to see the intact side. Patch 34 drops out at 57,603.8713311 s and 0.087133105698 mm. Force falls from 8.6381664460 to 8.2801398896 N. Both rows are present in [pulls](../../motion/v1.0.0/results/pulls_main.csv.gz). The later peak occurs at a different record. None of these rows contains a 3D fracture field.
4. Select **Protection vs. access · joint · 96100**. At 28,802 s both show 0.2498670532 cut fraction at patch 18. Activity read at **28,800 s** is 5.7707801636 h under protection and 5.7500965151 h under access alone. The masks, cuts, forces and peaks coincide in this check. The local values come from [offline replay](export.py). The [9F regional endpoints](../../biology/v1.0.0/results/local.csv) supply no intermediate frames.
5. Select **Threshold event**. Arm C at 51,300 s has three records in order, soak, loss and instantaneous latch. Root displacement changes from −0.081751 to −0.101342 to 0 µm. **No action** has 191 samples and no latch for seed 94000. **Complete early loss** ends at 47,400 s and confirms release 0.1 s later, without an assigned later peak. [9C source](../../independent-checks/v1.0.0/results/soak.csv)
6. Select **3D finite elements · 92002**. At 5.8 s, force changes from 0.8314415512 to 0.8214060856 N. The 6 s detection is later. The prescribed loss is patch 47. In **Four guided arms · 31000** the two prescribed losses are instead at 6.8 and 9.7 s. [Task 9 history](../../sign-map/v1.0.0/results/spatial_history.csv) · [Task 8 aligned records](../../motor/v1.0.0/results/aligned.csv.gz)

## Loading and rendering

The [recorded run](browser.json) used Chromium 156, headless Linux, AMD EPYC 9V74, two CPU quota cores, 8 GiB RAM limit, SwiftShader WebGL 2 and 1366 × 768 CSS pixels. One fresh local HTTP load transferred the 14,773,737-byte HTML payload before HTTP overhead. Navigation to the ready marker took 1.644 s. The first captured image was complete after 1.773 s. All compressed datasets are included up front. JSON decompression is on demand.

After two warm-up steps, the 20 successive Next actions took a mean 55.0 ms, median 16.7 ms and maximum 166.7 ms from dispatch to the next animation callback. Unchanged geometry and colors reuse the prior drawing. A callback is not proof of GPU presentation. This is a short test with many held samples, not a sustained orbit frame rate. Playback may skip records at speed. Step for exact ordering. No network latency, physical laptop GPU, battery or thermal measurements were available. The [Task 11 release check](../../3d-study-prompts.md#task-11) retains that limitation.
