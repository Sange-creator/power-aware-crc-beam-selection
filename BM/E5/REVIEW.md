# E5 adversarial review (TWC-reviewer role)

Reviewed: `BM/E5/e5.py`, `summary.txt`, `results.csv.gz` against `BM/E5/PROTOCOL.md` (commit 3df084d), with `BM/E1/e1.py` and `BM/E0/e0.py`. Written 2026-12-22. MEASURED development data only (scenarios 1, 2, 3, 4, 7). This is development evidence: nothing here was tuned or rerun on locked data.

**Bottom line.** I found no FATAL problems, and every verdict stands as the protocol words it: H1 (K3) PASS, H2 PASS, H3 FAIL, H4 PASS. But the conditional-control result is much weaker than "PASS" sounds. At n = 19, Mondrian almost always reduces to one of two things: the largest calibration score in the bin, or a full sweep. The H2 gain is confounded with reading 2–2.5 times more beams. The observable bins cannot see tower E's failure in the 3–6 dB true-SNR bin.

## 1. Line-by-line check against the protocol

| Item | Finding |
|---|---|
| Observable bin uses only Set-B | Pass. `obs_bins` uses `power[:, B]` with B = `arange(0,64,8)`, and o = 10 log10(max/min). Test requests are binned with `obin[test]` from the same function. Full-64 information enters only through `thr` and the scores. Scores come from full sweeps for calibration, and for test requests they are used only to judge outcomes. No leakage. |
| Bin edges | Pass. `np.digitize(o, (6, 12))` gives O1 < 6, O2 6–12 and O3 ≥ 12. 6 dB falls in O2 and 12 dB in O3, and the self-check confirms this. |
| Mondrian quantile, correct n_b | Pass. `e1.conf_K(S[cal][obin[cal]==b], α, 56)` uses rank ⌈(1−α)(n_b+1)⌉ with n_b equal to the bin's own count. |
| Fallback rule | Pass. The bin falls back when n_b < ⌈1/α⌉ − 1 (9 at α .10, 19 at α .05). Then K_b = 56 and the request costs 64 readings. This threshold is the same point at which conf_K itself would return M. |
| Marginal comparator | Pass. It uses the same `des[arm, s]`, the same S and the same cal/test split. |
| True-SNR bins | Pass. `e1.snr_bins` matches the E0 definition (max/min of all 64 beams; < 3, 3–6, ≥ 6 dB). They appear only in evaluation counts and are never used to set K. |
| ≥ 5% share rule | Pass, using the literal reading: share is pooled over splits for each tower, arm and setting. O3 (≤ 0.3%) and E O2 (0.4%) are correctly left unjudged. |
| Arm T | Pass. Calibration comes from the early half of sequences and testing from the later half (`e1.designs`). The limit is α + 0.05. |
| Settings, seed, splits | Pass. Seed base is 122000 with 1000 splits. Settings are (.10, 19) as primary, plus (.10, 49) and (.05, 49). |

## 2. Independent re-implementation

`/private/tmp/claude-501/s/825986092096/scratchpad/indep.py` reuses only the E1 loader, guard, designs and MLP-B pretrain/fine-tune. It writes its own code for:
- Set-B indices;
- observable and true bins;
- the served-beam miss, computed directly from the ranked beams rather than through the score;
- the conformal rank and the fallback.

I ran it on splits 0–11 for towers A, B and E, arm R, in all 3 settings: 108 split-settings in total. Every field matched `results.csv.gz` exactly, with no differences:
- n and readings;
- miss;
- n and miss for each observable bin;
- miss for each true bin;
- the three K values.

Examples:

| Tower | Split | Setting | Miss | Readings | K (O1, O2, O3) |
|---|---|---|---|---|---|
| E | 0 | α .10, n 19 | 131/704 | 6446 | 1, 56, 56 |
| B | 0 | α .10, n 19 | 216/2973 | 33616 | 4, 0, 56 |
| A | 0 | α .10, n 19 | 15/4303 | 144526 | 56, 5, 56 |
| A | 2 | α .10, n 19 | 723/4292 | 40728 | — |
| B | 3 | α .10, n 49 | 173/2759 | — | — |

