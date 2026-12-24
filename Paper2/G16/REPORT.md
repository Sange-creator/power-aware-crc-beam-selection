# G16 report: fewer sweeps, drive order, reading noise (MEASURED, 2026-12-24)

> **Note 2026-12-24 (E30):** Site B here includes the 6.5 m recording lag of scenario 3. Repeated without it in G22 (`Paper2/G22/REPORT.md`).

## Outcome
| Arm | Lookup safe at | Lookup at least 10% shorter at | Verdict |
|---|---|---|---|
| 6 + 9 sweeps | 6 of 6 | 0 of 6 | not enough local data |
| 6 + 19 | 6 | 0 | not enough |
| 12 + 9 | 6 | 3 | not enough |
| **12 + 19** | 6 | **4** | passes, cheapest one seen (31 sweeps) |
| 25 + 9 | 6 | 5 | passes (34 sweeps) |
| 25 + 19 (standard) | 6 | 5 | passes |
| 25 + 39 (4 sites) | 4 of 4 | 3 of 4 | not judged, sites missing |
| **Drive order, 25 + 19** | **3 of 6: fails** | 6 (three of them unsafe) | **limit of the claim** |
| Noise 0.2 dB | 6 | 5 | passes |
| Noise 0.5 dB | 6 | 5 | passes, but 12.4 instead of 8.4 readings |

## The failure: later drives
Sweeps from the first 25 drives, tests on all later ones. Target 10%.

| Misses | A | B | E | F | H | C |
|---|---|---|---|---|---|---|
| **Lookup** | **13.3%** | **22.8%** | 6.9% | **16.6%** | 7.8% | 6.4% |
| Kernel | **19.9%** | **38.0%** | 8.4% | **36.4%** | 7.9% | 6.5% |
| Chosen fixed search | 3.5% | 4.7% | 4.5% | 7.9% | 10.2% | 5.7% |
| Free | 6.7% | 4.9% | 5.5% | 5.4% | 7.0% | 6.0% |

**The random splits of G13 to G15 hid this.** With mixed drives the calibration sweeps look like the test. In order they do not: the guarantee needs exchangeable requests. Searches without position are hardly affected.

**Likely cause (`why.py`, after the result):** the relation between position and best beam moves within a site. At A the best beam shifts by about 5 beams between the first and the second half of the drives, which are different recording sessions. At B the misses of Lookup grow over the later drives, from 10% to 34%. At F there are only 4 later drives. Whether GPS error, a moved vehicle antenna or the scene causes the drift was not tested.

## Other findings
- Break-even against the best rival with 25 + 19 sweeps: 550 to 1,650 requests, never at B.
- **The kernel needs less local data.** With 6 + 9 sweeps it averages 9.8 readings against 11.9 for the chosen search and 12.6 for Lookup, though it loses at B and C. Seen after the fact; its prior comes from A, B and E. It also suffers most in drive order.
- Our expectation that 0.5 dB noise breaks the target was wrong; the lists become longer instead.

## Limits
The test drives in drive order are fixed, so SE over role draws is too small. Order is confirmed by clock times only at College Ave. A, B and H change scenario inside the test set. Noise was drawn once per recorded sweep.

## Checks
The standard arm equals G15; in drive order every test drive comes later than every sweep used. Run once.
