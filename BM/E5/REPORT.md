# E5 report: SNR-Mondrian calibration of BM-Case1 top-K (kill rule K3)

- **Date:** 2026-12-22.
- **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (28580a3).
- **Data:** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7. Development evidence only.

**Files:**
- Code: [e5.py](e5.py)
- Results: [summary.txt](summary.txt), [results.csv.gz](results.csv.gz)
- Adversarial check: [REVIEW.md](REVIEW.md). An independent reimplementation matched every count and every K across 108 split-settings.

**Runtime:** 83 s. **Peak memory:** 1.3 GB.

## What was run

This is the E1 method: read every 8th beam, rank the rest with the network, and read the top K.

Instead of one K for all requests, the method calibrates a separate K for each **observable signal bin**. The bin is the spread of the 8 Set-B readings: < 6, 6–12 or ≥ 12 dB. If a bin has too few calibration sweeps, the rule falls back to reading all remaining beams.

- **Primary setting:** α = 10%, 19 calibration sweeps.
- **Comparator:** the usual single (marginal) K, on the same splits.

## Results (primary, arm R, tower level)

| Tower | Mondrian miss / readings | Marginal miss / readings | Worst true-SNR bin (Mondrian vs marginal) |
|---|---|---|---|
| A | 0.041 / 29.7 | 0.071 / 12.0 | 0.045 vs 0.073 |
| B | 0.038 / 21.9 | 0.074 / 11.8 | 0.049 vs 0.091 |
| E | 0.082 / 15.1 | 0.089 / 14.5 | 0.145 vs 0.158 |

**Fallback to all beams:**
- 60% of splits in tower A's low bin.
- 96% of splits in tower B's high bin.

## Pre-registered verdicts (the checker agrees with all of them)

| ID | Verdict | Plain meaning |
|---|---|---|
| H1 (**K3**) | PASS, so K3 does not trigger | Every observable bin stays ≤ α + 0.03 with 19 sweeps. **However**, this works only through a conservative rule: with 9–18 sweeps in a bin, K is the largest score seen, and the method often falls back to reading every beam. |
| H2 | PASS 3/3 | The worst true-SNR bin improves, but mostly because Mondrian reads 2–2.5× more beams at A and B. Tower E's 3–6 dB bin still misses **14.5%**. |
| H3 | **FAIL 1/5** | It costs +9 to +19 readings in scenarios 1–4. |
| H4 | PASS | Holds in the order-forward arm. |

## What it means, plainly

1. **Conditional control is affordable only with enough calibration data.** With 19 sweeps, splitting them three ways leaves too few per bin, so the method plays safe by reading many beams. With 49 sweeps (descriptive), fallback mostly disappears at tower A and the cost drops to +0.8 readings. Tower B still falls back in 26% of splits.
2. **The observable bins are not the right ones for tower E.**
   - 99.6% of E's requests land in one bin, so Mondrian changes nothing there.
   - E's true problem bin (3–6 dB above the floor) still misses 14.5%. The spread of 8 readings does not reveal it.
3. **What the paper may say:**
   - Marginal coverage hides SNR-dependent misses (E0).
   - Observable-bin Mondrian keeps per-bin control but is expensive at small n.
   - **It does not fix the hidden failure at tower E.** That remains an open limitation and a future-work item: a better observable signal for "near-floor" requests is needed.

## Limits

- The bins were fixed in advance and were not tuned. Different edges might split tower E better, but choosing them now would be exploratory.
- Calibration samples are clustered within drives.
- Verdicts use point estimates. No CI crosses a pass limit.

## Effect on E4 draft

The draft rule says C-H6 (Mondrian) becomes confirmatory if E5-H1 passes. It passed, so C-H6 stays in the E4 draft. Its wording is limited to **observable-bin** control, and its reading cost is reported. The claim of true-SNR control is dropped.
