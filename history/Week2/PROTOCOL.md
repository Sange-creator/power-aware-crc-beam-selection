# Week 2 transfer test: rules fixed before any target result

- Source: scenario 1 only. Network: 2 inputs, two hidden layers of 64, 64 outputs.
  Trained once per seed (3 seeds). Epochs and fine-tune settings are chosen on
  source-site data only (scenario 1 held-out sequences, scenario 2 = same base station).
- Development targets: scenarios 3, 4, 7. Scenarios 3 and 4 share a base station,
  so this is two independent new sites.
- Untouched: 5, 6, 8, 9. Not loaded by the script.
- Calibrated GPS for scenarios 3 and 4.
- Target split: 5 folds of whole sequences. Pilots come only from the other 4 folds.
- Budgets: 10 and 25 full sweeps, evenly spaced along the road (main) and random.
- Methods get the same pilots. Each recommends 8 of 64 beams.
- Two position inputs are both reported: metres from the base station, and
  per-site min-max (uses unlabelled route positions only).
- Primary metric: mean dB loss to the best beam, averaged per sequence.
  Secondary: fraction of positions above 1 dB.
- A method "wins" only if it beats pilot lookup at both development sites.
