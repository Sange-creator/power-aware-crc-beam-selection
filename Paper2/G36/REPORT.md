# G36: the network picks its four beams jointly (SIMULATED development; MEASURED, exploratory)

> **Correction E37 (2026-12-29):** the kernel or best list needs 3.3 feedback rounds on average, not one. The round-cost limits against the list in this report are wrong; see [ERRATA](../../docs/ERRATA.md).

> **Measured numbers replaced by [G37](../G37/REPORT.md) (E34):** site B was used here with a known recording fault.

2026-12-27. [Protocol](PROTOCOL.md) pushed before any result (commit 5c7ca8c). Same weights as before; only the choice of the four beams of a round changed. The rule was tuned on simulated training towers only.

## Outcome
**The main mark failed: at 1 dB noise the network now ties with GP-UCB (27.1 against 27.3 readings, 10% was needed).** As the protocol says, Nepal was not run and no further picking rule is tried on these cities. The change still helps everywhere:

| 4 beams per round | Network, old picks | **Network, joint picks** | GP-UCB | Joint against GP-UCB |
|---|---|---|---|---|
| SIMULATED development, **1 dB (main)** | 32.8 | **27.1** | 27.3 | 0.6% [-11, 11], runs +7, -6, +1 |
| SIMULATED development, 0.5 dB | 19.3 | **14.1** | 18.3 | 23% [18, 28], runs +25, +21, +23 |
| MEASURED, six used sites | 8.3 | **5.7** | 7.3 | 22% [14, 30], fewer at 6 of 6 |

| Mark | Result |
|---|---|
| 1. Main, 1 dB: at least 10% fewer readings than GP-UCB | **failed** (0.6%) |
| 2. Misses at most 10% in both simulated settings | met (9.3% and 8.5%) |

## The measured result changes the cost picture
- 5.7 readings in **1.4 rounds**, against 7.8 readings in one round for the best list: 27% fewer [16, 37], fewer at 6 of 6 sites, all three runs alike.
- On average the list is cheaper only if a feedback round costs more than about **4.8 readings** (1.8 to 26 by site). With one beam per round the limit was about one reading ([G34](../G34/REPORT.md)).
- Misses 6% to 9% by site; the list has 6% to 8%.

## Rule
After each pick, the scores nearby are lowered: 256 beams c = 0.88, w = 1.81, t = 0.63 (29 rules tried); 64 beams c = 0.84, w = 1.56, t = 0.57 (19 tried). On the training towers the readings until a good beam fell from 10.3 to 8.5 and from 5.7 to 4.8.

## Checks
- The old rule in the new code gives exactly the stored traces (tower 0, both noise levels, three networks).
- Scoring is the code of G35; rows of the unchanged methods are identical.
- The network's fixed cut 0.1 is also its best at both noise levels ([extra.txt](extra.txt)), so the tie at 1 dB is not caused by the cut.

## Limits
- The measured part had no mark, and all six sites were used before. **Exploratory.** It needs a fresh site to be confirmed.
- The rule was made because GP-UCB had won on these development cities, so the comparison there is not fresh either.
- One tuned GP-UCB; a longer tuning could improve it.
- A recorded sweep is both reading and truth on measured data; the 25 + 19 local sweeps are not counted.
