# G45: do many training cities help? (MEASURED, exploratory)

2026-12-29. [Protocol](PROTOCOL.md) pushed before the results. Search network for 64 beams, trained only in simulation, three runs each; six used sites, 25 + 19 local sweeps, 100 splits. None of the new networks has seen Tempe, the city of most measured sites.

## Result
| Training | Towers | Readings (runs) | Against c23 | Against GP-EI (6.3) |
|---|---|---|---|---|
| full: 24 cities with Tempe | 72 | 5.20 (5.30, 5.11, 5.19) | | 18% fewer [14, 24] |
| **c23: without Tempe** | 69 | **5.19** (5.11, 5.36, 5.11) | | **18% fewer [13, 25]** |
| c8: 8 cities | 24 | 5.11 (5.16, 5.11, 5.06) | 1.5% fewer | 19% fewer [15, 26] |
| c3: 3 cities | 9 | 5.39 (5.33, 5.10, 5.75) | 3.9% more [3.1, 4.6] | 15% fewer [10, 21] |
| c23one: 23 cities, one tower each | 23 | 5.14 (5.20, 5.18, 5.05) | 0.9% fewer | 19% fewer [14, 26] |

Every network reads fewer beams than GP-EI and than the best list at all six sites. Misses stay at or below 9.2% at every site on average. SIMULATED development towers: all between 5.07 and 5.16 readings.

## Marks
1. **c3 against c23: not clearly worse** (3.9%, 10% needed; runs overlap). So "trained on many cities" **leaves the claims**. The number of cities is not what makes the search work.
2. c8 against c23: no clear effect.
3. **Tempe had no effect** (0.1%). The c23 numbers go into the paper.

## What it means
- **The measured gain does not come from having simulated the city of the sites.** A search that never saw Tempe does the same. This removes the doubt of E36: for c23, c8, c3 and c23one the measured sites are in a city absent from training. Phoenix, the neighbouring city, is in c23, c23one and one run of c8; no run of c3 has any city in Arizona.
- With [G38](../G38/REPORT.md): what counts is varied training signals, not the network structure and not many cities.
- Three cities are slightly worse at six of six sites and their runs differ more (5.10 to 5.75), so a few more cities make the result steadier. That is a hint, not a result.

## Limits
The pick rule, the price per reading and the rivals were tuned on all 24 cities, Tempe included. 64 beams only; not tested for 256 beams with noise. Used sites. Three random choices of cities.

About 3 h of training and testing. Files: `summary64.txt`, `marks.txt`, `table64.npz`.
