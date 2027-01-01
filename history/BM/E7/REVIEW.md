# E7 adversarial review

- Reviewed: `BM/E7/e7.py`, `summary.txt`, `results.csv.gz`, `run.log`, against `PROTOCOL.md` (commit 00eb200).
- Date: 2026-12-22. Data: MEASURED dev scenarios 1, 2, 3, 4, 7 only. This is development evidence.
- Reviewer's own code: scratchpad only. Nothing in E1, E2 or E6 was edited, and nothing was committed.

## Verdict

- **No FATAL findings.** Both verdicts stand as the protocol's pass rules define them: A-H1 PASS (3/3 towers) and B-H1 PASS (2/3 towers).
- Neither pass can be read as good news for the method. The section "What may be claimed" below gives the wording.

## Independent reproduction

I wrote my own code for tower E, arm R, all 1000 splits. It has its own score S, its own noisy dB report (top-4, differential, quantised certification), its own S_c, its own conformal quantile, its own POOL pooling and its own served/miss count. Only the data loader, designs, pretrain/fine-tune and the noise seed were shared with e7.

- **Per-split K:** identical to the CSV in 19,000 of 19,000 (method, x, split) cells, covering all 16 CENS configurations, FULL at x=1 and x=2, and POOL.
- **Tower E numbers, all equal to `summary.txt`:**

| Quantity | Value |
|---|---|
| LOCAL x1 | 0.0193 / 20.92 |
| LOCAL x2 | 0.0171 / 17.62 |
| POOL | 0.0289 / 18.87, mean K 10.88 |
| N4q1s2 x1 (A-H1) | 0.0000 / 56.96 |
| N4q2s0 x1 | 0.0011 / 35.43 |
| N4q1s1 x1 | 0.0009 / 41.02 |
| x2: q1 = q2 at every σ | confirmed |
| S_c < S share at σ=2 | 0.0633 |
| Certified-not-good share at σ=2 | 0.5829 |
| C4 | 0.0000 / 20.00 |

- **Towers A and B,** recomputed from the CSV: POOL .0006/33.12 and .0002/34.52; N4q1s2 .0001/39.51 and 0/51.20; LOCAL .0142/15.76 and .0139/14.67. All match.
- **Part C arithmetic:** 49·64/H = 6.27, 1.57 and 0.63. For example, s7 LOCAL is 8 + 12.92 + 6.27 = 27.19. Correct.
- **Guard:** `calibrate.load(5, 6, 8, 9)` raises when imported through e7. `git status` shows only the four new E7 files.

## Line-by-line against the protocol

- **Noise before ranking and quantising.** Correct. `noisy_score` multiplies all 64 linear powers by 10^(σz/10), then calls `e2.report_parts` (rank, top-4, differential to the noisy max), then `e2.certified` on the noisy d.
- **Test judged on true powers.** Correct. `cm` and `thr` come from the true `power`, and noise touches only `pw_cal`.
- **POOL composition.** Correct. It pools 49 target scores and 98 source scores, so n = 147, and conf_K takes the 146th smallest.
  - The source scoring is the E6-A code verbatim: pretrain on the third tower, fine-tune on 6 source fit sweeps, then score 49 source calibration sweeps that are disjoint from the fit sweeps.
  - It asserts no scenario overlap with the target. I found no leakage.
- **Overhead.** The arithmetic is correct. Set-B is 16 for C4 and 8 for C8, so C4 = 20 and C8 = 16, matching the nominal values.

## Findings

### MAJOR 1: the A-H1 pass is close to vacuous

- With noise, the certification rule certifies a beam that is not truly good in 43–59% of calibration sweeps (σ=2, x=1). The lemma S_c ≥ S is broken in 6.3–8.2% of sweeps (A 0.082, B 0.078, E 0.063).
- The noisy reported best beam is always certified:
  - If it is a Set-B beam, S_c becomes 0 (anti-conservative).
  - If it lies deep in the MLP order, S_c becomes large (conservative).
