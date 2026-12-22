# E7 report: report-error sensitivity, pooled multi-site baseline, overhead model

**Date:** 2026-12-22.
**Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (53edfb0).
**Data:** MEASURED DeepSense dev scenarios 1, 2, 3, 4, 7 (development evidence).

**Files:**
- Code: [e7.py](e7.py)
- Results: [summary.txt](summary.txt), [results.csv.gz](results.csv.gz)
- Adversarial check: [REVIEW.md](REVIEW.md). An independent reimplementation matched 19,000 of 19,000 per-split K values.

**Runtime and memory:** 3 min, about 1 GB.

## A. Calibration from noisy phone reports

Each reported power has Gaussian error σ dB, and the test is judged on the true powers. Settings: top-4 reports, 1 dB steps, 1 dB criterion. Arm R, tower level.

| σ | Tower A miss / readings | Tower B | Tower E |
|---|---|---|---|
| 0 | 0.010 / 16.9 | 0.006 / 16.3 | 0.013 / 22.4 |
| 1 dB | 0.001 / 25.6 | 0.001 / 29.1 | 0.001 / 41.0 |
| **2 dB (A-H1)** | 0.000 / **39.5** | 0.000 / **51.2** | 0.000 / **57.0** |
| 3 dB | 0.000 / 50.8 | 0.000 / 58.0 | 0.000 / 60.6 |

**A-H1: PASS, but only because the list grows almost to an exhaustive sweep.**

- With noise, reports often "certify" the wrong beam (43–59% of sweeps at σ = 2 dB).
- The safety lemma is broken in 6–8% of sweeps.
- The net effect is still conservative, so the miss rate stays safe.
- Calibrating from reports is therefore safe, but **only cheap with near-perfect reports**.
- The noise model (noise on all 64 beams) is the harsher reading.

## B. Pooled multi-site baseline

The target's 49 calibration scores are pooled with 98 scores from the other towers.

| Tower | POOL miss / readings | LOCAL miss / readings |
|---|---|---|
| A | 0.0006 / 33.1 | 0.014 / 15.8 |
| B | 0.0002 / 34.5 | 0.014 / 14.7 |
| E | **0.029** / 18.9 (CI excludes 0.02) | 0.019 / 20.9 |

**B-H1: PASS (2/3).** Pooling gives no per-site control:
- At towers A and B it wastes about 18–20 readings.
- At tower E it under-covers (2.9%, inside the band but above the target).

This repeats the "borrowed fails" pattern seen in E0 and E6.

## C. Overhead per request

Readings include amortised calibration probes. Scenario s1 / tower-E scenario s7:

| Scheme | H = 500 | H = 2000 | H = 5000 |
|---|---|---|---|
| LOCAL (full-sweep calibration) | 22.0 / 27.2 | 17.3 / 22.5 | 16.4 / 21.5 |
| Censored, error-free (N4q2) | 32.1 / 41.7 | 27.4 / 37.0 | 26.5 / 36.1 |
| Censored, σ = 2 dB (N4q1) | 45.8 / 63.2 | 41.1 / 58.5 | 40.2 / 57.6 |
| C4 (≈ NR hierarchical) | 20 | 20 | 20 |

LOCAL beats C4 on readings only at s1–s4, and only with H ≥ 2000. It then has a higher miss rate (1–2% vs ≈ 0%).

## What it means, plainly

1. **Realistic feedback makes calibration expensive.**
   - E2's "calibrate from phone reports" is safe even when the reports are noisy.
   - With 1–2 dB of report error, the list grows to 40–57 of 64 beams, which wipes out the saving.
   - The efficiency story needs **full-sweep calibration** (a few probes of 64 beams), not reports.
2. **Pooling across sites behaves like borrowing:** no per-site control, in either direction.
3. **The overhead accounting confirms the narrow efficiency claim:**
   - 15–17 vs 20 readings at the good towers, for a long-lived cell (H ≥ 2000);
   - a 1–2% miss instead of ≈ 0%.

## Effect on the E4 draft

C-H4 (cheap calibration from 1 dB reports) assumes error-free reports. E7 shows that it would not survive realistic report error. C-H4 stays secondary, and E7 is cited as the expected reason if it fails. No change was made to the confirmatory family.
