# G66 · Why did the simulated level fail?

2026-12-31. Exploratory diagnosis of existing results only. G61–G65 outcomes
are known. Commit before computing new diagnostics. No training, tuning,
new selector, raw recording access, site opening, downloads or paper edits.

1. SIMULATED. Reconstruct G61's 10, 5, 2, 1% thresholds independently per
   checkpoint using G37's 180 stored development tasks (15 towers in order,
   12 draws each). Keep the four-beam search, price 0.05 and >1 recorded dB
   miss definition. Select the largest level whose worst tower, averaged
   across draws and three runs, misses at most 10%. Report headroom,
   number of draw means above 10%, worst draw and worst tower by run.
   These are in-sample diagnostics on dependent tasks.
2. MEASURED. Verify G63 corrected first-sweep recorded-order results against
   archived G61/G63 plays. Contrast with G63 mixed test splits at each
   level. Preserve per-drive and equal-site weights, C1/C2 averaged as one.
   Report mean, worst and sites above 10%. A change of split also changes
   context and test population. It cannot establish a causal effect of time.
3. On the same recorded-order requests compare 5% with 2%. Count earlier
   stops, misses prevented and misses introduced by continuing, first-round
   contribution to the net difference and additional readings. Check the
   paired identity per drive. Report all sites, including any reversals.
4. MEASURED G62. Use stored frozen and planned sign-reversal summaries
   for scenario 41. Contrast 5% and 2% separately under each sign. Preserve
   the official outcome. Assess whether the orientation issue alone can
   account for all observed failures by checking the corrected six sites.
   Do not treat this street as a new place.

Stop and investigate if simulation selection differs from G61, controls
disagree beyond stored precision or paired counts fail. No causal claims,
new guarantees or confirmation. Keep original files and write only G66
outputs plus the project records. Document commands, inputs and limitations.
