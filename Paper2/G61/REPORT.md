# G61: can the stopping threshold be copied from simulation? (MEASURED, exploratory)

2026-12-29. [Protocol](PROTOCOL.md) with marks and three amendments, each pushed before its results. Six used sites, stored networks, nothing trained. A miss is a served beam more than 1 dB below the best on the recorded scale. Target 10%.

**Outcome: our headline was wrong.** Drafts 1 to 9 said the threshold cannot be copied. That holds only for the threshold set at 10% misses in simulation. Set more strictly, it works for the network without any calibration sweeps, and in recorded order it does better than 19 local users.

## Marks
| Mark | Result |
|---|---|
| A. In recorded order the local threshold misses less than the one copied at 10% | met: 18.1 against 20.4%, lower at 5 of 6 sites |
| B. The same with one new sweep per drive | met: 12.8 against 19.0%, lower at all six |
| C. No copied level holds at every site on mixed drives with fewer readings than the fixed search | **failed**: 5, 2 and 1% all hold |
| D. The level chosen in simulation (5%) keeps every site at 10% in recorded order | **failed**: worst 12.2%, four sites between 11.0 and 12.2% |
| E. At that level the network is the cheapest method that holds everywhere | **failed**, because D failed |

## Numbers (misses in %, mean of six sites, worst site in brackets)
| Search, threshold | Mixed drives | Readings | Recorded order | Readings |
|---|---|---|---|---|
| Network, copied 10% | 12.7 (19.5) | 4.3 | 20.4 (29.5) | 4.2 |
| Network, copied 5% | 5.0 (7.0) | 5.6 | 9.5 (12.2) | 5.6 |
| Network, copied 2% | 1.4 (2.6) | 7.9 | 2.2 (4.2) | 8.0 |
| Network, 19 local users | 8.3 (9.1) | 5.2 | 18.1 (27.3) | 4.6 |
| GP-EI, copied 5% | 9.9 (20.6) | 6.0 | 14.1 (20.2) | 5.8 |
| GP-EI, copied 1% | 3.0 (7.8) | 9.2 | 3.6 (7.1) | 9.2 |
| GP-EI, 19 local users | 9.5 (10.1) | 6.3 | 13.2 (17.2) | 6.5 |
| Fixed search, local | 5.7 (6.3) | 11.3 | 5.4 (8.6) | 11.3 |

Full output: [summary.txt](summary.txt), [extra.txt](extra.txt), [extra2.txt](extra2.txt), [mixed.txt](mixed.txt).

## What it means
1. A threshold set for the average over simulated towers does not control single sites. This is already so among the 15 simulated towers (0.7 to 15.9%).
2. 5% is the largest tried level at which no simulated tower exceeds 10%. This rule uses no measured data, but we wrote it down after seeing the measured results.
3. The high misses of the local threshold in recorded order are not calibration luck for the network (share 0.0001 of random splits), less clear for GP-EI (0.06).
4. A stricter local rule (smallest of 19) helps as well: 7.0% with renewal, 11.7% without.
5. The margin also works for networks without Tempe, from 3 or 8 cities, and without varied signals (then 8.9 readings).
6. No gain in speed. At 14 readings per round the 2% network costs 36; one-round lists at the shortest common length that holds everywhere cost 24 (trees, 10 beams) and 29 (tuned list, 15 beams). Those lengths were chosen with knowledge of the results.

## Limits
Used sites, five of them within 1.1 km. No guarantee for any copied level. The margin was examined after the first claim failed, so it is a hypothesis for fresh drives. At the 5% level the worst ten consecutive drives reach 23% misses, and one training run reaches 14.8% at a site. Site 4 has only four later drives.

## Checks
Local results and the 10% level equal G37 and G44 (mixed replay: difference below 1e-15). Site 2 has 3,042 users (E39). Run times: network replays 334 s and 1,692 s, everything else under 4 minutes. `net.npz`, `gp.npz` and `lists.npz` are not in the repository; `g61.py` and `extra2.py lists` rebuild them.
