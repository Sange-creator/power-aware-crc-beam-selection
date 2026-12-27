# G33: the search network on measured sites (trained SIMULATED, tested MEASURED, exploratory)

> **Measured numbers replaced by [G37](../G37/REPORT.md) (E34):** site B was used here with a known recording fault.

2026-12-27. Protocol: [PROTOCOL.md](PROTOCOL.md), written before training. Code, weights and cuts were locked in [FROZEN](FROZEN) and pushed (commit 6daef48) before sites F, H and C were run. All six sites had been used by earlier methods, so this is not a fresh confirmation.

## Outcome
**The main mark failed.** On measured data the network does not beat the best rival by the 10% set beforehand: its three runs need 0.1%, 4.0% and 4.0% fewer readings. **No gain of the neural network over the best rival may be claimed on measured data.**

| Mark | Result |
|---|---|
| 1. Misses at most 10% (plus two standard errors) at every site, each run | met, 6 of 6 for each run (highest single value 11.3%, run 0 at F) |
| 2. **Main:** every run at least 10% fewer readings than the best single rival | **failed** (0.1%, 4.0%, 4.0%) |
| 3. Fewer readings at 4 or more of 6 sites | met, 4 of 6 for each run |
| 4. SIMULATED development cities: fewer than BeamCount-64 | met, 3.3 against 4.0 |

## Readings of 64, one beam per round, 25 local sweeps
| Site | Network (runs 0, 1, 2) | BeamCount-64 | Kernel list | Lookup | Point |
|---|---|---|---|---|---|
| A | 3.8, 3.8, 3.8 | 4.4 | 6.6 | 8.1 | 6.2 |
| B | 7.1, 6.6, 6.8 | **5.5** | 12.0 | 12.2 | 11.8 |
| E | 4.2, 4.3, 4.2 | 4.9 | 7.1 | 8.5 | 7.8 |
| F | 3.2, 3.2, 3.4 | 3.7 | 5.5 | 7.5 | 7.1 |
| H | 5.3, 4.6, 4.4 | **4.3** | 6.5 | 7.3 | 8.4 |
| C | 3.2, 3.2, 3.2 | 4.1 | 9.0 | 6.6 | 15.2 |
| **Mean** | **4.47, 4.30, 4.30** | **4.48** | 7.77 | 8.36 | 9.40 |

Mean saving of the network over BeamCount-64 with the six sites redrawn: 2.7% [-11%, 15%]. It loses clearly at B (24% more) and at H (10% more), and wins by 11% to 22% at the other four. All values, with misses: [summary.txt](summary.txt).

## What else came out (no marks were set for these)
1. **Two searches trained only in simulated cities work at real sites.** Network and BeamCount-64 both read about 42% fewer beams than the best one-length list (kernel) on average, at every site, with misses near 10%. Seeing the readings and stopping per user is what helps, not the neural network. Two cautions: a list needs one round of feedback and the searches about 4.5; and the lists miss less often (6% to 8% against 9% to 10%), because one common length cannot be tuned finely.
2. **Four beams per round:** network 8.2 to 8.4 readings, BeamCount-64 14.9. This is **not** a win on measured data: the kernel list needs 7.8 readings in a single round, or about 10 if its length is rounded up to multiples of 4 ([recheck.txt](recheck.txt)). BeamCount-64 is a weak rival in this setting.
3. **Without local sweeps** (facing and noise floor still taken from the 25 sweeps): network 8.2 to 8.7, BeamCount-64 5.4. The network depends more on local sweeps. BeamCount-64 even does better without them at A and E (4.0 and 3.8 against 4.4 and 4.9).

## Repair before the lock
In the secondary run without local sweeps the measured floor was not subtracted, so nearly every search ended in a full scan. Repaired after sites A, B, E and listed in the protocol. The main setting is unchanged. A check on the number of simulated users was also loosened, because one small tower has fewer users than it asked for.

## Checks
- All 20 hashes in FROZEN agree after the runs.
- [recheck.py](recheck.py) scores the saved traces again with plain loops: same misses and readings on every fourth split at all sites. It shares the data loader and the traces, so it does not test those.

## Limits
- All sites used before; six sites are few. The 100 splits of a site share the same drives, so the standard errors in mark 1 are too small.
- The recorded values fit amplitude better than power at A, B and E. This was not checked against the DeepSense documentation. If true, 1 dB here is 2 dB in power.
- A recorded sweep is both the reading and the truth. Real reading noise is not tested.
- The cost of 25 + 19 local sweeps is not included in the readings.

## Meaning for the paper
Gap 1 of the [outline](../../paper/unseen/OUTLINE.md) is answered: negative for the network against the best rival. By the rule set there, the paper is a simulation paper with an honest measured section, not a TWC or TCCN claim of a measured gain. With 256 beams and noise (SIMULATED, G31) the network still wins; with 64 beams and about 4 readings there is little left to save.
