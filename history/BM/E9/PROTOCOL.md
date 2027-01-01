# E9 protocol: can a stronger learner beat the best simple search?

**Written 2026-12-23, before the code. NOT RUN: waits for the owner's go-ahead.** Closes gap G1 of [the outline](../../../paper/eval/OUTLINE.md).
**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7 (towers A, B, E). **Development evidence only.** Scenarios 5, 6, 8, 9 and College Ave are not loaded. Simulated data is used only to pretrain one learner group, and is labelled.

**Purpose:** try honestly to break our own message. The learners get as much freedom as the simple searches had.

## 1. What we already know (same data, so not a surprise test)

- E8 tested one small network with a **calibrated** list. Saving: +1.01 / +1.84 / −7.48 readings at A / B / E.
- **The same network with a fixed list does better at A and B.** From `BM/E8/summary.txt`: at 10 readings it misses 0.0176 (A) and 0.0169 (B). The best simple search needs 13 readings to match either. That is a saving of **3 at A and B**. At E it needs about 17–18 readings against 11, so it still loses.
- So "saves less than 2 readings" holds for the calibrated list only. **Tower E decides this test.**
- Stated expectation: savings of 2 or more at A and B, not at E. Outcome 2 below.

## 2. Learners

Training uses the other two dev towers, 4,000 steps, batch 256, Adam 1e-3, no early stopping, no tuning on the target. Every learner is the average output of 3 seeds. Inputs are the readings in dB relative to the strongest reading.

**Core family, 48 learners** = every combination of:
- **Read pattern** (stride/start, 0-based): 8/0, 8/3, 6/1, 10/1.
- **Size:** 2×128, 3×512.
- **Training goal:** best beam (cross-entropy); any beam within 1 dB (soft labels, equal weight); all 64 powers in dB (squared error, ranked by predicted power).
- **Training data:** as measured; or **augmented**, to cover weak signals and other street layouts. Per sample: floor f = median of its 16 weakest beams; the part above f is reduced by U(0, 12) dB; 0.3 dB of independent noise is added to the readings only; beam order is mirrored with probability 0.5 and shifted by up to ±8 beams, with empty places filled with f. Labels come from the changed powers before noise.

**Extra groups, 14 learners:**

| Group | Learners | What it adds |
|---|---|---|
| SEQ | patterns 8/3 and 6/1, with and without augmentation (4) | Reads one beam at a time and updates its ranking after each. Trained on random read sets with a mask. 3×512, all-powers goal |
| TREE | 4 patterns (4) | Extra-trees, 300 trees, all-powers goal |
| PEAK | 8/3 and 6/1, augmented (2) | Adds the interpolated peak position of E8 as an input. 3×512, soft labels |
| SIM | 8/3 and 6/1 (2) | First trained on the 51 **SIMULATED** E3 towers, then on the two dev towers. 3×512, soft labels, augmented |
| LOCAL | 8/3 and 6/1 (2) | Last layer adapted on 49 sweeps at the target (600 steps, lr 1e-2). 2×128, best-beam goal, augmented; 100 splits |

**Total: 62 learners.** A convolutional network is left out: on this machine it was about 250 times slower to train than the small network.

**Three list rules**
- **Fixed:** K = 1…12 extra readings, the same for all requests. 62 × 12 = 744 choices, similar to the 925 searches.
- **Calibrated:** conformal K from 49 local sweeps, α = 0.02, as in E8. Not used for LOCAL, whose sweeps are already spent.
- LOCAL's 49 sweeps are not counted in its readings. This favours the learner and is stated wherever it is reported.

## 3. Simple searches

The same 925 as E8, unchanged. No search is added after seeing learner results.

## 4. Comparison

- Splits, test sets and weights are E8's: 1,000 splits, seed base 145000. Arm R is primary, arm T secondary.
- A learner choice counts only if its miss is ≤ 0.02 (calibrated: ≤ 0.02 + 2·SE).
- Its saving = fewest readings of any simple search whose miss is no higher, minus its own readings.
- **Best learner at a tower** = the choice with the largest saving, picked with full knowledge of that tower. The best simple search is picked the same way.
- Intervals: two-level bootstrap (splits × drives, 2,000 resamples), choosing both again in every resample. Taking a maximum pushes savings up, which **favours the learner**. LOCAL is resampled over its own 100 splits.

