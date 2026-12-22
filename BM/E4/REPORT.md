# E4 report: one-shot confirmation on College Ave

**Date:** 2026-12-22. **Approved by the owner** the same day.
**Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before the code (6b4bd6b). **Code:** [e4.py](e4.py), frozen before any beam data was read (fe1d728).
**Data:** MEASURED DeepSense 32, 33 and 34: 11,655 samples, 64 drives. **Unseen until this run. Run once.**
**Files:** [summary.txt](summary.txt), [results.csv.gz](results.csv.gz), [run.log](run.log), [REVIEW.md](REVIEW.md). Runtime 168 s.

> **Correction note, 2026-12-22 (Review 3, ERRATA E16–E20):** the results below are unchanged, but the baselines were weak. A plain grid at 16 readings ties F8 here (0.0079 / 0.0023), and a 17-reading search misses 0.0018 / 0.0000. C-H2 and C-H3 should not be used as evidence of a practical gain.

## Result in short

All three confirmatory pass rules hold at both towers. Two are statistically confirmed; the third is just short of it.

| ID | Statement | CA1 | CA2 | Holm p | Verdict |
|---|---|---|---|---|---|
| C-H1 | P keeps the 2% miss target | 0.0156 (limit 0.0227) | 0.0074 (limit 0.0215) | 0.0003 | **Confirmed** |
| C-H2 | Our ranking beats coarse search at 16 readings | 0.0086 vs 0.0216 | 0.0022 vs 0.0125 | 0.0006 | **Confirmed** |
| C-H3 | Under 20 readings, miss within 0.02 of C4 | 15.27 readings, 0.0156 vs 0.0000 | 15.95 readings, 0.0074 vs 0.0000 | 0.0505 | **Passed, not statistically established** |
| C-H4 | Cheap calibration from phone reports (secondary) | 26.06 amortised readings | 22.90 | – | **FAIL**, as expected in advance |
| C-H5 | Validity with random drives (secondary) | 0.0166 (limit 0.0212) | 0.0160 (limit 0.0211) | – | PASS |
| C-H6 | Control per observable bin (secondary) | worst bin 0.0703 (limit 0.13) | 0.0256 | – | PASS |

- The C-H1 p-value tests a miss rate of 0.04 or more. It does not prove that the miss rate is below 0.02.
- C-H3's p-value fails only on the miss part at CA1. C4 never missed there, so the question becomes whether P's miss is below 0.02. The readings part is clear.

## Arm T (time order, primary): miss [95% interval] / readings

| Method | CA1 | CA2 |
|---|---|---|
| P (conformal K) | 0.0156 [0.0108, 0.0210] / 15.27 | 0.0074 [0.0041, 0.0113] / 15.95 |
| F8 (fixed top 8) | 0.0086 [0.0060, 0.0116] / 16.00 | 0.0022 [0.0010, 0.0037] / 16.00 |
| C8 (coarse) | 0.0216 [0.0152, 0.0287] / 15.99 | 0.0125 [0.0051, 0.0231] / 15.96 |
| C4 (coarse) | 0.0000 / 20.00 | 0.0000 / 19.99 |
| BOR (borrowed K) | 0.0051 [0.0033, 0.0074] / 18.57 | 0.0013 [0.0005, 0.0024] / 18.57 |
| CR (phone reports) | 0.0024 [0.0013, 0.0038] / 25.11 | 0.0008 [0.0004, 0.0015] / 21.87 |

Arm R gives the same picture (`summary.txt`).

## What this means

1. **The method carries over to a new street and new hardware.** The model never saw this site. With 6 + 49 local sweeps it kept the target.
2. **The ranking advantage is real but smaller than on dev.** It misses 2.5 and 5.6 times less often than coarse search, against about 4–22 times on dev scenarios 1–4 (E1).

## What this weakens (descriptive, not pre-registered tests)

1. **Borrowed calibration did not fail here.** It missed 0.0013–0.0051, at about 3 more readings than P. Under-protection by borrowed K in this formulation is therefore seen at one tower only (dev tower E). The supported claim is that borrowing gives **no assurance**, not that it usually fails.
2. **A fixed top 8 did better than the calibrated list.** P − F8 miss is +0.0070 [0.0038, 0.0110] at CA1 and +0.0052 [0.0027, 0.0083] at CA2, at nearly equal readings. F8 failed only at dev tower E (0.053). Calibration works as **insurance** for hard sites; it did not improve performance here.
3. **The ranking advantage is about the 1 dB miss only.** In mean power loss, coarse search is no worse: F8 − C8 is +0.017 dB [0.003, 0.032] at CA1 and +0.011 dB [−0.014, 0.028] at CA2. With the noise floor subtracted, the miss rates tie at CA1 (0.0494 vs 0.0499).
4. **Floor-subtracted misses of P are well above 2%:** 0.069 at CA1 and 0.025 at CA2.
5. **Single draws vary.** P misses more than 4% in 8% of draws at CA1 and 1.5% at CA2.

## Limits

- College Ave is **one independent site**: the two towers are 66–68 m apart.
- Arm T has only 10 and 8 test drives, so its intervals are approximate.
- Arm T tests order **within one recording session**. The gap between the last early drive and the first test drive is about 105 s at CA1 and 25 s at CA2. It is not a day-to-day test.
- It is the same dataset family (DeepSense) and the same city as most dev sites, though with different hardware (testbed 5).
- 0.94% of samples had missing beams, filled as the protocol says. For those samples the fill uses all 64 beams, including beams the method would not have read.
- College Ave is **no longer unseen**. Nothing may be tuned on it.

## Consequences

- Kill rule K4 is met: everything above is reported, including the failure and the weakening results.
- The claims ledger ([../CLAIMS.md](../CLAIMS.md)) is updated: claims 2, 3 and 6 are stronger; claims 1 and 5 are narrower.
