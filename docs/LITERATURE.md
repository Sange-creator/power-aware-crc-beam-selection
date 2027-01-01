# Related work

Working notes for the related-work section. "Read" says how deeply each item was checked: **full** (paper read), **abstract** (abstract or summary only), **memory** (known but not re-checked). Verify anything not marked full before citing details.

## Closest work: conformal beam selection

| Paper | What it does | Shift | Data | Read |
|---|---|---|---|---|
| SCAN-BEST, Weicao Deng, Binpu Shi, Min Li, Osvaldo Simeone, IEEE TCCN 2026 (doi 10.1109/TCCN.2026.3657091), arXiv 2503.13801 | Sub-6 GHz estimate to near-field beam set; CRC threshold on an uncertainty-adjusted score so the set holds an ε-suboptimal beam (rate ratio ≥ 1−ε) w.p. ≥ 1−α; then in-band training | Weighted CRC (Tibshirani 2019), likelihood ratio from a calibration-vs-test classifier on unlabelled inputs, threshold at α − ω′; assumes P(label given input) unchanged | Simulated only: one indoor room 13.2×26.5 m, Remcom ray tracing, 73 GHz, 256 antennas; shift = LoS proportion changed within the same room (not a new site) | full TeX source v5 (2026-12-19) |
| Few-Shot Beam Selection via ICL and Conformal Prediction, arXiv 2611.07306 (ISIT 2026 workshop) | In-context transformer adapts from 19 samples, no fine-tuning; cross-validation conformal sets | New site via few-shot | Simulated, QuaDRiGa, 28 GHz, 128 beams | abstract + HTML body |
| Post-Hoc Conformal Prediction for Reliable Wireless Communications, Su, Zhu, Simeone, Fischione, arXiv 2609.26625 | Fix set size, estimate miscoverage after the fact (BCP, ST-BCP, δ-PAC) | Not discussed | Simulated, DeepMIMO | HTML body, partly truncated |
| Meta-learned context-dependent conformal prediction (ML-WCP), Yoo, Park, Popovski, Kang, Simeone, arXiv 2501.14566 | Meta-learns covariate likelihood ratios from context; zero-shot weighted CP | Yes, main topic | Mostly simulated; one real 5G traffic set | HTML body |
| Transition-aware conformal prediction for GPS-aided UAV beam tracking (SCP-ETP) | Sequential conformal sets; coverage 0.945, set size 3.61 | — | DeepSense scenario 23 (UAV) | search summary only; arXiv ID not found |

## Online, few-shot and hierarchical conformal (added 2026-12-19, P0)

| Paper | What it does | Shift / setting | Data | Read |
|---|---|---|---|---|
| OCPQ: Skalse, Pona, Simeone, Paoletti, "Online Conformal Prediction Beyond Feedback," arXiv 2608.07139 (2026) | Each round: output a set **or** query the label, not both; partial-monitoring reduction; coverage ≥ β − O(T^-1/3) with an expected T^-1/3 query fraction | Online, non-i.i.d. streams | General (not beams) | full HTML read 2026-12-19 (some appendices via summary); overlaps D3, see `P0/REPORT.md` |
| GHCP: Mallick, Tchetgen Tchetgen, Dobriban, Lee, "Generalized Hierarchical Conformal Prediction," arXiv 2608.15500 (2026) | Hierarchical conformal for an unseen group that already has a few observations; random "donated" reference group size restores symmetry; beats HCP and within-group split CP at small n | New group with few samples (our new-site setting) | Simulation (K=20) and ACS PUMS income | full HTML read 2026-12-19 (Alg. details, App. B/C via summary); overlaps D2; **letter baseline**, see `P0/REPORT.md` |
| Ge, Bastani, Bastani, "Stochastic Online Conformal Prediction with Semi-Bandit Feedback," ICML 2025, PMLR 267:18954–18965 (arXiv 2405.13268) | Label seen only if inside the set; sublinear regret vs optimal conformal predictor | Online | Retrieval, images, auctions | arXiv API abstract |
| Yang, Kim, Park, "Online Conformal Prediction with Adversarial Semi-bandit Feedback via Regret Minimization," arXiv 2604.17984 (ICLR 2026) | Adversarial semi-bandit online CP (EXP3.P-based) | Online, adaptive adversary | General | arXiv API abstract |

