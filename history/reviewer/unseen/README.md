# Rerun the main unseen-city result (SIMULATED)

The result: a network trained in 25 cities finds a beam within 1 dB of the best in four cities it never saw, with fewer readings than the best rival without a network ([Paper2/G31](../../../Paper2/G31/REPORT.md)). All data here are ray-traced, not measured.

## Verify it (under one minute on an Apple M1)
```bash
python3 -m pip install -r requirements.txt
```
```bash
unzip -o unseen_city_artifacts.zip
```
```bash
python3 reviewer/unseen/verify.py
```
Run these in the root of a fresh clone. The zip is **not in git** (433 MB, 675 files: weights, fitted rivals, the four cities, stored searches). `pack.py` makes it; its SHA-256 on 2026-12-27 is `27081b59523a8dcc66429234375e2c75b8582bc262993168f0e487b46c66da20`. It still needs a public home (for example Zenodo) before submission.

`verify.py` checks the hashes of all frozen files, plays the three networks and the rival again on two test towers and compares every step with the stored searches, and scores the main setting with separately written code. Tested on 2026-12-27 from a fresh clone plus the zip: all steps identical, PASS, 36 s. Not tested on another computer; there, small rounding differences are possible.

## Recalibrate it for another site or target
The stopping threshold needs 19 users of the new site with known powers. `Paper2/STRESS_G30/stress.py` (`table`) redraws those users and sets the threshold again, for both fallback rules. `test_rule.py` there checks the rule on made-up data.

## Go further back
| Step | Command | Time (M1) | Extra input |
|---|---|---|---|
| Score all settings | `cd Paper2/G31 && python3 test.py score` | minutes | the zip |
| Stress test | `cd Paper2/STRESS_G30 && python3 stress.py score A2` | 1 to 2 min | the zip |
| Train one network | `cd Paper2/G30 && python3 train.py v3 0 14000 dev` | 22 to 31 min | city files of 25 training cities (3.5 GB with all others, not in the zip) |
| Fit the rival | `python3 rival.py tune`, `states`, `fit` in `Paper2/G30` | not recorded in one place | the same |
| Make the cities | `Paper2/G9` (OpenStreetMap, Sionna RT), `Paper2/G4` (DeepMIMO) | hours | downloads, see [docs/DATA.md](../../../docs/DATA.md) |

**Training is not repeatable bit for bit.** Two runs with the same seed on the Apple GPU differ already after 100 steps (checked 2026-12-27). A new training run gives a new network of similar quality, not the same one. The paper must give the weights and report several runs.

`Paper2/G31/test.py play` refuses to run twice by design. The stored searches are the record of the one-time test.
