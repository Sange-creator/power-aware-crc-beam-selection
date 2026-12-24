# G22 protocol: main results with position lags removed (MEASURED)

Written 2026-12-24 after G21, before any rerun. P0 checked lags only in scenarios 1 to 4 and 7. Six used sites, exploratory.

1. **Audit** all 11 scenarios with P0's measure: the lag L within 20 samples (beam at t with position at t + L of the same drive) that gives the largest rank correlation between bearing and best beam.
2. **Correction rule, fixed now:** a scenario is corrected if the correlation gains more than 0.01 (P0's rule) **and** the lag is at least 3 m of driving. Smaller lags are left alone, being within GPS error. Samples without a partner are dropped.
3. **Rerun** with corrected positions, nothing retuned: G15 (random splits, all rivals), arm T of G16 (drive order, random roles) and G17 (rolling, k = 1 and never).

**What the paper shows.** Both versions. The corrected one becomes the main table, because the lag is a fault of the recordings and not of the method, and the recorded one is printed next to it at every site that changes. The correction uses the beam data of the scenario, so it is a repair of a dataset and not a step a base station could take on day one. That is said in the paper.

Marks as before: Lookup at least 10% fewer readings than the best rival at 4 or more sites (C1); within 10% + 2 SE at 5 or more sites with one sweep per drive; and, for the claim that sweeps go stale, **over the limit at 2 or more of 6 sites when never refreshed (G17 windows). If not, that claim is dropped to a remark.** Before correction it was 2 of 6 (B, F).

## Part b, added 2026-12-24 after part a and before these reruns
For consistency every other test quoted in the paper is repeated with the lag removed, nothing else changed: borrowed lengths (G14), numbers of sweeps and noise (G16), parts of the method (G18, random splits), other targets (G19). The marks are those of the original protocols. In particular: **if the borrowed length for Lookup no longer fails at B, the paper drops the statement that borrowing can miss 27% at a site**, and says that the failure was due to the recording fault.

## Part c, added 2026-12-24 before its run
The refresh tests quoted in the paper (one sweep every 2 or 4 vehicles, G17; renewing only the map or only the calibration sweeps, G19) are repeated with the lag removed, unchanged otherwise. The paper quotes only these numbers from then on.

## Part d, added 2026-12-24 before its run: is the repair selective?
A referee can say that only the lag that hurts us was repaired. Sensitivity test: the best lag of the audit is removed in **all** scenarios, however small (2: -4, 3: -6, 4: +1, 7: -1, 5: -5, 8: -4, 9: -2, 32: +1, 34: +3 samples). Random splits and one sweep per vehicle, as in part a. Reported in the paper in one sentence whatever it shows; the main results stay with the rule of part a. If Lookup is then at least 10% shorter at fewer than 5 sites, the paper says that the result depends on the repair rule.
