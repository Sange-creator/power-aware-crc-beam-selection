# E4 protocol (FINAL): one-shot confirmation on College Ave (MEASURED, DeepSense 32–34)

**Status: FINAL, 2026-12-22. Approved by the owner on 2026-12-22 ("Approve E4").** This file is committed before the E4 code is written and before any beam index, beam power or mmWave value of scenarios 32–34 is read. It replaces [PROTOCOL_DRAFT.md](PROTOCOL_DRAFT.md), which is kept for the record. Changes from the draft are listed in section 7.

**One shot.** The methods run once on College Ave. Results are reported whatever they are (kill rule K4). Nothing is retuned.

**Scope of the approval:** scenarios 32, 33 and 34 only. Scenario 6 stays locked and its status is still open. Scenarios 5, 8 and 9 are not loaded. The simulated test cities stay locked.

## 1. Sites

| Tower | Scenarios | Drives | Order |
|---|---|---|---|
| CA1 | 32 + 33 (same mast, 5.3 m) | 15 + 18 = 33 | 32 (01:22–01:51), then 33 (04:09–04:45) |
| CA2 | 34 (66–68 m from CA1) | 31 | 06:36–07:27 |

- CA1 and CA2 are reported separately, but College Ave counts as **one independent site**: the towers are under 100 m apart.
- Order is by each drive's first `time_stamp`. The files have no date, so clock order is assumed to be time order.
- In arm T at CA1, the early set is all of 32 plus the first 8 drives of 33. The test set is the last 10 drives of 33.

## 2. Data checks (not outcomes; run once before any method)

1. Each beam file has exactly 64 values.
2. **Missing values.** The DeepSense pages say that under 1% of power vectors contain NaN and should be treated as zero. The score uses logarithms, so a NaN, zero or negative beam is set to the smallest positive power in the same sample. Such a beam can then never be the best beam. A sample with fewer than 32 positive finite beams is dropped. **Abort** if over 2% of a tower's samples need either treatment.
3. **Beam index.** The published `unit1_beam` equals argmax + 1 (or argmax, if 0-based) for ≥ 95% of samples. Otherwise **abort**, because the column order would be unclear.
4. Row counts are 3,235 / 3,981 / 4,439, and drives are 15 / 18 / 31.
5. Report only: power range, share of samples per SNR bin, share of samples whose best beam is in Set-B.

Set-B is columns 1, 9, …, 57 (1-based), as on dev. If the loader crashes on file format, it may be fixed and disclosed, but only before any method has run.

## 3. Frozen methods

Common settings are those of `BM/E1/e1.py`, imported and not edited: 2×128 ReLU MLP, Adam lr 1e-3, 4,000 steps, batch 256; last layer fine-tuned on 6 target sweeps for 600 steps at lr 1e-2; model seed = draw mod 3.

| ID | Method |
|---|---|
| P | B8 + MLP-B + conformal K; α = 0.02, x = 1 dB, n = 49. Pretrained on all samples of all dev towers (scenarios 1, 2, 3, 4, 7) |
| F8 | Same ranker, fixed K = 8 (16 readings) |
| C4, C8 | Coarse search (nominal 20 / 16 readings) |
| CR | P with K from censored top-4 reports at 1 dB steps (E2 `N4q1`). Amortised readings = (1 − p)R + 64p, p = 49/2000 |
| M | SNR-Mondrian K (E5) at α = 0.10, n = 19, with the E5 observable bins (Set-B max/min < 6, 6–12, ≥ 12 dB) and fallback rule |
| MARG | Marginal K at α = 0.10, n = 19 (reference for M, descriptive) |
| BOR | Descriptive. K borrowed from dev: each dev tower is scored by a model pretrained on the other two and fine-tuned on 6 of its sweeps, 49 scores per tower, 147 pooled, α = 0.02 |

## 4. Design

**Arm T (primary).** For each tower:
- The early set is the first 23 drives in time order. The test set is every sample of all later drives (10 at CA1, 8 at CA2).
- 200 random draws. Each draw permutes the early drives: 6 give one fit sweep each and 17 give up to 3 calibration sweeps each, trimmed at random to 49.
- For n = 19, the first 7 calibration drives are used, as in E1.

