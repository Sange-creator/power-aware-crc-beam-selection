# Outline: the evaluation (negative-result) paper

**2026-12-23, outline v1.** Replaces the direction of `paper/bm/DRAFT.md` (do not submit). Follows the rule fixed in the E8 protocol.
**Status words:** *have* = committed result; *gap* = must be run or checked before submission.

> **STOPPED, 2026-12-23.** E9 ended with "it depends", so this message is dropped by the rule in section 4. [Review 4](../../history/BM/REVIEW4/REVIEW.md) advises returning to the project's original question. Kept for the record.

## 1. The message

> **Correction, 2026-12-23 (found while writing the E9 rules):** the message below is true for the **calibrated** list only. With a fixed list of 2 extra beams, the same network reads 10 beams at A and B and misses 0.0176 / 0.0169, where the best simple search needs 13. That is a saving of 3, not "less than 2". It still loses at E. The final wording waits for [E9](../../history/BM/E9/PROTOCOL.md); the likely message is "savings depend on the site".

> On a measured 60 GHz codebook with heavily overlapping beams, a 13-reading search with no training misses the 1 dB target in at most 1% of requests at three towers. A calibrated network saves less than 2 readings at two of them and costs 7.5 more at the third. Learned beam prediction should be judged against the best simple search, not a convenient one.

**Working title:** *How Much Does Learned Beam Prediction Save? A Measured Comparison with Well-Tuned Simple Search*

**Format:** IEEE Wireless Communications Letters or a workshop paper. One message, 3 figures, 2 tables. Not a TWC/TCCN paper with the present evidence.

**Three contributions**
1. A fair comparison rule: the learned method must beat the best of a whole family of simple searches, at the same miss rate and with every reading counted.
2. The measured result under that rule, including where the network does win.
3. A worked example of how a weak baseline creates a gain: our own.

**What we must not say**
- "Machine learning does not help beam prediction." We tested one small network, on one codebook and one dataset family.
- "Simple search always wins." At 9–12 readings the network is far better at towers A and B.
- That the interpolation search is new. It is a classical trick.
- "First to show this." See section 5.

## 2. Sections

| # | Section | Content | Evidence | Status |
|---|---|---|---|---|
| I | Introduction | Reading 64 beams is slow. Learned methods claim savings. Savings over what? | – | write |
| II | Setup | 64 beams from 16 elements, 1 dB miss, all readings counted, three dev towers, splits by whole drives | E1, E8 protocols | have |
| III | Methods | Network with 8 readings plus a calibrated list; 925 simple searches (window, side, interpolation, halving) | E8 | have |
| IV-A | Main result | Table 1 and Fig. 1 | E8 | have, dev only |
| IV-B | Where the network wins | 9–12 readings: A, B yes; E no | E8 | have, dev only |
| IV-C | How a weak baseline misleads | Same network against C8, C4, C5, then the best search | E1, E4, Review 3, E8 | have |
| IV-D | Does it hold on unseen data? | Frozen 13-reading search | – | **gap G2** |
| IV-E | Does it depend on beam overlap? | 16-beam subset: network 11–14.5 readings, plain search 10 | E6 | partly, **gap G3** |
| V | Limits and advice | What to report in a learned beam paper | – | write |

**Figures**
1. Miss against readings, one panel per tower: best simple search at each count, network with fixed list, network with calibrated list. This is the whole paper in one picture.
2. Readings saved, for the same network, as the baseline gets stronger.
3. Saving against beam overlap (needs G3).

**Tables**
1. E8 main table: miss, readings, saving with interval, per tower.
2. System parameters: carrier, array, codebook, drives and samples per tower, share of weak signals.

## 3. Numbers available now

| Tower | Network: miss / readings | Best simple: miss / readings | Saving [95%] | Frozen 13-reading search: miss |
|---|---|---|---|---|
| A | 0.0131 / 11.99 | 0.0097 / 13.00 | +1.01 [0.83, 1.27] | 0.0097 |
| B | 0.0136 / 11.16 | 0.0018 / 13.00 | +1.84 [1.65, 1.97] | 0.0018 |
| E | 0.0201 / 18.48 | 0.0117 / 11.00 | −7.48 [−7.85, −6.61] | 0.0011 |

