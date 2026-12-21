# E1 report: conformal top-K beam prediction from a measured subset vs coarse search

**Date:** 2026-12-22. **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (05091ad).

**Data:** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7. These are development evidence.

**Files:**
- Code: [e1.py](e1.py)
- Results: [summary.txt](summary.txt), [results.csv.gz](results.csv.gz)
- Adversarial check: [REVIEW.md](REVIEW.md). An independent reimplementation matched 600 of 600 checked numbers.

**Runtime and memory:** 7.3 min, peak about 1.8 GB.

## What was run

For each request, the base station reads every 8th beam (Set-B, 8 readings). A small neural network ranks the other beams from those 8 powers. It is pretrained on the other two towers, and its last layer is tuned on 6 local sweeps. The base station then reads the top K. K is set by conformal calibration on 49 local sweeps so the 1 dB miss rate is at most α = 2%.

This was compared against:
- **Coarse search:** C4 = every 4th beam then ±2, 20 readings. C8 = every 8th beam then ±4, 16 readings.
- **GEO:** a geometry rule with no model.
- **FIXK:** the same model with a fixed K.

There were 1000 random drive splits per setting, plus an order-forward arm.

## Results (arm R; 1 dB miss / mean readings)

| Method | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| **Primary: B8 + NN + conformal (α = 0.02)** | 0.022 / 15.6 | 0.009 / 15.7 | 0.014 / 14.7 | 0.013 / 14.7 | 0.020 / 21.0 |
| Same, order-forward arm | 0.025 / 15.4 | 0.009 / 15.4 | 0.011 / 14.8 | 0.011 / 14.8 | 0.016 / 21.7 |
| GEO B8 + conformal | 0.017 / 32.2 | 0.016 / 32.3 | 0.016 / 34.5 | 0.012 / 34.5 | 0.016 / 26.9 |
| NN fixed top-8 (16 readings) | 0.014 | 0.005 | 0.005 | 0.003 | 0.053 |
| **C4 coarse (20 readings)** | **0.003** | **0.000** | **0.003** | **0.000** | **0.000** |
| C8 coarse (16 readings) | 0.061 | 0.069 | 0.095 | 0.064 | 0.015 |
| E0 GPS conformal list (n = 9, α = 0.1) | ~0.09 / 33–38 beams | | | | |

## Pre-registered verdicts (the checker agrees with all of them)

| ID | Verdict | Plain meaning |
|---|---|---|
| H1 (**K1**) | **PASS 4/5**, so K1 does not trigger | In s1–s4 it uses fewer than 20 readings, with miss within 2 points of C4. **However**, the 2-point margin equals α, and the method misses 1–2% where C4 misses about 0%. So "beats coarse4 at matched KPI" **cannot be claimed**. Honest form: **about 20–25% fewer readings for 1–2% misses.** |
| H2 | PASS 5/5 | The network needs 15–21 readings against 27–35 for the geometry rule at the same miss. The model adds real value. |
| H3 | PASS 4/5 | At 16 readings with no calibration, the network's ranking misses **0.3–1.4%** against **6–10%** for C8 (s1–s4). It fails at s7, a low-SNR tower: 5.3% vs 1.5%. |
| H4 | PASS 5/5 | Order-forward miss is 0.9–2.5%. Calibration survives drive-order shift. |
| H5 | FAIL at s1 (0.0220 vs 0.0214) | Calibration is done per tower. Tower A as a whole is valid (0.015), so the guarantee is per tower, not per scenario. |

## What it means, plainly

1. **The 3GPP-style formulation works far better than the old GPS lists.**
   - About 15 readings at 1–2% misses, against 33–38 beams at 9% misses.
   - From 8 measured beams, a small network finds a beam within 1 dB **98–99%** of the time at 16 readings. Coarse search at the same 16 readings gets 90–94%. This is the clearest efficiency result so far.
2. **It does not beat the 20-reading coarse search on reliability.** That search almost never misses on this 4×-oversampled codebook. The honest trade is **4–5 fewer readings for a 1–2% miss rate**.
3. **What calibration buys is a guarantee and per-site adaptation, not efficiency.**
   - At s1–s4, a fixed top-8 was already as good.
   - At s7, a low-SNR tower where the model transfers poorly, fixed top-8 missed 5.3%. Conformal raised K and held the target (2.0%, at 21 readings).
   - This is the deployment-shift story, now in a form that matters.
4. **No rate gain can be claimed.** Effective-rate differences are ≤ 2.5% and depend on the SNR definition.

## Limits (from the review)

- **Exchangeability is approximate.** Calibration takes ≤ 3 samples per drive; the test uses all samples.
- **The guarantee is marginal.** For a single calibration draw, P(miss > 2α) is 7% / 4% / 14% at towers A / B / E.
- **The GPS ablation is not a fair test of GPS.** It used an unaligned position frame.
- **Training hyperparameters were set by the implementer.** They were not in the protocol.
- **Development data only**, and C4 is a strong baseline because the codebook is 4× oversampled.

## Next (per plan; K1 did not trigger)

**E2:** calibrate from **censored feedback** (top-4 beam reports plus a few full probes). This removes the need for 49 full local sweeps, which is the real cost.

Report against C4 honestly, with the miss/readings trade-off shown as a frontier rather than as a single "win".
