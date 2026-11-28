# Task 2 search log

**Executed November 28, 2026 (EST).** This targeted recheck covered indexed and public web results. It found no eligible public dataset for either target comparison. Both dental parent-enzyme papers identified by the focused PubMed and Europe PMC searches were read in full. Their comparators and endpoints leave both target questions open.

## Eligibility

- **Cleavage.** Native human or animal PDL. Exposure to the parent recombinant *Clostridium histolyticum* ColG construct reported by Tohar et al. Sustained stretch versus a relaxed comparator during exposure, with time-resolved cleavage or an independently calibrated cleavage readout. Record whether matched local exposure and accessible substrate are known. Parent enzyme identity alone qualifies a report for closer reading. [Tohar et al., §§2.1–2.5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/)
- **Socket.** Partial attachment loss followed by brief reverse movement or unloading versus continued loading from a comparable event, then a common final pull with peak force recorded. Check both enzyme and no-enzyme reports. A constant positive-force hold, imposed damage without a subsequent retreat contrast, or differing pull tools alone cannot supply the target contrast.

## Queries and coverage

**PubMed E-utilities** [ESearch/ESummary](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/). Title/abstract field tags, relevance order and retrieval limit 100 per query. All returned records had their title screened, with a PubMed EFetch book-title recovery for PMID 29276892. Repeated hits were deduplicated by PMID. The seven queries returned 100 distinct PubMed records.

| ID | Exact query | Hits screened |
|---|---|---:|
| P1 | `("periodontal ligament"[Title/Abstract] OR periodontium[Title/Abstract]) AND ("collagenase G"[Title/Abstract] OR ColG[Title/Abstract] OR "clostridium histolyticum"[Title/Abstract])` | 2 |
| P2 | `"periodontal ligament"[Title/Abstract] AND collagenase[Title/Abstract] AND (strain[Title/Abstract] OR stretch*[Title/Abstract] OR tension[Title/Abstract] OR load*[Title/Abstract] OR unload*[Title/Abstract])` | 10 |
| P3 | `("tooth extraction"[Title/Abstract] OR "dental extraction"[Title/Abstract] OR exodontia[Title/Abstract]) AND (collagenase[Title/Abstract] OR ColG[Title/Abstract])` | 6 |
| P4 | `("tooth extraction"[Title/Abstract] OR "dental extraction"[Title/Abstract] OR exodontia[Title/Abstract]) AND (retreat*[Title/Abstract] OR unload*[Title/Abstract] OR "back off"[Title/Abstract] OR "force drop"[Title/Abstract] OR "load reversal"[Title/Abstract])` | 69 |
| P5 | `("tooth extraction"[Title/Abstract] OR "tooth removal"[Title/Abstract]) AND ("force hold"[Title/Abstract] OR "initial damage"[Title/Abstract] OR "loading history"[Title/Abstract] OR "axial extraction"[Title/Abstract] OR "vertical extraction"[Title/Abstract])` | 9 |
| P6 | `("tooth extraction"[Title/Abstract] OR "dental extraction"[Title/Abstract] OR exodontia[Title/Abstract]) AND (retreat[Title/Abstract] OR retreating[Title/Abstract] OR unloading[Title/Abstract] OR "back-off"[Title/Abstract] OR "force drop"[Title/Abstract] OR "partial rupture"[Title/Abstract] OR "load reversal"[Title/Abstract])` | 5 |
| P7 | `("periodontal ligament"[Title/Abstract] OR "periodontal membrane"[Title/Abstract]) AND ("bacterial collagenase"[Title/Abstract] OR "clostridial collagenase"[Title/Abstract] OR "collagenase-treated"[Title/Abstract])` | 9 |

