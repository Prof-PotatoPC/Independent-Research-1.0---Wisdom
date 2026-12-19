# Task 6 handoff · Intact mechanics

**Task 6 analysis complete. The extraction validation gate remains open.** Use the [offline solver, validation status and convergence report](intact/v1.0.0/README.md), [material calibration and held-out comparison](intact/v1.0.0/calibration.md), [3D solution](intact/v1.0.0/results/intact.vtu) and [resolution table](intact/v1.0.0/results/resolution.csv).

## Passed

- The Task 4 boundary cases, affine element, rigid motion, force and moment balance, numerical energy checks and prescribed cohesive opening tests passed. The final two surface meshes gave 2.04478 and 2.04591 mJ separation work with an assumed fracture energy.
- On the Task 5 human FDI 31 reference, the 0.024 mm virtual displacement reached 1.9083 N after 6 s and relaxed to 1.3525 N after a 60 s hold. The peak numerical change screen is 0.00642 N in this specific small-motion test. The intermediate-mesh 3D file contains the displacement vectors and axial fiber strains at both times.

## Failed or unresolved

- The 5 N/min maxillary tensile summaries, reserved from local fitting, give 1.64 MPa slope RMSE. Donor-independent validation remains unavailable. The transferred matrix branch underrepresents cyclic loss. [Wu et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251174/#Tab2) · [Wu et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8117702/)
- The separate swine reference missed late creep by much more than reading uncertainty. Some hold predictions also exceeded its fitted displacement range. Keep the validation traces exposed and label later tuning exploratory. [Gadzella et al., Figs. 11–12](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/#F11)
- The matrix/fiber stiffness split, prestrain, directional distribution, restraint outside the collar, multiple relaxation times and physical failure law remain uncertain. The mode-I test checks prescribed opening only. A coupled full pull requires finite-deformation verification, calibrated separation, contact, friction and release checks.

## Effect on Task 7

Carry only conditional intact fields into exploratory coupling. Use the local coordinates, strain sign convention, region labels and initial configuration in the [Task 5 guide](anatomy/v1.0.0/README.md). Test constitutive scenarios separately. The study's target cleavage law remains unresolved. Before a directional extraction claim, require compatible mechanical validation and repeat convergence on the actual paired endpoint, including contact and detection resolution. Leave any sign inside that error envelope unresolved. [Study protocol](study-protocol-v1.0.0.md) · [Task 7 scope](3d-study-prompts.md#task-7)
