# Task 9D handoff · Temporary relief and the later pull

Completed 21 December 2026 UTC on branch task-9d-relaxation from 843591e. [Dated plan](relaxation/v1.0.0/plan.md) frozen at 731f7c4 · [Report](relaxation/v1.0.0/README.md) · [Figure](relaxation/v1.0.0/results/relief.png) · [Methods and data dictionary](relaxation/v1.0.0/methods.md) · [Grid](relaxation/v1.0.0/results/designs.csv) · [Decision table](relaxation/v1.0.0/results/targets.csv)

## What changed

[Reproducing 9B](relaxation/v1.0.0/results/start_differences.csv) gave −2.187 N with ColG and +0.304 N with vehicle for a stress-free versus 2% start. The inspected 22% difference concerns different starting conditions. The new paired test began at identical strain, hypothetically relieved each attachment during exposure, stopped chemistry and restored only the imposed offset. Damage and viscoelastic history persisted. No progressive extraction pull occurred during conditioning.

For **protect-20-16**, complete relief gave 24.53% lower peak and 23.49% on the reserved check. All 128 pairs had lower peaks and 127 had more cuts and less connected area as well. The access-only construction gave identical effects. Flat chemistry gave no resolved advantage and acceleration raised the peak by 24.25% and 22.70%. These are best-tested conditional results on a reduced incisor. No proof of maximum, feasible motor path, human effect or favored law follows. Task 6 mechanical validation failures and [9C's ledger](independent-checks/v1.0.0/ledger.csv) remain in force.

## IDs and files

Use case, test (base, time or mesh), seed and r. The zero command is the matched passive comparator. Each [main row](relaxation/v1.0.0/results/runs_main.csv.gz) or [check row](relaxation/v1.0.0/results/runs_check.csv.gz) contains the enzyme, vehicle and corresponding path-replay trajectories as endpoint columns. Join r = 0 for B, A and B-path vehicle. [Paired effects](relaxation/v1.0.0/results/paired.csv) include control contrasts, both trajectory replays, support, work, release and simulated uncertainty. [Curves](relaxation/v1.0.0/results/curves.csv) include early counts, numerical margins and simultaneous bands. [Increments](relaxation/v1.0.0/results/increments.csv) label a resolved negative increment as reverses, meaning relief is counterproductive over that step. [Joint refinement](relaxation/v1.0.0/results/joint.csv) is a post-grid sensitivity using the same seeds.

| Case and selection | Purpose |
|---|---|
| protect-20-16 / base / 95000 and 95100 / r = 0, 0.25, 0.5, 0.75, 1 | First main and check seeds. Seed 95000 lost 16 patches without relief and 19 at full relief, with 7.826 versus 6.352 N peaks. At 25% it lost no additional patches. |
| protect-00-16 and flat-20-16 | Zero initial tension and neutral chemistry. Use A versus D for zero exposure and C at r = 0 for zero added relief. |
| access-20-16 and accelerate-20-16 | Mechanistically indistinguishable access rival and sign reversal. |
| protect-20-1, protect-20-4, short, fast_decay, protect-link0 | Time, persistence and support challenges. With stiffness loss alone the reference 5% target failed. |
| mixed, high, exhaust | Early release, selection and absent pulls. No peak imputation. |
| split and split_independent | Structural checks at 96 patches. Use as sensitivities only. |

[Local starting tensions](relaxation/v1.0.0/results/local.csv.gz) · [Regional main](relaxation/v1.0.0/results/regional_main.csv.gz) / [check](relaxation/v1.0.0/results/regional_check.csv.gz) · [All soak steps main](relaxation/v1.0.0/results/events_main.csv.gz) / [check](relaxation/v1.0.0/results/events_check.csv.gz) · [Pull traces main](relaxation/v1.0.0/results/pulls_main.csv.gz) / [check](relaxation/v1.0.0/results/pulls_check.csv.gz). Dense traces use the first seed per design. For playback label the offset change explicitly. The root itself barely moves during ideal relief. No validated animation of material separation or individual collagen strands is available.

## Reproduce

Use the complete checkout, Python 3.12 and normal assertions. The commands regenerate the files in place. The two batch commands can run serially. Each took about 3–4 minutes here while sharing two cores. After dependency installation, verify.py alone checks the committed results without rerunning the model.

```bash
python3.12 -m venv work/relief-env
source work/relief-env/bin/activate
python -m pip install -r research/sign-map/v1.0.0/requirements.txt
cd research/relaxation/v1.0.0
export NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python -B archive.py
python -B adapt.py
python -B limits.py
python -B run.py main
python -B run.py check
python -B analysis.py
python -B joint.py
python -B figure.py
python -B verify.py
```

The [archived states](relaxation/v1.0.0/results/starts.csv) use 93000–93063. New primary 2% law-by-duration draws use 95000–95063 and 95100–95163 for independent replication. Other cases take the first 32 in each set. Bootstrap generator 9509. Separate daughter streams use seed + 400000. The 97 designs include structural splits, with 51,680 seed/command/grid rows per batch. These reuse seeds and are not independent donors. No eligible blind observation was identified in 9C and none was added here. Set aside new seeds before any 9E tuning and use 9D seeds only for regression or paired reference.

## Guidance for 9E

1. Begin with the [9E prompt](3d-study-prompts.md#task-9e). Recover actual attachment coordinates, balance forces and moments and recalculate clearance before any multidirectional motion. The 10 N/mm guide, ±0.015 mm axial guard and synthetic initial tension are scenario choices. The imposed offset intervention supplies an ideal comparison, not a command a motor can send.
2. In the reference 2% start and 16 h protective scenario target **50% and 75% integrated relief** on the same surviving fibers, weighted with passive-arm survival. These bracket the first tested levels meeting the assumed 5% lower-peak target in both batches under the primary and strict numerical rules. The observed integrated fixed-weight values were about 50.01% and 75.01%. Also test 25% as a near miss. The 1%, 10% and 20% reduction targets first qualified at 25%, 75% and 100% under the main rule. At 4 h the 5% target needed complete relief. At 1 h no level qualified.
3. Recompute regional dose, strain, support and final forces on every candidate path. A spatially uneven path with the same integrated relief can have a different outcome. Preserve passive waiting, the earlier controller, vehicle, both motion replays and the separate later pull. Track early release independently and report failure even when a target is unreachable. Compare the natural-decay and stiffness-only challenges with the reference. Validate any fixed policy on fresh draws.
4. Keep 9F separate. Source-specific local active ColG and early cleavage at monitored strain remain the key missing measurements. The 16 h [pig ColG versus PBS endpoint](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) gives no estimate of motor efficacy. [9C](task-9c-handoff.md) preserves its unresolved count discrepancies.

No 9E movement search or 9F biological ranking was performed.
