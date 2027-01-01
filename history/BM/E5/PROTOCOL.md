# E5 protocol: SNR-Mondrian calibration of BM-Case1 top-K (kill rule K3)

Written 2026-12-22, **before any E5 code**, and committed before running. E4 is reserved for the one-shot confirmations.

**Background:** E0 found that marginal conformal hides an SNR-dependent miss. At tower E, samples with a clear peak missed 15–18% while α was 10% ([BM/E0/REPORT.md](../E0/REPORT.md)).

**Kill rule K3** ([SYNTHESIS](../../../Paper2/AUDIT/SYNTHESIS.md), stated before this protocol): if SNR-Mondrian cannot keep the per-bin miss ≤ α + 0.03 with ≤ 19 sweeps, report it as a limitation and do not claim conditional control.

**Data:** MEASURED DeepSense dev scenarios 1, 2, 3, 4, 7, as development evidence. Locked scenarios 5, 6, 8, 9 and College Ave are guarded out.

## 1. Method

The base method is the E1 pipeline, frozen (`BM/E1/e1.py`):
- B8 Set-B (every 8th beam);
- MLP-B ranker, pretrained cross-tower, last layer fine-tuned on 6 fit sweeps;
- conformal K;
- x = 1 dB.

**Observable SNR bin.** For each request, define o = (max Set-B power) / (min Set-B power) in dB. This is known at test time from the 8 Set-B readings.

**Bins (fixed now):**
- O1: o < 6 dB
- O2: 6 ≤ o < 12 dB
- O3: o ≥ 12 dB

**Mondrian K.** K_b is the conformal quantile of the calibration scores in bin b, at level α.
- If bin b has fewer than ⌈1/α⌉ − 1 calibration sweeps, K_b = all remaining beams. This is valid and costly.
- Each test request uses the K of its own bin.

**Comparator:** marginal conformal K (E1) on the same splits.

**Settings:**
- **Primary:** α = 0.10, n = 19. This is K3's "≤ 19 sweeps".
- **Descriptive:** α = 0.10 with n = 49, and α = 0.05 with n = 49.

**Design:** the same as E1.
- 6 fit sweeps.
- Calibration: ≤ 3 samples per sequence, ⌈n/3⌉ sequences.
- Test on the remaining sequences.
- Arms: R (random) and T (order-forward).
- 1000 splits. Seed base 122_000.
- Two-level bootstrap.
- Calibration is done per tower and reported per tower and per scenario.

**True-SNR bins (E0 definition):** the sample's peak over its weakest of all 64 beams, in bins < 3, 3–6 and ≥ 6 dB. These are used **only for evaluation**, because they are not observable.

## 2. Hypotheses and pass rules (arm R, primary setting)

| ID | Statement | Pass if |
|---|---|---|
| E5-H1 (**K3**) | Mondrian controls miss within observable bins | At every tower, every observable bin holding ≥ 5% of that tower's test requests has miss ≤ α + 0.03. If it fails, **K3 triggers**: no conditional-control claim, and report it as a limitation. |
| E5-H2 | Mondrian reduces the worst true-SNR-bin miss | Worst true-bin miss (over bins with ≥ 5% of test requests) is lower under Mondrian than under marginal conformal at ≥ 2 of 3 towers |
| E5-H3 | The cost of conditioning is modest | Mondrian mean readings − marginal mean readings ≤ 3 in ≥ 3 of 5 scenarios |
| E5-H4 | Holds under order shift | Arm T: every observable bin with ≥ 5% share has miss ≤ α + 0.05 at every tower |

**Descriptive:**
- Bin shares and per-bin K.
- How often a bin has too few calibration sweeps (so K_b = all).
- The descriptive settings and per-scenario tables.

## 3. Outputs

In `BM/E5/`:
- `e5.py`;
- `results.csv.gz` (< 40 MB);
- `summary.txt`;
- `run.log`;
- `REPORT.md`;
- `REVIEW.md`.
