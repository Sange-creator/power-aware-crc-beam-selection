# G22 report: main results with position lags removed (MEASURED, exploratory, 2026-12-24)

**Audit:** only scenario 3 meets the correction rule (6 samples, 6.5 m, correlation 0.80 to 0.96). The other ten have lags of at most 2.4 m and are left alone. Only Site B changes in what follows, apart from small changes through the data of other sites used by the rivals and the kernel.

| | As recorded | Lag removed |
|---|---|---|
| B, random splits: Lookup / best rival | 12.2 / 11.4, 6% more | **10.1 / 11.3, 11% fewer** |
| Sites where Lookup is at least 10% shorter (random splits) | 5 of 6 | **6 of 6**, 11 to 41% |
| B, drive order, never refreshed (G17 windows) | 29.2% | **15.5%**, over the limit |
| B, one sweep per drive | 10.5%, 13% fewer readings | 9.7%, 17% fewer |
| Sites over the limit, never refreshed | 2 of 6 (B, F) | 2 of 6 (B, F) |
| Sites over the limit in the random-role test (G16, arm T) | 3 (A, B, F) | 3 (13.3, 15.1, 16.6%) |
| Sites within the limit and shorter, one sweep per drive | 5 of 6 | 5 of 6 |

**Later note (G25):** these are means over 100 splits. With 500 splits the savings are 11 to 37%, and the paper uses those.

## By the marks
C1 holds at 6 of 6. The rolling window holds at 5 of 6. "Sweeps go stale" keeps its mark with 2 of 6, but one of the two is F with 4 later drives, so it rests mainly on B, and on A in the other test. **It should be stated as "can", with these numbers.**

The lag itself teaches something: a timing fault present in one session and not in the next pushed misses to 29%, and one fresh sweep per vehicle brought them to 10.5% without anyone knowing of the fault.

## Limits
The correction was found from the beams of the scenario. B's saving of 11.1% is just above the 10% mark. Nothing was retuned.

## Parts b and c: all other quoted tests, lag removed
| Test | As recorded | Lag removed |
|---|---|---|
| Borrowed length, Lookup at B | 26.8% misses | 15.2%, still over the limit; 1 of 6 sites fails as before |
| 12 + 19 sweeps: sites with 10% saving | 4 | 4 |
| 6 local sweeps | 0 | 0 |
| 0.5 dB reading noise: sites with 10% saving | 5 | 5 (11.9 against 14.7 readings) |
| 5% target / 0.5 dB / 3 dB tolerance | 4 / 5 / 3 | 4 / **6** / 3 |
| Plain position list / with grid and climb | 17 to 19 / 8.3 | 16 to 18 / 7.8 to 8.0 |
| One sweep every 2 / 4 vehicles: sites within the limit | 5 / 4 (B fails at 4) | 5 / 5 |
| Only map / only calibration renewed | 5 / 5 | 5 / 5 |

By the plan of part b the borrowing statement stays, with the smaller number. Files: `rerun_*.txt`, `partc.py`.

## Part d: is the repair selective?
With the best lag removed in all scenarios, however small, Lookup saves 12 to 40% at 6 of 6 sites (A 32, B 13, E 12, F 40, H 32, C 30%). In drive order it stays within the limit at 4 sites when never refreshed and at 5 with one sweep per vehicle, as before. **The result does not depend on repairing only scenario 3.** `alllags.py`, `rerun_alllags.txt`.
