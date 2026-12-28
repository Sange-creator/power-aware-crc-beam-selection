# G34: which part of the search method matters on measured data (MEASURED, exploratory)

> **Correction E37 (2026-12-29):** the kernel or best list needs 3.3 feedback rounds on average, not one. The round-cost limits against the list in this report are wrong; see [ERRATA](../../docs/ERRATA.md).

> **Measured numbers replaced by [G37](../G37/REPORT.md) (E34):** site B was used here with a known recording fault.

2026-12-27. [Protocol](PROTOCOL.md) pushed before the run. The stored searches of [G33](../G33/REPORT.md) were scored again: no training and no new data. All six sites had been used before. Numbers: [summary.txt](summary.txt), code: [ablate.py](ablate.py) (6 s).

## Answers
| Question | Network | BeamCount-64 |
|---|---|---|
| **1. Is stopping per user needed?** Readings, per user against one common length, 1 beam per round | 4.4 against 6.3: **30% fewer** [24, 37], 6 of 6 sites | 4.5 against 6.0: **26% fewer** [22, 30], 6 of 6 |
| The same with 4 beams per round | 33% fewer [30, 37] | 31% fewer [26, 37] |
| **2. Is local calibration needed?** Worst site when the threshold is copied from simulation, 1 beam per round | **24.7% misses** (B), E 13.1% | **18.7%** (E), A 14.3% |
| The same with 4 beams per round | 28.4% (B), 15.9% (E) | 28.1% (E), 19.7% (B) |
| With 19 local users, worst site | 10.5% | 10.5% |
| **3. How much may a feedback round cost** before the kernel list (one round, 7.8 readings) is cheaper? | at most 1.0 reading | at most 0.95 reading |

## Meaning
1. Stopping per user is a main ingredient (10% was the bar).
2. **The threshold does not carry over from simulation, also on measured data.** Nineteen local users repair it for both searchers. This agrees with G32, which was simulated.
3. **The saving in readings is not a saving in time unless feedback is cheap.** One beam per round uses about 4.5 rounds. If a round costs more than about one reading, the list wins. With 4 beams per round the list is better even when feedback is free. This limit belongs in the abstract.

## Limits
- One common length misses less (7% to 8% against 9% to 10%), because a whole number of rounds cannot be tuned finely. Part of the 26% to 33% comes from that.
- The copied threshold pools users of five simulated development cities with equal weight.
- Six used sites; the 100 splits of a site share the same drives.
