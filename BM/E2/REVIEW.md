# E2 review: adversarial check (TWC-reviewer role)

**Date:** 2026-12-22.
**Checked:** `e2.py`, `summary.txt` and `results.csv.gz` (uncommitted) against [PROTOCOL.md](PROTOCOL.md) (commit 2c942b0).
**Data:** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7. These are development evidence only.

## Bottom line

- No FATAL problems were found.
- All five pre-registered verdicts stand: **H1 PASS, H2 FAIL (0/5), H3 FAIL (0/5), H4 PASS, H5 PASS.**
- H2 and H3 fail because of how the protocol was designed, not because of a code bug. The passes for H1, H4 and H5 follow almost automatically from E1 (see M2), so they add little new evidence.

## 1. Line-by-line check against the protocol

| Item | Protocol | Code | OK? |
|---|---|---|---|
| Report | top-N of all 64, d_i = P_best,dB − P_i,dB | `report_parts`: stable argsort of all 64 beams, d in dB from the true maximum | yes |
| Bins and certification | bin [mq, (m+1)q); certify if (m+1)q ≤ x; q = 0: d ≤ x; best always certified | `certified`: m = floor(d/q), (m+1)q ≤ x; slot 0 is always True | yes |
| S_c | 0 if a certified beam is in Set-B; otherwise the rank in the MLP-B order over Set-A \ Set-B | `pos64` and `censored_score`, using the same `order` (argsort of fine-tuned logits over NONB) as FULL | yes |
| Conformal quantile | ⌈(1−α)(n+1)⌉-th smallest | `e1.conf_K`, unchanged; at n = 49 and α = 0.02 this is the 49th, the maximum | yes |
| Amortised readings | (1 − p)R + 64p, p = 49/H; H = 2000 is primary | `amort`, applied to pooled R | yes |
| C4 / C8 | 20 / 16 | `e1.COARSE` (4,2) and (8,4); measured means are 20.00 and 16.00 | yes |
| Arm T | order-forward, as in E1 | copied from `e1.designs`, early half per scenario | yes |
| Seeds | different from E1 | split seed base 99_000 (E1 used 88_000). Model seeds 0, 1, 2 are the same as E1, as intended (frozen method). | yes |
| Pass rules H1–H5 | section 5 | `summarize`: H1 and H4 at tower level, H2 within 2.0 readings, H3 below 20 and miss ≤ 0.03 at H = 2000, H5 with 0 violations and 0 certified-but-not-good beams | yes |
| Training | E1 settings | pretrain 4000 steps, lr 1e-3, batch 256; fine-tune 600 steps, lr 1e-2 (from the e1 constants) | yes |

## 2. Independent re-implementation

**Scope:** splits 0–29 for every tower, both arms, x ∈ {1, 2}, α ∈ {0.02, 0.05}, and the methods FULL, N4q2, N4q0, N4q1, N2q1, N2q2 and N1q0. Certification, S_c, the full score S, the quantile, the served beam and miss were all re-implemented with per-sample loops. The only parts imported from `e1` were the loader and the MLP training functions.

**Result:** all **8,400 of 8,400** per-split rows match on K, n_test, readings and miss. My own lemma check found 0 cases of S_c < S.

Pooled values over these 30 splits (arm R, α = 0.02, x = 1):

| Method | Scenario | Miss | Mean readings |
|---|---|---|---|
| N4q2 | s1 | 0.0016 | 26.665 |
| FULL | s3 | 0.0166 | 13.868 |
| N4q0 | s7 | 0.0114 | 22.597 |
| N2q1 | s2 | 0.0005 | 22.448 |
| N4q2 | s7 | 0.0017 | 31.909 |

Each value is identical in mine and in E2.

**Re-pooled from `results.csv.gz` (all 1000 splits):**
- These summary numbers were reproduced exactly: FULL, N4q2, N4q0, C4 and C8 per scenario; N4q2 at tower level in both arms; all amortised values at the four horizons.
- **N4q2 equals N1q0, N1q1, N1q2 and N2q2 in 100% of split rows at x = 1.** N4q0 equals N4q1 in 100% of rows.

## 3. Findings

### FATAL
None.

### MAJOR

