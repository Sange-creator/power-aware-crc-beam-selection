# E0 report: corrections re-analysis (MEASURED development data)

Date 2026-12-22. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before code (f12bc28).
**MEASURED** DeepSense dev scenarios 1, 2, 3, 4 and 7. Towers: A = {1,2}, B = {3,4}, E = {7}.
These are **development evidence only**: the audit agents had already looked at these data.

**Files:**
- Code: [e0.py](e0.py)
- Results: [summary.txt](summary.txt), [results.csv.gz](results.csv.gz)
- Adversarial check: [REVIEW.md](REVIEW.md). An independent lookup reimplementation matched 30,000 per-split values exactly.

**Runtime:** 13.4 min on the M1, peak memory 1.9 GB.

**Fixes applied:**
- F1: cross-fitted source scores.
- F2: floor rounding.
- F3: 2000 splits.
- F4: two-level bootstrap.
- Seeds different from L2.

## Corrected headline (arm R = random drive splits, n = 9 calibration sweeps)

| Ranker | Method | Tower A | Tower B | Tower E |
|---|---|---|---|---|
| lookup | Local conformal | 0.092 / 35.7 | 0.095 / 37.6 | 0.090 / 32.8 |
| lookup | **Borrowed** (other towers) | 0.093 / 35.0 | **0.137** / 32.0 | **0.048** / 37.0 |
| lookup | Reweighted borrowed | 0.112 / 34.5 | 0.110 / 34.6 | 0.061 / 34.9 |
| transfer | Local conformal | 0.094 / 31.5 | 0.095 / 36.8 | 0.095 / 33.8 |
| transfer | **Borrowed** (cross-fitted) | **0.058** / 34.3 | **0.148** / 26.3 | 0.082 / 32.0 |
| transfer | Reweighted borrowed | 0.069 / 34.3 | 0.129 / 28.5 | 0.089 / 30.6 |
| none | **Coarse4 search** | **0.001 / 20 readings** | **0.002 / 20** | **0.000 / 20** |
| none | Coarse8 search | 0.069 / 16 | 0.090 / 16 | 0.017 / 16 |

Each cell is miss rate / mean list length (beams read). Target miss is α = 0.1. Two-level 95% CIs are in summary.txt and are about ±0.007–0.01.

## Pre-registered verdicts (adversarial check agrees)

| ID | Verdict | Meaning |
|---|---|---|
| H1 (kill rule K2) | **PASS** | After cross-fitting, borrowed calibration still misses α in **both directions for both rankers**: lookup B 0.137 and E 0.048; transfer A 0.058 and B 0.148. **K2 does not trigger**, so "borrowed lacks per-site control" stays. |
| H2 | PASS | Local conformal is valid under random splits. This is a sanity check that holds by construction. |
| H3 | **FAIL** | Under drive-order splits (calibrate on early drives, test on later ones), tower B with the transfer ranker misses **0.145** [0.125, 0.168]. Only 1 of 6 cells fails. There are no timestamps, so we call this an **order-dependent shift**, not proven time drift. |
| H4 | PASS (thin) | At tower E, samples with a clear peak (≥ 6 dB) miss **0.179** [0.146, 0.207], but that bin holds only 3% of E's samples. Stronger evidence: E's 3–6 dB bin misses 0.152, and B's ≥ 6 dB bin misses 0.123. |
| H5 | FAIL (uninformative) | The 0.134 reference ignores how few test units each split has. With that noise, the Beta law predicts about 0.19, so the observed values are consistent with it. |

## What it means, plainly

1. **The corrected numbers keep the core finding:** borrowing calibration from other towers gives no per-site control. It is too loose at one tower and too tight at another, for both rankers.
   - Earlier in-sample transfer numbers exaggerated it (B 0.239 → 0.148).
   - The direction at towers A and E flips once cross-fitted.
2. **Local calibration is valid only "on average".** That average hides two problems:
   - **SNR dependence.** Half of tower E's samples sit within 3 dB of the noise floor, where almost any beam counts as good. Samples with a real peak miss 15–18%.
   - **Order shift.** At tower B, calibrating on early drives and serving later ones broke the guarantee for one ranker.
3. **Coarse4 search beats every list on both readings and misses** (20 readings at ≤ 0.2% miss, against 33–38 beams at about 9%). This confirms the audit's critical finding, and it is why the paper moves to the BM-Case1 formulation (experiment E1).

## Errata status

The following ERRATA items now have corrected numbers from E0:
- E4: tower E local miss is 0.090, not 0.113.
- E6: cross-fitted transfer borrowed is 0.058 / 0.148 / 0.082.
- E7: SNR-conditional misses as above.

## Limits

- **Development data only**, already seen by the audit.
- **No timestamps**, so H3 is about drive order, not time.
- **Tower E's ≥ 6 dB bin has only 9 sequences.**
- **H5's pass rule was mis-specified** in the protocol.
- **The PAC rule is trivial at n = 9** (needs n ≥ 11 at β = 0.2) and equals local conformal at n = 19.

## Next

**E1:** BM-Case1 conformal top-K.
- Set-B = every 4th or 8th beam.
- Judge on readings, KPI-1 at 1/2/3 dB, RSRP loss, effective rate.
- Compare against coarse4/coarse8, NR P1→P2 and the sidelobe search.
- **Kill rule K1:** it must beat coarse4 in readings at matched KPI on at least 3 of 5 dev scenarios, or the efficiency claim is dropped.
- Report SNR-stratified results, and include the order-forward arm as a standard arm.
