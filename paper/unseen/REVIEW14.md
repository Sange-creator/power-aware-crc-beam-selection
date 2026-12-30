# Draft 14 · Independent review of G64 and G65

2026-12-31. The stored evidence supports the revised claims for these six previously used sites. No new experimental runs, training, tuning or downloads. The D125 title fits a transfer study with an empirical stopping rule.

## Method and limits

I inspected the protocols, scripts and reported results. Git places G64 protocol 3a677fd before 1158cb6 and G65 protocol b69415b before e94b4c6 and cee268a. This establishes commit order. Runtime provenance also rests on the run records. I independently grouped the stored rows using pandas, computed comparisons and intervals with NumPy, and checked generated tables. The numerical scope is G64, G65 and overlapping controls. Older studies, the original radio measurements and model fitting were outside this reanalysis.

## G64 · Accept with scope labels

Both network and CPU replays call G63's sign reversal on C1 and C2. The recorded context correlations range from +0.47 to +1 there and are negative at the other towers. The same physical orientation is assumed at smaller budgets. For thresholds pooled from measured towers the receiving site is excluded, including both towers for Site 6. Estimates on other sites can change when Site 6 contributes calibration data.

I averaged later drives within each tower and gave the two towers equal weight. All 12 method and renewal combinations in results.csv.gz agree with Site 6 in table.npz. Recomputing readings + 14 times rounds + 6.4 for renewal gives 28.89 for the chosen network and 27.73 for GP-EI without renewal. Solving the cost equality gives 12.22 requests, hence the first integer win is 13. No G59 configuration clears both marks. The first five site rows agree with the original controls across the single-beam, four-beam, ablation and city-count arrays. The 25+19 budget recovers the main network, GP and list means.

The four-beam G63 comparison survives. One beam saves only 2.3% over BeamCount, below the planned 10%. A common neural length needs 7.88 readings. With three context sweeps and 19 calibration users GP-UCB leads. An ideal signal costs 37.9% more readings. Three cities cost 3.8% more than 23. Mixed calibration users and later drives miss 11.4% and 18.6% when borrowing from measured towers. Model-rate changes versus GP-EI span +0.2 to +6.1% at costs 0 and 14, and all 12 bootstrap intervals against the original one-round list at 14 include zero. The separate adaptive update and historical slower-round examples were outside G64. Draft 14 labels them.

## G65 · Accept as sensitivity

G65 uses strict greater-than loss, full calibration histories, and the first 19 positions solely for local scoring. Copied cutoffs come from simulated development tasks. The measured drives inherit the G37 split and G44 ordered windows. Renewal uses earlier drives. The primary local stop uses the second order statistic. The smallest is reported separately in recorded order. The mixed replay can prune at the lower of the two second-rank cutoffs and all copied cutoffs because the set of failing rounds grows at the tighter tolerance. No mixed strict-local result uses the pruned histories. Squaring positive list powers halves the effective dB threshold and preserves ordering. Fixed-search menu selection stays frozen. I found no test-user contribution to the calibration scores.

From 18,760 rows I averaged per tower, merged C1 and C2, then averaged the six sites. The 1 dB local mixed controls for the neural and Bayesian methods and BeamCount agree with G64 to within 0.00005 readings and miss fraction. With the original 2% decisions rescored at half a dB, later misses reach 12.8% at Site 5. Recalibration reduces the mean to 3.51%, worst 6.59%, at 11.98 readings. The 5% level reaches 12.43% on later drives and 10.63% on mixed drives.

On mixed drives the recalibrated local network, GP-EI and climbing list need 8.07, 13.02 and 7.07 readings. With seed 0 and 4,000 paired site redraws in A, B, E, F, H, C order, network savings are 38.1% [32.2, 42.2] and −14.0% [−30.2, 1.0]. The list wins three sites on readings and all six on misses. With one beam, BeamCount needs 5.54 readings against 7.67 but exceeds 10% at two sites.

## Reproduction and readiness

The clean-checkout verification reproduced 32 historical checks, the G65 summary and controls, and the generated tables. G65/audit.py covers the main table, stored scenario 41 comparisons and round costs. E44 documents a double rounding error in draft 13. Full local replays need additional assets listed in [REPRODUCE.md](../../Paper2/G65/REPRODUCE.md). The journal version builds to 14 pages and the supplement to four.

**OJ-COMS assessment.** Suitable for author review as a bounded empirical study. Major revision risk remains. In descending order:

1. No independent new place. Scenario 41 tests fresh recordings on a familiar street.
2. The stopping level was selected after exploratory comparisons. No guarantee under site shift follows.
3. The reading advantage depends on the loss tolerance, and the measured scale is uncertain.
4. Six nearby sites and few later drives limit the precision of paired intervals.
5. Timing and modeled rate cannot establish an operational speed gain. Full replication needs external recordings and local model assets.

The authors still need to review the overlap and submission checklist.
