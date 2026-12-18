# FDI 31 · Mesh quality report v1.0.0

**Geometry checks passed on all three resolutions.** The files support a test of intact mechanics with a local, idealized support. The largest interpretive uncertainty is the representation of the socket wall and the assumed fiber field. Small changes in total volume with refinement give no estimate of force error. [Reference and section views](README.md) · [All measurements](meshes/metrics.json) · [Audit code](verify.py)

## Construction and scope

The original D31 and L31 are closed but independently triangulated. The cortical STL is closed. The cancellous STL has open edges, so we use its local surface and treat containment near boundaries as uncertain. Rigid registration is shared across the four sources. D31 and L31 have 2,690 and 1,876 source triangles. Directly merging coincident vertices would leave unmatched interfaces. [Source models and methods](https://data.mendeley.com/datasets/97c3pf8h2h/1)

1. Isotropically remesh D31 in PyMeshLab for 12 iterations with reprojection, target edges 0.32, 0.21 and 0.15 mm. Smooth vertex normals by Euclidean Gaussian weighting (σ 0.35 mm, cutoff 0.85 mm) and renormalize. For each triangle, test the centroid of its vertices offset 0.12 mm along those normals for inclusion in L31. Retain the largest face-connected patch and fill islands of the complement. This samples near half the nominal shell width and removes pinholes.
2. At each vertex offset 0.25 mm outward, compute signed pseudonormal distances to L31 and both bone surfaces (negative inside). Use the smaller signed bone distance. Shift the nominal width by half the difference between bone and ligament distances to distribute the mismatch. Clamp to 0.16–0.34 mm. This computational bound limits extreme offsets at ambiguous margins.
3. From this provisional outer surface sample the bone union along each normal every 0.05 mm to 1.05 mm. Starting with the third sample, stop at the first distance more than 0.015 mm outside and use the preceding depth. Limit the collar to 0.15–1.00 mm. Keep 35% of each raw depth and width plus 65% of its Gaussian neighborhood mean. This regularizes the mesh near the crest and represents **one combined bone domain**. It truncates deeper support, smooths thin areas and can fill local gaps. The two bone inputs remain traceable in the archive.
4. Mesh the tooth with TetGen preserving surface triangles. Extrude the root patch into 2/3/4 equal PDL intervals and 3/4/5 equal local bone intervals. Split each triangular prism into three linear tetrahedra using global vertex order for compatible side diagonals. Use one node per shared position. Orient each seed as specified in the [field definition](README.md#what-constrains-the-fiber-field) and trace from 0.00001 mm inside the PDL to avoid hitting the starting face. Require the first exit to hit the bone surface. Compute chord length from the unshifted root centroid.

These settings are assumptions (A). The [ledger](provenance.csv) uses M for measured or directly recorded source geometry and values, D for digitized figure readings, E for estimates transferred from another tissue or preparation, and A for modeled inputs. No D inputs enter the geometry. Segmented surfaces include the authors’ processing. Calculations on a model quantify the model.

## Element and interface checks

| Quantity | Coarse | Intermediate | Refined |
| --- | ---: | ---: | ---: |
| Nodes | 12,211 | 39,655 | 101,815 |
| Tooth tetrahedra | 32,709 | 114,812 | 313,749 |
| PDL tetrahedra | 13,236 | 46,152 | 120,096 |
| Bone tetrahedra | 19,854 | 61,536 | 150,120 |
| Minimum signed determinant, mm³ | 0.001014 | 0.000277 | 0.000107 |
| Nonpositive determinants | 0 | 0 | 0 |
| Minimum mean ratio, all tissues | 0.090 | 0.104 | 0.104 |
| PDL mean ratio, minimum / median | 0.402 / 0.636 | 0.343 / 0.641 | 0.355 / 0.655 |
| Distinct PDL intervals per column | 2 | 3 | 4 |
| Smallest PDL interval, mm | 0.0804 | 0.0536 | 0.0402 |
| Faces per interface | 2,206 | 5,128 | 10,008 |
| Root–PDL area, mm² | 101.947 | 102.241 | 102.297 |
| PDL–bone area, mm² | 117.834 | 118.158 | 118.210 |

For each linear tetrahedron the determinant of the three edge vectors from its first node is constant throughout, equal to six times signed volume. Acceptance requires strictly positive values. The dimensionless mean ratio is 12(3V)^(2/3) divided by the sum of six squared edge lengths, with 1 for a regular tetrahedron. Low outliers occur in the tooth. Inspect distortion and sensitivity when choosing the mechanical formulation. No mechanical acceptance threshold has been established.

The verifier paired faces by sorted node triples. Each tissue was face-connected. The two triangle lists exactly matched the corresponding two-owner faces. There were no faces with more than two owners or direct tooth–bone pairs. Each interface was a connected disk with one rim. Each material skin and the combined exterior was closed, consistently wound and free of CGAL-detected self-intersection. An initial PyMeshLab intersection screen flagged some intermediate and refined facets, including spatially separated triangles. The independent CGAL polygon mesh test on the full-precision coordinates resolved those flags. Column IDs and consecutive levels verified the layer counts with three tetrahedra per seed per layer.

## Agreement with the source

| Measure | Source | Coarse | Intermediate | Refined |
| --- | ---: | ---: | ---: | ---: |
| D31 volume, mm³ | 184.003 | 183.083 | 183.615 | 183.803 |
| D31 surface, mm² | 218.928 | 217.925 | 218.358 | 218.534 |
| D31 span along z, mm | 18.180 | 18.160 | 18.173 | 18.171 |
| L31 volume, mm³ | 28.126 | 27.755 | 27.913 | 27.949 |
| L31 total surface including rim, mm² | 224.928 | 225.048 | 224.914 | 225.182 |
| Median column width, mm | 0.250 nominal | 0.254 | 0.253 | 0.254 |
| PDL absolute distance to source, 95th percentile, mm | — | 0.072 | 0.061 | 0.057 |
| Source L31 to rebuilt PDL, 95th percentile, mm | — | 0.053 | 0.049 | 0.044 |
| Socket interface to nearest source bone, 95th percentile, mm | — | 0.075 | 0.076 | 0.076 |
| Bone collar volume, mm³ | local crop | 135.750 | 136.926 | 137.418 |
| Bone tetrahedron centers outside source by sign test, % | — | 2.16 | 2.49 | 2.52 |

Distance summaries use unweighted surface vertices against triangles for PDL, and interface face centroids against the nearer bone surface for the socket. These sampled errors can miss between-sample maxima. The refined PDL surface differs from L31 by up to 0.179 mm at sampled vertices. The largest estimated bone centroid overrun is 0.246 mm. The local sign test is approximate for open surfaces. Refined column widths span 0.161–0.340 mm (5th–95th percentiles 0.185–0.323 mm). These differences reflect reconstruction and source mismatch. The persistent socket error with refinement motivates explicit support and thickness sensitivities.

Refined volume differences from the source are −0.11% for D31 and −0.63% for L31. From intermediate to refined, root area changed by +0.055% and PDL volume by +0.126%. These comparisons use the earlier value as denominator. Source imaging and segmentation uncertainty are unknown. Mesh ranges describe spatial or numerical variation, without a donor confidence interval.

## Reference lengths and orientation

| Refined region | Seeds | Root area, mm² | PDL volume, mm³ | Chord min / median / max, mm |
| --- | ---: | ---: | ---: | ---: |
| Cervical | 3,400 | 34.499 | 9.348 | 0.169 / 0.260 / 0.336 |
| Middle | 4,061 | 41.494 | 11.217 | 0.215 / 0.360 / 0.481 |
| Apical | 2,547 | 26.304 | 7.384 | 0.224 / 0.247 / 0.332 |

Every seed had positive length, the assigned regional tilt and a unit direction within 10⁻¹². The endpoint-to-target residual was below 2 × 10⁻¹⁵ mm across meshes, within the 10⁻⁶ mm arithmetic tolerance. The middle chords are longer because they cross obliquely. These reference lengths define initial attachment geometry. They leave the stress-free lengths unresolved.

**Reproduction check.** Rebuilding in a fresh pinned Python environment reproduced the coordinate, connectivity, label and orientation arrays exactly on this machine and returned identical metrics. Elsewhere, compare decoded data and the numerical report, since compressed VTU bytes can vary. [Reproduction commands](README.md#reproduce) · [Metrics](meshes/metrics.json)

## Applicability to third molars

The source omits FDI 38 and 48. An erupted mandibular third-molar extension needs a licensed, matched third molar and socket with actual root count, fusion, curvature, furcations, interradicular bone and PDL, eruption level, attachment loss, adjacent second molar, surrounding cortical plates and mandibular canal. Define the extraction axis, contact surfaces and clearance path for that tooth. For an impacted tooth, additionally reconstruct orientation and depth relative to the second molar and ramus, overlying bone, follicular space, root development and the actual exposed or attached regions. Document any modeled access opening, bone removal or tooth sectioning as separate geometry states. A scaled incisor cannot establish those contacts or load paths. [Source inventory](https://data.mendeley.com/datasets/97c3pf8h2h/1) · [Roadmap scope](../../3d-study-roadmap.md)
