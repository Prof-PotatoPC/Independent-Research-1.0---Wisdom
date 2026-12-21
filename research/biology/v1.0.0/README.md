# Task 9F · What can the evidence distinguish?

**Stretch protection and altered enzyme access remain indistinguishable from cuts and force alone in these simulations.** The available experiments distinguish some responses in their own preparations. None of the 18 sources tests how measured stretch changes early cleavage by active dental collagenase G (ColG) in native periodontal ligament (PDL) at matched local exposure. The direction and size in that tissue remain open.

[Evidence table with primary URLs](results/evidence.csv) · [Assay comparisons and methods](assays.md) · [Claim register](claims.md) · [Plan committed at 9d6b965](plan.md) · [Reproduction and playback](../../task-9f-handoff.md)

## What the biology allows us to say

The clearest dental observation is a lower average extraction peak after parent ColG exposure in split pig premolar roots. The 46 visible pairs averaged 160.37 N with ColG and 197.08 N with vehicle. The paired difference was −36.72 N, with an adverse reading envelope of −38.87 to −34.57 N. These are digitized values. The paper reports 44 pairs in its results and 20 above 20% reduction. We count 18 above that threshold, 17–19 with reading error. The envelope captures graphical error only. Jaw-level uncertainty cannot be reconstructed. No strain or unloading arm was included. [Tohar et al., Fig. 4 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/#jfb-13-00076-f004) · [Dental recheck](results/dental.csv)

[Human PDL cells in gels](https://pubmed.ncbi.nlm.nih.gov/12941067/) changed their matrix remodeling after release. [Rat PDL](https://pubmed.ncbi.nlm.nih.gov/17266965/) relaxed differently after bacterial collagenase pretreatment. [Swine PDL specimens](https://link.springer.com/article/10.1007/s10237-021-01493-x/tables/1) showed residual stretch. These concern different causal steps. None compares external parent ColG cutting under matched local activity at different fiber strains.

Across other tissues, strained [bovine scleral fibrils](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) eroded more slowly by a stiffness-based measure, while [lung fibers](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4) lost more modulus at higher stress. A [tendon force-decay proxy](https://doi.org/10.1016/j.actbio.2026.01.056) showed an interior minimum that predicted omitted conditions poorly. Those outcomes cannot be pooled as direct cleavage rates. [Assay-specific rankings and uncertainties](assays.md)

## Why two explanations give exactly the same observations

In the model, a patch's remaining susceptible fraction S is multiplied at each update by exp(−H). H is the time integral of baseline hazard × intrinsic strain response × locally active enzyme availability. If the mechanical equations depend on these factors only through S, shifting the full strain multiplier from the intrinsic response into availability preserves H. The same starting state, damage thresholds and controller inputs then give the same next state, including any loss. Repeating that argument gives identical histories. This is a constructed equivalence. Independent effects of binding, swelling or transport on mechanics could break it. [Rate implementation](../../sign-map/v1.0.0/core.py) · [Task 9E update](../../motion/v1.0.0/motion_trial.py)

[Fourteen archive comparisons](results/history_checks.csv) across 9D and 9E found **zero difference at stored precision** in the checked cuts, support, motions and force records. For 9E this includes 16 matched seeds, three enzyme paths per seed and first-seed traces in each batch. Maximum differences in the last recorded patch activity integral reached 4.29 equivalent active hours. These are simulated activity proxies. In [9C's distinct short guided comparison](../../independent-checks/v1.0.0/results/rivals.csv), mechanical loss alone differed from protection by 0.083 mN trace RMSE but 76.4 mN absolute peak RMSE. The flat law differed by 0.021 and 5.19 mN respectively. Those rivals stayed close on some readouts while differing on others. These are distances between simulations, with no empirical likelihood attached.

![Raw and activity-normalized model predictions](results/mechanisms.png)

### The most discriminating missing observation

The key observation is a **within-donor early cleavage ratio per locally active parent ColG exposure** at known local fiber strain in native PDL, before support loss. Record the raw rate per initial accessible pool, local active enzyme, accessible substrate and changing strain separately. The same bath concentration need not give the same local activity. Compare a matched vehicle history, viability, background cleavage and integrity to identify chemical versus mechanical changes. A change in substrate accessibility can still masquerade as altered intrinsic chemistry if only enzyme abundance is known. A middle and higher strain observation are needed to test a reversal.

The examples below are dimensionless stretched/relaxed ratios from the [archived assumptions](../../independent-checks/v1.0.0/plan.md) and [transfer formulas](../../sign-map/v1.0.0/core.py). The 4% and 8% levels illustrate the model. Their applicability to native tissue is unknown. [Prediction table](results/predictions.csv)

| Candidate | Local activity at 4% | Raw early rate at 4% | Activity-normalized at 4% → 8% | What would challenge it |
|---|---:|---:|---:|---|
| Intrinsic protection | 1 | 0.499 | 0.499 → 0.249 | A precise flat or rising normalized response |
| Strain independence with constant access | 1 | 1 | 1 → 1 | A reproducible normalized change, or changing local activity for the constant-access part |
| Intrinsic acceleration | 1 | 1.575 | 1.575 → 2.480 | A precise flat or falling normalized response |
| Access-only mimic | 0.499 | 0.499 | 1 → 1 | A residual strain effect after activity and substrate normalization |
| Interior minimum, illustrative tendon transfer | 1 | 0.612 | 0.612 → 0.735 | No recovery at higher strain with adequate precision |
| Mechanical damage alone | No added enzyme in vehicle | Excess specific cuts absent | Undefined without exposure | A reproducible enzyme-specific cleavage difference after matching motion and pre-existing damage |

A flat normalized ratio plus a changing raw ratio and changing local activity supports access over intrinsic strain sensitivity. A lower normalized ratio supports protection conditional on those controls. No detectable difference is insufficient to establish equivalence. See the [predefined interval rule](plan.md). Assess motor efficacy separately with paired motion and no-motion observations, local integrity, a common subsequent pull and all early releases.

## Three different questions about the simulations

### 1. Can motion relieve residual tension?

Yes, in the guided incisor with persistent starting tension. At 2% assumed peak initial strain over 16 h under protection, the full-state search achieved **10.80 / 10.75%** mean integrated relief and fixed encoder feedback achieved **9.66 / 9.83%** against waiting. The slash separates main and reserved batches. Tension is integrated over common surviving attachments with passive chemical weights. The [9E finite bound](../../motion/v1.0.0/methods.md) excludes 50% and 75% in its reference domain. It gives no evidence for a biological law. The [initial-state contrast](../../task-9d-handoff.md) and ideal uniform relief are separate comparisons.

### 2. Does lower tension change cleavage?

Only under some response rules. [Replay of the 9E paths](results/local_means.csv) resolves the first 300 s update before any disconnection. The values are area-weighted **percentage-point changes** versus waiting, averaged over the same 16 draws. Strain is the signed effective strain after the first move. The combined policy uses each law's passive history. Its precise motion can differ by law.

| Root third | Strain under protection | Cut under protection | Cut under access mimic | Cut under flat | Cut under acceleration |
|---|---:|---:|---:|---:|---:|
| Cervical | −0.156 | +0.0127 | +0.0127 | 0 | −0.0059 |
| Middle | −0.708 | +0.0442 | +0.0442 | 0 | −0.0326 |
| Apical | +0.522 | −0.0246 | −0.0246 | 0 | +0.0321 |

In the middle third the first activity change was zero under protection and +0.00888 equivalent active hours under the access mimic. The two models predicted exactly the same extra cuts. By 16 h the average cut differences under protection were +2.79 points in the middle and −1.78 at the apex. These model outputs describe the first simulated update. Direct early rates remain unmeasured. [Individual local contrasts](results/local.csv) include the encoder and the limiting cases.

### 3. Does the support change lower the later peak?

Sometimes. **All 64 full-state reference pairs had more cleavage and positive relief, yet 20 had a higher peak.** Twelve retained more connected area despite additional cuts. In four pairs connected area fell and the peak rose. Threshold crossings, location of residual support and mechanical memory all matter. This paired description cannot isolate each causal contribution. [Counts](results/discordance.csv) · [Main](../../motion/v1.0.0/results/pairs_main.csv) · [Reserved](../../motion/v1.0.0/results/pairs_check.csv)

![Changes in cleavage, area and later peak](results/support.png)

Under protection the following comparisons use their own matched passive B. C−B below zero indicates a lower later peak. The last column subtracts the corresponding vehicle replay difference. Reference batches contain 64 draws each in 9D and 32 each in 9E. Do not pair rows across tasks.

| Comparison | Passive → intervention mean peak, N, main | C−B, N, main / reserved | Replay-adjusted, N, main / reserved |
|---|---:|---:|---:|
| Waiting, 9E | 10.017 → 10.017 | 0 / 0 | 0 / 0 |
| Ideal complete relief, 9D | 10.027 → 7.568 | −2.460 / −2.269 | −2.459 / −2.268 |
| Full-state motion, 9E | 10.017 → 9.734 | −0.283 / −0.224 | −0.224 / −0.168 |
| Fixed encoder, 9E | 10.017 → 9.712 | −0.305 / −0.201 | −0.232 / −0.126 |

[Matched contrasts with pointwise 95% intervals](results/contrasts.csv) also include ideal 50% and 75% settings. The reserved 9F replay-adjusted intervals include zero for full-state motion (−0.350 to +0.025 N) and encoder (−0.262 to +0.025 N). Retain the original [9E numerical decisions](../../motion/v1.0.0/results/resolution.csv). After numerical margins the reserved upper C−B limits were +0.048 and +0.029 N. Neither a reliable decrease nor the assumed 5% peak target was established.

### What survives if the law or support changes?

Entries are **percent reduction in later peak** versus waiting, main / reserved. Negative means harder. Compare like draws within each column. The persistent-law 9E rows here use eight matched draws per batch so that protection and access can be compared directly. The headline 32-draw results above remain primary. The smaller reserved subgroup's 5.47% cannot replace that test. [Contrasts](results/contrasts.csv) · [9D target decisions](../../relaxation/v1.0.0/results/targets.csv)

| Scenario | Ideal complete, 9D | Full state, 9E | Encoder, 9E |
|---|---:|---:|---:|
| Protection or equivalent access | 24.53 / 23.49 | 2.98 / 5.47 | 2.91 / 4.08 |
| Flat intrinsic and access | within 0.001 of zero | 0.49 / 0.49 | 0.72 / 0.67 |
| Acceleration | −24.25 / −22.70 | −0.74 / 0.48 | 0.82 / 1.71 |
| Protection, stiffness only | 4.20 / 4.19 | 0.73 / 0.88 | 0.63 / 0.77 |
| Protection, residual half-life 0.5 h | 2.05 / 2.64 | 0.29 / −0.56 | −1.84 / −0.51 |

The fixed encoder still relieved tension under flat and accelerating chemistry. Extra cleavage disappeared or reversed. With flat chemistry there was zero additional support loss and the small peak decreases changed sign after vehicle replay adjustment. Stiffness-only weakening preserved connected area despite more cuts. With rapid natural relaxation the long holds increased the remaining tension integral, particularly for the fixed encoder. The [post hoc taper](../../motion/v1.0.0/data.md#follow-up-checks-within-9e) recovered about 12.58% of a small remaining integral with only 0.68 / 0.14% peak reduction. No 9D or 9E matched nonmonotone arm exists. Do not interpolate its peak from the other laws.

**Bottom line.** The model supports partial redistribution of tension, conditional on a guided tooth, assumed initial stress and fixture. The available dental observations do not identify the strain law or establish a motor benefit. The independent [mechanical validation failures](../../intact/v1.0.0/calibration.md) remain material to every force interpretation.