## Transfer and generalization of beam prediction

| Paper | What it does | Data | Read |
|---|---|---|---|
| Morais and Alkhateeb, ICC 2023, arXiv 2205.09054 | Real GPS beam prediction baselines (kNN, lookup, NN) | DeepSense 1–9 | README + abstract |
| Tosi et al., arXiv 2503.14287 | Fine-tune a reference-gNB model with 5% of target data; ~80% top-1 | Wireless InSite, 27 gNBs Frankfurt, 27 Seoul | HTML body, partly summary |
| WAIR-D, arXiv 2212.02159 | Dataset; also pretrain on 1,000 maps and fine-tune at new environment for spatial beam prediction | PyLayers on OSM, 10,000 environments | **full** |
| Beam index map prediction in unseen environments from geospatial data, arXiv 2510.17738 | CNN predicts beam maps from BS position and geospatial data | — | search summary only |
| Wireless dataset similarity, arXiv 2601.01023 | Predicting cross-dataset transferability | — | memory (cited in Week1 report) |
| TUNE (Gu et al.) | Transfer for beam selection in unseen environments | — | memory |

## Simulation practice

| Source | How simulations were built | Read |
|---|---|---|
| DeepMIMO, arXiv 1902.06435 | Wireless InSite on fixed scenes; reproducible from scenario + parameters | search summary |
| ViWi, arXiv 1911.06257 | 3D modelling tool scenes imported into Wireless InSite; images + channels | search summary |
| Sionna RT, arXiv 2303.11103 | Differentiable ray tracing; Blender-OSM add-on for scenes | search summary |
| Multi-city Sionna pipeline, arXiv 2501.06945 | Blender Python API with OSM, building footprints, terrain | search summary |
| 3GPP TR 38.843 (Rel-18 AI/ML air interface) | Beam management evaluated mainly with TR 38.901 statistical models; map-based hybrid option proposed; generalization results in clause 6.3.2.4 | drafts only |

## Conformal methods under shift (ML side)

| Paper | Relevance | Read |
|---|---|---|
| Tibshirani et al., Conformal prediction under covariate shift, arXiv 1904.06019 | Likelihood-ratio weighting; fails when overlap is poor | search summary |
| Cross-validation conformal risk control, arXiv 2401.11974 | Efficient with scarce data; no shift | search summary |
| Conformal risk control (Angelopoulos et al.) | Base method for monotone losses | memory |
| Robust conformal under f-divergence shift (Cauchois et al.) | Guarantee within a shift ball | memory |
| Jackknife+ (Barber et al.) | Reuse data for fitting and calibration | memory |
| Adaptive conformal inference (Gibbs and Candès) | Online drift | memory |
| Wang and Qiao, arXiv 2502.17744 | Weighted conformal with source and target samples | search summary |

## How we differ (current claim, not yet proven)

1. Real measured multi-site test (DeepSense), where closest work is simulated.
2. Measured evidence that a transferred conformal cutoff breaks under site shift (Week 4).
3. Splitting a few target sweeps between adapting the ranker and calibrating the list.
4. Map input pretrained on many simulated sites, tested on real sites.
5. Measured evidence (Week 7) that feature-weighted calibration, the shift fix used by SCAN-BEST-type methods, does not restore the guarantee across real sites; difficulty-aware lists with target-only calibration do.

## Paper 2 (G0-a, 2026-12-20): D4 and few-shot conformal beams
- **Deng, Li, Xu, Li (arXiv 2611.07306, ISIT 2026 workshop).** Few-shot beam selection: in-context learning plus leave-one-out conformal sets from 19 support samples in a new environment; 128-beam DFT; QuaDRiGa 28 GHz (simulated). **Closest to Paper 2's C2.** Differences: no power-aware (1 dB) target, no search/readings cost, no lower bound, no measured data or site-shift failure analysis. Must be a baseline.
- **Sun & Zhou (arXiv 2601.16799).** Noisy-20-questions adaptive beam alignment with trained questioner; no guarantee, no bound.
- **Tsiligkaridis, Sadler, Hero (IEEE T-IT 2014, arXiv 1306.1922).** Noisy 20 questions: entropy reduction ≤ capacity per query; tool for a D4 proof, but bounds entropy/MSE, not miss probability, no beamwidth term.
- Seen, to read: Chiu–Ronquillo–Javidi (JSAC 2019) hierarchical posterior matching; Hussain & Michelusi beam-alignment latency bounds; large-deviation hierarchical-search miss bounds (arXiv 1611.04212).

