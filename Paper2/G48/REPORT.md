# G48 report: what a miss costs, computing time, BeamCount in recorded order

2026-12-29. MEASURED powers, all six used sites, exploratory. The rates come from a MODEL. [Protocol](PROTOCOL.md) written first. Nothing was trained, tuned or selected.

## Outcome, unfavourable points first
1. **Fewer readings are not always more rate.** Where 64 readings take 5% of the time and rounds are free, the network (4 beams per round) has 0.1 to 2.2% **less** rate than the plain fixed search.
2. **The network's misses are worse** than those of the fixed search: 2.5 against 1.6 dB on average, and 2.6% against 0.3% of users lose more than 3 dB.
3. **Computing is too slow in our code.** One round takes 1.06 ms on one processor core. At 120 kHz that is as long as about 119 symbols; the network beats the one-round list only if a round costs less than about 19 readings (0.17 ms at one symbol each).
   Correction 2026-12-29: 19 readings is the limit if a round costs both searches the same. The one-round list needs no computing after its readings. With computing c and waiting w in readings per round, the network is ahead only if 1.3c + 0.3w is below about 5.8, so c must stay below about 4.5 (0.04 ms) even with free feedback.
4. **BeamCount fails in recorded order.** With one new sweep per drive it is within 12% misses at 2 of 6 sites, without at none.
5. For the network: it has the lowest number of readings among the searches with 4 beams per round, more rate than GP-EI in every case, and leads the fixed search when beam search takes half of the time or a round costs 14 readings (except at 5%).

## Check before scoring
Misses and readings equal the stored values of G37, G39, G46 and G22 (largest difference 3e-15), also for the network, user by user (1.14 million plays per setting). The mean loss of the fixed search (0.226 dB) equals the older value of G27. All 100 splits were used for the network with one beam per round.

## (a) Loss and rate
Recorded dB, mean of six sites, 100 random splits.

| Search | Mean loss | 95% point | Loss of a miss | Worse than 3 dB | Misses | Readings | Rounds |
|---|---|---|---|---|---|---|---|
| Network, 4 per round | 0.35 | 1.71 | 2.5 | 2.6% | 8.3% | 5.2 | 1.3 |
| GP-EI, 4 per round | 0.37 | 1.53 | 2.0 | 1.5% | 9.5% | 6.3 | 1.6 |
| Network, 1 per round | 0.42 | 1.99 | 2.6 | 3.4% | 9.9% | 3.9 | 3.9 |
| BeamCount, 1 per round | 0.38 | 1.66 | 2.2 | 2.1% | 9.7% | 4.1 | 4.1 |
| GP-EI, 1 per round | 0.39 | 1.58 | 2.1 | 1.7% | 9.9% | 5.5 | 5.5 |
| Best list, with climb | 0.24 | 1.69 | 3.3 | 3.8% | 6.7% | 7.1 | 3.3 |
| List read in one round | 0.35 | 1.35 | 2.0 | 1.2% | 7.8% | 11.0 | 1.0 |
| Fixed search | 0.23 | 0.99 | 1.6 | 0.3% | 5.7% | 11.3 | 2.0 |

If the recorded values are amplitudes, every loss in dB doubles.

Change of the mean rate of the network (4 per round), smallest and largest over SNR 0 and 20 dB and both readings of the recorded dB:

| Against | A round costs | 5% | 20% | 50% |
|---|---|---|---|---|
| Full scan | 0 readings | -4.7 to +3.0% | +11.8 to +20.9% | +74 to +89% |
| Full scan | 14 | -5.0 to +2.7% | +11.4 to +20.5% | +90 to +106% |
| Fixed search | 0 | **-2.2 to -0.1%** | -0.7 to +1.4% | +2.5 to +4.6% |
| Fixed search | 14 | -1.4 to +0.6% | +2.8 to +4.9% | +14.5 to +16.9% |
| Best list | 0 | -4.0 to -0.4% | -3.5 to +0.1% | -2.6 to +1.0% |
| Best list | 14 | -1.8 to +1.9% | +6.8 to +10.8% | +35 to +40% |
| GP-EI, 4 per round | 0 | +0.2 to +1.5% | +0.5 to +1.8% | +1.1 to +2.4% |

