# Review 4: stress-test rules

**2026-12-23, written before the code and before the full E9 result.** All results are EXPLORATORY. College Ave is post hoc and descriptive: nothing is chosen on it. Scenarios 5, 6, 8, 9 are not loaded.

**Targets:** our newest claims (E8, the 13-reading search, the evaluation paper).

| ID | Objection | Test | Objection holds if |
|---|---|---|---|
| S1 | The 13-reading search depends on a lucky grid start | Stride 6 + interpolation + 2, at all 6 starts, towers A, B, E and College Ave. E8 tried only 2 starts | Miss > 0.02 at any tower for 2 or more of the other 5 starts |
| S2 | Truth and readings are the same recording, so noise cancels | Add independent reading noise of 0.3 and 0.5 dB (sd) to the readings used for choosing; judge on the recorded powers. Methods: 13-reading search, a noisy full sweep of all 64, E8's network with K = 2, and a 6/1 2×128 soft-label augmented network with K = 1. 5 noise draws | The full sweep itself misses > 0.02 at 0.5 dB |
| S3 | Few independent drives | Number of drives with any miss, and the share of misses from the worst 3 drives | Worst 3 drives hold > 50% of misses |
| S4 | 10 against 13 readings does not matter in practice | Time per reading for CSI-RS at 120 kHz, share of a 20 ms period; mean power loss in dB for each method | Saving < 0.5% of airtime |
| S5 | A non-learned method that uses the same local sweeps was never tried | Choose 13 fixed beams greedily from 49 local sweeps to cover as many as possible within 1 dB; read once, no second round. 200 E8 splits | It misses no more than the 13-reading search at any tower |

S4's timing uses standard 5G numerology (one 120 kHz symbol, about 8.9 µs) and ignores beam switching and reporting time.

## Added after reading the E9 result, before running

| ID | Objection | Test | Objection holds if |
|---|---|---|---|
| S6 | E9 gave the searches only 2 grid starts, and S1 shows that starts matter | Same search family with **all** starts for every stride. Fewest readings at miss ≤ 0.02 and ≤ 0.01, E8 splits, arm R | The best search at the 0.02 target comes within 1 reading of E9's best learner at A or B |
| S7 | The best all-round learner (SEQ 8/3 aug, 3 extra readings, 11 in total) was judged on noise-free replays | S2's noise test for it, against the interpolation search from start 1 with 2 extra readings (13) | At 0.3 dB its miss is above 0.02 at any tower where the search stays at or below 0.02 |

The learners also had only a few read patterns, so S6 favours the searches. It is a limit on E9, not a new gate.

| ID | Question (added last, before running) | Test |
|---|---|---|
| S8 | Does local calibration matter once the learners are varied? This is the project's original question | For each of the 60 learners with both rules and each tower: borrowed K = smallest K with miss ≤ 0.02 at both other towers. Compare its miss and readings at the target with calibrated K. Descriptive; learners are related, so counts are not independent evidence |