**M1. The primary configuration is degenerate at x = 1 dB, by protocol design.**
- With q = 2 the smallest bin upper edge is 2, which is greater than 1. So N4q2 certifies only the best beam, and S_c is simply the rank of the best beam. K then becomes a conformal "include the best beam" list, which is a stricter target than "within 1 dB".
- This explains the cost of about 11–14 extra readings and the miss of about 0.1%.
- This could have been seen from the protocol before running. The pre-registered H2 and H3 FAIL verdicts **stand**.
- The honest wording is: *with 3GPP-style 2 dB differential reports, censored calibration at a 1 dB KPI reduces to best-beam-rank calibration and loses the efficiency.*
- Any choice of q or x made now would be post hoc and **exploratory only**. This applies to:
  - N4q0 / N4q1: 17.5–17.9 amortised readings at s1–s4;
  - x = 2 dB, where N4q2 certifies beams.

**M2. H1, H4 and H5 are near-tautological. The claim must be scoped to match.**
- S_c ≥ S holds sample by sample. So K_c ≥ K_FULL on the same calibration set, and the censored miss is at most the FULL miss in every split. Validity is therefore inherited from E1; it is not new evidence.
- The lemma's guarantee still rests on E1's **block exchangeability**: up to 3 samples per calibration drive, while the test uses all samples. Arm T is not exchangeable at all.
- The guarantee also assumes the report is error-free. Here the report and the ground truth come from the same measured powers, so UE measurement noise and errors in reporting the best beam are absent by construction. With real reports the certified set may not be a subset of the good set.
- The miss of about 0.001 against α = 0.02 shows heavy over-coverage, not tightness.

**M3. Amortisation accounting.**
- The protocol counts only the n = 49 probes. The 6 fit sweeps are also full 64-beam sweeps and are omitted.
- Each censored probe is still charged 64 readings, so in this model censoring saves no readings. The E1 motivation of "no 49 full sweeps" is not represented.

Readings at H = 2000 for s1 / s2 / s3 / s4 / s7, counted three ways:

| Method | p = 49/H (protocol) | p = 55/H (adds fit sweeps) | Overhead form, R + 64·55/H |
|---|---|---|---|
| N4q2 | 27.10 / 27.09 / 28.26 / 28.27 / 35.44 | 27.22 / 27.20 / 28.37 / 28.38 / 35.53 | 27.94 / 27.92 / 29.12 / 29.13 / 36.48 |
| FULL | 16.74 / 16.80 / 15.85 / 15.86 / 22.02 | 16.88 / 16.94 / 16.00 / 16.00 / 22.15 | 17.31 / 17.37 / 16.40 / 16.41 / 22.73 |

The H3 verdict does not change under any of the three ways.

FULL would satisfy the H3 rule at s1–s4. It is not the pre-registered configuration, so this result is **exploratory**. At H = 500, FULL is 19.5–20.9 even with p = 49/H.

### MINOR

**m1.** The H1 "SE" is the Monte Carlo SE across splits, about 0.0001. The bound is therefore effectively α. This is the same as E1 and does not matter here.

**m2.** H is applied through the formula. Arrivals were not simulated in order. This is the literal reading, as stated in implementer deviation 3.

**m3.** N4q0 and N4q1 are identical at x = 1 (d < 1 vs d ≤ 1). The q = 1 sensitivity adds nothing at x = 1.

**m4.** `REPORT.md` and the project records (LOG, DECISIONS, PROJECT) are not yet written. CLAUDE.md rule 8 requires them.

## 4. Blinding guard

- `e1` is imported, which installs `guarded_load` with ALLOWED = {1, 2, 3, 4, 7}. The data root must be `Gathered_data_DEV`.
- `run_tower` re-installs the guard inside each spawned worker.
- The only data access is `calibrate.load`.
- I confirmed that `load(6)` raises.
- `run.log` shows that only scenarios 1–4 and 7 were loaded.
- **The guard is OK.**

## 5. What may be claimed

**May be claimed (development evidence):**
- Conformal K calibrated from censored top-N reports remains conservative at every tower: miss of 0.05–0.15%, arm T included.
- This follows from S_c ≥ S, which was verified in 7,938,000 checks and independently.

**May not be claimed:**
- That censoring is cheap: it costs +10.6 to +13.8 readings.
- That the method beats C4 once probes are counted.

**Required framing:** under the protocol's decision rule, efficiency must be stated as "given a calibrated cell", and the abstract must say so.
