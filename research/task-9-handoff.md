# Task 9 handoff · Sensitivity, sign and identifiable claims

[Start with the sign map](sign-map/v1.0.0/README.md) · [Model and evidence ledger](sign-map/v1.0.0/methods.md) · [Claims](sign-map/v1.0.0/claims.md) · [Task 8 baseline](task-8-handoff.md)

## Deliverables

Base commit `a8b6399`. Reproduce with `sh run.sh` in [sign-map/v1.0.0](sign-map/v1.0.0/). The [19-factor screen](sign-map/v1.0.0/results/sensitivity.csv) prioritized orientation, kinetic law and recovery. The [design table](sign-map/v1.0.0/results/cases.csv) links case IDs to 120 core and 40 additional settings. Each uses the same 160 synthetic seeds, three matched arms and two numerical refinements. [Effects](sign-map/v1.0.0/results/effects.csv) separates conditional, policy and replay results. Negative ΔF in mN favors retreat.

The main grid gave 18 lower, 52 higher, 44 small and six boundary-overlap cells for confirmed pairs. These counts carry no population weights. No kinetic-law-independent reduction emerged. With unmodified axes, strength coupling and 60 s recovery, cases 90–92 gave −1.85, +0.28 and +2.06 mN under protection, flat and accelerating kinetics. With the stricter individual-error screen only cases 74 and 79 retained decreases. Both assume a protective plateau, −12° orientation shift, strength loss and prolonged recovery. Neither showed a timing benefit. All 160 mean equal-travel timing contrasts stayed within resolution. [Strict comparison](sign-map/v1.0.0/results/strict.csv)

## Checks passed and limitations

- Task 8 regression, kinetic functions, matched seeds and actions, zero exposure, flat survival, local unloading, retained roots and release checks passed. [Checks](sign-map/v1.0.0/verify.py) · [Regression](sign-map/v1.0.0/results/regression.csv)
- Twelve paired 3D conditioning checks on one seed, including an exploratory follow-up, passed equilibrium and positive Jacobian checks. The 96-unit split retained mean direction in the eight selected cases. [Hybrid estimates](sign-map/v1.0.0/results/hybrid.csv) · [Split patches](sign-map/v1.0.0/results/subpatches.csv)
- The constant-access flat rival missed absolute reference peaks by 5.44 mN RMS. Variable access reproduced the protective history exactly. Held-out bead and fibril comparisons favored different response shapes. The best discriminator is early local cleavage per measured active exposure with strain and damage recorded independently. [Claim register](sign-map/v1.0.0/claims.md)
- The numerical checks do not resolve donor variability, true cyclic response, endogenous failure, early release or human extraction validity. Full 3D separation remains unvalidated. Task 8 load-dependent timers stay excluded because their magnitudes were step-sensitive.

## Implications for Task 10

Use [Task 8 aligned records](motor/v1.0.0/results/aligned.csv.gz) for the four-arm example with its actual break times. Task 9 has different seeds and one prescribed loss. [Task 9 spatial histories](sign-map/v1.0.0/results/spatial_history.csv) contain summary traces for seed 92002, patch 47 lost at 5.8 s and retreat at 6 s. Repeated times label the jump. Arms 0 and 1 denote advance and retreat. The hybrid carries survival and axial history into a reduced pull. These CSVs contain no full 3D fracture displacement frames. Export fields from the solver if needed and distinguish model stages visually. Keep chemistry, rupture, strain and actuator force separate. Do not splice Task 7 fixed-hold playback onto Task 9 conditioning as one trajectory.

Show the assumed law, paired band and transfer limitations alongside any sign. Cases 20 and 30 illustrate recovery, cases 90–92 isolate the law, and 74 and 79 show the exploratory extreme. [Task 10 prompt](3d-study-prompts.md#task-10) remains open.
