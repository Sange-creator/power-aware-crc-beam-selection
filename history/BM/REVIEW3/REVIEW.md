# Review 3: strict reviewers and supervisor

**Date:** 2026-12-22. **Reviewed:** `paper/bm/DRAFT.md`, `BM/CLAIMS.md`, E0–E7.
**New evidence:** [PROTOCOL.md](PROTOCOL.md), [stress.txt](stress.txt), [followup.txt](followup.txt). All of it is **exploratory**. College Ave numbers are **post hoc and descriptive**.
**Who wrote this:** the same AI assistant that did the work, playing each role. It is not independent peer review. A human expert should still read the paper.

## Verdict

**Not ready to submit. All five reviewers would reject the current draft.** The code, conformal calibration and records hold up. The problem is the comparison: the coarse searches we compared against were weak, and stronger ones that need no training or calibration remove most of the claimed benefit.

| Role | Score | Main reason |
|---|---|---|
| R1, beam management | 3/10 reject | Weak baselines; simple searches match or beat the method at most towers |
| R2, conformal and statistics | 4/10 reject | Guarantee tests are close to automatic; confirmatory hypotheses overlap |
| R3, measurement | 4/10 major | Power data at College Ave looks compressed; the 1 dB target is close to the noise |
| R4, machine learning | 3/10 reject | A frozen step makes the model worse; no ablation was ever reported |
| R5, novelty and reproducibility | 4/10 reject | Standard method; one dataset family; checks are not independent |

## Critical flaws

### F1. Simple searches we never ran beat the method on its own terms (R1)

Model-free, no training, no calibration, 1 dB miss / readings, all samples:

| Tower | P, our method (arm R) | BIN: every 8th beam, then ±4, ±2, ±1 | C5: every 5th ±2 | C6: every 6th ±3 |
|---|---|---|---|---|
| A | 0.0155 / 16.1 | 0.0638 / 14 | **0.0033 / 17** | 0.0035 / 17 |
| B | 0.0150 / 14.4 | 0.0775 / 14 | **0.0069 / 17** | 0.0063 / 17 |
| E | 0.0197 / 20.6 | **0.0070 / 14** | 0.0012 / 17 | 0.0047 / 17 |
| CA1 | 0.0147 / 15.6 | 0.0201 / 14 | **0.0007 / 17** | 0.0015 / 17 |
| CA2 | 0.0158 / 14.6 | 0.0171 / 14 | **0.0009 / 17** | 0.0025 / 17 |

- **The "15 against 20 readings" headline depended on C4 reading more than it needs to.** Against C5 the saving is about 1–3 readings, for 2–20 times the misses, and it is negative at tower E.
- At tower E, BIN is better on both counts: fewer readings and fewer misses.
- At College Ave, BIN reads about 1 beam fewer than P with a similar miss rate. On the E4 arm T drives, P − BIN is −0.005 at both towers, and both intervals include 0 (drives-only bootstrap).
- **Cost.** Paying back all 55 local sweeps takes about 560–650 requests against C4, but about **1,500–2,500** against C5. The reported amortisation also left out the 6 fit sweeps.

### F2. The confirmed ranking gain at College Ave does not survive a fair baseline (R1, R4)

C-H2 compared fixed top 8 (16 readings) with C8. Reading every 4th beam and stopping also costs 16 readings:

| E4 arm T, 16 readings | CA1 | CA2 |
|---|---|---|
| F8, our ranking | 0.0086 | 0.0022 |
| C8, the baseline we chose | 0.0216 | 0.0125 |
| **EVEN16, a plain grid with no refinement** | **0.0079** | **0.0023** |

- C-H2 still stands exactly as pre-registered. Its meaning does not: the ranking beat a poor search, not a poor budget.
- The gain is real at dev towers A and B, where the grid misses 0.103 and 0.055 against 0.010 and 0.004 for our ranking. It reverses at tower E (0.025 against 0.053).

### F3. Our fine-tuning step makes the model worse (R4)

The method tunes the last layer on 6 local sweeps. Without that step (dev, fixed top 8, 16 readings):

| Tower | With tuning | Without | Conformal readings with → without (miss) |
|---|---|---|---|
| A | 0.0099 | **0.0017** | 16.1 → **12.2** (0.013) |
| B | 0.0040 | **0.0006** | 14.4 → **10.9** (0.015) |
| E | 0.0533 | **0.0284** | 20.6 → 18.4 (0.020) |
| CA1 (post hoc) | 0.0065 | 0.0053 | 15.6 → 15.0 (0.015) |
| CA2 (post hoc) | 0.0055 | 0.0034 | 14.6 → 13.2 (0.016) |

- We had a warning and did not act on it: E3 recorded that tuning cut top-1 accuracy from 0.59 to 0.22.
- E1–E7 therefore all tested a needlessly weak version of the method.
- **This is also the best lead we have.** At A and B, the untuned model needs 11–12 readings against 17 for C5. It is an exploratory finding on data we have used heavily.

