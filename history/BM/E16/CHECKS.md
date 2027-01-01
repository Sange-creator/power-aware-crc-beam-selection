# E16 attacks (written after the frozen run, before running them; post hoc, exploratory)

P-cover failed F3 and is dropped. These checks concern the simple lists: P-named, P-skip1, and N-APS as their named-beam counterpart (same data, settings and conformal rule).

- **B1 fair floor:** the floor holds for samples with another drive within 0.25 m and for a stated coverage. Recompute list sizes on exactly those samples and set the floor at the coverage *the power-aware list actually reached*. Interval: drives resampled jointly for the list and for R2. "Below the floor" counts only if the upper end of size / floor is under 1.
- **B2 price:** mean dB loss of the best listed beam, for goal-N and goal-P lists.
- **B3 same length:** cut the N-APS list to P-named's average length by lowering its threshold, and report how often it still contains the named beam.
- **B4 cause of the P-cover failure:** share of samples whose first good beam comes only after all neighbours are covered.
