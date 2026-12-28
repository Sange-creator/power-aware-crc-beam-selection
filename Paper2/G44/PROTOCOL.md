# G44 protocol: does renewing the local sweeps repair the search in time order? (MEASURED, exploratory)

Written 2026-12-29 before any of these runs. G43: in drive order the network keeps its target at 2 of 6 sites. G17/G22/G24 repaired most of this for Lookup. Same windows here (`Paper2/G17/rolling.py`, lag repair of scenario 3). No weight, setting or stopping price changes. Scenarios 6 and 41 stay closed.

**Design.** Drives in order of their number. The first 6 give 25 context sweeps, the next 19 one calibration sweep each. Every later drive is a test drive, up to 10 requests, scored with sweeps of earlier drives only. The threshold is set again for each drive.

| Arm | Context | Calibration |
|---|---|---|
| Never | first 25 | first 19 |
| Calibration only | first 25 | newest 19 |
| **Every drive (primary)** | the 25 before those | newest 19, one new sweep per drive |
| Every 4th drive | as above | as above, one new sweep per 4 drives |

Network with 4 joint picks (three training runs) and GP-EI with 4 per round; 10 draws of the sampled moments (4 at H, which has 194 later drives). The renewed list and the renewed fixed search come from the stored G22 results (`Kernel`, `Chosen fixed search`).

**Marks**
1. **Repaired:** primary arm of the network misses at most 12% at 5 or more of 6 sites (same limit as G43).
2. **Still useful:** there it needs at least 10% fewer readings than the renewed list on average over six sites.
3. Price, reported without a mark: requests per sweep from which it is cheaper than the fixed search, 64 / (readings saved).

| Outcome | Consequence |
|---|---|
| 1 and 2 | Method paper stands: search from simulation, stop set locally **and renewed** |
| 1 only | Renewal is the message; the network is optional |
| 1 fails | No method claim over time. The paper becomes a study of how calibration goes stale |

**Expectation:** B, E, H, C kept; A doubtful; F fails or cannot be judged (4 later drives). So mark 1 is a coin toss.

**Limits known now:** sliding windows have no finite-sample guarantee under drift. One full sweep per vehicle is expensive. Order is checked against clocks only at C. Used sites.