The pooled numbers from the CSV also match `summary.txt`:
- Observable-bin miss, Mondrian: A O1 .0263, A O2 .0504, B O1 .0453, E O1 .0822.
- Worst true bin, Mondrian vs marginal: A .0453 vs .0730, B .0491 vs .0907, E .1454 vs .1575.
- Readings: A 29.69, B 21.90, E 15.10.

## 3. FATAL

None.

## 4. MAJOR

**M1. At n = 19, Mondrian is "largest score in the bin or full sweep", not a quantile.**
- For every n_b from 9 to 18, conf_K's rank equals n_b, so K_b is the largest calibration score in the bin.
- Among non-fallback splits, n_b ≤ 18 holds in 100% of cases for A O1, A O2 and B O2, and in 95.8% for B O1.
- Fallback happens in 60% of splits for A O1 and 96% for B O2.

The guarantee is formally valid but conservative by construction. Overall miss is .04 at A and B against α = .10. The implementer said the pass relies on fallback. I partly refute that:
- In non-fallback splits only, bin miss is still within the limit: A O1 .067, A O2 .059, B O2 .085.
- This subset is chosen by n_b, so its estimate is selection-biased.
- Those splits pass only because K is the maximum score.

H1 stands. Describe it as "valid but conservative".

**M2. The H2 gain is confounded with reading more beams, and at tower E it comes from rounding of the rank.**
- At A and B, Mondrian reads 29.7 and 21.9 beams against about 11.9 for marginal. Reading more beams lowers the miss in every bin, so the gain is not evidence of conditioning as such.
- At α .10, n 49, the reading gap is small at A (+0.8) and moderate at B (+2.8), and Mondrian's worst true bin is still lower (A .065 vs .076; B .064 vs .088). This is descriptive support only.
- At E, the gain of 0.012 (paired split-bootstrap CI for the 3–6 dB difference: [−.015, −.010]) does not come from conditioning. In 13.3% of splits one calibration sweep lands in O2. With n_b = 18, the O1 K becomes the largest score instead of the 18th of 19.
- At α .05, n 49, E is identical under both methods, and in arm T it is identical too.

H2 still passes at 2 of 3 towers (A and B), but it is not clean evidence that conditioning helps.

**M3. The observable bins hardly split the data at B and E, and they miss E's failure.**
- At E, 99.6% of requests fall in O1, so Mondrian is almost the same as marginal there.
- At B, 83% fall in O1.
- O3 is empty everywhere.
- At E, the 3–6 dB true-SNR bin (share .446) misses .145 under Mondrian (.167 in arm T), far above α + 0.03.

So the Set-B max/min proxy does not identify the samples that conditioning was meant to protect.

**M4. H3 FAIL: the cost is large.** Mondrian needs +9.1 to +18.6 more readings in scenarios 1–4 (verdict stands). Any write-up must give the cost alongside the H1 pass.

## 5. MINOR

- m1. Verdicts use pooled point estimates, not CIs, as in E1. The upper CIs do not change any verdict. The largest are E O1 .093, A O2 .059 and arm-T E O1 .114, all below their limits.
- m2. Protocol §1 equates K3's "≤ 19 sweeps" with n = 19 calibration sweeps. The 6 fit sweeps come on top, so a site actually spends 25 full sweeps.
- m3. Calibration takes up to 3 samples per sequence, so they are clustered. Within-bin exchangeability is therefore approximate, as in E1.
- m4. REPORT.md is a required output and has not been written yet.
- m5. The true ≥ 6 dB bin at E (share .020) is not judged. Its miss is .25 under both methods.

## 6. What may be claimed (development evidence, MEASURED, not confirmed)

**May be claimed:**
- On dev towers A, B and E with 19 calibration sweeps, a Set-B-observable SNR-Mondrian list keeps miss ≤ α + 0.03 in every observable bin with ≥ 5% share. K3 does not trigger.
- This comes from a conservative max-score or full-sweep rule that costs 9–19 more readings at A and B.

**May not be claimed:**
- That observable-SNR conditioning gives true-SNR conditional control. Tower E's 3–6 dB bin is still at .145.
- That it lowers the worst true-bin miss at matched cost.
- That conditioning is cheap (H3 failed).

Calling any of this "confirmed" would need new unseen data.