**Deployable comparison (secondary, but it controls the wording):** the learner choice, and separately the simple search, with the fewest readings among those with miss ≤ 0.02 at both *other* towers. Both are then applied to the target. Learners scored at the other towers were trained partly on the target tower. This leak favours the learner and is reported.

## 5. Decision, fixed now (arm R, tower level)

A tower is a **learner win** if the best learner saves ≥ 2 readings and the lower end of its 95% interval is above 0.

| Outcome | Rule | What we do |
|---|---|---|
| **1. Message wrong** | Learner win at A, B **and** E | Drop the negative paper. Write a protocol for the winning learner on new data |
| **2. It depends** | Learner win at one or two towers | The paper's message becomes "savings depend on the site". It must state the wins as plainly as the losses |
| **3. Message holds** | No learner win | The message stands, and in a stronger form |

**Second rule, for wording.** If the deployable learner misses more than 0.02 at some tower while the deployable simple search does not, we may say learned savings were *not dependable across these towers*. If both do, or neither does, we may not.

No learner, list rule or search may be added after the first full run. Later ideas are exploratory and cannot change the outcome.

## 6. Descriptive

- **Ceiling (not deployable):** 3×512, soft labels, patterns 8/3 and 6/1, trained on half of the target tower's own drives and tested on the other half, then swapped. It asks whether more suitable training data could ever close the gap at E.
- Lowest miss at each reading count, 8–20, learners against searches.
- Which ingredient helps: mean change from augmentation, size, goal and pattern.
- The winners at 2 and 3 dB, and with the noise floor subtracted (gap G5).
- Savings by true-SNR bin.

## 7. Checks before results count

1. The 8/0, 2×128, best-beam, unaugmented learner with seeds kept separate must reproduce E8's U: miss 0.0131 / 0.0136 / 0.0201 and readings 11.99 / 11.16 / 18.48.
2. The simple searches must reproduce E8's per-tower misses exactly.
3. Augmentation with 0 dB, no noise, no mirror and no shift must return the input unchanged.
4. SEQ must never read a beam twice, and must count every reading.
5. The winning learner's miss is recomputed by separately written code.
6. The data guard must refuse scenarios 5, 6, 8, 9 and 31–34, and the locked simulated cities.

## 8. Running it

Towers and learner groups run as separate parallel jobs (at most 4), each saving its own scores. The comparison then runs from the saved scores. Timed on random numbers only: 3 s per small and 9 s per large network, so roughly 10–15 minutes in total.

## 9. Limits known in advance

- Two training towers. Failure at E may come from too little variety in training, not from learning itself. The ceiling and SIM help to judge this but do not settle it.
- No position, camera or history input. The claim covers beam-power inputs only.
- Data already used many times.

## 10. Amendment (2026-12-23, during training, before any full result was read)

**What was seen.** The comparison code was tested on scores from a 20-step smoke run. These were expected to be meaningless but were not: networks trained for 20 steps are already good, and the trees were fully trained. The smoke output showed learner wins at A and B and a near tie at E (+1.00). This amendment was written knowing that.

**Problem found.** Section 4 lets a learner win at any miss below 0.02. Near zero misses, one or two samples decide. In the smoke run a tree at A had 0 misses at 17 readings, and the only searches with 0 misses needed 33, so it "saved 16". At 17 readings the best search missed 0.0007, which is no practical difference.

**What changes.** Nothing in sections 4 and 5: they stay binding and decide the outcome. One comparison is **added** and always reported beside it:

- **At the target:** fewest readings with miss ≤ 0.02 for each side, each picked per tower. The same at ≤ 0.01. Intervals from the same resamples, with both picked again.
- If the two comparisons disagree about a tower, the report says so and the paper uses the more cautious wording.
