# G65 · What changes at half a recorded dB?

MEASURED, exploratory. Six used sites. The [protocol](PROTOCOL.md) was committed as b69415b before execution. Independent paper validation is pending.

## What changes

**The strict stopping rule still works on these sites after recalibration, at a higher cost.** On later drives in recorded order, the network with the 2% level goes from 2.4% misses and 7.9 readings to 3.5% and 12.0 readings. The worst site goes from 4.2% to 6.6%. All six stay below the 10% target. The 5% level misses 12.4% at Site 5. On mixed drives, the recalibrated 2% level misses 3.2% on average, worst 6.3%, with 11.9 readings. The 5% level misses 10.6% at Site 5.

**Keeping the original cutoff gives a different answer.** If we simply score the original 2% network decisions at the tighter tolerance, misses on later drives average 7.7% and reach 12.8% at Site 5. The 2% level describes calibration in simulation. It gives no guarantee at a measured site.

**The advantage over the climbing list disappears.** On mixed drives with the same 25 context and 19 calibration sweeps per tower, the network formerly saved 20.5% of readings over the list. At half a recorded dB it needs 14.0% more on average. Each wins on readings at three sites. The 95% interval for the network's saving spans −30.2% to +1.0%. The list misses less often at every site. The network still saves 38.1% [32.2%, 42.2%] over GP-EI.

| Mixed drives with local calibration | Original misses / readings | Same decisions scored at 0.5 dB | Recalibrated misses / readings |
|---|---:|---:|---:|
| Network, four | 7.9% / 5.13 | 16.2% | 9.0% / 8.07 |
| GP-EI, four | 8.7% / 6.16 | 21.1% | 9.4% / 13.02 |
| Climbing list | 5.8% / 6.45 | 7.1% | 6.2% / 7.07 |
| Fixed search | 5.7% / 11.31 | 15.3% | 5.3% / 12.93 |

With one beam per round the ranking reverses. The network goes from 3.72 readings to 7.67 and BeamCount from 3.80 to 5.54. BeamCount exceeds 10% misses at Sites 2 and 3. The network stays below 10% at all six on mixed drives.

## How to read the result

A miss means the served beam falls more than 0.5 recorded dB below the strongest. This checks the effect of interpreting readings as amplitudes. It cannot identify the instrument's physical units. The network weights, input features, beam selection, score prices and original fixed-search menu selection stay frozen. For the new criterion we recompute local cutoffs and separately derive copied cutoffs from the same SIMULATED development tasks. The two data sources never contribute to one average.

We use G63's orientation at C1 and C2, the G37 lag correction and the original calibrated coordinates. Each site gets equal weight, with C1 and C2 averaged first. Whole drives stay separate. The order replay averages draws per later drive. The mixed replay uses 100 splits and equal drive weights within splits. Four later drives at Site 4 and nearby sites limit generalization. No new place was tested.

## Validation handoff

The affected results are the main mixed/recorded table, copied-level comparisons, real-site readings and the sentences on savings versus GP-EI and the climbing list. Preserve the original 1 dB findings with their definition. The [full comparison](summary.txt) and [aggregated rows](results.csv.gz) provide the sensitivity results.

The public [reproduction instructions](REPRODUCE.md) distinguish checking aggregated results from replaying the models. The first-round and rate summaries reproduce 32 historical checks. G64 comparisons have separate checks. The draft's renewed GP-EI row averaged already rounded site percentages. Its 9.6% becomes 9.7% when rounding once (9.65569%). The generator now uses full precision. The paper agent should review this discrepancy when regenerating the table.

## Execution

From Paper2/G65, system Python 3, Apple M1, one replay with one GPU worker and at most three CPU workers. Original seeds were 1301 and split 0–99, [1700, draw] for recorded windows, [50, tower, draw] for simulated development tasks, checkpoint indices 0–2, and seed 0 for 4,000 site bootstrap draws. G61 uses ten recorded draws per tower except H with four. G22 lists and fixed search use 100 except H with 30.

- `python3 experiment.py` took 352 seconds through the simulated and recorded-order results. I stopped the initial full mixed replay before it wrote mixed outputs and used a separate implementation that stops processing a test user once all necessary thresholds have been crossed. Calibration rows always run to completion.
- `python3 rivals.py` took 841 seconds. The script is now called `baselines65.py` to avoid a name collision with G15.
- The first mixed launcher name collided with G61's mixed module. I renamed it before running the mixed replay.
- `python3 mixed_drives.py` took 1,947 seconds. All corrected 1 dB controls passed the specified tolerances.
- The first export caught that list and fixed results were stored by draw. I regenerated these recorded-order summaries by later drive (17 seconds) and verified their averages agreed within 1e-10. `python3 summarize.py --export` took under a second.
- `python3 paper/unseen/checks.py --raw --verify` from the repository root took 8 seconds. It matched checks.txt and the new aggregate inputs. See REPRODUCE.md for the public checks.