**Europe PMC REST** [Search endpoint](https://www.ebi.ac.uk/europepmc/webservices/rest/search). Title/abstract search with JSON lite results and a 100-record page. All results were inspected. The three queries returned 28 distinct records, all MED-indexed, so there is overlap with PubMed. P4 and E3 contained many hits for endodontic retreatment, implant loading or unrelated hypofunction. P6 serves as a narrower mechanical check.

| ID | Exact query | Hits screened |
|---|---|---:|
| E1 | `TITLE_ABS:"periodontal ligament" AND (TITLE_ABS:"collagenase G" OR TITLE_ABS:ColG OR TITLE_ABS:"Clostridium histolyticum")` | 2 |
| E2 | `TITLE_ABS:"periodontal ligament" AND TITLE_ABS:collagenase AND (TITLE_ABS:stretch* OR TITLE_ABS:strain OR TITLE_ABS:tension OR TITLE_ABS:unload* OR TITLE_ABS:load*)` | 10 |
| E3 | `(TITLE_ABS:"tooth extraction" OR TITLE_ABS:"dental extraction") AND (TITLE_ABS:retreat OR TITLE_ABS:unload* OR TITLE_ABS:"force drop" OR TITLE_ABS:"force hold" OR TITLE_ABS:"load reversal" OR TITLE_ABS:"initial damage")` | 17 |

**Firecrawl web index.** Eight ranked results requested per query and all returned titles and snippets screened. Six searches returned eight links each, for 48 links across queries and 47 distinct URLs. Two successful searches returned no web links. Ranking and index coverage limit their interpretation.

| ID | Exact query | Links screened |
|---|---|---:|
| W1 | `"periodontal ligament" "collagenase G" strain tension cleavage` | 8 |
| W2 | `"periodontal ligament" collagenase strain during digestion load cleavage` | 8 |
| W3 | `"tooth extraction" "retreat" "collagenase" force unloading` | 0 |
| W4 | `periodontal ligament tooth extraction unloading retreat force drop actuator matched pull` | 8 |
| W5 | `"periodontal ligament" "ColG" "collagenase" stretch native` | 8 |
| W6 | `"In Vitro Effects of Collagenase on Biomechanical Properties and Morphological Features of the Rat Molar Periodontal Ligament" Kawada Komatsu` | 8 |
| W7 | `"Tooth Extraction" "force hold" "load reversal" periodontal actuator` | 0 |
| W8 | `"tooth extraction" "force drop" periodontal unloading experiment biomechanics` | 8 |

**Firecrawl paper index.** A supplementary ranked search requested 12 papers using `native periodontal ligament strained during exposure to recombinant Clostridium histolyticum collagenase G Tohar excised porcine human cleavage controlled strain`. It returned 12 papers, including the two dental studies, rat PDL pretreatment and non-PDL collagen studies already identified. It supplied no additional eligible primary dataset.

The indexed searches completed successfully. A direct Europe PMC full-text XML request for Gadzella et al. timed out. The same article was retrieved in full via PMC HTML. Several direct PubMed article-page requests prompted a cookie check, and the corresponding abstracts were recovered via NCBI EFetch XML. The retrieval log records those attempts separately from the screening results.

## Primary near matches

| Record and evidence checked | What it measured | Eligibility gap |
|---|---|---|
| Tohar et al. 2022, full text §§2.1–2.5 and Fig. 4 | Parent truncated recombinant ColG versus vehicle in contralateral split porcine premolar roots. Extraction force and displacement were recorded after 16 h exposure. | The required cleavage comparison needs measured loading during exposure and an early cleavage readout. The published force endpoint follows a single pull. [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9225053/) |
| Ansbacher et al. 2023, full text Methods and Fig. 3 | Parent ColG versus engineered variant, contralateral porcine premolar roots, force and displacement measured after exposure. Their separate type I collagen activity assay concerns residual activity after temperature pretreatment. | The dental arms compare enzyme constructs and the activity assay does not impose strain on native PDL. Neither test contains the socket controller contrast. [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10353231/) |
| Kawada and Komatsu 2000, full-text PDF Methods §§3–4 | Native rat molar PDL sections were treated with a commercial bacterial collagenase preparation, then washed before mechanical testing. Failure mechanics and collagen morphology were examined. | The Sigma type VII preparation is not established as the recombinant dental construct. Incubation did not include controlled strain arms. [Publisher article](https://doi.org/10.2330/joralbiosci1965.42.193) |
| Komatsu et al. 2007, author abstract | Native rat first-molar PDL sections were treated with bacterial collagenase before histology and stress-relaxation testing. | The abstract does not establish recombinant dental construct identity. Mechanical loading followed treatment. [PubMed](https://pubmed.ncbi.nlm.nih.gov/17266965/) |
| Human PDL-cell tension study, 2003, author abstract | Free-floating versus attached collagen gels with PDL cells. The group reported cell-mediated collagen loss and detected MMP-2 and MMP-9 in culture media. | Cultured gels and endogenous remodeling differ from native PDL cleavage under matched exogenous parent ColG exposure. [PubMed](https://pubmed.ncbi.nlm.nih.gov/12941067/) |
| Watanabe-Nakayama et al. 2016, full text Results and Methods | High-speed AFM visualized ColG-mediated degradation of rat-tail type I collagen reassembled into microribbons. A separate bulk activity assay used bovine skin type I collagen. | Non-PDL substrate and no relaxed-versus-stretched comparison. [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931465/) |
| Gadzella et al., full text Methods §§2.3.1–2.3.2 and Figs. 11–13 | Swine incisor biomechanics, force holds after a ramp and experiments with PDL damage imposed by a periotome. | The load hold maintains the specified positive force. The protocol lacks a force-drop-triggered reversal, continued-loading comparator, and common later pull. [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11745890/) |
| Gadzella et al. 2024, author abstract | Inverse model fitted three mechanical loading schemes for vertical swine incisor extraction. | The abstract describes loading-case calibration and force-time prediction without a paired event-triggered retreat. [PubMed](https://pubmed.ncbi.nlm.nih.gov/38941913/) |
| Human orthodontic preloading, author abstracts | Weeks of orthodontic preloading versus unloaded premolars. Endpoints include retained PDL staining, extraction duration or difficulty and biomolecule outcomes. | Different intervention and timescale. Neither report tests an acute retreat after a cut with a standardized later force peak. [Preapplication study](https://pubmed.ncbi.nlm.nih.gov/32005470/) · [Preloading and PDL biomarkers](https://pubmed.ncbi.nlm.nih.gov/32475846/) |
| Dietrich et al. 2020, author abstract | Instrumented vertical force in 59 routine human root extractions. | Clinical peak-force benchmark without matched retreat and continue arms. [PubMed](https://pubmed.ncbi.nlm.nih.gov/32279853/) |

A patent located on the web describes collagenase exposure followed by extraction along the tooth axis. Its claim set supplies adjacent method context and no eligible matched comparison. [US10016492B2, claims](https://patents.google.com/patent/US10016492B2/en#claims)

**Coverage limit and effect on Task 3.** Indexing depends on terminology, metadata and public availability. This recheck does not establish that an unindexed, unpublished or differently described study is absent. Compound definitions and matched endpoints must be verified if a new candidate appears. Existing proxy and benchmark records retain their prespecified roles. The target native PDL rate ratio and the empirical retreat effect both remain unidentified in the public inputs retrieved here.
