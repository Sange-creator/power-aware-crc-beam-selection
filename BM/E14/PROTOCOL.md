# E14 kill test: does sweeping again gain anything?

Written 2026-12-23 before the code. MEASURED; stopped-car runs of E11 (<= 0.05 m per step) in scenarios 2, 32, 33, 34, the only repeated sweeps we have. Used before, descriptive.

Take m = 1, 2, 3, 5 consecutive sweeps, average the power per beam, pick the strongest. Judge the pick on the mean of the next 3 sweeps of the same run, which played no part in the choice. Same starting points for every m.

**Report:** power gained over m = 1 in dB, and how often the pick is within 1 dB of the best on the judging sweeps. Interval by resampling runs.

**Kill rule:** if m = 5 gains less than 0.1 dB in at least 3 of 4 scenarios, a "sweep again or accept" method has nothing to win here and is not built.
