# E3 adversarial review (SIMULATED data only)

Date: 2026-12-22. Reviewer role: adversarial checker. I read `PROTOCOL.md` (commit c53dc3d), `e3_build.py`, `e3.py`,
`summary.txt`, `run.log`, `towers.csv`, `build_towers.csv`, `results.csv.gz`, and the references
(`Paper2/AUDIT/simulation.md`, `Paper2/G1/build.py`, `Paper2/G0/headroom.py`, `BM/E1/e1.py`, `Sim/noise_floor_fit.py`).
I changed nothing except adding this file. The check scripts are in the session scratchpad (`e3rev/beams.py`,
`repro.py`, `hyp.py`), not in the repo. No locked city, no DeepSense data, no downloads.

**Bottom line.** I found no code bug. Every number I recomputed matches. The verdicts stand under the protocol as
written: H1 PASS, **H2 FAIL (K5 triggers)**, H3 PASS, H4 PASS, H5 PASS. There is one MAJOR problem with what the
fidelity gate means (M1). The floor is still about 35 dB lower than the fitted floor, so the rebuilt simulation is not
"DeepSense-like".

## Independent recomputation

| Check | Result |
|---|---|
| Beam powers from raw DeepMIMO paths. I used my own steering-vector code, not `array_gain`, on 80 random kept users at each of 3 towers: Phoenix bs0, Santa Clara bs1, San Diego bs0 (240 users) | Max error 6e-8 of the row peak (float32 rounding). Best beam agrees for 100% of users. |
| F2 yaw and kept set, recomputed (same 3 towers) | Identical: 120°, 300°, 0°. Kept 2285, 18069, 16941. |
| F3 offsets (`default_rng(31)`, 51 draws) and median clean peak | Identical to the npz files. |
| F1 rule | Matches the protocol formula: Σ over paths of path power × \|AF\|², 16 elements, 64 beams uniform in sin over ±60°, behind-array paths zeroed. |
| Reproduced from scratch at Phoenix bs0 and Santa Clara bs1, splits 0, 3, 6: LOCO pretrain (seed 0), 6-user fine-tune, my own score and quantile code; CONF K, CONF miss, FIXK-8, C4 and C8 miss | **30 of 30 numbers equal `results.csv.gz`** to 5 significant digits. Examples: Santa Clara bs1 s3: K = 21, miss 0.0020, FIXK-8 0.044, C4 0.022, C8 0.0885. Phoenix bs0 s3: K = 5, miss 0.0405. |
| H1 to H5 recomputed from `results.csv.gz` (pooled misses / pooled test users) | Same as `summary.txt` for primary, floor0, floor-25 and old. |
| Borrowed K excludes the target city | An assert in the code checks this. Also, Kb is identical for all 3 towers of a city in each split (max 1 unique value), as it should be when the whole city is excluded. |
| SIM-4 reference values (old yaw) | Phoenix bs0 0.81, Los Angeles bs0 0.54, Columbus bs1 0.30, Denver bs1 0.24. All equal to the audit. |
| SIM-3 reference values | Old max-of-4: within1 = 1. New 16-element codebook: within1 = 2. This agrees with the audit ("1 to 2" against "2 to 5"). |

## Line-by-line against PROTOCOL

- **Codebook, power sum, yaw, floor seed, coverage cut:** implemented as written. The coverage cut is
  `peak >= floor` (and `floor + 5 dB` for cut5).
- **Leave-one-city-out:** `city != hold_ci`, with an assert. My bit-exact reproduction used the same filter.
- **Fit, calibration and test sets:** disjoint (assert), 6/49/≤2000.
- **Pass rules:** coded exactly as in protocol §3. H2 is on pooled tower miss: > 0.04 and < 0.01, each needing ≥ 10% of towers.
- **Locked-city guard:** present in both scripts.
- **Frozen pieces equal e1.py:** conf_K, served_curve, scores, net, inputs, pretrain/fine-tune settings, and COARSE C4 = (4, 2), C8 = (8, 4).

## Findings

### FATAL
None.

### MAJOR

**M1. The floor is not the fitted floor, so the fidelity gate passes only nominally.**
- The protocol (F3) sets the floor at "median clean peak + [−6, 0] dB". The implementer took the median over all kept
  users, which is the literal reading.
- The [−6, 0] dB range in `Sim/noise_floor_fit.py` was fitted on a different population: users within 10 dB of the
  site's p95 peak.
- Over the 51 towers, the median peak of that population is **35 dB** (median; range 3 to 68 dB) above the median used by E3.
- So the E3 "primary" floor sits about 35 dB below the fitted floor. That is lower even than the old −25 dB setting, measured in the fit's own reference.
- The symptoms:
  - peak/median is 20.7 dB, against 2.1 to 7.1 dB measured;
  - the median number of beams within 1 dB is 2 (26 towers at 2, 25 at 3), against 4 to 6 measured;
  - about 44% of users are dropped, because a floor near the all-user median cuts about half of them by construction.
