# Outline: the unseen-city paper (version 1, 2026-12-27)

Status words: **have** = committed result; **gap** = must be run, proved or read first. Everything marked have is SIMULATED unless it says measured.

## 1. Message
> A network trained in many cities can search for a beam in a city it has never seen, choosing each reading from the ones before it. The network carries over; its stopping threshold does not. Nineteen local calibration users repair the threshold, so that misses stay at or below 10% on average, also with noisy readings. In four unseen simulated cities this took 37% fewer readings than the best rival without a network.

**Title:** *Power-Aware Conformal Risk Control Under Deployment Shift* (the owner's title). It fits again: the shift is the new city, and G32 shows what breaks. Suggested subtitle: *Learned Beam Search in Unseen Cities*.

**Venue:** IEEE TWC or TCCN once the measured gap is closed. **Not ICML in this form:** a transformer that learns to query and to stop across tasks is published (ICPE, ICLR 2026), and calibrating a whole stopping policy is known (section 3). The application and the evidence are the contribution.

**Separate from the OJ-COMS paper** (measured, position lookup, one length per site). No shared results; each must cite the other.

## 2. Claims

| # | Claim | Evidence | Weakest point | Status |
|---|---|---|---|---|
| C1 | In four unseen cities the frozen network needs 37% fewer readings than the best rival at 1 dB, 4 per round [26, 47]; 46% at 0.5 dB; 18% without noise | [G31](../../Paper2/G31/REPORT.md), protocol and hashes first | Simulated; cities opened by older methods; runs differ (45, 27, 39%); at 1 dB two thirds of the readings are fallback, so the total depends on its price (41% less in the search part alone) | have |
| C2 | A copied threshold misses up to 18.5% at a tower; 19 local users bring the mean to at most 10% | [G32](../../Paper2/G32/REPORT.md), G31 | Exploratory | have, repeat by protocol |
| C3 | The guarantee holds for a non-monotone, noisy search whose served beam may change, with a noisy fallback | [SAFE_STOP](../../Paper2/G28/SAFE_STOP.md), [G29](../../Paper2/G29/REPORT.md) | Small step beyond known results; average only; known noise size | have, short proof to write |
| C4 | Training with noise is what makes it work at 1 dB (469 to about 49 readings on development cities, 1 per round) | [G30](../../Paper2/G30/REPORT.md) | v3 also got the noise level and a served-beam output; not separated | **gap: ablation** |
| C5 | It works on measured data | [G33](../../Paper2/G33/REPORT.md), MEASURED, exploratory | Works (misses near 10%, 42% fewer readings than the best list) but only ties with BeamCount-64 | **closed, negative for the network** |

## 3. What is new, after reading
| Paper | What it already has | What it lacks for our question |
|---|---|---|
| ICPE, Russo et al., ICLR 2026 (2506.01876) | Transformer trained over tasks that picks queries, stops and answers in context, fixed confidence | No beams; the error level is met through training or a test over tasks, not by calibration at the new site |
| Zhang, Yu, Zhu, Evans, SPAWC 2025 | Causal transformer choosing beams from past pilots, 25 mixed channel settings | Fixed number of rounds; statistical channels, test drawn from the same mixture; no guarantee |
| BeamCast, 2612.31604 (ICC 2027 submission) | **28 GHz DeepMIMO, 13 training and 3 unseen test cities** | Tracks moving users, noise-free; no stop per user and no miss guarantee |
| MiCP, 2604.01413 | Conformal thresholds for stopping after several turns, error budget split over turns | Language models; 300 calibration cases |
| BCEA, 2606.16667 | **States our principle: calibrate the scores of the whole acquisition policy**, sequential stopping allowed | Controls errors among accepted answers and may abstain; needs hundreds of cases |
| Early classification, 2402.00857 | Calibrated stopping time with learn-then-test | Same: high-confidence statement; the data do not depend on choices |
| SpikeCP, 2305.11322 | Stop when the conformal set is small, Bonferroni over checkpoints | Passive input stream |
| Chiu, Ronquillo, Javidi, 1812.07722 | Bayesian adaptive beam search with variable stopping | Error control needs a correct single-path channel model |
| Deng et al., 2611.07306 | In-context beam sets from 19 local samples | One pass over a set fixed beforehand; new access point in one simulated area |
| SCAN-BEST, 2503.13801 | Conformal beam set holding a near-best beam | Set fixed beforehand |

**We must not claim:** first conformal stopping rule, first in-context search, first beam model for unseen cities, a new conformal principle.

**We may claim, as far as we have read:** a learned beam search that adapts to its readings, combined with a miss-rate guarantee calibrated at the new site from 19 users, tested on whole unseen cities with noisy readings. Write "we are not aware of", not "first".

**Why a guarantee on average?** The high-confidence kind used by BCEA and 2402.00857 cannot be given with 19 users: even with no failure among 19, 0.9^19 = 0.135 is above 0.10, so 90% confidence in a 10% miss rate needs at least 22 users with no failure. Say this openly; it answers a sure referee question.

## 4. Sections
1. **Introduction.** New site, costly sweeps, what carries over and what does not (one figure: misses per Nepal tower, copied against local threshold).
2. **Related work.** Learned active search; conformal beams; calibrated stopping. Table above.
3. **Problem.** 256 beams, 1 dB target, readings and rounds, noise model, what the site supplies (0 to 25 local sweeps, 19 calibration sweeps).
4. **Search network.** Inputs, training on towers of other cities, noise, served beam, stop output.
5. **Guarantee.** Theorem: early error at most q/(n+1), fallback error at most d; random rank. Shortlist fallback as a lemma. Limits stated next to the theorem.
6. **Setup.** Cities, splits, protocol dates, BeamCount and older rivals.
7. **Results in unseen cities.** Main table, all three runs, readings against rounds, 25/6/0 local sweeps.
8. **What breaks under shift.** C2, wrong noise size, wrong positions.
9. **Measured sites.** Gap 1.
10. **Limits.**

Figures: (1) copied against local threshold per tower; (2) one search step by step; (3) readings against rounds at three noise levels; (4) saving per tower, 18 towers; (5) measured sites.

## 5. Gaps, in this order

| # | Gap | How | Stop rule | Needs |
|---|---|---|---|---|
| 1 | **Measured data.** Our network is for 64 antennas and 256 beams; DeepSense has 16 elements and 64 beams (both 4 times oversampled) | Train the same network on the training cities with a simulated 16-antenna, 64-beam array; freeze; run it on the used DeepSense sites with 25 + 19 local sweeps against Lookup, BeamCount and the fixed search | Protocol first. If it does not beat the best rival at most sites, the paper says so and claims simulation only | About 3 trainings; no download. Sites are all used, so **exploratory** |
| 2 | Ablations: no noise in training, no noise level, strongest reading served, blind to readings, one length for all | Development cities, one training each | Drop C4 if noise training is not the main cause | about 2 hours |
| 3 | Wrong noise size (told 0.5, true 1 dB), noise in local and calibration sweeps, outliers | Stored models, development cities | If misses pass 12% under mild error, state it in the abstract | under 1 hour |
| 4 | An established active-search rival: posterior matching adapted to a fixed beam list, or the fixed-round transformer of Zhang et al. | Development cities, tuned on training cities | If within 10%, C1 must be reworded | half a day |
| 5 | Time instead of readings: sweep cost, delay per round, setup cost of 44 sweeps | From stored traces | none | short |
| 6 | Fresh confirmation in a locked city | Only after 1 to 4, one run, by protocol | One run | **owner's approval** |
| 7 | Reading left: the parts of SCAN-BEST v5, 1812.07722, 2302.08969 and SpikeCP not seen in full; a second search | | | short |

**Gap 1 result (2026-12-27): negative.** The network saves 0.1% to 4.0% over BeamCount-64 at the six measured sites; 10% was needed. The second half of the rule below applies.

**Decision rule for the venue.** Gap 1 positive: TWC or TCCN. Gap 1 negative: a simulation paper with an honest measured section, aimed at IEEE OJ-COMS, IEEE Access or a conference (ICC, Globecom).
