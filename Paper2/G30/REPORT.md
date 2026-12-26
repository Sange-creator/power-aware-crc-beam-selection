# G30 report: a search network that has learned with noisy readings

**SIMULATED. Development evidence only.** 15 towers in five development cities (Nairobi, Prague, Dhaka, San Francisco, Columbus), 25 local sweeps, 19 calibration users, 8 splits. [Protocol](PROTOCOL.md) written before training. The four Nepal cities and the locked cities were not opened.

## In short
A network trained with reading noise beats every rival we have in all five settings, for all three training runs. At 1 dB noise, where the old network lost badly, it needs 42% to 60% fewer readings than the best rival. Mark 1 (misses at most 10%) was missed by a hair without noise in two of three runs; a check made afterwards shows this is chance of the calibration draw.

## Result at the settings fixed before the run
Readings per request (misses).

| Setting | run 0 | run 1 | run 2 | best rival | old network | no search |
|---|---|---|---|---|---|---|
| no noise, 1 per round | 9.8 (9.9%) | 10.3 (**10.2%**) | 9.8 (**10.1%**) | 13.5 (9.9%) | 10.7 | 256.0 |
| 0.5 dB, 1 per round | 12.1 (9.4%) | 12.5 (9.4%) | 12.9 (8.6%) | 19.9 (10.4%) | 15.3 | 272.7 |
| 1 dB, 1 per round | 43.6 (9.2%) | 56.7 (8.5%) | 45.7 (8.3%) | 88.0 (8.3%) | 469.1 | 577.2 |
| 0.5 dB, 4 per round | 18.6 (9.4%) | 21.6 (9.3%) | 19.8 (9.2%) | 37.4 (9.1%) | 24.1 | 272.7 |
| **1 dB, 4 per round (main)** | 75.9 (8.4%) | 111.8 (8.3%) | 79.5 (8.4%) | 191.5 (8.1%) | 482.6 | 577.2 |

Saving against the best rival, 95% interval (cities and towers redrawn):

| Setting | run 0 | run 1 | run 2 |
|---|---|---|---|
| no noise, 1 | 27.6% [20.8, 35.2] | 24.1% [17.1, 33.0] | 27.7% [20.4, 35.5] |
| 0.5 dB, 1 | 39.0% [25.3, 51.9] | 37.2% [22.6, 50.2] | 35.2% [12.5, 50.1] |
| 1 dB, 1 | 50.5% [17.9, 71.1] | 35.6% [**-24.6**, 71.0] | 48.1% [3.3, 76.2] |
| 0.5 dB, 4 | 50.3% [44.6, 55.4] | 42.3% [27.7, 53.5] | 47.1% [37.0, 56.5] |
| **1 dB, 4** | 60.3% [40.6, 77.9] | 41.6% [17.0, 66.2] | 58.5% [33.0, 79.3] |

## Marks

| Mark | run 0 | run 1 | run 2 |
|---|---|---|---|
| 1. Mean misses at most 10% everywhere | pass | **fail** (10.2% without noise) | **fail** (10.1% without noise) |
| 2. Main: 1 dB, 4 per round | pass | pass | pass |
| 3. 0.5 dB, 4 per round | pass | pass | pass |
| 4. Fewer readings than no search | pass | pass | pass |
| 5. No more than 12.3 readings without noise | pass | pass | pass |

## Two checks made after the result (exploratory, `resplit.py`)
The main run draws the calibration users once per split, so single numbers move with luck. Here the same searches are kept and the calibration users are redrawn 100 times.

- **Misses.** Without noise: 9.9%, 10.0%, 10.1% for the three runs. The proof puts the mean at no more than 10%; the rest is drawing noise. With noise the mean is between 8.3% and 9.7%. The worst of the 15 towers is at 10.5%. The 3 to 8 towers above 10% in `summary.txt` are therefore mostly luck of the draw and not towers where the method fails. The mark 1 verdicts above stay as they are.
- **A harder comparison.** The stopping setting (cut) was fixed before the run. If the rival may choose its best cut afterwards and the network keeps its own:

| Setting | run 0 | run 1 | run 2 |
|---|---|---|---|
| no noise, 1 | 26.2% | 22.9% | 25.8% |
| 0.5 dB, 1 | 39.6% | 35.3% | 36.1% |
| 1 dB, 1 | 37.6% | 16.8% [-6.2, 38.8] | 31.1% |
| 0.5 dB, 4 | 51.6% | 47.7% | 47.3% |
| **1 dB, 4** | 54.0% [47.4, 62.5] | 32.2% [9.1, 52.9] | 44.7% [29.4, 60.3] |

**Quote these, not the 60%.** At 1 dB, 4 per round: 32% to 54%.

**Leak check** (`leak.py`): junk in the true powers and in every reading not yet taken changes nothing, for all three runs in all five cities.

## What it means
- The failure at 1 dB came from training without noise, not from the idea of a learned search.
- The rival was trained with the same noise, was told the noise level and also chooses its served beam. The remaining gap is what the network learns beyond counted antenna statistics.
- Runs differ. Run 1 is clearly weaker at 1 dB, and at 1 dB with one reading per round its advantage is not certain. The paper must show all runs, not the best.

## Limits
1. Simulation only.
2. These five cities were used to choose cuts and rivals in earlier steps. This is not a fresh test.
3. The noise is Gaussian in dB with a known size. The channel stands still during the search and the fallback.
4. The 25 local and 19 calibration sweeps are taken as free of noise and their cost is not counted.
5. The guarantee is an average over calibration draws and users, not a promise for one tower with one draw.
6. The saving counts readings. Rounds at 1 dB, 4 per round: 6.0 to 6.4 against 8.5.

## Files
`summary.txt` (all runs), `summary_seed0.txt` (as first reported), `resplit.txt`, `leak.txt`, `train_v3_*.log`. Training: about 22 minutes per run on an Apple M1. Weights stay in `Sim/out/g28_models/v3_{0,1,2}.pt` (not in git). Repeat: `python3 train.py v3 <run> 14000 dev`, `python3 run.py net v3_<run>`, `python3 run.py score v3_0,v3_1,v3_2`, `python3 resplit.py`.
