# E9 report: stronger learners against the simple searches

**Date:** 2026-12-23. **Protocol:** [PROTOCOL.md](PROTOCOL.md), with an amendment made after a smoke run (section 10).
**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7. The SIM group was pretrained on SIMULATED towers. **Development evidence only.**
**Files:** [learners.py](learners.py), [compare.py](compare.py), [summary.txt](summary.txt), [results.csv.gz](results.csv.gz), [check.txt](check.txt), [train.log](train.log). Training took 54 min (we had estimated 10–15); the comparison takes 45 s.

## Outcome: 2, "it depends"

Learner win at towers A and B, no win at E, in both arms. By the rule fixed in advance, the message "simple search wins" is dropped. This is what we had expected.

**At the 2% target** (fewest readings with miss ≤ 0.02, each side picked with hindsight per tower, arm R):

| Tower | Best learner: miss / readings | Best simple search: miss / readings | Saving [95%] |
|---|---|---|---|
| A | 0.0123 / 10 | 0.0097 / 13 | 3 [3, 3] |
| B | 0.0140 / 10 | 0.0194 / 12 | 2 [2, 3] |
| E | 0.0082 / 11 | 0.0117 / 11 | 0 [0, 1] |

**The binding rule** (largest saving at equal or lower miss) gives +16 [4, 18] at A, +3 [3, 3] at B and +1 [0, 1] at E. **Do not quote the 16.** It compares 0 misses at 17 readings with 0 misses at 33, while a 17-reading search already misses only 0.0007. Our rule allowed this; the amendment explains it.

## What else came out

- **E8's result at tower E was a training problem.** E8's network needed 18.5 readings there. With weak-signal training data, a small network reaches 0.0011 at 12 readings.
- **That fix costs something elsewhere.** At 13 readings, augmentation lowers the mean miss at E (0.062 → 0.033) but raises it at A (0.011 → 0.029) and B (0.013 → 0.020).
- **Bigger networks did not help.** Mean miss was about the same or slightly worse with 3×512.
- **One learner works at all three towers, seen with hindsight:** the one-beam-at-a-time network from grid 8/3, augmented, with 3 extra readings. 11 readings, worst miss 0.0142. The best single search needs 13 (worst 0.0097). It takes four rounds of measurement against two.
- **Chosen without hindsight, both sides fail somewhere.** The learner picked on A and B misses 0.179 at E. The search picked on B and E misses 0.036 at A. By the wording rule we may **not** say that only learned savings are undependable.
- **Calibrated lists** save +1.9 / +3.0 / −0.8 readings at A / B / E.
- **Ceiling:** trained on tower E itself, a network needs 9 readings (miss 0.0175). So E is not impossible for learning.

## Checks

- E8's network is reproduced exactly (0.0131 / 11.99, 0.0136 / 11.16, 0.0201 / 18.48).
- A separate loop gives the same misses for 8 fixed picks. Retraining the all-round network repeats 100% of its saved reads.
- All 5,005 searches (every grid start) leave the wins at A and B in place, and give the search the edge at E (10 readings). See [Review 4](../REVIEW4/REVIEW.md), S6.

## Limits

- **Noise-free replay.** With 0.3 dB of extra reading noise, the all-round network misses 0.024 / 0.035 / 0.052, and the 13-reading search 0.018 / 0.015 / 0.013 (Review 4, S7).
- Best of 804 choices against best of 925 on data used many times. Every number here is optimistic.
- Parts of the result were seen in the smoke run before training ended.
