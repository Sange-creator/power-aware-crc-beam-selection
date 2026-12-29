# G56 · What limits the search, and open review findings

**MEASURED, exploratory, used sites. 2026-12-29.**

## Where the cost comes from (Sites 1 to 3, first 40 splits, cost at 14)
| Cause | Size |
|---|---|
| Reading one beam in one round | 15, cannot be avoided |
| Batch size not chosen for the round cost | about 2 (first round 4: 24.4; 6: 22.4) |
| Ranking the beams at a site never seen | about 3.7 readings (9.04 against 5.33 with a ranking trained on the same site) |
| Length set from 19 users | 1.3 to 1.8 readings |

Even with a ranking trained on the same site the cost would be about 19.3, against 23.0 for the list on the same splits.

## Recorded order, one new sweep per drive
| | Fixed 10% level: misses, sites within 12%, readings | Adaptive level |
|---|---|---|
| Network, 4 per round | 12.8%, 4, 5.2 | 11.1%, 5, 7.8 |
| Network, sizes of G57 | 10.9%, 5, 5.8 | **10.2%, 5, 7.6** |
| Tuned list | 17.4%, 4, 8.1 | 13.4%, 5, 12.2 |
| Trees, common length | 15.6%, 5, 6.6 | 13.5%, 5, 9.8 |
| Trees, length per request | 19.3%, 1, 5.6 | 15.1%, 5, 10.0 |

The adaptive level (Gibbs and Candes, step 0.05) meets the mark for all, by reading more. Site 4, with four later drives, fails for all: too short to adapt.

## Rounded reports
Strongest beam named and given to 1 dB, others in 2 dB steps, one training run, 12 or 25 splits: 5.57 readings against 5.48, misses 8.4% both. With the sizes of G57 6.23 against 6.03, misses 7.3 against 7.4%. Cost at 14 rises by 0.4 and 0.9.
**Corrected:** a first version did not say which beam was strongest among near ties and needed about 50 readings (`rounded_unnamed.txt`). A real report names it.

## Higher round costs, mean cost over six sites
| Round cost | 0 | 14 | 28 | 56 | 112 | 224 |
|---|---|---|---|---|---|---|
| Network, sizes for 14 | 5.8 | 22.5 | 39.3 | 72.8 | 139.8 | 273.7 |
| Network, sizes for 28 | 7.5 | 22.6 | 37.6 | 67.8 | 128.1 | 248.8 |
| Tuned list | 8.7 | 22.7 | 36.7 | 64.7 | 120.7 | 232.7 |
| Trees, common length | 7.8 | 21.8 | 35.8 | 63.8 | 119.8 | 231.8 |

From 28 up, one round is cheaper. The protocol also named the modeled rate at 56 to 224. It was not computed.

## Training defects of G55 repaired (Sites 1 to 3)
Cost at 14: 22.20 after, 22.12 before. The defects did not matter.
