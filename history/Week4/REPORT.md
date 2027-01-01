# Power-Aware Conformal Risk Control Under Deployment Shift

Working direction, exploratory results only. Can a cutoff learned elsewhere be reused safely, and how many new full sweeps are worth spending to replace it?

## Pilot

Run `cd Week4 && python3 pilot.py` after the root README setup. See summary.txt and pilot.csv. Only development scenarios 3 and 7 are loaded. Across 200 overlapping random splits per scenario, sample one uniform position per sequence. Fit the Week 3 distance-weighted lookup with three target sweeps. Reserve 19 other sequences for calibration and the remainder for testing. Use the first 3, 9 or 19 reserved sweeps. Each full sweep measures 64 powers. For a fixed ranking, score each sweep by the first rank whose power is within 1 dB of the strongest. Compare to first rank achieving the exact maximum and a fixed list of eight.

Use the ceil(0.9(n+1)) order statistic of n calibration scores, falling back to all 64 beams if unavailable. This is split conformal prediction for a binary exceedance loss. Under exchangeability of calibration and future scores conditional on training, the future rank falls above that cutoff with marginal probability at most 10% by rank symmetry. Ties are conservative. This does not guarantee performance conditional on every observed calibration set, street, or shifted population. Sequence grouping helps limit dependence but cannot establish exchangeability.

## Findings

At 19 calibration sweeps, transferring only the cutoff from scenario 7 to 3 gives 20.87% failures versus 8.77% locally. In reverse, 5.08% becomes 8.98%. Mean local sizes are 39.47 and 31.12 respectively. The ranker always uses three local sweeps. No model weights transfer. The imported cutoff uses zero local calibration sweeps, so these comparisons have different costs. Data reuse precludes treating 200 splits as independent sites. Three calibration sweeps force the conservative full search. Nine allow the first nontrivial cutoff.

## Next decision

Compare against [SCAN-BEST](https://arxiv.org/abs/2503.13801) and [few-shot conformal beam selection](https://arxiv.org/abs/2611.07306). Study how to divide a fixed total budget between improving the ranking and calibrating the cutoff. Freeze allocation before final calibration or use separate selection data. Compare lookup with Week 3 transfer, include total beam readings and fallback costs, and evaluate spatial and temporal shift separately. Keep scenarios 5, 6, 8 and 9 locked pending a written confirmation protocol. No novelty claim yet.
