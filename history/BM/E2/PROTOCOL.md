# E2 protocol: calibration from censored beam reports and amortised probe cost

Written 2026-12-22, **before any E2 code**, and committed before running.

- **Plan:** [Paper2/AUDIT/SYNTHESIS.md](../../../Paper2/AUDIT/SYNTHESIS.md) §5, experiment E2 (decisions D37, D38).
- **Method under study:** the E1 primary ([BM/E1/REPORT.md](../E1/REPORT.md)), frozen as in `BM/E1/e1.py`:
  - B8 Set-B (every 8th beam, 8 readings);
  - MLP-B ranker (cross-tower pretrain, 6-sweep fine-tune);
  - conformal K at α = 0.02, x = 1 dB.
- **Data:** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7. These are development evidence. Scenarios 5, 6, 8, 9 and College Ave are guarded out.

## 1. Questions

1. **Censoring.** In 3GPP beam reporting the UE reports only its top-N beams, with quantised differential RSRP, not all 64 powers. Can conformal K be calibrated from such reports and stay valid? What does it cost in readings?
2. **Amortised cost.** Calibration sweeps are full 64-beam reads (probes). If their cost is spread over the requests served, does the method still use fewer readings per request than coarse search?

## 2. Censored score (conservative by construction)

Each calibration sweep yields a report of the top-N beams of all 64 (N ∈ {1, 2, 4}).

- **Differential RSRP:** d_i = P_best,dB − P_i,dB, quantised to steps of q dB (3GPP-style differential L1-RSRP):
  - q = 2 dB primary;
  - q = 1 dB sensitivity;
  - q = 0, unquantised, as a reference.
- **Bins:** a reported beam lies in bin [m·q, (m+1)·q).
- **Certified good beams:**
  - the reported best beam;
  - any reported beam whose bin upper edge (m+1)·q ≤ x, or with q = 0, d_i ≤ x.
- **Censored score S_c:**
  - S_c = 0 if a Set-B beam is certified good;
  - otherwise, the rank in the MLP-B order over Set-A \ Set-B of the first certified-good beam.
  - The best beam is always certified, so S_c is finite.
- **Lemma (stated now, checked in code):** the certified set is a subset of the true good set, so S_c ≥ S (the full-information E1 score). Conformal K from S_c is therefore ≥ K from S at the same quantile, and the marginal guarantee P(miss) ≤ α still holds. This needs the reports to be correct and the calibration sweeps to be exchangeable with test requests.

**Configurations:**
- N ∈ {1, 2, 4};
- q ∈ {0, 1, 2};
- full information (E1) as reference.

**Primary censored configuration:** N = 4, q = 2.

## 3. Amortised readings

Each tower serves a horizon of H requests (test requests in arrival order within the split). Calibration uses n = 49 probes, so probe rate p = n / H.

- Mean readings per request = (1 − p)·R + p·64, where R is the method's mean operational readings.
- **Primary horizon:** H = 2000 (p ≈ 0.025).
- **Sensitivity horizons:** H ∈ {500, 1000, 5000}.
- **Coarse search** has no calibration. C4 costs 20 and C8 costs 16 at every horizon.

## 4. Design

The same as E1 (`e1.py`):
- 6 fit sweeps;
- n = 49 calibration sweeps (≤ 3 per sequence, ⌈n/3⌉ sequences);
- test on the remaining sequences;
- arm R (random) and arm T (order-forward);
- 1000 splits;
- two-level bootstrap.

**Reused code:** the E1 code paths for the loader, guard, ranker and splits.

**Seed:** base 99_000, so splits differ from E1. Per-scenario reporting, with calibration at tower level.

## 5. Hypotheses and pass rules (arm R unless stated; x = 1 dB; α = 0.02)

| ID | Statement | Pass if |
|---|---|---|
| E2-H1 | Censored calibration is valid | Primary censored config (N = 4, q = 2): miss ≤ α + 2·SE at every **tower** (A, B, E). Towers, because E1 showed the guarantee is per tower. |
| E2-H2 | Censoring costs little | Primary censored config: mean readings − full-information readings ≤ 2.0 in ≥ 3 of 5 scenarios |
| E2-H3 | Including probes, still cheaper than coarse search | Primary censored config at H = 2000: amortised readings < 20 (C4) and miss ≤ 0.03, in ≥ 3 of 5 scenarios |
| E2-H4 | Order shift | Primary censored config in arm T: miss ≤ 0.04 at every tower |
| E2-H5 | The lemma holds on data | S_c ≥ S for 100% of calibration sweeps, in every configuration (a code and logic check) |

**Descriptive only:** all N × q configurations, all horizons, 2/3 dB KPIs, and SNR strata.

**Decision:**
- **H1 and H3 pass:** the reliability-plus-efficiency story survives realistic feedback. Next: E3 (simulation rebuild), then E4 (one-shot confirmations, with user approval).
- **H3 fails:** the paper's efficiency claim is limited to a "given a calibrated cell" framing, and the abstract must say so.

## 6. Outputs

In `BM/E2/`:
- `e2.py`
- `results.csv.gz` (< 40 MB)
- `summary.txt`
- `run.log`
- `REPORT.md`
- `REVIEW.md`
