# G67 · Automatic selection after G66

2026-12-31. SIMULATED development only. Before computing G67. G66 is
known. Diagnose and iterate without selecting on measured sites. No
architecture changes, training, locked sites, downloaded data or paper edits.

Use the original G37 simulation archive in G33 tower order (G33 DEVC
only, five cities, three towers each, seeds [50,tower,draw], draws 0–11).
25 context sweeps, no extra calibration sweeps, four beams per round,
three fixed networks evaluated separately, miss above 1 recorded dB.
Use G66 scores and strict crossing, completing all 64 after 48 if needed.
Assume direction already aligned as in the simulator. Orientation errors
are a separate input problem. Report any fallback cost in readings.

Hold out one entire development city in turn, including its cutoffs.
On the other four, compute per-network G61 cutoffs at 1, 1.5, 2, 2.5,
3, 4, 5 and 10% using only those simulated users. Controls: fixed 2%,
fixed 5% and the old G61 tower-average selector (10/5/2/1).
Average the three networks within draw, draws within tower, towers
within city and cities equally. Report individual-run failures too.

Primary iteration: select one common level minimizing readings among
policies keeping every training draw at or below 7.5% mean misses.
This reserves a prespecified quarter of the 10% target for shift.
Second iteration if needed: optimize separate first and later levels,
first no higher than 2% (G66), later at least first, same guard.
Third if needed: use the second family with a 6% guard. Include a
full-scan fallback if none qualify. Ties prefer smaller first then later
levels. Report every attempted iteration, including failures.

Stop at the first rule with (a) no held-out draw mean above 10%,
(b) lower mean readings than fixed 2%, and (c) savings in at least
four of five held-out cities. Freeze its settings fitted to all 15
development towers and commit before testing fresh simulated draws.
If none pass, diagnose the failure before further work. G67 is a
development screen, not confirmation. No selection on fresh validation
results. Retain all settings, results, seeds, and checks of the G66
controls. Validation beyond simulation requires a new measured place.