### F4. The guarantee tests are close to automatic (R2)

- With random splits, the conformal guarantee holds by theorem. C-H5, E1-H5 and similar tests check the code, not the world. ERRATA E3 already said this about the older weeks.
- C-H1 (time order) is a real test, but a weak one: the test drives follow the calibration drives by 25–105 seconds in one session.
- With 49 sweeps and a 2% target, K is simply the largest calibration score.
- **The three confirmatory hypotheses are not three findings.** If P's miss is at most 0.02, the miss part of C-H3 follows, because C4's miss cannot be negative.

### F5. No regime is shown where calibration is worth its cost (R1, R2, supervisor)

- At College Ave a fixed list of 8 did better, and borrowed calibration was safe.
- Calibration helped at one tower, E, where 14-reading BIN is better anyway.
- The paper cannot tell an operator when to calibrate. That was the point of the project.

## Major flaws

- **M1. College Ave power looks compressed (R3).** Strong signals there have implausibly wide beams: for the strongest 10% of samples, 12–13 beams lie within 1 dB and 37–40 of 64 within 3 dB. At dev tower A it is 4.5 and 7.6. Peaks bunch just under 0.8, while beams far from the peak keep rising. This fits receiver compression, but strong reflections or a different array pattern could also explain it. **It makes the 1 dB task easier at College Ave**, which weakens E4 as a transfer test: 8 random extra beams already bring the miss to 0.06–0.08.
- **M2. 1 dB is close to the measurement noise (R3).** Far-from-peak beams change by about 0.24–0.79 dB between consecutive samples, some of it real movement. "Best of 64" is picked from noisy values, so some misses and hits are noise. No repeat-measurement check was done.
- **M3. The KPI flatters weak signals (R3).** With the noise floor subtracted, P misses 6.9% at CA1, over three times the target. At towers E and CA1, 53% and 33% of samples are within 3 dB of the floor.
- **M4. "New site" is thin (R5).** Four sites in total, all DeepSense. College Ave is one site and one session per tower.
- **M5. No shift-aware baseline (R2).** The paper is about site shift but compares with no conformal method designed for shift in the current formulation.
- **M6. Time is ignored (R1).** Each sample is treated as a fresh request, yet at College Ave the previous sample's best beam is still within 1 dB 98% of the time. We tried two naive trackers and they did **not** work well (5–13% misses there, far worse at B and E). So this objection is open, not proven.
- **M7. Overhead is not in 3GPP units (R1).** Shared broadcast beams and per-user beams are counted the same.
- **M8. Novelty is thin (R5).** Standard split conformal, a small standard network, a simple censoring remark. A close paper exists (Shafiei et al., arXiv 2612.30613, one simulated tower). Several citations are still unverified.

## Minor flaws

- The draft mixes three targets and sample sizes (0.10 with 9, 0.02 with 49, 0.10 with 19) and two formulations.
- 12 result subsections, no figures, and `[CITE?]` placeholders.
- We chose the baselines ourselves, so we chose what we beat. Baselines should come from the literature or a full sweep over strides.
- "Independent check" means another AI agent recomputed the numbers. It catches code errors, not bad design. It did not catch F1–F3.
- Pre-registration is our own git history from one day. It is honest but weaker than an external registry.

## What survives

1. The code and numbers: every experiment was reproduced.
2. Local calibration holds the target on average, as theory says, including at College Ave.
3. Borrowed calibration gives no assurance (one clear failure, at tower E).
4. At dev towers A and B, a pretrained network ranks beams far better than any search at 10–16 readings. This is where a real contribution could be.
5. The honest negative results: per-draw risk, noisy phone reports, no saving on a 16-beam codebook.

## Supervisor's letter

You have been careful about honesty and careless about the question. Twice now a simple search has undone the headline: in Week 12, and again today. Each time we had tested our method against ourselves, not against the best simple alternative.

**Stop now:** figures, LaTeX, and any new conformal variant. Do not submit this draft.

**Do these, in order:**

1. **Fix the baselines for good.** Every stride with every refinement width, the 14-reading search, and the plain grid. Report the best one at each reading count as a curve. A method must beat that curve.
2. **Test the untuned model properly on dev, protocol first.** Gate: at all three dev towers it must need at least 2 fewer readings than the best simple search at the same miss rate. My expectation is that it passes at A and B and **fails at E**. If it fails, say so.
3. **Explain when a network helps.** It wins at A and B, where signals are strong and beams narrow, and not at E or College Ave. If a few local readings can predict that, *that* is a paper: "when does learned beam prediction beat a simple search, and can a site tell in advance?"
4. **Then get new data.** College Ave is used. Scenario 6 has only about 12 drives, and our design needs 23 before testing starts. A second dataset with narrow beams matters more than anything else.
5. **Show the plan to a human expert in beam management** before running it.

**If step 2 fails**, write a short, honest evaluation paper: simple searches match learned conformal lists on oversampled codebooks. It is modest, but true and useful.
