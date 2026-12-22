# E4 checks

Two independent agents checked E4. Neither edited the repository.

## Before the run (code review, no College Ave beam data read)

- No blocking bug. Methods, splits, statistics and pass rules match [PROTOCOL.md](PROTOCOL.md).
- Fixed before the freeze commit (fe1d728): all data checks now finish before any method starts; `--check` also needs committed code; results are saved before the summary is built; two more imported files are covered by the freeze check; beam-file paths with a leading slash are handled.
- After the fixes, tower E of the dry run was identical to the earlier dry run.
- Dry run, arm R, against earlier results: P miss 0.0145 / 0.0142 / 0.0191 (A / B / E) against 0.0147 / 0.0137 / 0.0196 in E1; borrowed K at E 0.0521 against 0.0537 in E6.

## After the run (own code, from the raw beam files)

- **108,000 of 108,000** (draw × drive) rows match for P, F8, CR, C4 and C8, in both arms and at both towers. K matches in every draw for P and CR.
- Fit, calibration and test drives are disjoint in all 2,400 designs. The arm T test drives are the latest by time.
- 109 samples (0.94%) have missing beams. They are exactly the 109 samples whose published best-beam label differs from ours: the label points at a missing beam.
- **C-H3 is on the borderline.** Over 40 other bootstrap seeds, p averages 0.051 (0.046–0.055), and 30% of seeds fall at or below 0.05. The pre-registered seed gave 0.0505, and that is the reported value.
- C-H1 and C-H2 are confirmed under every seed tried.

**Not independently recomputed:** M and MARG (so C-H6), borrowed K, the 2 and 3 dB misses, and the per-bin tables. The same code reproduced the earlier E5 and E6 values for M, MARG and borrowed K on dev data.
