# Audit: measured-data pipeline (MEASURED, DeepSense dev scenarios 1, 2, 3, 4, 7 only)

Auditor role: senior reviewer. Date 2026-12-22. Read-only; no repo file changed. No locked data
(5, 6, 8, 9, College Ave, DeepMIMO test cities) was opened. Check scripts lived in the session
scratchpad and used the repo's own functions (`Week3/calibrate.load`, `Week6/difficulty.profile/labels/quantile`,
`Paper2/G2/g2c_real`).

## Summary

The loading code itself is clean: correct power file, calibrated GPS for 3 and 4, lat/lon order,
0-based beam indices used internally only, linear power, sequence-level units in every later week.
The problems are in **what the evaluation design can and cannot show**, and they hit the headline table
of `Letter/L2_REPORT.md` and the P0 checks. Three are MAJOR, three MINOR.

| ID | Severity | One line |
|---|---|---|
| DATA-01 | MAJOR | Tower E is mostly flat-profile samples; on samples with a real peak the 10% target is missed at 16% |
| DATA-02 | MAJOR | "95% sequence bootstrap" CIs for local calibration ignore calibration-draw randomness; the Group E flag (11.3%) is a Monte Carlo artefact (true 9.3%) |
| DATA-03 | MAJOR | Random permutation of drives makes local validity hold by construction; time-forward calibration at scenario 4 misses 12.3% |
| DATA-04 | MINOR | Scenario 5's base station is 38.6 m from site A's; independence of the Week 8 confirmation is unverified |
| DATA-05 | MINOR | Week 2 picks fine-tune settings with a random-row split (rule 4) |
| DATA-06 | MINOR | Week 1 scripts load scenarios 5, 6, 8, 9; "6 is still unread" is not literally true |

## DATA-01 (MAJOR): the miss guarantee is mostly earned on flat-profile samples at tower E

- Where: the score definition, `Week6/difficulty.py:47` `good = power >= power.max(1, keepdims=True) * 10 ** -0.1` (raw power, includes the floor). The same in `Week5/budget.py:33-34`, `Letter/l2_runs.py` (via w6.labels), `Paper2/G2/g2c_real.py:68`.
- Data fact (scenario 7): 53.6% of samples have their strongest beam **less than 3 dB** above the median
  weakest-beam level (0.068); 97.7% are below 6 dB; in 21% of samples ≥ 32 of 64 beams are "within 1 dB of the best".
  Scenarios 3/4 have 11%/23% below 3 dB; scenarios 1/2 about 4.5%.
- Effect (lookup, 6 fit + 9 cal, local split CP, 1,500 splits): miss by peak-over-floor of the test sample

  | scenario | all | peak ≥ 3 dB (share) | peak ≥ 6 dB (share) | peak < 3 dB |
  |---|---|---|---|---|
  | 1 | 9.8% | 10.0% (96%) | 10.2% (80%) | 4.6% |
  | 2 | 9.4% | 9.7% (96%) | 9.9% (84%) | 2.5% |
  | 3 | 9.2% | 9.9% (90%) | 10.3% (42%) | 3.2% |
  | 4 | 9.3% | 10.8% (81%) | 13.2% (36%) | 3.1% |
  | 7 | 9.2% | **15.9%** (46%) | 17.2% (3%) | 3.4% |

- Meaning: the marginal 10% holds, but at tower E it is bought by flat-profile samples where almost any list
  "succeeds". For users with a clear best beam the tower misses 16%. P0's "floor" variant (subtract the floor, keep
  a 1 dB tolerance) is a robustness check of the marginal claim, not of this conditional failure.
- Affects: `Letter/L2_REPORT.md` headline row "Local, lookup" E 11.3% / 30 and claim 4 "local calibration with
  9 sweeps holds at all towers"; `P0/summary.txt` C2/C3. Also makes tower E a weak test of power-awareness.
- Fix: report miss and list size stratified by peak-over-floor (or restrict to samples with peak ≥ 3 dB as a
  pre-registered secondary population); consider Mondrian (SNR-bin) conditional calibration; state the share of
  flat samples per tower in the paper.

## DATA-02 (MAJOR): intervals for local calibration are too narrow; the Group E flag is noise

- Where: `Letter/l2_runs.py:165-168` aggregates misses per sequence over the 100 fixed splits; `boot()`
  `l2_runs.py:234-237` resamples sequences only. `P0/checks.py:197-215` does the same.
  The per-split calibration draw (which sets k) is held fixed, so its variance (per-split SD 11.3% at E,
  `l2_main/summary.txt` line 35) is not in the interval.
- Evidence: rerunning exactly the L2 local/lookup pipeline at scenario 7 with seeds `1000*t+split`, 100 splits,
  reproduces 0.113. With 3,000 fresh splits the mean is **0.0932 (MC SE 0.0018)**; 100-split block means range
  0.080-0.114. Scenario 4: 0.0933 (blocks 0.082-0.116). The reported CI for E, [10.0, 12.7], excludes the true
  value 9.3%.
