# E10 protocol: does local calibration survive reading noise?

**Written 2026-12-23, before the code. NOT RUN: waits for the owner's go-ahead.** Follows Review 4 (F2, F4, supervisor step 2).
**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7 (towers A, B, E). **Development evidence only.** Scenarios 5, 6, 8, 9 and College Ave are not loaded. Noise is added by computer and labelled as such.

**Question:** at a new site, is a list length K borrowed from other towers unsafe, and is a locally calibrated K safe, when readings are noisy?

## 1. Why this is not automatic

Until now one recorded sweep served as both the readings and the answer. A real tower chooses beams from noisy readings, and it never sees the true powers, not even while calibrating.

- The conformal guarantee covers the miss rate **as measured in calibration**. If one noisy sweep is both reading and answer, its own errors are hidden, and the true miss rate can be higher than promised.
- With noise, reading more beams can make things worse, because a weaker beam may look best by luck. The miss is then no longer guaranteed to fall as K grows, which the usual rule needs. Section 4 handles this.

**Already seen on this data:** without noise, borrowed K was over target for 16 of 45, 1 of 43 and 35 of 57 learners at A, B and E, and calibrated K was never above 0.023. With 0.3 dB noise, networks with a fixed K missed 0.024–0.19. A noisy full sweep misses 1.1–1.7% at 0.5 dB.

**Stated expectation:** the cheap calibration (C1) breaks the target. The safer ones (C2, C3) hold it, but need many more readings. Outcome 2 or 3 below.

## 2. Noise

**Model:** the recorded powers P are treated as the truth. Every reading is P plus independent Gaussian noise in dB, with standard deviation σ. σ = 0, 0.1, 0.2, 0.3, 0.5.

**Step N0, done and committed before the main run: how large is σ here?**
- Take consecutive samples of the same drive whose GPS positions differ by at most 0.2 m (if fewer than 100 pairs exist at a tower, the 100 closest).
- For beams within 6 dB of the peak in both samples: difference in dB, minus the median difference over those beams, divided by √2. σ₀ is 1.48 × the median absolute value.
- Real movement is still inside this number, so σ₀ is an **upper estimate**.
- **Primary σ** = the median of the three towers' σ₀, rounded up to the next value in {0.1, 0.2, 0.3, 0.5}. If it is above 0.5, the primary σ is 0.5 and the report must say that a 1 dB target cannot be checked with this data.

## 3. Learners

- E9's **24 small core networks** (2×128: 4 read patterns × 3 goals × with and without augmentation), retrained exactly as in E9, 3-seed average. The large ones are left out because size made no difference in E9.
- **Two rankers without training:** interpolation order from grids 6/1 and 8/3. Reported separately, not counted in the tests.
- Reference: every 4th beam, then ±2 (20 readings, no calibration), under the same noise.

## 4. List-length rules

All are at target α = 0.02 with 49 calibration requests, unless stated. The served beam is the one that **looks** best among those read. It is judged on P: a miss is more than 1 dB below the true best.

**Score:** one more than the largest K at which the request is a miss (0 if it never is). It is safe when the miss is not steadily falling. If the request is a miss even after reading everything, the rule falls back to reading all beams. K is the usual conformal quantile, which is the largest score for n = 49.

| Rule | Reading used for choosing | Answer used in calibration | Cost | Possible in practice? |
|---|---|---|---|---|
| **C0** oracle | noisy | true P | – | No. It checks the code: theory guarantees it |
| **C1** one sweep | noisy sweep W | the same W | 49 sweeps | Yes. This is what we have done so far |
| **C2** two sweeps | W | a second noisy sweep W′ | 98 sweeps | Yes |
| **C3** added noise | W plus extra noise of σ | W | 49 sweeps | Yes, if σ is known. Also run with σ guessed at half and at double |
| **BOR** borrowed | – | smallest K with true miss ≤ α at both other towers, same σ | 0 | Yes. Given true powers there, which favours it |

If no K qualifies for BOR, it reads all beams. This removes S8's gap, where such learners were left out.

## 5. Tests (primary σ, arm R, tower level)

500 splits, seed base 152000, E8's split design. 10 independent noise draws per σ, with different draws for calibration, second sweep and test. Standard errors are over splits. Intervals come from the two-level bootstrap (splits × drives, 1,000 resamples).

| ID | Statement | Holds if |
|---|---|---|
| **H1** | A practical local rule is safe (C1, C2 and C3 tested separately) | At **every** tower: mean true miss over the 24 networks ≤ 0.02 + 2·SE, and no network above 0.03 |
| **H2** | Borrowing is unsafe | At **two or more** towers, at least a quarter of the 24 networks have a true miss above 0.02 + 2·SE |
| **H3** | The safe rule is worth its cost | Median readings over the 24 networks ≤ 20 at every tower, for a rule that passes H1. 20 is what the untrained reference reads |

Three practical rules are tried in H1, so passing by luck is easier. The report states all three, whatever the outcome.

## 6. Decision, fixed now

| Outcome | Rule | What we do |
|---|---|---|
| **1. Claim survives** | H1 for some rule, H2, and H3 for that rule | Outline the calibration paper around that rule |
| **2. Safe but costly** | H1 and H2 hold, H3 fails | The claim becomes "local calibration is safe but costs more than a simple search". A short letter at best |
| **3. Calibration fails** | H1 fails for C1, C2 and C3 | The original claim is withdrawn for noisy readings. Look for new sites, or write the technical report |
| **4. Borrowing is fine** | H1 holds, H2 fails | "Borrowing is unsafe" is withdrawn |

If H1 holds at the primary σ but not at the next larger one, the outcome stands but must be called sensitive to noise.

No rule, learner or noise model may be added after the main run. Later ideas are exploratory.

## 7. Descriptive

- All rules at every σ, in arm T, and at α = 0.05 and 0.10.
- Tolerance 2 and 3 dB instead of 1 dB. If only these survive, that is reported as exploratory and needs its own protocol.
- Mean loss in dB; share of splits where a rule reads all beams; chance that one calibration run ends above 0.04.
- The gap between the miss that C1 **thinks** it has and its true miss. This may be the most useful number for a reader.

## 8. Checks before results count

1. At σ = 0, C0, C1, C2 and C3 give the same K, and match E9's calibrated miss within 2·SE on these splits.
2. C0 passes H1 at every σ. If it does not, the code is wrong and nothing is reported.
3. The full sweep's miss matches Review 4: 0.0114 / 0.0157 / 0.0166 at 0.5 dB, within sampling error.
4. A separately written loop recomputes K and miss for one network, tower and σ.
5. Smoke runs use shuffled powers only, so that no real result is seen early (a mistake in E9).

## 9. Running it

One job per tower and read pattern, at most 4 at once, each saving its scores. Our E9 estimate was four times too low, so this is only a guess: 15–30 minutes.

## 10. Limits known in advance

- P is itself a noisy recording. Its best beam is partly lucky, so true miss rates cannot be known exactly here.
- Independent noise with one σ is a simplification. Weak beams are probably noisier.
- Three towers, all used many times. **This test can rule the claim out. It cannot confirm it; that needs new sites.**

## 11. Amendment (2026-12-23, before the real run; only shuffled-power results had been seen)

- Step N0 gave a **primary σ of 0.2 dB** (`n0.txt`), committed before this code.
- **Check 2 is corrected.** C0 can meet the target only where reading all 64 beams misses less than α. With shuffled powers at 0.5 dB, a full sweep misses 0.021, so C0 must fail there. The check now applies wherever the full sweep misses ≤ 0.02. Tests and decisions are unchanged.