Source: `BM/E8/summary.txt`. MEASURED, development data.

## 4. Gaps, in order

| ID | Gap | Why a reviewer rejects without it | Test | What could happen |
|---|---|---|---|---|
| **G1** (rules: [E9](../../history/BM/E9/PROTOCOL.md)) | **The learned side is too weak** | "You beat one small network." This is the mirror image of our old mistake: a weak opponent, now on the other side | Dev only, protocol first. A family of learners as broad as the search family: larger networks, boosted trees, training with added noise to cover weak signals, the interpolated peak as an input, several read patterns. Same rule: best learner against best search | **It can end this paper.** If a learner saves 2 or more readings at all three towers, the message is wrong and we say so |
| **G2** | The 13-reading search was the best of 925 on the same data | Selection bias | Freeze it, then one run on unseen data. It needs no calibration, so **scenario 6 (915 samples, 12 drives) is large enough to try it**, with wide intervals. A calibrated network cannot be tested there (it needs 49 calibration sweeps, one per drive) | It may miss more than 2% |
| **G3** | One codebook | "Of course overlapping beams are easy" | Existing 51 simulated towers, labelled SIMULATED: vary the overlap. The measured 16-beam subset stays as the only measured point | It may show where networks start to win. That would be the most useful figure |
| **G4** | Prior work not settled | "Known" | Section 5 | Contribution 1 may shrink |
| **G5** | Noise in the 1 dB target | Some misses are measurement noise | Report 2 and 3 dB, and floor-subtracted results, for the E8 methods | Ranking may change |

**Order:** G4 and G1 first, since either can stop the paper. Then G3 and G5. G2 last, because it can be done only once.

**Scenario 6 needs the owner's decision.** Its metadata was loaded in Week 1, but no beam result was ever computed (ERRATA E14).

**Stop rule.** If G1 finds a learner that saves 2 or more readings at all three towers, drop this message. If G2 misses more than 2%, report it and remove the "13 readings" recommendation.

## 5. Prior work check (2026-12-23, quick, NOT conclusive)

Four web searches and five arXiv queries. **No paper with this exact message was found, but most of the arXiv queries returned nothing, so this does not establish novelty.** Abstracts only; nothing below was read in full.

| Work | Relevance |
|---|---|
| arXiv 2602.21664 (Feb 2026) | **Closest on the search side.** Uses the power ratio of two DFT beams for super-resolution angle estimation, then adds a network. Interpolating between beams is therefore known. Must be cited |
| arXiv 2404.15326, 2310.19323 | 3GPP-style learned spatial beam prediction. Check which non-learned baselines they use |
| arXiv 2209.08198 | Learned probing beams, compared with exhaustive and other codebook searches. Reports large gains, the opposite message |
| arXiv 2111.09676 | Radar-aided prediction on DeepSense 6G; its lookup-table baseline is weaker than its networks |
| 3GPP TR 38.843, BM-Case1 | **Must read.** Which non-AI baselines does it define? If it already includes interpolation, contribution 1 shrinks |

**Still to do:** read the TR clause, read the closest paper in full, and tabulate the baselines used in 10–15 learned beam papers. That table would show whether weak baselines are common. **Until it exists, the paper must not claim that they are.**

## 6. Expected reviewer attacks

| Attack | Answer today | Good enough? |
|---|---|---|
| Your network is weak | Shifted read patterns were tried; same conclusion | **No, G1** |
| You picked the best search after looking | Yes, on purpose, to favour the baseline | Yes for the comparison; no for the recommendation, G2 |
| Only one dataset family | True | Partly, stated as a limit |
| Overlap makes this obvious | The 16-beam subset gave no saving either | Partly, G3 |
| Where is the contribution? | The comparison rule and the measured evidence | Fair for a letter, thin for a journal |
| Calibration was not needed | Fixed lists are shown next to calibrated ones | Yes |

## 7. What is reused and what is dropped

- **Reused:** E8 (core), E6 16-beam test, E1 and E4 as the weak-baseline example, Week 12 (first time a simple search won).
- **Dropped from the main text:** borrowed calibration, Mondrian calibration, censored reports, per-draw risk. They are sound, but they belong to a different question.
- **College Ave:** may appear only as post hoc, descriptive numbers. It cannot confirm anything new.