- At n=49 and α=0.02, conf_K is the **sample maximum**, so the large-S_c tail dominates. Mean K is 31–49 of 56 (39.5–57.0 readings of 64). Validity therefore comes from the list growing towards a near-exhaustive sweep, not from the guarantee surviving.
- Nothing shows the result would hold at a larger α or n, where the quantile is not the maximum and the 6–8% downward violations could matter. That was not tested, and is not to be tuned now.

### MAJOR 2: the noise model is the strongest of two readings

- The protocol's wording is "each reported power gets noise … before the UE ranks", which is circular. The implementation puts noise on all 64 measurements. That is a defensible literal reading, and it is listed as Deviation 2.
- A milder reading would put noise only on the 4 truly-top reported values, so the reported set and the best beam stay among the true top 4. That reading would likely give much smaller K inflation.
- The cost figures in Part A are therefore specific to this noise model. The report must state it.

### MAJOR 3: B-H1 passes on the conservative side

- At towers A and B, POOL miss is 0.0006 and 0.0002, at a cost of about 33–35 readings against LOCAL's 15–16.
- The only under-coverage is at tower E: 0.0289 [0.0233, 0.0338] (T arm: 0.0258). It is inside the band, so it does not count.
- So the result shows "pooling is miscalibrated (wasteful at A and B, slightly under at E)". It does not show "pooling breaks the guarantee". It repeats E6's BOR result (A .0002, B .0001), which is expected because 98 of 147 scores come from the sources.
- Part of the change at E is mechanical. LOCAL at n=49 uses the sample maximum, while POOL uses the 2nd-largest of 147.

### MINOR

1. **Source scores were redrawn with seed base 155000** (Deviation 1). E6's exact scores could have been regenerated with seed base 144000, because the pretrain is seeded by MODEL_SEEDS and the split rng is [144000+s, ti, 2, si]. That would be the more literal "from E6-A". The distribution is the same, so this is immaterial to the verdicts.
2. **Part C report bits are 44 for every scheme.**
   - This makes the column uninformative. Full-information calibration reports 64 powers per probe sweep, not 4 beams, and coarse C4/C8 need no N=4 report.
   - The protocol pairs the bits term with H, which suggests amortised calibration-report bits (49·44/H for CENS, larger for LOCAL and POOL).
   - The implementer's reading is listed and labelled. The part is descriptive, so no verdict depends on it.
3. **The probe term is 0 for coarse search.** That is sensible, but it departs from "the same accounting". It is listed.
4. **The x2 q1 and q2 rows are identical by construction.** The summary should not present them as two results.
5. **REPORT.md and the project records are not yet written** (rule 8).

## What may be claimed (development evidence, measured dev sites)

- **Report noise does not break validity, but it costs readings.**
  - Under i.i.d. Gaussian per-beam noise of σ ≥ 1 dB on all 64 measurements, censored top-4 calibration (q=1, x=1, α=0.02, n=49) stayed conservative: tower miss ≤ 0.0011.
  - The cost was 26–61 readings per request instead of 16–22.
  - Do not claim "censored calibration is robust to report errors". Claim "it fails safe but expensively, because noise certifies wrong beams in about half of the sweeps and breaks S_c ≥ S in 6–8%".
- **Pooling 98 leak-free source scores with 49 target scores gives no target-level calibration.**
  - Miss is 0.0002–0.0006 with about 2.2× the readings at A and B, and 0.029 (CI excludes 0.02) at E.
- **Part C:** at s1–s4, LOCAL beats C4 in readings only at H ≥ 2000 (16–17 vs 20), and with a higher miss (for example 0.021 vs 0.0025 at s1). At s7, LOCAL is worse than C4 at every H (21.5 or more). CENS and POOL never beat C4. Part C is descriptive, with no pass rule.
- Scenarios 5, 6, 8 and 9 were not touched. Any confirmation needs new unseen data.
