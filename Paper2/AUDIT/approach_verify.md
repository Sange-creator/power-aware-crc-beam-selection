# Skeptic verification of APPROACH-01..06 (2026-12-22)

Read-only. I checked by reading the cited files and recomputing numbers from the MEASURED dev data (Week1/data, scenarios 1,2,3,4,7 only), using system python3 in the scratchpad (`/private/tmp/claude-501/s/825986092096/scratchpad/chk.py`). No locked data (scenarios 5,6,8,9, College Ave, DeepMIMO test cities) was opened.

## Recomputed evidence (MEASURED, dev scenarios 1/2/3/4/7)

| Quantity | 1 | 2 | 3 | 4 | 7 |
|---|---|---|---|---|---|
| coarse4 (stride 4, ±2) misses, raw / floor-subtracted (%) | 0.25 / 0.54 | 0.00 / 0.07 | 0.34 / 0.54 | 0.00 / 0.32 | 0.00 / 0.12 |
| coarse(8,±3), 14 readings, raw misses (%) | 7.0 | 7.1 | 9.8 | 6.7 | 2.7 |
| coarse(4,±1), 18 readings, raw misses (%) | 0.8 | 0.3 | 1.6 | 0.9 | 0.0 |
| Every-4th beam alone, raw misses (%) | 16.2 | 5.4 | 6.4 | 4.8 | 2.5 |
| Beams within 1 dB, raw -> floor-subtracted | 4.8->3.4 | 5.4->3.9 | 5.9->3.8 | 7.1->4.0 | 17.8->4.7 |
| Share with >4 beams within 1 dB, raw (%) | 31 | 46 | 65 | 70 | 83 |
| Median 10log10((max-floor)/floor) (dB), matches finding | ~7.8 | ~7.9 | ~2.8 | ~2.0 | ~-0.4 |
| Median max / 10th-pct beam (dB) | 8.0 | 7.7 | 3.8 | 3.4 | 2.2 |
| Share with max/floor ratio < 5 dB (%) | 13 | 9 | 57 | 64 | 93 |

Floor = median per-sample minimum (P0 `floor_of`). The per-sample minimum is very stable (CV 2-7%), so it is a credible noise floor.

## Verdicts

| ID | Verdict | Severity after | Reason |
|---|---|---|---|
| APPROACH-01 | CONFIRMED | CRITICAL | All coarse4 numbers reproduce. Stronger: a zero-sweep coarse(8,±3) search uses 14 readings at 2.7-9.8% misses on every dev scenario, so even the 25-sweep lists (16-18 beams, Week8:39) are beaten at equal miss level. The project already accepted this internally (Week12 H3, PROJECT.md D21/D22, Letter L2 shows coarse4), but `paper/main.tex` (abstract, lines 21/187: 34.9->26.4) has no coarse baseline and Week8/REPORT.md:39 ("72-75% fewer readings") is unretracted. Caveat: the "40x misses" compares dev coarse4 with the site-8/9 list (different sites). |
| APPROACH-02 | PARTLY | MAJOR | The >4-within-1-dB shares (31/46/65/70/83%) reproduce, and censored top-4 reporting does make the score an upper bound (conservative). But the premise is not wrong: scarce full narrow-beam (CSI-RS/P2) sweeps are exactly what the project budgets; SSB beams are wide beams, not the 64-beam narrow codebook. This is a framing/realism issue that overlaps APPROACH-01 (the coarse stage is cheap), not a validity defect. |
| APPROACH-03 | CONFIRMED | MAJOR | SNR, good-beam counts and max/p10 reproduce (definition: (max-floor)/floor). Site 7 is 93% within 5 dB of the floor; 17.8 good beams collapse to 4.7 after floor subtraction. The Week 13 site-7 "-27% readings" is also at 11.7% vs 2.8% misses, so it is not a win anyway. Overstatement: P0 C2 also tested A2 (borrowed cutoff fails), which could fail; only A3 (local validity) is near-automatic. coarse4's own advantage survives floor subtraction (<=0.54%). |
| APPROACH-04 | CONFIRMED | MAJOR | Miss-magnitude (dB loss) is reported only for rankers in Week2/Week3; no conformal report gives RSRP loss, KPI at 2/3 dB, small-K KPI-1, or effective rate vs overhead. Lists of 26-40 beams are outside the K range 3GPP evaluates. |
| APPROACH-05 | PARTLY | MAJOR | G2-c C1 FAIL and the exchangeability diagnosis are in REPORT_G2c.md as stated; the product form checks (0.8^9/2=0.067 = K1 bound; 0.8^n<=0.1 -> n>=11). Overstated: exchangeable sites (a random draw from a population of heterogeneous sites) still allows site shift; the failure is population shift (fresh cities harder; permutation p=0.07). T3 also has a necessity/converse part (theory.md:14), so "novelty thin" is a judgement, not a defect. |
| APPROACH-06 | PARTLY | MAJOR | Confirmed: no BM-Case1 Set-B-RSRP-input baseline exists anywhere in the repo; every-4th-alone misses reproduce; G1 numbers (7-40 deg, top-1 0-4%) are in Paper2/G1/REPORT.md. Errors: G1 is SIMULATED (DeepMIMO), not measured; the Week 12 exploratory method is not Set-B-input prediction but a position (lookup) ranking of the 16 coarse beams (exploratory_coarse_cp.py:15-16); and its 13-17 readings come at 1.7-3.8% vs ~0.1% misses, a trade, not a dominance. |
