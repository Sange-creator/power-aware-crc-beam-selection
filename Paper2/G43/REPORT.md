# G43 report: the network breaks its target in time order; a fairer saving over the list is 22%

MEASURED, exploratory, six used sites A B E F H C. [Protocol](PROTOCOL.md) first. No method changed. Code path checked: on random splits of site F it reproduces G37 exactly (`verify.py`).

## 1. Drive order: FAILED (needed 5 of 6 sites, got 2)
| Misses % | A | B | E | F | H | C | Kept |
|---|---|---|---|---|---|---|---|
| Network, 4 per round | 25.1 | 19.5 | 11.3 | 18.1 | 14.2 | 7.0 | **2 of 6** |
| GP-EI, 4 per round | 17.4 | 14.3 | 9.4 | 11.9 | 12.2 | 8.9 | 3 of 6 |
| List, G13 settings | 19.6 | 20.7 | 8.1 | 30.8 | 7.9 | 6.3 | 3 of 6 |

All three training runs agree. We expected one to three failures; there are four. The network is no safer than the rivals and worse than GP-EI at five sites.

Limits: order is the drive number, checked against clocks only at C. A and B change scenario inside the test set. F has 4 test drives. No interval. Whether renewed sweeps (G24) repair it was not tested for this search.

## 2. Same miss rate as the list: saving stands, smaller
Against the stronger list, 22% [9, 35] fewer readings instead of 27%, at 6 of 6 sites. The list wins when a feedback round costs more than 4.9 readings (6.4 before).

Runtime: list 17 s, network 219 s, GP-EI 19 s.
