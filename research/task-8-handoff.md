# Task 8 handoff · Matched virtual extractions

**Completed scope** · [Report and figures](motor/v1.0.0/README.md) · [Assumptions and reproduction](motor/v1.0.0/methods.md) · [Task 7 context](task-7-handoff.md) · [Protocol](study-protocol-v1.0.0.md)

## What to carry forward

The question was whether briefly backing off after a detected loss reduces the force needed later. The answer in this benchmark is **no demonstrated reduction**. The retreat unloaded 919 of 919 initially taut surviving bundles. The main protective scenario produced slightly more cleavage at the tip yet required an additional 4.035 mN on the later pull (paired 95% simulation interval +3.909 to +4.173 mN, 31 confirmed pairs). The change was +3.341 mN across all 40 assignments. Both signed work and positive input increased and release time was unchanged. [Event example](motor/v1.0.0/results/event.png) · [Primary outcomes](motor/v1.0.0/results/primary.csv) · [Bundle forces](motor/v1.0.0/results/local_forces.csv)

With equal travel and different timing, retreat minus replay was +0.016 mN (−0.002 to +0.036 mN, 26 pairs), below resolution. Both no enzyme and no strain effect gave about +4.417 mN versus their own continued advance. Longer recovery and removal of relaxation reversed the sign within resolution. This implicates mechanical history in the small modeled increase. Neither a real benefit nor a real penalty has been established. [Comparisons](motor/v1.0.0/results/peaks.csv)

## Files and checks

- Base revision `ca1a860`. Work under [motor/v1.0.0](motor/v1.0.0/). Use [designs](motor/v1.0.0/results/designs.csv) to identify 30 designs and [extractions](motor/v1.0.0/results/extractions.csv) for the 4,800 runs. Join by design, seed and arm. [Paired differences](motor/v1.0.0/results/pairs.csv) are retreat minus comparator. Keep adjacent donor exchange pairs together. All designs reuse the same 40 seeds on one FDI 31 geometry.
- [Sensing](motor/v1.0.0/results/detections.csv.gz) and [hidden rupture](motor/v1.0.0/results/losses.csv.gz) are separate. Among 44 primary loss groups there were three misses and two false calls. The 33 actions include both false calls. [Aligned traces](motor/v1.0.0/results/aligned.csv.gz) use time zero at true loss. Chemical fractions are expected first cuts. Smooth chemical changes do not supply a discrete event time.
- **Passed.** Task 4 checks, Task 6 benchmark rerun, equilibrium and finite-motion checks, motor history pairing, matched dose, chemical shutoff, zero-exposure and flat-law controls, replay distance, local force audit, guided clearance, complete-loss and censored fixtures. All assigned arms reached a comparable final pull. [Disposition](motor/v1.0.0/results/disposition.csv) · [Error screen](motor/v1.0.0/results/resolution.csv)
- **Failed or limited.** A load-dependent timer changed the mean from +189.5 to +134.7 mN when steps were halved. Its timing contrast changed sign. The intact surrogate deviates up to 11.2 mN from the Task 6 curve. Task 6 high-rate and creep limitations persist. The 48-patch model has assumed separation, no rotation and a certified noncontact path only on this guide. No matched human motor test or native ColG strain law validates these results. [Calibration](intact/v1.0.0/calibration.md) · [Methods](motor/v1.0.0/methods.md)

## Unresolved decisions for Task 9

1. Keep the prescribed-event benchmark separate from fatigue and chemical weakening. Refine timing and failure-unit size before interpreting the load-dependent result. An intrinsic protective law and altered access remain observationally interchangeable here.
2. Carry recovery, matrix memory, rate, sensor error, attachment strength, kinetic transfers and geometry as distinct uncertainties. Preserve no-action and false triggers in policy estimates. An effect below the paired error screen stays unresolved. Absolute force transfer needs independent validation.
3. Early release was structurally excluded from these assignments. If widening failure ranges, implement per-arm stopping and test early discordance, contact retention and missing final peaks using the existing fixtures. A rotating or impacted tooth requires new contact geometry and mechanics.

This handoff closes Task 8. [Task 9](3d-study-prompts.md#task-9) remains open.
