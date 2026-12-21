# E2 report: calibration from censored beam reports, and amortised probe cost

**Date:** 2026-12-22. **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (2c942b0).

**Data:** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7. These results are development evidence.

**Files:**
- Code: [e2.py](e2.py)
- Results: [summary.txt](summary.txt), [results.csv.gz](results.csv.gz)
- Adversarial check: [REVIEW.md](REVIEW.md). An independent reimplementation matched 8,400 of 8,400 per-split rows.

**Runtime:** 1.8 min, peak memory about 1.6 GB.

## What was run

This is the E1 method, frozen: read every 8th beam, rank the rest with the neural network, and read the top K. The new part is how K is calibrated. Instead of full 64-beam calibration sweeps, the cell learns only the UE's **top-N report** (N = 1, 2 or 4) with power differences rounded to q dB (q = 0, 1 or 2). A beam counts as "good" in calibration only when the report proves it is within 1 dB of the best.

Calibration probes still cost 64 readings each. That cost is spread over a horizon of H requests.

## Protocol design error (ours, found by the run)

The pre-registered primary configuration (N = 4, q = 2 dB, x = 1 dB) **can never certify any beam except the best**. A 2 dB rounding step cannot show that a beam is within 1 dB. So the primary configuration behaves exactly like N = 1.

This came from the protocol as written, not from a code bug. Both agents confirmed it. The verdicts below are reported as registered. Any better choice of q is **exploratory**.

## Results (arm R, α = 0.02, 1 dB miss / mean operational readings)

| Calibration from | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| Full sweeps (E1) | 0.023 / 15.6 | 0.009 / 15.6 | 0.015 / 14.6 | 0.014 / 14.7 | 0.019 / 21.0 |
| **Top-4, 2 dB steps (primary)** = top-1 | 0.002 / 26.2 | 0.000 / 26.2 | 0.001 / 27.4 | 0.000 / 27.4 | 0.002 / 34.7 |
| Top-2, ≤ 1 dB steps | 0.005 / 20.7 | 0.001 / 20.7 | 0.003 / 19.6 | 0.002 / 19.6 | 0.006 / 26.2 |
| Top-4, ≤ 1 dB steps (exploratory) | 0.017 / 16.7 | 0.006 / 16.8 | 0.007 / 16.3 | 0.005 / 16.3 | 0.013 / 22.5 |
| C4 coarse search | 0.003 / 20 | 0.000 / 20 | 0.003 / 20 | 0.000 / 20 | 0.000 / 20 |

**Amortised readings at H = 2000** (49 probes × 64 readings spread over the horizon):

| Configuration | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| Primary | 27.1 | 27.1 | 28.3 | 28.3 | 35.4 |
| Top-4, 1 dB steps | 17.9 | 17.9 | 17.5 | 17.5 | 23.5 |
| Full sweeps | 16.7 | 16.8 | 15.9 | 15.9 | 22.0 |
| C4 | 20 | 20 | 20 | 20 | 20 |

Adding the 6 fit sweeps to the probe count changes these by at most about 0.8 readings. No verdict changes.

## Pre-registered verdicts (the checker agrees with all of them)

| ID | Verdict | Plain meaning |
|---|---|---|
| H1 | PASS | Censored calibration stays valid at every tower (miss 0.05–0.15%). This is close to automatic, because a censored score is never smaller than the full score. |
| H2 | **FAIL 0/5** | The primary configuration costs +10.6 to +13.8 readings over full sweeps. |
| H3 | **FAIL 0/5** | With probes counted, the primary configuration needs 27–35 readings, above C4's 20. |
| H4 | PASS | Order-forward miss is ≤ 0.15% at every tower. |
| H5 | PASS | The censored score was below the full score in 0 of 7.9 million checks, so the lemma holds. |

**Pre-registered decision (H3 fails):** the efficiency claim is limited to **"given a calibrated cell"**, and the abstract must say so.

## What it means, plainly

1. **Calibrating from realistic beam reports is safe, but only as cheap as the reports are fine.**
   - Coarse reports (top-1, or 2 dB steps) make the list long: 26–35 readings.
   - Fine reports (top-4 with 1 dB resolution) cost only about 1–2 readings more than full sweeps. Amortised, that is about 17.5–18 readings vs C4's 20 at s1–s4 (s7 still loses).
   - **This finding is exploratory.** We chose it after seeing the data, so it cannot count as evidence until it is confirmed on new data.
2. **The weak tower (s7) loses to coarse search in every variant once costs are counted.**
3. **For the paper now:** the efficiency claim is "given a calibrated cell", as pre-registered. What the method contributes is a **reliability guarantee under realistic feedback**, plus per-site adaptation (E1). The cheap-calibration variant (fine reports) is a **hypothesis to pre-register for the confirmation test**, not a result.

## Limits

- The protocol chose a degenerate primary (q = 2 > x = 1). Our error.
- Validity comes from E1, including its block-exchangeability caveat. Reports are assumed error-free.
- The horizon cost uses a formula; it is not simulated.
- Development data only.

## Next

- **E3: simulation rebuild.** Use a 16-element codebook, an SNR cut-off and a floor sweep.
- **Before E4 (confirmation):** pre-register the fine-report variant (top-4 with ≤ 1 dB resolution) as a confirmatory hypothesis. Then test it on unseen data, with user approval.
