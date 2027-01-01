# G10 protocol: the locked Pokhara test (SIMULATED)

Written 2026-12-23. **Status: waiting for the user's approval. Nothing of Pokhara is downloaded, built or read.** Known so far, from the inventory of 2026-12-20: 22,076 mapped buildings in the box 28.195-28.235 N, 83.95-83.99 E, 1.1% with a height.

**Question.** Does the frozen G9 model, trained on 12 other cities, need fewer beam readings than the best untrained rule in Pokhara, at the same 10% miss target?

## Fixed before the test
- **Model:** the three Ray2 networks of `Paper2/G9/FROZEN`, averaged. No retraining, no tuning, no choice between models after seeing Pokhara.
- **Download:** one OpenStreetMap file for the box above. No other city.
- **Areas, chosen by a grid and not by hand:** nine points, latitudes 28.2017, 28.2150, 28.2283 and longitudes 83.9567, 83.9700, 83.9833, in a random order fixed in `g10.py`. The first **four** points that qualify are used. A point qualifies if mapped buildings cover at least 15% of the 400 m around it (G9, amendment 1) and it gives three usable towers (at least 200 reachable users each). Beam results play no part in this. With only three qualifying points, three are used; with fewer, the test is **inconclusive** and no replacement city is taken.
- **Towers, users, ray tracing, inputs:** the code of G9, unchanged. Three towers per area, so 12 towers.
- **Heights:** tag or floors x 3.2 m; otherwise drawn from the known heights in the downloaded file. The model's map shows 9 m there.
- **Comparison:** 3 m position error, 25 local sweeps, 19 separate calibration sweeps, one-knob calibration, 100 splits per tower, seed 10. Rivals: model-free search, Point, Lookup, Hybrid.

## Marks (all three needed)
1. **Against the model-free search:** at least 30% fewer readings.
2. **Against the best of Point, Lookup and Hybrid** (lowest mean over all towers): at least 10% fewer readings, fewer at 9 or more of 12 towers (7 of 9 with three areas), and the 95% interval of the saving, resampling whole towers, above zero.
3. **Misses:** mean at most 10% + 2 SE, and at most 13% at 85% or more of the towers.

| Outcome | What the paper may say |
|---|---|
| All met | In simulation, a model trained on 12 cities transferred to unseen Pokhara, given 25 local sweeps |
| 1 and 3 met, 2 not | Hybrid is the method. No claim that learning helps in Pokhara |
| 3 not met | The calibration failed there; reported as the main finding |
| Inconclusive | Reported as such |

## Also reported, without a pass mark
- 0 and 6 sweeps; exact positions; the networks without a map (does the map matter?); the G8 model trained on 16 US cities.
- **Cost of the local sweeps:** requests needed before the 25 extra sweeps (256 readings each) are paid back, against the model-free search.
- **Heights:** the same towers and users traced again with unknown heights drawn evenly between 6 and 15 m. The result is called robust to heights only if Ray2 still needs fewer readings than the best rule at three quarters of the towers.

## Disclosures
- The two-city gate meant to open this test was inconclusive (Darjeeling dropped). Biratnagar alone met its marks. The user decides whether to go on.
- **The plan of 2026-12-19 asked for more:** 30% fewer readings than the best of coarse search **and lookup**. The marks here are those used since G4. Judging by Biratnagar (13%), the older mark would probably be missed; the paper reports the result against both.
- The registry foresaw Google building heights, then 6-15 m at random. G9 and this test draw from known heights instead; the 6-15 m run covers the difference.
- "Best untrained rule" means the three rules above. A stronger classical way to use the local sweeps, such as a tuned kernel method, was not built; a reviewer may ask for it.
- Code checks before approval, on used-up Biratnagar only: the test code repeats the G9 numbers exactly (31.8 against 36.6 readings), and the scene code runs through on a second Biratnagar area. In that area the one traced tower saw every user, so open areas with little to gain can also occur in Pokhara. The rules are not changed to avoid them.

## Limits
Simulated, one simulator, flat ground, mostly guessed heights. Towers in one city are not independent cities: this tests Pokhara, not cities in general. It says nothing measured about Pokhara.

## Order
User approves this file and the download, `APPROVED` records it with the hash of this file, one download, areas, tracing (about 80 s per tower, twice), one test, report whatever comes out. After the approval, code changes only to repair crashes, and they are reported. Pokhara is then used up. The other locked cities stay locked.