The searches with one beam per round lose to the fixed search in every case as soon as a round costs 14 readings.

**Expected against found.** Mean loss below 0.5 recorded dB for all: yes (at most 0.42). Network loses a little more than the fixed search: yes. A small gain in rate over the fixed search at 5 and 20%: **no at 5%** (zero or negative without round cost), about zero to +1.4% at 20%.

**Added after the results** (`g48.py extra`, stored files only, `summary_extra.txt`; asked for by reviewers of the draft, exploratory). Rates from the model:
- Against the best other search, full scan included, the network leads in none of the 12 cases with free rounds (-4.7 to -0.2%) and in 10 of 12 when a round costs 14 readings (-5.0 to +2.6%). With free rounds the best other search is the best list in 8 cases, BeamCount in 3, the full scan in 1.
- Against the one-round list at 14 readings per round: +0.1 to +1.0%, +0.6 to +1.5%, +1.6 to +2.6% at 5, 20, 50%. All 12 intervals with sites redrawn include zero.
- The network serves 76, 20 and 4% of the users after one, two and more rounds; GP-EI 54, 36 and 10%.
- Recorded order (G44) without Site F, which has four later drives: with one new sweep per drive the network misses 10.5% and GP-EI 10.3%, difference 0.2 points [-0.6, 1.0]; without new sweeps 16.2% and 13.6%, difference 2.6 [1.6, 3.7].

## (b) Computing time
Per feedback round, one user, one thread, Apple M1, choice of beams and stop score included. 42 users, 12 rounds each (47 gaps for one beam per round); first pass as warm-up.

| Search | Median | 95% point |
|---|---|---|
| Network, 4 per round, processor | 1.06 ms | 1.13 ms |
| Network, 4 per round, GPU | 9.81 ms | 11.15 ms |
| GP-EI, 4 per round | 1.59 ms | 1.63 ms |
| GP-EI, 1 per round | 1.50 ms | 1.89 ms |
| BeamCount, 1 per round | 1.77 ms | 1.90 ms |
| BeamCount, 4 per round | 2.10 ms | 2.27 ms |

GP-EI and BeamCount also need 0.5 and 1.0 to 1.2 ms once per user (preparation and first round). Not optimised. All rounds up to the length limit are counted, most of them later than a user normally needs. Browser and other desktop programs of the laptop were open (load average about 5); no other program of ours ran. The lists and the fixed search were not timed.

## (c) BeamCount, one beam per round, recorded order
| Misses % at A, B, E, F, H, C | | Within 12% | Readings |
|---|---|---|---|
| Never renewed | 38.0 14.5 14.4 23.0 31.2 14.2 | 0 of 6 | 3.5 |
| Calibration only | 14.1 11.4 12.8 19.3 9.2 13.9 | 2 | 4.4 |
| **One new sweep per drive** | 16.6 12.02 10.2 17.0 11.1 12.4 | **2 of 6: FAILED** | 4.3 |
| Every 4th drive | 32.9 11.6 10.0 18.5 14.8 13.9 | 2 | 3.9 |

Expected to fail, and it does. B misses the limit by 0.02 points; with it the count would be 3, still a failure. Same harness gives the stored GP-EI values of G44 exactly (A, first draw). F has 4 later drives.

**Consequence.** "Which search to use" changes: BeamCount is not advised if the site may change, and the choice by cost of a round must include computing. See the correction at outcome 3.

## Limits
- Used sites, random drives in (a), exploratory.
- The rate is a formula with assumed SNR and time share, not throughput. The noise floor in the recordings hides part of the loss at weak sites.
- Recorded dB may be 2 dB of power; both are shown.
- The list keeps settings tuned with the climb. The network with one beam per round was not tested in recorded order.

## Run
`g48.py cpu` 4 min, `net 4` 18 min, `net 1` about 15 min, `count` 11 min, `score`, `table`, `time cpu`, `time gpu`, `order` 10 min, `orderscore`. A first `net 1` run was stopped at site B because it was slow (a new array shape every round) and started again with fixed shapes; the results do not depend on it. User-level plays (`play_*.npz`) are not in git; they are rebuilt by these commands.
