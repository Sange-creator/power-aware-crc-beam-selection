# E14 report: sweeping again gains almost nothing, so the method is not built

MEASURED, stopped cars, descriptive. Rules: [PROTOCOL.md](PROTOCOL.md). Output: [e14.txt](e14.txt).

| Scenario | Two sweeps name the same beam (E11) | Power lost by trusting one sweep | Gain from averaging 5 sweeps | One-sweep pick within 1 dB |
|---|---|---|---|---|
| 2 | 0.877 | 0.007 dB | 0.004 dB | 100% |
| 32 | 0.565 | 0.032 dB | 0.014 dB | 100% |
| 33 | 0.634 | 0.045 dB | 0.030 dB | 99.4% |
| 34 | 0.396 | 0.047 dB | 0.008 dB | 99.5% |

**Kill rule met in 4 of 4 (3 needed).** Prior work is also crowded: fixed-confidence and variable-length beam search (arXiv 2209.02896, 1812.07722), successive rejection (1807.05660), fixed-budget best beam (2301.03456).

**Useful for the paper:** the sweeps often disagree on the name of the best beam, yet trusting a single sweep costs under 0.05 dB on average. The error is in the label, not in the link.

**Limits:** only 4 to 11 stopped runs per scenario; strong signals; the "judged best" uses 3 noisy sweeps, so the loss is approximate. Weak signals could behave differently.
