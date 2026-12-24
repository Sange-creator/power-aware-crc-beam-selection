# G24 report: other ways to renew the sweeps (MEASURED, exploratory, 2026-12-24)

Lookup, lag removed, vehicles in order, one sweep per vehicle. Mean over six sites.

| Arm | Readings | Misses | Sites within the limit |
|---|---|---|---|
| Window 25 + 19 (G17) | 7.9 | 9.6% | 5 |
| **Growing map, newest 19 calibrate** | **7.1** (9.4% fewer) | 9.7% | 5 |
| Growing map and calibration | 7.1 (9.7% fewer) | 9.9% (B 11.6%) | 5 |
| ACI 0.05 on the window | 9.0 | 9.4% | 6 |
| ACI 0.02 on the window | 8.3 | 8.8% | 6 |
| ACI 0.05, sweeps never renewed | 11.5 | 9.8% | 6 |

Both growing arms meet the rule set before the run. The paper recommends the growing map: it is as short as the other and misses less at B. ACI needs more readings, as 19 sweeps make its steps coarse. Its sixth site is F at 16.8% misses with 4 later drives and a wide error bar, not a success.

Limits: used sites; the longest record has 194 later drives, so very old sweeps were never tested. The window arm equals G22 exactly (checked in the code).
