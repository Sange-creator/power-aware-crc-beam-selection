# G25 protocol: independent rebuild of the headline (MEASURED)

Written 2026-12-24 before the run. Only the text of `paper/journal/main.tex` is followed; no search or calibration code of G12 to G24 is imported, only the file loader `BM/E11/stage2.py`. New random splits (seed 2025, 300 per site, 100 at Sites 2 and 5 for run time). Lag of scenario 3 removed by own code. Methods: Lookup and the fixed bit-reversed order, both with the climb and the same calibration.

**Pass:** at every site, mean readings within 5% of the paper (Lookup 8.1 / 10.1 / 8.5 / 7.5 / 7.3 / 6.6; fixed order 13.8 / 13.5 / 11.8 / 14.8 / 16.6 / 10.9) and misses at most 10%. Any difference is reported and explained. The order of the "gaps halved each time" beams is read as: every 4th, then offset 2, then the odd beams, each group by score.