## Evaluation paper: simple search vs learned prediction (2026-12-23, abstracts only)
- arXiv 2602.21664: power ratio of two DFT beams for super-resolution alignment, plus a GRU. Closest to our interpolation search; must cite.
- arXiv 2404.15326, 2310.19323: 3GPP-style learned spatial beam prediction; non-learned baselines still to be checked.
- arXiv 2209.08198: learned probing beams, large reported gains over codebook search.
- To read: 3GPP TR 38.843 non-AI baselines for BM-Case1. Search was quick and does not establish novelty (paper/eval/OUTLINE.md, section 5).

## Label reliability and limits (E11, 2026-12-23; quick search, not a full review)
- Morais et al., arXiv 2205.09054 (read as HTML): per-scenario top-1 27.8–55.6%; names label noise and near-equal beams as causes, leaves analysis to later work, gives no ceiling.
- arXiv 2202.00395 (ICLR 2023), 2505.20761: Bayes error from soft or repeated labels. The method family we use.
- arXiv 2405.02140 (NeurIPS 2024), 2610.08785: entropy lower bounds on conformal set size. Ours uses pair agreement instead, which repeated sweeps estimate directly.
- arXiv 2308.06868: wrong top-1 guesses usually land on neighbouring beams.
- Vuckovic, Hosseini, Rahnavard, MILCOM 2024 (text searched for limit, noise, label and similar-beam terms): **already argues that several beams perform alike and proposes power-based metrics.** So "judge by power" is not our idea. We found no measured ceiling or repeated-sweep test in it.
- arXiv 2601.01033 (read in full by a helper agent): scenario 33 top-1 is 0.23-0.31 for camera, lidar, radar and GPS and 0.60 when mmWave power is used; one sweep's argmax is the truth and label noise is not discussed.
- Hashir, Memoona, Kim, IEEE Access 2025 (10.1109/ACCESS.2025.3626953): 82.6-90.3% top-1 with 64 beams on scenarios 1-9; stated input is GPS plus all beam powers. See BM/E15.
- Stopping rules and best-beam identification under noise: arXiv 2209.02896, 1812.07722, 1807.05660, 2301.03456 (search summaries only). Reason the method in E14 was not pursued.
- **AL-Fadhli, AL-Fadhli, Jurn, manuscript in preparation; code github.com/ROBIN-SENPAI/mmwave-conformal-beam-sets (2026-12-15):** 64-beam DeepSense sets with miss = no beam within 1 dB, LAC/APS/RAPS/top-K, plus closed-loop tracking, scenarios 8, 9, 23, 31-34. **Closest work to this project's original question.** README read only.
- Cover and Hart, IEEE Trans. Inf. Theory 1967: nearest-neighbour bound; the source of the top-1 ceiling.
- Shafiei et al. 2612.30613 (first 40% read, rest summarised): within-epsilon guarantee, greedy cover, simulated data; no size floor for named-beam sets found.
- **Sason and Verdú, IEEE Trans. Inf. Theory 2018 (arXiv 1701.01974), Theorem 10, read in part:** list-decoding bound with Rényi entropy for a FIXED list size. At order 2 it implies our floor for fixed lists (our derivation). No average-length version found in the parts read. **Credit it.**
- Correia et al., NeurIPS 2024 (arXiv 2405.02140), read in part: eq. (8), rearranged, is the entropy floor used in E16b (for many calibration samples). Nothing based on pairs of labels found.
- SCAN-BEST v1 read mostly verbatim (end summarised): loss is "no beam within a spectral-efficiency ratio 1-eps"; ray-traced data; no size floor, no comparison with exact-best sets. The published version was not read.

