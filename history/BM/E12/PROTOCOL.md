# E12 protocol: does the label ceiling survive with less overlapping beams?

Written 2026-12-23 before the code. MEASURED DeepSense, all 11 scenarios of E11. No scenario is unseen and nothing is tuned; the results are descriptive, with predictions stated first. Scenario 6 is not read.

**Why.** The 64 beams come from 16 antenna elements, about 4 times oversampled. A reviewer can say E11 only shows that neighbouring beams overlap.

**Test.** Keep every s-th beam, s = 1, 2, 4, 8 (64, 32, 16, 8 beams). Average over all s starting beams. The best beam, "within 1 dB" and R2 are recomputed among the kept beams. Everything else is as in E11 (r = 0.25 m, two-sided drive bootstrap). s = 4 is primary, being closest to non-overlapping beams.

**Predictions**
- Q1: the ceiling rises from s = 1 to 4 in every scenario.
- Q2: at s = 4 the upper end of the ceiling interval is still below 0.95 in at least 9 of 11.
- Q3: our position model stays below the upper end of the ceiling in every scenario and spacing.
- Q4: at s = 4 the named beam of one drive is within 1 dB for another drive at the same place at least 0.05 more often than the names agree, in at least 9 of 11.

**Reading.** Q2 fails: the ceiling is mainly a product of oversampling, and E11 must say so in its headline. Q2 and Q4 hold: it is not only that.

Also reported: runner-up gap, stopped-car agreement, floor on the 90% named-beam set, power given up by keeping fewer beams, and the published scenario 1 values for 64/32/16/8 beams (0.556/0.713/0.862/0.902, arXiv 2205.09054 Table III; their way of thinning is not described).
