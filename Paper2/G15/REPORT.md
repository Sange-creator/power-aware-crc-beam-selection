# G15 report: rivals without position that use the same local sweeps (MEASURED, 2026-12-24)

> **Note 2026-12-24 (E30):** Site B here includes the 6.5 m recording lag of scenario 3. Repeated without it in G22 (`Paper2/G22/REPORT.md`).

## Outcome: Lookup wins at 5 of 6 sites. By the rule, claim C1 stands
Mean readings with 25 + 19 local sweeps and a 10% target. The rival is the best at each site, picked with hindsight; it was the chosen fixed search everywhere.

| Site | Lookup | Kernel | Best rival: chosen fixed search | Free | Lookup without position (local average) | Lookup against the rival |
|---|---|---|---|---|---|---|
| A | 8.1 | 6.6 | 12.0 | 13.8 | 14.9 | 33% fewer |
| **B** | 12.2 | 12.0 | **11.4** | 14.6 | 14.9 | **6% more, no win** |
| E | 8.5 | 7.1 | 10.2 | 11.8 | 13.3 | 17% fewer |
| F | 7.5 | 5.5 | 11.9 | 14.8 | 14.7 | 37% fewer |
| H | 7.3 | 6.5 | 12.4 | 16.6 | 14.8 | 41% fewer |
| C | 6.6 | 9.0 | 9.9 | 10.9 | 11.8 | 33% fewer |
| Mean | 8.4 | 7.8 | 11.3 | 13.7 | 14.1 | |

Misses are 4.5 to 9.8% for every method and site. The kernel wins at 4 of 6.

## What it means
- **The gain comes from position, not from local data alone.** Lookup with position removed needs 14.1 readings on average, about as many as the search that ignores local sweeps (13.7).
- **The fair saving is smaller than first reported.** Against the search without position in G13 it was 17 to 56%. Against the best rival it is 17 to 41% at five sites, and there is none at B.
- As expected, Lookup fails at B.

## Limits
- The position cover rival (18 to 24 readings) had no first grid, while Lookup had one. **It says nothing about the method of Va et al.**, which still needs a fair test.
- Local cover and local average without a grid are weak for the same reason; the version with the grid is the fair one.
- All sites were used before. Weighted calibration (SCAN-BEST) and the in-context network (2611.07306) were not run.

## Checks
The cover search equals a plain loop on 20 random cases. Lookup, Free and the kernel equal G14 at every split. One run, 20 seconds.
