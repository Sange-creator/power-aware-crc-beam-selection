# How the two papers overlap

Internal comparison of the drafts on 29 December 2026. The [unseen-city paper](../main.tex) cites the [position paper](../../journal/main.tex) as “in preparation” in [its bibliography](../refs.bib). Confirm that status with both authors before release.

Both papers use the same six DeepSense sites, the scenario 3 timing repair, a 1 dB miss definition, 25 context sweeps and 19 calibration sweeps. Both examine recorded order and sweep renewal. Their simulations overlap in Pokhara and Biratnagar. These are shared evaluations, so the second paper cannot count those sites as fresh evidence.

## Measured baselines on random drive splits

| Method | [Position paper, 500 splits](../../journal/tab_main.tex) | [Unseen-city paper, 100 splits](../tab_real.tex) |
|---|---|---|
| Kernel list with climb | Kernel, 7.1 readings, 6.9% misses | Best list, 7.1 readings, 6.7% misses |
| Fixed search | Chosen fixed, 11.3 readings, 5.8% misses | Fixed search, 11.3 readings, 5.7% misses |

The rounded reading counts agree. The tables average different numbers of splits, and the unseen-city paper also describes the choice between two list tunings. These tables alone cannot isolate the effect of either difference. Use each paper’s own baselines for its comparisons.

## Distinct claims

- The position paper compares Lookup to searches without position, tests sensitivity to the GPS timing repair and reports a separate 12-drive evaluation. That evaluation tested Lookup and cannot validate the network.
- The unseen-city paper tests a network trained in simulation, joint beam selection, stopping per request and a calibrated fallback. Its 18% saving compares the network with GP-EI on random splits. The [recorded-order results](../tab_order.tex) show why this saving alone cannot establish deployment performance.