- Affects: every "Local" CI in the L2 headline table; the "Group E flag" section ("1.3-point excess");
  "Splits reuse sequences, so the bootstrap is the honest interval" (L2 Limits) is wrong for methods whose cutoff
  is re-drawn per split. Borrowed/source cutoffs are less affected (cutoff fixed per seed), but they still have
  only 3 model seeds, which the bootstrap also ignores.
- Fix: for local methods use ≥ 2,000 splits and a two-level interval (resample sequences, then splits), or report
  MC SE alongside; drop the Group E flag paragraph or restate it as MC noise.

## DATA-03 (MAJOR): random permutation of drives hides within-site time drift

- Where: `Week5/budget.py:56-57`, `Week6/difficulty.py:28-29` `one_per_sequence` returns
  `rng.permutation(...)`; fit/cal/test are then a random split of all drives of the scenario. Used by Week5,
  Week6, Letter L2, P0. Under this design the cal and test units are exchangeable by construction, so
  "local calibration is valid" (H1 in Week5/6/L2, A3 in P0) can only fail through Monte Carlo noise.
- A deployer calibrates on the first drives and serves later ones. Time-forward check (fit+cal drawn from the
  first half of the drives in seq_index order, test on the second half; lookup 6+9; 1,500 splits):

  | scenario | random | time-forward |
  |---|---|---|
  | 1 | 9.8% | 9.6% |
  | 2 | 8.8% | 8.3% |
  | 3 | 9.1% | 9.2% |
  | 4 | 9.5% | **12.3%** (SE 0.3) |
  | 7 | 9.0% | 8.5% |

- Meaning: scenario 4 shows real temporal shift within one site; the guarantee does not carry forward in time
  there. This is a new, publishable observation (shift exists even without changing site) and a reviewer
  objection if missing.
- Fix: add a pre-registered time-forward design as the primary deployment-realistic evaluation; keep the random
  design as the exchangeable sanity check.

## DATA-04 (MINOR, unverified): scenario 5 may not be a separate site from A

- From `Week1/audit.csv` (base-station coordinates only): BS of scenario 5 is **38.6 m** from the BS of {1, 2};
  {8, 9} is 115 m away. `docs/DATA.md:14` lists 5 as its own site. If the routes overlap, the Week 8 confirmation
  on 5 with A among the sources is not an independent site test.
- Fix (owner, since 5 is now used): compare route GPS of 5 with 1/2 and state the result in DATA.md.

## DATA-05 (MINOR): Week 2 tuning uses a random-row split

- `Week2/transfer.py:152-153`: `idx = permutation(len(xy)); pilot, test = idx[:25], idx[25:]` on scenario 2,
  so test rows are neighbours (0.43 m apart) of pilot rows in the same drives. This favours memorising
  fine-tune settings (more steps, higher lr). Tuning only, and Week 2 is not in the headline, but it breaks rule 4.

## DATA-06 (MINOR): Week 1 scripts load locked scenarios

- `Week1/measured.py:5-9` and `Week1/rescue.py:5-9` loop `range(1,10)` and `np.load` the powers of 5, 6, 8, 9
  (shape/finite/min>0 asserts; counts written to `Week1/audit.csv`, which has a scenario 6 row: 915 samples, 12
  sequences). Nothing was tuned on them, but "6 is still unread" (CLAUDE.md, D17) should read "6 was loaded only
  for a shape audit in Week 1", and re-running these scripts touches locked data.

## Checked and found OK (no finding)

- Columns: `unit1_pwr_60ghz` (linear, all > 0, no exact max ties, no duplicate rows); `unit2_loc_cal` for 3, 4
  (calibrated GPS correlates far better with best beam than raw: rho 0.80/0.95 vs 0.47/0.46 at lag 0).
- Coordinates: arrays are (lat, lon); `(pos - bs) * [111320, 111320 cos(lat)]` gives (north, east) metres. The
  111,320 m/deg used for latitude is 0.4% high at 33°N: negligible.
- Beam indices: only argmax/argsort over the 64 power columns; no 1-based beam label file is used.
- Sequence boundaries: in all five scenarios the gap between consecutive drives (8-17 m median) is far above the
  step (0.4-2.2 m); no drive appears split into two ids.
- Grouping: A = {1, 2}, B = {3, 4}, E = {7} held out together in Week3/5/6/L2/G2-c; sequence ids made unique
  across scenarios in `g2c_real.load_group`.
- G2-c fit-sequence leakage: `g2c_real.py:69-70` removes only the 6 fit samples, not their drives. Measured effect
  on M1 area miss is ≤ 0.0005 (A 0.0992 vs 0.0997 with fit drives excluded; B 0.0903 vs 0.0906; E 0.0898 vs 0.0896).
- GPS lag: scenario 3 lag (-6 samples, 6.5 m) is handled by the L2 `--lagfix` sensitivity run; scenarios 2 (-4)
  and 4 (+1) have smaller lags that are not corrected (reported in P0 C1).
