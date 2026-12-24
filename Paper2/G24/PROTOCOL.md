# G24 protocol: is the rolling window the right way to renew? (MEASURED)

Written 2026-12-24 before any run. A referee will ask why the oldest sweeps are thrown away, and why the known method for changing data, adaptive conformal inference (ACI, Gibbs and Candes 2021), is not compared. Lag-corrected data of G22, six used sites, exploratory, Lookup, vehicles in order, one sweep per vehicle, 100 draws (30 at H), same test rows as G17.

| Arm | Map | Length |
|---|---|---|
| Window (G17) | 25 sweeps before the newest 19 | newest 19 |
| Growing map | all sweeps before the newest 19 | newest 19 |
| Growing both | the first 25, then new sweeps go to map and calibration in turn; nothing dropped | all calibration sweeps |
| ACI on the window | as Window | as Window, but the target follows a <- a + g(0.10 - miss), where miss is whether the used length failed on the sweep of the vehicle just served; g = 0.05 |
| ACI, never renewed sets | first 25 | first 19, target adapted as above |

g = 0.05 is fixed now; 0.02 is reported for information.

**Reading.** An arm replaces the window as the recommended upkeep in the paper only if it is within 10% + 2 SE at as many sites and needs at least 5% fewer readings on average. Everything is reported. Expectation: the growing map is a little shorter and equally safe; ACI changes little, since 19 sweeps give a coarse length.
