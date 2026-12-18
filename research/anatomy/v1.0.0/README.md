# Task 5 · Human mandibular left central incisor, FDI 31

**Anatomical reference v1.0.0** · [Mesh quality and limitations](quality.md) · [Input ledger](provenance.csv) · [Task 4 handoff](../../task-4-handoff.md) · [Study protocol](../../study-protocol-v1.0.0.md)

The three meshes represent the same single-rooted human tooth, periodontal ligament (PDL) and local socket wall. The full tooth includes the crown. Two labeled surfaces connect the root to the ligament and the ligament to the bone. The refined mesh has **four layers through the PDL**. Its median column length is **0.254 mm**. This measures the reconstruction of a **modeled** 0.25 mm ligament. The model provides an anatomical starting point for intact mechanics. [Díaz et al., v1, Steps to reproduce](https://data.mendeley.com/datasets/97c3pf8h2h/1)

![Longitudinal and transverse cuts of D31, with the source outlines and a close-up of the tetrahedral layers](sections.png)

The right panel cuts through tetrahedra. Each layer can contribute several polygons. The middle panel overlays the original D31 and L31 contours at the same physical scale as the underlying section. [Plot code](sections.py)

## Locate and use the geometry

| Resolution | Volume and orientation fields | Tetrahedra | PDL layers | Root attachment sites |
| --- | --- | ---: | ---: | ---: |
| Coarse | [coarse.vtu](meshes/coarse.vtu) | 65,799 | 2 | 2,206 |
| Intermediate | [intermediate.vtu](meshes/intermediate.vtu) | 222,500 | 3 | 5,128 |
| Refined | [refined.vtu](meshes/refined.vtu) | 583,965 | 4 | 10,008 |

Open a VTU in ParaView, color by cell array `domain`, and use Threshold to isolate the ligament (2). Color by `third` to inspect regional labels. To display the direction field, extract the root triangles (12), apply Cell Centers, and use Glyph with orientation array `axis` and a uniform scale. Retain the original cells when measuring lengths. The triangle blocks label surfaces and contribute no material volume.

| Array | Meaning |
| --- | --- |
| `domain` | Tetrahedra 1 tooth, 2 PDL, 3 local bone. Triangles 12 root–PDL and 23 PDL–bone. Both triangle sets face outward from the root. |
| `third` | 1 cervical, 2 middle, 3 apical, 0 outside the ligament and interfaces. |
| `column`, `level` | Point arrays. Column ID starts at 1, with level 0 on root and level 2, 3 or 4 at the socket depending on resolution. Subsequent levels span bone. Off-column nodes carry 0 and −1 respectively. |
| `seed` | One-based root triangle index within domain 12. Shared by the tetrahedra in the overlying prism stack and the matching radial triangle 23. IDs are local to one mesh. |
| `axis`, `chord_mm`, `bone_face` | Root-to-bone unit vector in local coordinates, geometric reference length in mm, and one-based index within domain 23 hit by that ray. Stored on the root seed, its radial partner and its PDL stack. Oblique rays can land on another stack. Non-PDL volumes carry zeros. |

For each seed, take the centroid **p** of triangle 12. Its attachment on bone is **p** + `chord_mm` × `axis`. Use the actual target triangle for interpolation. The centroid in local mm is also the initial lever arm about the chosen tooth origin. Task 4 defines its tensile direction from bone to root, so use **−axis** for that convention. These sites sample a continuum. For integrated quantities, weight by attachment area or element volume as appropriate. Counting sites as physical bundles would make fiber content depend on resolution. [Task 4 kinematics](../../load-sharing/v1.0.0/README.md#slack-directions-and-rotation)

## Source, scale and coordinate frame

Cristian Díaz, Carlos Andres Ferro Sanchez and Oscar Campo (2024), *Data of 3D models of human jaw with teeth, ligaments, and bone structures*, Mendeley Data v1, 6 August 2024. The authors combined segmented human mandibular imaging and scanned crowns and generated a radial PDL shell. The archive covers 37 through 47, excluding third molars. This release adapts the source through rigid transformation, surface remeshing, conforming reconstruction, bone truncation, volume meshing and field assignment. Reuse the adapted geometry and figure under **CC BY 4.0**, credit the creators and this adaptation, link the license and identify changes. [Dataset DOI](https://doi.org/10.17632/97c3pf8h2h.1) · [License](https://creativecommons.org/licenses/by/4.0/) · [License metadata](https://api.datacite.org/dois/10.17632/97c3pf8h2h.1)

Use **Teeth/STL/D31.stl**, **PDL/STL/L31.stl** and both **Bones** STL files in the same archive. The [frame record](meshes/frame.json) contains exact member names, SHA-256 hashes, transforms and region planes. Scale is 1 mm per STL coordinate unit (A). STL lacks a unit tag. Both paired IGES global headers give MM and model scale 1.000 (M). The D31 span and reconstructed shell dimensions provide scale checks. The source tooth has one continuous tapered root in the longitudinal sections and a single closed contour at local z = −8, −5 and −2 mm. [Source archive](https://data.mendeley.com/public-api/zip/97c3pf8h2h/download/1)

1. Merge coincident STL vertices. Origin **o** is the uniform-volume centroid of D31 in source mm, approximately (−243.665597, −276.911819, 2.567966).
2. Set **z** to the largest eigenvector of the centered, unweighted D31 vertex covariance. Choose its sign toward positive source Z, pointing from apex toward crown. This is the proposed positive pull axis. Form **x** by normalizing source Y × **z**, then **y** = **z** × **x**. This defines a right-handed local frame independent of fixture placement.
3. Stack those three unit vectors as rows of **R**. For column vectors use **p** = **R**(**P** − **o**) and **P** = **R**ᵀ**p** + **o**. Rotate vectors without translation. All four source surfaces share the transform. No independent alignment is fitted.
4. Divide the axial bounds of L31 (−10.122023 to +0.323715 mm) into equal thirds. Assign the entire stack from its root centroid. The middle interval is [−6.640111, −3.158198) mm. Lower values are apical, higher values cervical. These are reproducible regional masks (A), with a nonplanar cervical margin inherited from the shell.

## What constrains the fiber field

Human maxillary anterior specimens showed higher fiber area fraction and tensile strength in the middle region, with a sparser apical network. Loading direction mattered. This supports distinguishing the regions and testing directional response. The anatomical transfer to this mandibular incisor is uncertain. [Liu et al., 2024, abstract](https://pubmed.ncbi.nlm.nih.gov/39299626/)

- **Orientation (A).** Define the radial direction from the root triangle centroid to its corresponding outer triangle centroid. Cervical and apical seeds use this local direction, which fans around the apex. Middle seeds tilt 45° toward the crown by adding the normalized projection of +z into the radial tangent plane and renormalizing. Wu et al. describe middle obliquity and apical radial organization in their discussion. The angle, sign, sharp transitions and simplified cervical field are assumed here. Compare radial, reversed obliquity and smoother transitions in later sensitivity work. [Wu et al., 2023, Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC10573969/)
- **Dispersion and crimp (A).** One preferred axis per seed represents zero within-seed spread. The straight chord has unit path-to-chord ratio. Orientation varies across seeds. Neither local angular variance nor a slack or stress-free length distribution is identifiable from these surfaces or the regional summaries. Treat spread, waviness and initial strain as open inputs. Preserve the chord as the geometric reference when varying recruitment. [Liu et al., 2024](https://pubmed.ncbi.nlm.nih.gov/39299626/) · [Protocol](../../study-protocol-v1.0.0.md)
- **Density (M at source, E if transferred).** The five section values per region give means of 60.31%, 63.14% and 51.99% for neck, middle and apex. The same 15 entries appear under different specimen descriptions in two papers. The ledger retains one set and its section ranges. Their statistical independence and transfer to D31 are unresolved. Stain-derived collagen content, fiber area fraction and bundle count per area are distinct quantities. The VTUs leave density unassigned. [Wu et al., 2023, Methods and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10573969/#materials-16-06582-t003) · [Wu et al., 2025, Methods and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11819989/)

## Reproduce

From this directory on Linux x86-64 with CPython 3.12, use the dataset's Download All archive. The scripts operate on archive members directly. The pinned packages include native libraries, including PyMeshLab which needs the system OpenGL runtime.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
curl -fL https://data.mendeley.com/public-api/zip/97c3pf8h2h/download/1 -o jaw-v1.zip
.venv/bin/python -B build.py jaw-v1.zip rerun/meshes
.venv/bin/python -B verify.py jaw-v1.zip rerun/meshes
.venv/bin/python -B sections.py jaw-v1.zip rerun/meshes
```

Compare `rerun/meshes/metrics.json` with the [released measurements](meshes/metrics.json). To remeasure the supplied grids directly, run the verifier with `meshes` as the last argument. It refreshes the metrics file. Full-precision values allow arithmetic checks. They do not imply equivalent imaging accuracy. [Construction and audit methods](quality.md)
