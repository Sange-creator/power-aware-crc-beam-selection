# E11 protocol: how reliable is the "best beam" label?

**Written 2026-12-23, before the code.** Direction chosen by the agent under the owner's instruction to decide without asking (D52).
**Data:** MEASURED DeepSense. No simulation.

## 1. Question

Beam prediction papers score a model by top-1 accuracy: did it name the beam that was strongest in the recorded sweep? That beam is the largest of 64 noisy numbers, and neighbouring beams overlap. If two sweeps from the same place name different beams, part of every model's "error" is not the model's fault.

1. How often do two sweeps from the same place agree on the best beam?
2. What is the highest top-1 accuracy that any position, camera, lidar or radar model could reach?
3. Does judging by power ("within x dB of the best") remove the problem, and for which x?
4. What does this do to conformal beam sets? (The project's topic: power-aware risk control.)

## 2. The limit

Let S be everything about the scene that stays the same between two sweeps taken back to back. Let Y be the label from one sweep, and p_y(S) its probability. A sensing model sees X, which carries no information about receiver noise, so X and Y are independent given S. Then:

- top-1 accuracy ≤ C, where C = E[max_y p_y(S)].
- If m sweeps share the same S and are independent given S, let R_m be the chance that all m name the same beam. Then R_m = E[Σ p_y^m], and **R_2 ≤ C ≤ (R_m)^(1/m)**.

*Proof.* Σ p² ≤ max p · Σ p = max p. Also (max p)^m ≤ Σ p^m, and x^(1/m) is concave, so E[max p] ≤ E[(Σ p^m)^(1/m)] ≤ (R_m)^(1/m). ∎

These are elementary facts about repeated labels; Bayes-error estimation from soft labels is known (Ishida et al., ICLR 2023, arXiv 2202.00395). What may be new is measuring it for beams. The bound does **not** apply to models that read some beams of the same sweep.

## 3. Same place

- Consecutive samples of one drive. "Same place" means GPS movement ≤ 0.05 m between neighbours. The wavelength is 5 mm and RTK GPS is good to about 1–2 cm, so no position sensor can tell such samples apart.
- An **episode** is a maximal run of such samples. Pairs and triples use neighbouring samples in an episode. Each episode is one cluster in the bootstrap, and results are also shown with equal weight per episode.
- Calibrated GPS is used for scenarios 3, 4, 8, 9, except that movement uses whichever GPS track the project rules require (the same one).

**Is it noise or slow change?** Agreement is measured at lags of 1, 2, 3, 5 and 10 samples inside episodes. If it falls steadily with lag, part of the disagreement is real change.

## 4. Two stages

**Stage 1, exploratory:** scenarios 1, 2, 3, 4, 7. Definitions above may be adjusted here, and every change is recorded.

**Stage 2, frozen replication:** scenarios 5, 8, 9 (site 5, site 8/9) and College Ave 32–34 (site 10).
- These sites were already used, for other questions. They are **not unseen**, and nothing is tuned on them. This is a frozen repeat of a measurement, not a confirmation on new data. Some related College Ave numbers are already known (the previous best beam stays within 1 dB in 97.7% of consecutive samples).
- Scenario 6 stays untouched.
- The hypotheses for stage 2 are written into section 6 after stage 1 and committed before stage 2 runs.

## 5. Measures

1. R_2, R_3 and the bracket for C, per site.
2. Retest within x dB: how often the best beam of one sweep lies within x dB of the best in the next, x = 0.5, 1, 2, 3.
3. By peak-to-floor ratio.
4. All samples, not only stopped cars: agreement against distance moved.
5. A typical position model on the same samples (k-nearest neighbours, random split as in the literature, and by whole drives), against the limit.
6. Conformal sets at 90%: size needed to contain the *named* beam, against a beam within 1 dB, for the same position ranker.