## Unseen-city beam prediction (2026-12-23, for G4; read in part through a web reader)

- **arXiv 2612.31604 (BeamCast):** DeepMIMO v4, 19 cities split by city, predicts from held beam powers and motion. No map, no lookup baseline, no miss guarantee.
- **arXiv 2510.17738 (Jaensch et al.):** image network from a height map to a beam index, Berlin only, no new-city test and no local sweeps. Our U-Net candidate follows its style.
- **arXiv 2612.02118:** radio map from terrain, corrected in context with 8 to 128 local measurements. Path gain, not beams. Source of the idea to feed local sweeps as input.
- **arXiv 2602.09685:** 16 coarse powers to fine beams, tested across cities. No map or local sweeps.
- Not found: building map + few local sweeps + unseen city + miss-rate control + strong local baselines. Quick search, not a full review.

2026-12-23 audit, methods excerpts checked (partial): [SCAN-BEST](https://arxiv.org/abs/2503.13801), [ICL+CVCP](https://arxiv.org/abs/2611.07306), [position-aided prediction](https://arxiv.org/abs/2205.09054). Split and evaluation comparison in [review](../history/review/REPORT.md).

## For the journal outline (2026-12-24, search summaries only, to be read in full)
- **Va, Choi, Shimizu, Bansal, Heath, IEEE Trans. Veh. Technol. 67(5), 2018 (arXiv 1705.05942):** position-indexed fingerprint database gives candidate beam pairs, chosen with a power-loss probability; ray-traced channels. **Close to our Lookup; must be credited and used as a rival.**
- arXiv 2504.09310: review of conformal calibration in wireless systems before, during and after deployment, with a beam-set example.


## 2026-12-24 · Measured letter

See [WCL novelty review](../paper/wcl/NOVELTY.md) for source links and overlap, especially existing 1 dB conformal beam sets.

## Noisy beam search with a stopping guarantee (2026-12-26, for G28 to G30; search results and abstracts only, NOT read in full)
- Two-stage and elimination search over beams under noise is known: Explore and Eliminate (arXiv 1812.00508), Successive Subtree Elimination, UB3 (arXiv 2301.03456). Our shortlist fallback is a tool in this family, not a novelty claim.
- SCAN-BEST (arXiv 2503.13801) is the closest work with a conformal guarantee for beams.
- "Look Again Before You Abstain" (arXiv 2606.16667): repeated looks before abstaining; must be read before any claim about calibrated stopping.
- Not found: calibrated early stopping of a learned beam search with noisy readings at an unseen site. Quick search only; a full reading is needed before the paper says so.

## Reading for the unseen-city paper (2026-12-27); supersedes the 2026-12-26 search note
Depth: **main text** = text of the paper without appendix, read by the assistant; *part* = cut off or partly summarised; *agent* = read by a helper that reported back.
- **ICPE (2506.01876, ICLR 2026), part (methods and first experiments):** transformer trained over tasks picks queries, stops and answers in context; fixed confidence through a learned stop action, formal control by a sequential test over tasks (appendix, not read). Limits our machine-learning novelty.
- **BCEA, "Look Again Before You Abstain" (2606.16667 v5), most of the main text:** calibrate the scores of the whole acquisition policy, sequential stopping included; selective risk with high confidence, hundreds of cases. **States our calibration principle. Credit it.**
- **MiCP (2604.01413), main text up to the experiments:** conformal stopping over several turns with an error budget per turn.
- **Early classification (2402.00857), introduction and marginal method:** learn-then-test stopping time; passive data stream. With 19 users this kind of high-confidence statement is impossible at 10% (0.9^19 = 0.135).
- **BeamCast (2612.31604), main text except the end:** 28 GHz DeepMIMO, 13 training, 3 validation, 3 unseen test cities; tracking; noise-free; no guarantee. We are not first with unseen cities.
- **Zhang, Yu, Zhu, Evans, SPAWC 2025, main text:** transformer active sensing, fixed rounds, K = 25 statistical channel settings, tested on the same mixture; no stop, no guarantee.
- **SpikeCP (2305.11322), agent, part:** stop when the conformal set is small, Bonferroni over checkpoints; passive input.
- **Chiu et al. (1812.07722), agent, part:** posterior matching with variable stopping; needs a single-path model. **Tandler et al. (2302.08969), agent, part:** reinforcement learning, fixed horizon. **Khalili et al. (2102.10229), agent, full:** fixed number of slots.
- **Deng et al. (2611.07306), agent, full text without proof or figures:** 19 support samples, one pass over a set fixed beforehand; new access point positions in one 100 m area. The helper doubts the stated 1 - alpha level (leave-one-out sets usually give 1 - 2 alpha); not checked.
- **Jaensch et al. (2510.17738), agent, full:** 609 areas inside Berlin; the authors say that several cities are left for later.
- Abstract only: 2611.16148 (calibrated early termination in vector search), 2610.40421 (adaptive wafer inspection with a conformal stop), 2607.00860, 2603.17622, 2602.18151.
- **Not found:** a learned search that adapts to its readings, with a miss-rate guarantee calibrated at the new site, tested on unseen cities with noisy readings. Two rounds of searching, not a systematic review.

## Found in the strict review, 2026-12-27 (search summaries only, not read)
- **Best Arm Identification Based Beam Acquisition, arXiv 2307.05023:** beam choice as best-arm identification with a fixed budget (corrected 2026-12-29, E38); picks a beam group, then the best beam; noise depends on the mean power. **Published rival to run or discuss.** It also bears on our shortlist fallback.
- **Learned Beam Refinement for Full-Duplex Systems, arXiv 2612.12723:** transformer neural process with calibrated early stopping for sequential probing. **Read before claiming anything about learned stopping.**
- **Selective Conformal Risk Control** (ResearchGate 398721023) and conformal abstention papers: to check against the calibrated fallback of STRESS_G30.

## Novelty check for the search method (2026-12-27)
Six search rounds plus reading; not a systematic review. *Helper* = read by a web reader that reported back.
- **2610.40421, Dekhovich, Smith, Soloviev (wafer inspection), method section read:** learned next patch plus conformal stop per wafer, calibrated along the policy's path with 2,281 samples; the authors state that the refined thresholds no longer give an exact finite-sample guarantee. Closest in structure. Credit it.
- **2612.12723, Ge and Roberts (learned beam refinement), helper, full HTML:** next beam from a transformer neural process, stop per user pair from a miss chance corrected by a small network; no guarantee, same site, readings without noise. Measured self-interference, simulated user links.
- **2603.24024, Orimogunje et al., helper, HTML:** number of probes set before probing from the entropy of a sensing prior; temperature scaling; DeepSense 42 and 44 to 43; no guarantee.
- **2601.16799, Sun and Lin Zhou (noisy twenty questions), helper, part:** adaptive queries, stop on the belief; assumes the noise model; simulated.
- **2611.01107, Saeed and Khokhar (digital twin), helper, part:** fixed beam subset per region; simulated only.
- **2611.20665, SiGMA, helper, extracted summary:** trained on a twin of DeepSense scenario 3, tested on its measured data; fixed scan. So training in simulation and testing on DeepSense is not new.
- **2210.12625 and 2307.05023 (best-arm beam search), 2210.12625 algorithm read in the PDF text and run as a rival in G35; 2307.05023 through a helper:** 2PHT&S stops at a set confidence under an assumed reading model, no site knowledge. The other uses a fixed plan with many beams at once.
- **2512.00036 (Shiroya et al., refined Bayesian optimisation), read through a helper, HTML except figure values:** Gaussian process with expected improvement, zero prior mean, 15 random + 50 chosen + 15 refining probes of 684 pairs, measured 60 GHz indoor, fixed budget, no guarantee, no prior from other sites. **Not the rule of our GP-UCB rival** (0912.3995 with batches of 1206.6402). Its pick rule was run as GP-EI in [G39](../Paper2/G39/REPORT.md) with the help our searches get, and is our strongest rival; its full procedure was not run.
- **Not found:** a beam search trained only in other, simulated places, with a per-user stop calibrated by a few users of the new site and a miss guarantee, tested on measured sites.
