# G41 protocol: calibration when nothing is known exactly

Written 2026-12-28, before any code or result of this step. The owner asked for the work to go on without questions. No download, no locked city, Nepal not used. **SIMULATED, exploratory:** the five development cities were used before. Nothing here changes the method; it closes a gap that the draft admits.

## The gap
In all our noisy tests (256 beams, 0.5 and 1 dB) the station knew, for each of its 19 calibration users, the true powers of all beams. A real station only has noisy readings. STRESS_G30 showed that one noisy scan as the reference is too strict: 62% of the users fall back at 1 dB. "Labels need repeated readings; their cost is not in our tables" is what the draft says now. The 25 context sweeps were noise-free as well.

## What a station can do
For each calibration user, all with fresh noise:
1. Run the search to its end (72 readings) and write down which beam it would serve after each round.
2. Run the fallback (320 readings: a scan of 256 beams, then the 8 strongest 8 more times) and write down the beam it serves.
3. **Label step (k, m):** take the k strongest beams of that scan together with all beams written down in 1 and 2. Read each of them m more times and average. A served beam is called good if its average is at most 1 dB below the highest average.

The highest of several noisy averages is on average too high, so mistakes lean towards calling a good beam bad, which is the safe side. Cost per calibration user: 72 + 320 + m times the number of beams in step 3. Context sweeps are single noisy scans.

**Main setting, fixed now: k = 16, m = 16.** Also shown: k in {8, 16, 32} with m in {1, 4, 16, 64}. These are not used to choose anything.

## What theory still gives
The theorem holds for the measured labels. A new user is truly missed with probability at most 10% **plus** the chance that the user is truly missed while the label step would have called the beam good. This second term is measured here (called "slip").

## Runs
Fifteen towers in five cities, 1 dB (main) and 0.5 dB, 4 beams per round, 8 splits per tower, 40 calibration draws, scoring of G36/G38. Searches: the three stored networks with joint picks (cut 0.1, as always) and GP-EI (the strongest rival; it gets its best cut, chosen on these cities). Three cases:
- **known:** noise-free context, true labels (the stored results; new code must give them again),
- **context:** noisy context, true labels,
- **all noisy:** noisy context, measured labels.

## Marks, for "all noisy" in the main setting
1. True misses of the network at most 10% on average over the towers, at both noise levels.
2. The network needs at most 10% more readings than in the case "context", at both noise levels.
3. The network against GP-EI: reported with interval, no mark (no clear difference at 1 dB was already known).
Also reported: slip, fallback share, readings spent on the site before the first user is served, and after how many users this is paid back compared with the calibrated fallback alone (320 readings per user, itself calibrated).

## Limits known beforehand
The noise is Gaussian in dB and equal for all beams, and independent between readings. The channel stands still during labelling (several hundred readings per calibration user). Five used cities.
