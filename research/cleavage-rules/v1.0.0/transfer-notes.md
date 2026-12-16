# Transfer sensitivity and Camp extrapolation

The source ratios describe their own assays. The target contrast $R$ is the initial cleavage rate at one nominated sustained stretch divided by the rate in relaxed native PDL, with matched parent dental ColG exposure. The evidence search supplies no eligible native PDL record or a molecular-force to ligament-strain relation. [Task 2 evidence and exact searches](../../evidence/v1.0.0/search-log.md) · [Parent dental ColG study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/)

## Camp roadmap calculation

Use the rounded source rates 0.050 s⁻¹ at nominal zero and 0.005 s⁻¹ for the slow phase at 3.6 pN. Their ratio is 0.10. In the one-log-slope model $k(f)/k(0)=\exp(\beta f)$, $\beta=\log(0.10)/(3.6\ {\rm pN})=-0.639607\ {\rm pN}^{-1}$. The prediction at 9.4 pN is $0.10^{9.4/3.6}=0.0024484$, or 0.0001224 s⁻¹. The reported 9.4 pN slow rate is 0.005 s⁻¹, equivalent to a ratio of 0.10 and about 40.8 times the extrapolated rate. Using opposite corners of the reported force mean ± SD ranges (3.6 ± 1.1 and 9.4 ± 1.3 pN) yields a predicted ratio of 0.0000525–0.01891. Those corners perturb force while holding the rounded rates fixed. [Camp results, Figure 4 and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4)

The zero-force rate is an aggregate bead-detachment rate. The two loaded rates are late, slow-phase estimates that may reflect single tethers. The early phase could involve multiple tethers or multistep degradation. The calculation exposes failure of that particular extrapolation for the published phase contrast. It cannot rank intrinsic initial cleavage models or distinguish a molecular plateau from an observation-phase transition. Two calibration loads leave an unconstrained extra saturation scale underidentified. [Camp discussion of phase interpretation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4)

## Conditional transfer analysis

For a dimensionless contrast $r$ in a source observable, assume $R=r^\alpha$. The three values of $\alpha$ preserve a tenth, half, or all of the log contrast. They are sensitivity settings with no empirically fitted scale. Under sign-only transfer, a protective source conditions $R$ to the interval $(0,1)$, and an accelerating source conditions it to $R>1$. Either interval crosses one boundary of the protocol's 0.80–1.25 band. With no transfer, all positive $R$ remain admissible. The separate null scenario fixes $R=1$ by assumption. The continuous band boundary for each point contrast is $\alpha=\log(b)/|\log(r)|$, where $b$ is the upper fold margin. The scenario CSV records this threshold for the protocol's 1.10, 1.25 and 1.50 fold margins. [Study protocol](../../study-protocol-v1.0.0.md)

| Source contrast and observation model | Proxy ratio | Target ratio if 10% of log contrast transfers | Target ratio if all transfers |
| --- | ---: | ---: | ---: |
| Camp 3.6 pN slow phase / nominal-zero aggregate | 0.100 | 0.794 | 0.100 |
| Camp 3.6 pN fast phase / nominal-zero aggregate | 0.560 | 0.944 | 0.560 |
| Adhikari 5.2 / 0.25 pN at 240 s, cumulative bead-loss hazard | 0.588 | 0.948 | 0.588 |
| Adhikari same conditions and time, fraction of beads lost | 0.814 | 0.980 | 0.814 |
| Flynn low load / slack, background-corrected radial erosion rate | 0.249 | 0.870 | 0.249 |
| Mansoor static heel point / slack, force-model degradation rate | 0.374 | 0.906 | 0.374 |
| Deng 600 kPa / unloaded, linear loss of modulus at 60 min | 2.480 | 1.095 | 2.480 |
| Deng same conditions and time, logarithmic loss of modulus | 4.172 | 1.154 | 4.172 |

The Camp phase choice can move the attenuated point contrast across 0.80. At 240 s the Adhikari bead-loss definitions put the unchanged point contrast on opposite sides of 0.80. These same-time comparisons use $H=-\log S$ or $L=1-S$ and are observable-level contrasts at calibration loads. They are sensitive to time, and their values do not identify $t=0$ slopes. The 120 s alternatives are supplied in the CSV. A matching no-enzyme blank exists at 0.25 pN, with none verified at 5.2 pN. The diagnostic uses the displayed normalized bead survival. [Camp Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4) · [Adhikari Figure 2b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2)

Flynn uses the no-enzyme radial change rate less the enzyme-exposed radial change rate. The background is common to the ratio. Published mean ± SD corners give a proxy sensitivity envelope of 0.112–0.641. Mansoor uses source-fitted force-proxy rates under static 0%, 100% and 150% of specimen-specific heel-point strain. The central 150%-versus-slack ratio rises to 0.540 from 0.374 at the heel point. This reverses the slope above the heel point in the source means. Deng uses $1-M_t/M_0$ or $-\log(M_t/M_0)$ for endpoint modulus loss. Both Deng point contrasts favor acceleration under full transfer. Both become within-band points under strong attenuation. [Flynn Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3773243/) · [Mansoor Figure 5](https://doi.org/10.1016/j.actbio.2026.01.056) · [Deng Figure 4c](https://pmc.ncbi.nlm.nih.gov/articles/PMC11584708/#Fig4)

The CSV envelopes are descriptive sensitivity ranges. For Adhikari they combine available plotted counting bounds and the repeat-reading envelope. For Mansoor they use the reported bounds on separate source-fitted rates and the reading envelope. Deng's whisker type is unknown. Intervals from distinct groups are combined by endpoint corners. The source-fitted Camp rates give no interval here. Source scatter, digitization and the unknown dependence across group estimates prevent interpreting these corner ranges as joint confidence intervals. They also omit uncertainty about transfer. A scenario point inside the protocol band does not establish equivalence in native PDL.

Full transfer of the scleral erosion and lung modulus-loss proxies produces opposite target directions. With ten percent transfer their point ratios fall inside the equivalence band. A single common direction across all proxy point contrasts is incompatible with their opposing signs. Both the sign and shape of the native-PDL rate law remain unidentified.

## Reproduce

Use the evidence-release directory as input. The script writes the roadmap diagnostic, source proxy contrasts and target scenarios as CSVs. IDs, units and source provenance are explicit. M and D identify source-reported and digitized values respectively. E identifies off-target inputs in the sensitivity scenario and A identifies the assumed mapping.

```sh
python transfer.py --data-dir ../../evidence/v1.0.0 --output-dir .
```
