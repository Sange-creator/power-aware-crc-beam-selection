# SIMULATED | Biratnagar safety correction, 2026-12-23

**Both savings thresholds fail under exhaustive fallback.** Post-hoc sensitivity analysis of G9, not new confirmation. Frozen outputs unchanged.

At 25 context sweeps and 19 separate calibration sweeps, in 33/300 tower-splits (5, 24 and 4 by tower) the conformal cutoff is infinite. In these splits all methods try the same 64 coarse starts with a climb from the best. No maximum ties were found on this grid. Thus their final actions agree regardless of ranking. The code labels these failures for learned rules but reports zero fallback for Free by construction.

Replace that branch by measuring all 256 beams, reusing readings. Under the fixed power-vector simulator, this adds 20.776789 reads per request on average to every method and removes 0.343 percentage points of misses. This also explains why the absolute Ray2 advantage survives while percentage savings fall. An exhaustive scan is one sufficient fix, not a claim of minimum cost.

| Comparator | G9 reported saving | Corrected mean readings, Ray2 vs comparator | Saving range | Threshold |
|---|---:|---:|---:|---:|
| Hybrid | 13.1% | 52.58 vs 57.38 | 8.20–8.53% | 10% |
| Free | 40.4% | 52.58 vs 74.18 | 29.00–29.23% | 30% |

Ranges propagate ±0.05 rounding of the [published inputs](../Paper2/G9/gate_gps3.txt). They are not confidence intervals. Miss rates are empirical. The increment comes from the actual terminal actions on 300 test positions per split. No network re-training or re-inference. Same users recur. These are three towers in one simulated city. Acquisition costs excluded. For Free, adapter payback in absolute requests stays unchanged if calibration is shared.

The 18th smallest of 19 calibration scores is infinite exactly when at least two cannot succeed at the last coarse step. For a finite cutoff q, a test suffix score ≤ q implies success. At q=infinity this implication needs an action guaranteed to succeed. Full scan restores that implication under fixed measured powers, not arbitrary shift. The original code can fail even with exchangeable scores (see [test](../review/check.py)).

Run from root with python3 Week14/audit.py and the three cached inputs identified in summary.txt. Use a scratch checkout to avoid replacing outputs. Inspect results.csv.gz for paired split adjustments. Runtime about 6 s. See [review](../review/REPORT.md).
