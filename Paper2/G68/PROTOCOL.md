# G68 · SIMULATED development, 2026-12-31

After G67, retain its archive, city folds, weights, held-out success
criteria, controls, 1 dB definition and costs unchanged. No new data.
Test one delayed relaxation rule. Keep fixed 2% through m rounds
(m from 1 to 12), then increase each network's score cutoff by a common
offset from 0, .05, .1, .25, .5, .75, 1, 1.5, 2, 3, 4, 8.
Minimize training mean readings subject to every training draw mean
at most 7.5%. Break ties by smallest offset then longest protection.
If infeasible use fixed 1% under the same guard, otherwise scan all.
Report all choices and individual breaches. If successful refit on
all development data, commit thresholds and validation protocol before
fresh simulation. This is exploratory. No measured or locked sites.
