# Task 8 · Did a brief retreat make the next pull easier?

**The retreat briefly unloaded every stretched bundle we tracked. It did not make the later pull easier in the main virtual test.** On average the later peak rose by 4.03 millinewtons (0.022%). The increase also appeared with no enzyme. Replaying the same amount of motion at another time gave an indistinguishable peak. These runs give no evidence for a benefit from timing the retreat to a break.

[Event trace](results/event.png) · [Extraction analysis](results/analysis.csv) · [Individual runs](results/extractions.csv) · [Protocol and model](methods.md) · [Handoff](../../task-8-handoff.md)

This is a **conditional motor benchmark** on a guided, single-rooted lower incisor (FDI 31). It uses 48 regions of the Task 5 attachment surface, fits the intact response from Task 6 and calls the Task 7 cleavage laws. It introduces assumed break events and a new, unvalidated separation rule. There is no measured human extraction force or tested clinical setting here. A wisdom tooth could be mechanically very different. [Study protocol, experiment 2](../../study-protocol-v1.0.0.md) · [Task 7 handoff](../../task-7-handoff.md)

## Watch what happens at a break

![Four aligned curves show motor retreat, simulated reaction, survivor strain and cumulative cleavage around a partial attachment loss](results/event.png)

Read the dotted line first. At 6.8 s in [case 31000](results/example.csv), a partial loss dropped the simulated reaction from 0.980 to 0.972 N. At that very instant the surviving root-tip bundles **stretched more**, from 1.748% to 1.758% on average. The compliant fixture allowed the root to move. This illustrates why a force drop alone cannot identify unloading. [Task 4 derivation](../../load-sharing/v1.0.0/README.md)

At 7.0 s the motor started backing up. At 7.2 s the reaction had fallen to 0.681 N and the same group's strain to 1.248%. Under the protective assumption, decreasing stretch allows slightly more cutting. The lower right curve measures the percentage of initially accessible sites cut at least once. The cut fraction keeps rising even while tension falls. The dotted replay arm had already retreated at 4 s. Its motion overlaps continued advance in most of the window.

Across the 31 confirmed cases, the 475 initially taut apical and 444 taut cervical bundles all had lower strain **and** lower modeled tensile force at the end of withdrawal than immediately before loss, immediately after loss, at command onset and under continued advance at the same instant. Mean apical tension went from 2.516 mN before loss to 2.578 mN after loss, then to 1.563 mN after retreat, versus 2.757 mN with continued advance. Eighteen cervical bundles went slack. All 466 middle bundles in the survivor set started slack. Their signed strain rose toward zero without gaining tensile force. Eight survivors failed later during conditioning. These are repeated local comparisons within 31 sockets. [Individual forces](results/local_forces.csv) · [Regional counts](results/unloading.csv)

## Paired extraction results

Each of 40 virtual cases ran four ways per design. The main design assumes that stretching protects collagen from cleavage with equal local exposure. The primary subset requires a detected partial loss, an eligible command and two completed pulls. Positive differences mean retreat required **more** force or work. Values are simulated means. Parentheses give paired 95% bootstrap intervals for changes across the synthetic cases.

| Outcome in 31 confirmed pairs | Advance | Retreat | Retreat minus advance |
|---|---:|---:|---:|
| Final tensile peak, N | 18.212115 | 18.216150 | +0.004035 (+0.003909 to +0.004173) |
| Whole-procedure peak, N | 18.212115 | 18.216150 | +0.004035 (+0.003909 to +0.004173) |
| Net total work, mJ | 2.538926 | 2.539982 | +0.001056 (+0.001034 to +0.001077) |
| Positive input work, mJ | 2.550576 | 2.555065 | +0.004489 (+0.004009 to +0.005014) |
| Release from start, s | 16.2529 | 16.2529 | 0 (0 to 0) |
| Release from final pull, s | 3.2529 | 3.2529 | 0 (0 to 0) |
| Mechanically lost area at 10 s, % | 6.226 | 6.226 | 0 percentage points |
| Neck sites cut at 10 s, % | 0.9586 | 0.9614 | +0.0028 percentage points |
| Middle sites cut at 10 s, % | 0.9950 | 0.9950 | 0 percentage points |
| Tip sites cut at 10 s, % | 0.8019 | 0.8140 | +0.0122 percentage points |

[Primary table with all intervals](results/primary.csv) · [Per-seed differences](results/pairs.csv) · [All regional and work comparisons](results/analysis.csv)