**Arm R (secondary).** 1,000 random splits over all drives with the same counts. All remaining drives are the test set, as in E1.

**Seeds.** `default_rng([133000 + draw, tower index, arm index])`, with borrowed designs keyed separately.

**Uncertainty.**
- Intervals are 95% percentile intervals from the two-level bootstrap (draws × test drives, crossed), with 10,000 resamples.
- "SE" in the pass rules is the Monte Carlo SE over draws (`e1.ratio_mcse`), as in E1. It ignores the sampling of test drives, so the rule is strict.
- **Known weakness, stated in advance:** arm T has only 10 and 8 test drives, so its intervals will be wide and approximate.

## 5. Hypotheses (arm T unless stated; every rule must hold at both towers)

**Confirmatory family**

| ID | Statement | Pass if |
|---|---|---|
| C-H1 | Validity at a new campaign | P miss ≤ 0.02 + 2·SE |
| C-H2 | Model ordering beats coarse refinement at equal readings | F8 miss < C8 miss |
| C-H3 | Efficiency trade-off | P mean readings < 20 **and** P miss ≤ C4 miss + 0.02 |

**Secondary**

| ID | Statement | Pass if |
|---|---|---|
| C-H4 | Cheap calibration from fine reports (a hypothetical mode: 3GPP steps are 2 dB) | CR amortised readings < 20 **and** CR miss ≤ 0.03 |
| C-H5 | Validity in arm R | P miss ≤ 0.02 + 2·SE |
| C-H6 | Control per observable bin | M miss ≤ 0.13 in every observable bin with ≥ 5% of test requests |

**p-values for the confirmatory family.** These are reported beside the pass rules and do not change them. They are one-sided, from the paired bootstrap, computed as (1 + count)/(1 + 10,000). The larger of the two towers' values is taken, then Holm-adjusted over the three hypotheses at 0.05.
- C-H1 null: P miss ≥ 0.04, the margin used for order shift in E1-H4. A large p means validity was not shown at that margin; it does not mean validity was refuted.
- C-H2 null: F8 miss ≥ C8 miss.
- C-H3 null: P readings ≥ 20 or P miss ≥ C4 miss + 0.02 (the larger of the two p-values).

**Wording rule.** A hypothesis is "confirmed" only if its pass rule holds and its Holm-adjusted p is ≤ 0.05. If only the pass rule holds, it is "passed, not statistically established".

**Expectations stated in advance.** C-H4 is expected to fail if reports are noisy (E7).

**Descriptive.**
- Misses at 2 and 3 dB, mean RSRP loss, floor-subtracted miss, and misses by true-SNR bin.
- P(miss > 0.04) over draws; the dev range is 0.05–0.12.
- Miss with each test drive weighted equally.
- Per-scenario results in arm R.
- BOR and MARG.

## 6. Procedure

1. Commit this protocol.
2. Write `e4.py`. Its `--dry` mode uses each dev tower as a stand-in target (pretrained on the other two) and a synthetic folder to test the College Ave loader. The guard blocks 5, 6, 8 and 9 always, and 32–34 unless `--final` is given.
3. An independent agent reviews the code against this protocol without touching College Ave.
4. Commit the frozen code. `--final` refuses to run if `e4.py` or this file differs from the commit, or if final results already exist.
5. Extract only the beam-power files, then run `--final` once.
6. An independent agent recomputes the numbers with its own code.
7. Write `REPORT.md` the same day. A failure of C-H1 or C-H3 is a headline limitation.

## 7. Changes from the draft (all made before any College Ave beam data was read)

1. **Missing values.** The draft aborted unless every sample had 64 finite beams. The DeepSense pages state that some do not, so the draft would have aborted on a known feature. Section 2 now follows the documentation.
2. **Fit sweeps.** The draft said both "the 6 earliest fit sweeps" and "each draw randomises which early drives are fit". The second is used, as in E1 arm T.
3. **SE and p-values** are now defined exactly, along with the wording rule.
4. **Beam-index check** now has a tolerance.
5. **One-sample-per-drive calibration** is dropped. The draft already noted it is infeasible here.
6. **GPS lag.** The L3 audit asked for a GPS–beam lag diagnostic. No E4 method uses GPS, so it is not run.
