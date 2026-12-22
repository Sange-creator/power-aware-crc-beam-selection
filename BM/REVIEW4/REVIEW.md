# Review 4: strict reviewers and supervisor

**Date:** 2026-12-23. **Reviewed:** E8, E9, the evaluation-paper outline, and how we have been working.
**Evidence:** [PROTOCOL.md](PROTOCOL.md), [stress.txt](stress.txt), [followup.txt](followup.txt), [calib.txt](calib.txt). All EXPLORATORY. College Ave is post hoc and descriptive.
**Written by the same AI assistant that did the work.** This is not independent peer review.

## Verdict

**Reject, from all five. Drop the "simple search wins" paper.** Its message lasted one day. The code is sound and the records are honest, but the project keeps changing its claim on the same three towers. The original question, whether a list length can be borrowed from other sites, has the best evidence we own, and we had stopped working on it.

| Role | Score | Main reason |
|---|---|---|
| R1, beam management | 3/10 | The savings at stake are 1–3 readings: 0.13% of airtime for one user |
| R2, statistics | 3/10 | Best of about 800 against best of 925, on three towers used in every experiment |
| R3, measurement | 3/10 | Readings and truth are the same recording |
| R4, machine learning | 4/10 | The learner is now fairly tested, but no choice works everywhere without hindsight |
| R5, novelty | 3/10 | Baseline and learner are known; prior work is still unread |

## Critical flaws

### F1. The conclusion follows whichever side we worked on last (R2, supervisor)

| Step | Claim | What overturned it |
|---|---|---|
| E1–E4 | Network saves about 5 readings | Better searches (Review 3) |
| E8 | Search wins; network loses by 7.5 readings at E | Better training (E9) |
| E9 | Networks win at A and B, tie at E | Reading noise (S7) weakens it |

Each step was done properly by itself. Together they show that **these three towers can no longer settle this question.** Every number is now a best-of-hundreds on familiar data.

### F2. Reading noise reverses the ranking (R3)

We replay one recorded sweep, so the reading and the truth share the same noise. Miss with independent reading noise added:

| Method | Tower | 0 dB | 0.3 dB | 0.5 dB |
|---|---|---|---|---|
| All-round network, 11 readings | A / B / E | 0.014 / 0.013 / 0.008 | **0.024 / 0.035 / 0.052** | 0.045 / 0.093 / 0.132 |
| Interpolation search, 13 readings | A / B / E | 0.010 / 0.002 / 0.001 | 0.018 / 0.015 / 0.013 | 0.040 / 0.070 / 0.070 |
| Full sweep, 64 readings | A / B / E | 0 | 0.001 / 0.001 / 0.000 | 0.011 / 0.016 / 0.017 |

- At 0.3 dB the network breaks the 2% target at all three towers and the search does not. At 0.5 dB neither holds.
- We do not know the true reading noise. Neighbouring samples differ by about 0.2–0.6 dB, part of it real movement (Review 3).
- The noise is added on top of what is already in the recording, and the network has 2 fewer readings. So this shows fragility; it is not a fair equal-cost contest.
- **Every miss rate in this project has the same problem**, including E1–E7 and College Ave.

### F3. The savings do not matter in practice (R1)

3 readings are about 27 µs, or 0.13% of a 20 ms period for one user (one 120 kHz symbol per reading; switching and reporting ignored). At A, the 13-reading search loses 0.075 dB on average. No operator would deploy a network for this. It could matter with many users, or far larger arrays. We have shown neither.

### F4. We drifted away from the project's question (supervisor)

The title is *Power-Aware Conformal Risk Control Under Deployment Shift*. E8, E9 and the outline ask which method reads fewer beams. Calibration had become a side note.

**Yet E9 holds good evidence on the original question.** We took all 60 learners that have both rules. For each, the list length was borrowed from the other two towers, or calibrated locally (S8, arm R, target 0.02):