- With the floor at −1 dB on the fit population, I get a peak/median of 3.5 dB.
- The audit's SIM-1 compared the two references without noticing the difference. The protocol inherited the mismatch.
- **H1 stands under the literal rule.** But E3 cannot claim that the rebuilt simulation matches DeepSense. It is a
  high-SNR, strong-user regime. Under the protocol's own decision logic it should be described as a stress test.
  The floor sweep (0 to −25 dB) never reaches the realistic regime, because every sweep value uses the same reference.

**M2. Fine-tuning hurts the ranker.**
- Top-1 on the target tower is 0.59 before fine-tuning (seed 0, all users) and 0.22 after (test users, mean over towers).
- The method is frozen from E1 (600 steps, lr 1e-2, 6 labels), so this is not a bug, and H5 still passes.
- But no E3 result can be read as "the fine-tuned MLP-B is a good ranker". Part of the variation in CONF K between towers may come from overfitting during the fine-tune.
- This should be reported. Changing the method needs a new protocol.

**M3. H2 fails by a narrow margin, but in the same direction everywhere.**
- 3 of 51 towers are above 0.04: Philadelphia bs1 0.095, San Diego bs2 0.084, Chicago bs0 0.044. A pass needed 6.
  Two more towers sit between 0.035 and 0.04.
- H2 fails in all 7 settings, including the old pipeline (0.078 / 0.235). So the K5 failure is **not caused by the fixes**.
- I tested whether the H2 pattern is an artefact:
  - Borrowed miss tracks the tower's own conformal K (r = 0.92). That reflects how hard the tower is.
  - It does not track behind-array share (r = −0.03), kept users (r = 0.05) or fine-tune accuracy (r = −0.13).
  - The highest tower, Philadelphia bs1, has only 1386 kept users. But its miss is a population quantity (200 splits), not noise.
  - Yaw failures do not drive it. Phoenix bs0 is now 0% behind and has borrowed miss 0.001. San Francisco bs0 (0.35 behind) has 0.020.
- **The K5 verdict stands.** Caveat: it is conditional on the M1 high-SNR regime, and on borrowed-K transfer under this method.

### MINOR

1. **The implementer note is wrong in two places, though `summary.txt` is right.**
   - "Borrowed K is about 15–16 at every tower" is wrong. Kb is 9.0–9.5 on average (7–12 per split). 17.0–17.4 is the
     number of readings (8 + K).
   - "Highest misses at Santa Clara bs1, Philadelphia bs1 and San Diego" is wrong. They are Philadelphia bs1, San Diego bs2
     and Chicago bs0. Santa Clara bs1 is 0.023.
   - Do not carry either statement into REPORT.md.
2. **H3 is close to guaranteed by construction.** Users are sampled i.i.d. and n = 49 at α = 0.02 gives K = the maximum
   calibration score, so a mean miss of about 0.015 is expected. It shows that the code is correct, not that the
   method is robust under shift.
3. **The yaw rule is power-weighted, which favours near users.** Two towers got worse: San Francisco bs0 went
   0.12 → 0.35 and Indianapolis bs0 went 0.02 → 0.16. The rule as written was followed. Report it.
4. **SNR strata:** the < 3 dB bin is empty by construction, because the floor is added and peak ≥ floor. The strata
   say nothing about low SNR.
5. **S90 for H1** pools test users that are resampled across splits, so the same user is counted many times. The
   effect on the median is negligible, because the threshold of 32 is far from 5.
6. **Missing outputs:**
   - REPORT.md is missing.
   - The records (`docs/LOG.md`, `DECISIONS.md`, `DATA.md`, `PROJECT.md`) are not updated (CLAUDE.md rule 8).
   - `.gitignore` does not cover `e3_bs*.npz`.

## What may be claimed (all SIMULATED, never pooled with measured)

- The rebuild implements fixes SIM-1 to SIM-4 as the protocol states them, and it is numerically verified. The yaw fix
  removes the Phoenix bs0 and Los Angeles bs0 artefacts.
- **K5 triggers.** Drop all simulation-based heterogeneity claims, including the G2 tower ICC story. Under borrowed K,
  only 3 of 51 towers exceed 2α. The result is the same in every floor and cut setting, and in the old pipeline.
- Local conformal K holds per tower when users are i.i.d. (mean miss 0.0148, worst tower 0.020). It uses about 18
  readings on average, against 20 for C4.
- At 16 readings, FIXK-8 beats C8 at 50 of 51 towers. This qualitatively replicates E1's ordering.
- **Not claimable:**
  - that the simulation matches DeepSense statistics (M1);
  - that MLP-B fine-tuning helps (M2);
  - any statement about low-SNR users.
