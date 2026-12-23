# E16 report: our covering method failed its frozen test; simple power-aware lists beat a floor that no named-beam list can beat

MEASURED DeepSense, 64 beams, position-only models, whole drives held out, 90% target. Rules: [PROTOCOL.md](PROTOCOL.md) with amendment; frozen in commit 1d2a33f; attacks: [CHECKS.md](CHECKS.md). Outputs: `dev_first.txt`, `dev.txt`, `frozen.txt`, `checks.txt`. Run time: dev 84 s, frozen 110 s, checks 28 s.

## Frozen predictions (scenarios 5, 8, 9, 32, 33, 34)

| | Prediction | Result |
|---|---|---|
| F1 | No named-beam method beats the floor at 90% coverage | holds, 6 of 6 |
| F2 | P-cover (ours) is below the floor in at least 4 of 6 | holds, 4 of 6 |
| F3 | P-cover at least 5% shorter than the best rival in at least 4 of 6, interval above zero in 3 | **fails: 1 of 6, 1** |
| F4 | P-cover covers at least 87% | holds, 6 of 6 |

**P-cover is dropped, by the rule.** It looked best on the first dev run (15-30% shorter at four of five). A simple rival added before the freeze (skip direct neighbours of listed beams) matched it at two dev scenarios. In the frozen run it used 17.4 beams at scenario 5 against 2.9 for the rival. Likely cause: once all neighbours are covered, the method has no order for the remaining beams, so a few hard cases push the threshold to "list everything". That happens for about 4% of samples at 5, 8 and 4, so it does not fully explain why only 5 and 8 broke. A repair is possible but would need new data to confirm.

## What holds: average list length, on samples where the floor applies

Post hoc and exploratory (attack B1). The floor is set at the coverage each power-aware list actually reached.

| Scenario | Named-beam list (N-APS) | Power-aware, same ranking (P-named) | Power-aware, skipping neighbours (P-skip1) | P-skip1 / floor for any named-beam list |
|---|---|---|---|---|
| 1 | 3.41 | 1.03 | 1.15 | 0.57 (0.52-0.62) |
| 2 | 4.45 | 1.53 | 1.58 | 0.64 (0.55-0.76) |
| 3 | 12.20 | 3.91 | 3.45 | 0.87 (0.68-1.05) |
| 4 | 12.26 | 4.02 | 3.33 | 0.76 (0.58-0.95) |
| 7 | 11.48 | 2.57 | 2.28 | 0.56 (0.40-0.71) |
| 5 | 6.34 | 3.10 | 2.81 | 1.25 (1.02-1.55) |
| 8 | 5.46 | 2.05 | 1.95 | 0.76 (0.71-0.83) |
| 9 | 6.26 | 2.56 | 2.17 | 0.71 (0.67-0.75) |
| 32 | 4.31 | 1.00 | 1.00 | 0.37 (0.33-0.41) |
| 33 | 4.68 | 1.00 | 1.00 | 0.38 (0.32-0.45) |
| 34 | 4.65 | 1.00 | 1.00 | 0.36 (0.33-0.40) |

- Same data, same type of model and same conformal rule, with neighbour settings tuned separately for each goal (corrected, E26): asking for "within 1 dB" instead of "the named beam" makes lists **2.0 to 4.7 times shorter** (P-named, median 3.1).
- P-skip1 is shorter than **any** position-only list that contains the named beam as often could be, in **9 of 11** scenarios (P-named: 8 of 11). Scenario 3 is unclear and scenario 5 is not below.
- **Price:** the best listed beam is on average 0.10-0.45 dB below the strongest, against 0.02-0.13 dB for named-beam lists.
- Cut to the same length, the named-beam list contains the named beam only 42-69% of the time.
- The neural network was not better than neighbours for named-beam lists in 10 of 11 scenarios (N-LAC; equal at 34).

## What is ours and what is not

- **Not ours:** conformal beam sets that contain a beam within epsilon of the best. SCAN-BEST (arXiv 2503.13801) and Shafiei et al. (2612.30613, with a greedy cover) have such guarantees, and AL-Fadhli et al. have a manuscript in preparation with LAC, APS and RAPS sets at 1 dB on DeepSense (public code, 2026-12-15).
- **Possibly ours, not found so far:** the floor on the size of any named-beam list from repeated passes, and showing that power-aware lists go below it.

## Limits

1. The two goals are different, so this is not one method beating another at the same task. The point is that the named-beam goal is costly by nature.
2. Drives make samples dependent; coverage is measured, not guaranteed. It ran from 0.876 to 0.994.
3. The B1 comparison was designed after seeing the frozen run. No scenario is unseen.
4. The floor holds for position-only models, includes GPS error and assumes the best beam depends little on position within 0.25 m.
5. Ten percent misses is a loose target. A fixed 13-reading search without any model misses under 2% (E8). These lists are short, not better than search for reliability.

## E16b: two gaps closed (rules in `PROTOCOL_GAPS.md`, output in `gaps.txt`)

**G1, 16 beams (MEASURED, post hoc): fails.** P-named is below the fair floor in 4 of 11 scenarios for both starting beams (6 needed): scenarios 1, 32, 33, 34. Named-beam lists are then only 1.1 to 1.5 times longer than P-named. So the message holds for closely spaced beams only. The P-skip1 numbers at 16 beams are not meaningful: the code padded the 16 kept beams with 48 dummy ones, and the skipping rule lists dummies before near neighbours. They are left in the output and not used.

**G2, floors compared (SIMULATED labels, known truth): the pair floor wins.** It is tighter than the entropy floor in 33 of 33 cases, reaching a median 77% of the true smallest size against 58%. The entropy floor was given the true entropy, which cannot be known in practice; the pair floor needs only two passes per place. The entropy floor used here is a standard Fano form that we derived, not the exact bound of arXiv 2405.02140, which may be tighter.