| Tower | Borrowed: learners over target | Worst miss | Calibrated: learners over target | Worst miss |
|---|---|---|---|---|
| A | 16 of 45 | 0.045 | 0 of 60 | 0.018 |
| B | 1 of 43 | 0.026 | 0 of 60 | 0.020 |
| E | **35 of 57** | **0.179** | 6 of 60 | **0.023** |

- 3 to 17 learners per tower had no list length of 12 or less that worked at both other towers.
- Borrowing fails for many models, not just for one weak network, and at two towers instead of one.
- Local calibration never missed by more than 0.023. It costs 49 sweeps and, at E, about 5 more readings (17.9 against 13.0, medians).
- **Caution:** theory already promises the calibrated result on average. The learners are related, so 35 of 57 is not 35 independent failures. There are still only three towers.

## Major flaws

- **M1. Lucky grid start (S1).** The 13-reading search misses 2–5% at A and B from four of its six starts. E8 tried two starts. Three other 13-reading searches also work everywhere (S6), so a 13-reading search exists, but the exact recipe is not robust.
- **M2. A badly designed win rule (R2).** It let 0 misses at 17 readings "save 16". We caught it only through a smoke run, which also leaked early results.
- **M3. Neither side transfers without hindsight (R4).** The learner picked on A and B misses 17.9% at E; the search picked on B and E misses 3.6% at A.
- **M4. No explanation (R4).** Training on weakened signals helps E and hurts A and B. We cannot tell a site in advance which model it needs.
- **M5. Prior work (R5).** A public GitHub project appears to use parabolic interpolation as a baseline already, and reports a small network beating it with 8 measured beams. We saw only a search summary. The 3GPP TR baselines are still unread.
- **M6. Few misses (R2).** At E the search misses 1 sample of 856. The difference between 0.001 and 0.002 there is one sample.

## Objections that did not hold

- **"The searches were restricted."** With 5,005 searches, networks still save 3 readings at A and 2 at B (S6).
- **"A few drives cause the misses."** Not where misses are numerous: the worst 3 drives hold 13–22% (S3).
- **"13 fixed beams from local data would do."** They miss 13–21% (S5).

## What survives

1. The code: E8 reproduced exactly, picks recomputed, retraining identical.
2. At towers A and B, in noise-free replay, networks need 2–3 fewer readings at the 2% target.
3. **A borrowed list length is unreliable, across many models. Local calibration is not.** This is the project's own claim.

## Supervisor's letter

You test hard and report honestly. But you let each reviewer objection choose the next research question. In two days the paper has argued for the network, for the simple search, and for "it depends". None of these is why we started.

**Stop:**
1. The evaluation paper as outlined.
2. Any further method contest on towers A, B and E. They are used up for that purpose.
3. Quoting readings saved as the contribution.

**Do, in this order:**
1. **Return to the original question.** *How far off is a list length borrowed from other sites, across many models, and what does local calibration cost?* Methods become the test bed, not the claim. The simple search stays in as an honest reference.
2. **Fix the replay problem.** Estimate reading noise from the data, add it to readings and to calibration, and check whether the guarantee still holds. ~~If calibration uses equally noisy readings, theory says it should. Show it.~~ *Corrected 2026-12-23: theory covers only the miss rate as measured in calibration. A noisy sweep used as its own answer hides its errors, so the true miss rate can be higher. Rules for the test: [E10](../E10/PROTOCOL.md).*
3. **Read the prior work** in full before writing: the TR clause, SCAN-BEST, Shafiei et al. and Deng et al.
4. **Get new sites.** Three towers cannot support a claim about sites. This limit decides the venue, not the writing.
5. **Ask a human expert** to read the one-page version first.

**Venue, honestly:** with present data, a letter or workshop paper. A journal needs new measured sites.

**When to stop:** if noise breaks calibration as well (step 2), and no new sites can be found, publish the code and records as a technical report and close the project.
