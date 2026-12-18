# Discovery 07 — When local validation misleads us

Run python3 stress.py in this directory with NumPy and pandas. Results are synthetic. No neural model was trained. Seeds 2400–2499 each share random draws across cases. The first 10 or 25 positions supply pilots, the last 600 are held out. Each sweep gives 64 powers. Select eight beams and average the gap to the strongest, clipped at 20 dB per point. ok denotes a mean gap at most 1 dB. cvL and cvS are leave-one-out pilot losses for linear and two-center correction. Lower wins with linear winning ties. Frozen is a comparator only.

Slope and switch are controls. Rare uses a 5% secondary direction. Noisy adds independent 3 dB standard deviation Gaussian errors to each pilot beam in dB. Combined adds both switching and slope. Curve uses sinusoidal drift. Cluster uses that same drift and identical test points but confines pilots to 15% of the position interval. These are abstract coordinates with independent test points, not physical vehicle tracks.

To audit confident failures filter runs.csv to n=25, min(cvL,cvS) <= 1 and ok=False. Counts out of 100 per case are cluster 100, rare 15, noisy 2, all others zero. This diagnostic is retrospective. It is not a deployed rejection rule.

## Next independent test
Before inspecting new outcomes lock a spatial coverage rule using planned route coordinates only. Divide the route into five equal segments. If any segment lacks a pilot, flag insufficient coverage. Compare uniform random, concentrated and evenly spaced sampling at equal budgets. Include curved drift, abrupt blockage, mixed drift and switching, and a local nearest-neighbor baseline. Count deferrals and extra sweeps. A rule that rejects everything has no deployment value. Check whether collecting missing segments reduces false confidence and whether a nonlinear correction then improves actual loss. Test on separate vehicle passes before making practical claims.

## Proposed paper decision
Train a small source network once. Freeze data splits by site and drive before model selection. Compare frozen, simple corrections, local lookup, selector, fine-tuning and scratch training at the same target budget. Report per-site loss, tail risk, failures, fits, time, and sweeps. Use paired uncertainty by drive. Keep the simplest approach if the new method adds no reproducible benefit. No novelty or real-world performance claim yet.
