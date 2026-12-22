# E6 report: reviewer asks on measured data

- **Date:** 2026-12-22.
- **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (169f7dd).
- **Data:** MEASURED DeepSense dev scenarios 1, 2, 3, 4, 7. These are development evidence.
- **Files:** [e6.py](e6.py), [summary.txt](summary.txt), [results.csv.gz](results.csv.gz).
- **Check:** [REVIEW.md](REVIEW.md). An independent reimplementation matched every K exactly and every per-split miss to within 5e-7.
- **Runtime:** 4.6 min.

## A. Borrowed K in the BM-Case1 setting

Borrowed K pools scores from the other two towers, with leak-free scoring. α = 0.02. Arm R, tower level:

| Tower | Borrowed miss [CI] / readings | Local miss / readings |
|---|---|---|
| A | 0.0002 / 41.8 | 0.015 / 15.7 |
| B | 0.0001 / 42.6 | 0.013 / 14.7 |
| E | **0.054 [0.046, 0.062]** / 17.5 | 0.019 / 20.9 |

**A-H1: PASS (3/3).** Borrowing fails in both directions in the BM-Case1 setting too:
- At tower E it misses **2.7× the target**, and 59% of draws exceed 4%.
- At towers A and B it wastes about 27 readings.

The checker notes that the A/B direction is partly mechanical. At α = 0.02 the conformal K equals the maximum score, and pooling more scores raises that maximum. The evidence that carries the claim is tower E's under-coverage.

## B. Per-draw risk, one sample per drive, PAC

**How often a single calibration draw misses more than 4% (twice the target):** for the E1 method this is **5–12% by tower**: A 0.080, B 0.046, E 0.116. So the 2% target holds on average over calibration draws, not on every draw.

**B-H1 PASS:** calibration with one sample per drive stays valid (A 0.014, B 0.014, E 0.019). It costs no extra readings in arm R. In arm T it is not feasible at towers A and E, which have only 25–26 early drives, so it falls back to reading all beams.

**B-H2: PASS, but vacuous. This is our protocol error.** At β = 0.04 and δ = 0.1, the PAC rule needs at least 57 calibration sweeps. With 49 it always reads all 64 beams. **PAC per-draw control is not affordable at this budget.**

**Floor-subtracted miss** (descriptive) is 0.024 / 0.037 / 0.034 at towers A / B / E. It is above α at every tower, so the guarantee is weaker when "good" excludes noise.

## C. Codebook without 4× oversampling (16 beams)

| Scenario | 10-reading coarse search: miss | Network + conformal: miss / readings |
|---|---|---|
| s1 | 0.048 | 0.012 / 11.1 |
| s2 | 0.066 | 0.012 / 11.1 |
| s3 | 0.076 | 0.013 / 11.6 |
| s4 | 0.054 | 0.016 / 11.6 |
| s7 | 0.005 | 0.016 / 14.5 |

**C-H1: FAIL (0/5).** On a 16-beam codebook the network needs 11–14.5 readings, against 10 for coarse search.
- It is more reliable in s1–s4 (1.2–1.6% vs 4.8–7.6% misses).
- It does **not** use fewer readings.

## What it means, plainly

1. **"Borrowing fails" now holds for the new method on real data.** Tower E is under-protected (5.4% vs 2%). This answers the reviewer's main ask.
2. **The 2% guarantee holds on average, not for every calibration draw.** About 1 in 10 draws gives more than 4% misses. The distribution-free fix (PAC) is unaffordable with 49 sweeps.
3. **The readings saving depends on the 4×-oversampled codebook.** With 16 non-overlapping beams the method trades readings for reliability instead.
   - This must be stated in the paper.
   - It narrows the efficiency claim to oversampled codebooks, which DeepSense hardware uses.

## Protocol error noted

**B-H2 (PAC at n = 49):** the pass rule could only pass vacuously. Like E2's q > x error, it is recorded and not repaired after the fact.