All 31 had a higher simulated peak, by 3.31–4.86 mN. All 40 cases per design reached the pull in both arms, with zero discordance, early releases or censoring. The early-release risk difference and resampling interval are identically zero by construction. The benchmark cannot estimate a real early-release risk. [Disposition](results/disposition.csv) · [Separate early-release and censor tests](results/edge_cases.csv)

## What did the controls rule out?

![Policy differences in final peak compared with advance or replay under six assumptions](results/contrast.png)

The figure includes all 40 assignments, including missed and false triggers. Each line below states its own denominator. The no-effect law allows cleavage at a constant rate. Vehicle switches it off entirely.

| Comparison | Pairs | Mean change in peak, mN | 95% interval, mN |
|---|---:|---:|---:|
| Retreat vs advance, all assignments | 40 | +3.341 | +2.638 to +3.914 |
| Retreat vs pause, confirmed | 31 | +2.849 | +2.760 to +2.946 |
| Retreat vs replay, all assignments | 40 | +0.018 | +0.001 to +0.040 |
| Retreat vs replay, confirmed and equal travel | 30 | +0.014 | −0.002 to +0.032 |
| Same travel and different timing | 26 | +0.016 | −0.002 to +0.036 |
| No strain effect vs its own advance, confirmed | 31 | +4.417 | +4.272 to +4.582 |
| No enzyme vs its own advance, confirmed | 31 | +4.417 | +4.272 to +4.582 |

In the 26 timing comparisons, 13 favored each policy. The differences were below the assumed 1 mN resolution. The same timing test gave +0.026 mN for the flat law and vehicle. In the active protective case the extra cleavage offset about 0.38 mN of the increase seen with the flat law. The constructed access-only rival reproduced the protective result. [All peak contrasts](results/peaks.csv) · [Resolution](results/resolution.csv)

**Why could the force rise despite extra cutting?** The matrix retains a memory of earlier motion. Returning to the same position left different internal states. Retreat reduced the mean internal displacement at pull onset from 0.003821 to 0.003603 mm, increasing subsequent resistance in this model. With 100 s recovery the change in peak fell to −0.343 mN and removing the relaxing branch gave −0.440 mN. Both apparent benefits fall below resolution. Letting cleavage reduce failure thresholds also changed the size of the effect (+2.274 mN). The study has no reliable basis for claiming a human benefit or harm.

## Checks and limits

- **Detector.** The primary retreat arm detected 41 of 44 simulated loss groups, missed three and made two false calls from injected instrument artifacts. Of 43 calls, eight were repeats. Of 35 first calls, two were too late. The 33 actions included 31 confirmed losses and both artifacts. [Detection audit](results/detector_audit.csv) · [Sensor readings](results/detections.csv.gz) · [Independent break log](results/losses.csv.gz)
- **Passed within the benchmark.** Identical histories through the decision, zero exposure, flat-law survival, replay distance, force balance, intact ramp comparison, clearance and retained damage passed. Refining the anatomical mesh moved the primary mean from +4.035 to +4.039 mN. Halving the time and pull steps moved it by less than 0.001 mN. The largest confirmed paired screen including sensor resolution was 1.010 mN. The 90% and 99% primary intervals remain above that screen. This checks discretization for this model only.
- **Failed or unresolved.** The intact approximation differs by up to 11.2 mN on the Task 6 ramp and hold. That absolute mismatch exceeds the paired signal and cannot serve as a bound on errors in paired extraction peaks. The 48-patch failure scale, tissue kinetics, sensing and human separation remain unvalidated. [Intact comparison](results/intact_check.csv) · [Earlier validation failures](../../intact/v1.0.0/calibration.md)
- **Independent load-driven challenge.** Replacing scheduled losses with load-dependent timers gave +189.5 mN in 28 confirmed cases and +189.8 mN under flat cleavage. Step refinement changed the former to +134.7 mN. Among 18 time-shifted equal-motion pairs the replay contrast changed from +19.7 to −23.4 mN with intervals spanning zero. This test failed to establish a stable magnitude or timing advantage. Keep it separate from the prescribed-loss test. [Model definitions](methods.md) · [Designs](results/designs.csv)

## Reproduce offline

Use the repository checkout, including the Task 5 meshes and frozen Task 3, 6 and 7 files. Tested with Python 3.12.14, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, meshio 5.3.5 and Matplotlib 3.10.8. From this directory, with dependencies installed, run the following. The commands regenerate this version's results in place.

```sh
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
mkdir -p results
python -B geometry.py
python -B analysis.py
python -B verify.py
python -B audit.py
python -B report.py
```

[Methods and file guide](methods.md) · [Task 8 handoff](../../task-8-handoff.md)
