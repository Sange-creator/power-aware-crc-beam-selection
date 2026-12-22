# E6 review (adversarial check, TWC-reviewer stance)

Reviewed: `BM/E6/e6.py`, `summary.txt`, `results.csv.gz`, `run.log` against `BM/E6/PROTOCOL.md` (commit 169f7dd), `BM/E1/PROTOCOL.md`, `BM/E1/e1.py`, `BM/E0/e0.py`. Date 2026-12-22. MEASURED development data (scenarios 1, 2, 3, 4, 7). Development evidence only.

**Bottom line.** I found no FATAL problem. The code follows the protocol, and my independent re-implementation reproduces the per-split numbers exactly. All four verdicts stand as computed. Two of them still need careful wording in the paper: B-H2 passes only vacuously, and at towers A and B the A-H1 result is partly mechanical. See the MAJOR items.

## 1. Line-by-line check against the protocol

| Item | Finding |
|---|---|
| Guard | e6 imports e1, checks that `calibrate.load is e1.guarded_load`, re-installs the guard in each worker, and its self-check asserts that 5, 6, 8 and 9 raise. Only towers A, B and E are loaded. OK. |
| Part A leakage | Source `s_t` is scored by a model pretrained on the third tower `u` (asserted `u != s_t` and disjoint from the target) and fine-tuned on 6 fit sweeps of `s_t`. The calibration samples come from `s_t` sequences disjoint from those fit sequences (asserted). No target data enters `bor_scores`; only `D[s_t]` and `D[u]` are used. Each split takes 49 scores per source, 98 pooled, with `conf_K` at α = 0.02. OK. |
| ONE design | Uses the same fit sweeps as the standard design. The pool is the non-fit sequences (early half only in arm T). It draws `n = min(49, pool)` sequences and **one** sample from each (`rng.choice` of a single index). The rule "n < 49 gives K = all" is applied. My own run asserts that the number of distinct calibration sequences equals n. OK. |
| PAC rule | `pac_K` = the smallest K with P(Bin(n, 0.04) ≤ #{S > K}) ≤ 0.1, else M. This is the protocol text, and the self-check matches it against E0's closed form. OK. |
| C16 | C16 = 0-based {0, 4, …, 60}, which is 1-based {1, 5, …, 61}. P-C16's Set-B is C16 positions {0, 4, 8, 12}, i.e. beams {0, 16, 32, 48}. The own miss is judged against `thr16` = 1 dB below the best of the 16 beams, and the P-C16 label is the argmax over the 16 beams. Readings are EX16 = 16, H-C16 = 8 + 2 = 10 (left edge would give 9; it never occurs), and P-C16 = 4 + K. OK. |
| Pass rules | A-H1: outside [0.01, 0.03] **and** the CI excludes 0.02, at ≥ 1 tower. B-H1: miss ≤ 0.02 + 2·SE at every tower. B-H2: P_split(miss > 0.04) ≤ 0.10 at every tower. C-H1: reads < 10 and miss ≤ H-C16 + 0.02 in ≥ 3 of 5 scenarios. Each rule is coded as written. OK. |
| Statistics | Uses E1's `boot` (two-level) and `ratio_mcse`. B1 uses the per-split tower miss pooled over test requests. OK. |

## 2. Independent re-implementation

Script: `/private/tmp/claude-501/s/825986092096/scratchpad/indep.py`. It covers tower E, arm R, splits 0–11, so all three model seeds.

- **Written from scratch:** the feature and network code, a single-split fine-tune loop (not batched), an explicit walk down the ranked list for the scores and served power, the conformal quantile, PAC (brute-force binomial), the ONE design, borrowed K (source models pretrained on the third tower, fine-tuned and scored), P-C16 (16-logit head), and H-C16 coarse search.
- **Reused from e1.py:** only the loader/guard and `designs()`, so that the random draws are the same.

Agreement with `results.csv.gz`, all 12 splits:

| Quantity | Max abs. difference |
|---|---|
| K for STD, PAC-STD, ONE, BOR and P-C16 | 0 (e.g. BOR K = 13, 8, 8, 6, 7, 9, …) |
| P-C16 readings, H-C16 readings | 0 |
| Per-split miss for STD, ONE, BOR, P-C16 (own) and H-C16 (own and vs best of 64) | ≤ 5e-7 (CSV rounding) |

From the CSV, independently of `summary.txt`, I recomputed:

- BOR tower E, arm R: miss 0.0537, P(> 0.04) 0.589, reads 17.51.
- BOR, arm R: A 0.0002 / 41.80 reads; B 0.0001 / 42.58.
- STD tower E: P(> 0.04) 0.116.
- ONE: A 0.0141 / 15.76 reads; E 0.0189 / 21.00.
- PAC-STD: 64 readings.
- All Part C scenario numbers (H-C16 and P-C16, own miss, readings and miss vs best of 64).

Every one matches the summary. The E1-primary rerun also matches E1 (s1 0.0221 vs 0.0220; s2 0.0086 vs 0.0088; s7 0.0189 vs 0.0196).

## 3. Findings

### FATAL
None.

### MAJOR (about what may be claimed; the code is correct)

**M1. B-H2 passes vacuously.**
- Arithmetic: 0.96^49 = 0.135 > 0.1, and the rule first becomes feasible at n = 57 (0.96^57 = 0.098).
- So for n ≤ 49 no K is admissible. PAC-STD and PAC-ONE always read all 64 beams, with miss 0.
- The verdict "PASS" is formally correct, but it shows nothing about PAC giving per-draw control at a useful cost.
- This is a protocol-design flaw that could have been computed beforehand. The paper must say "infeasible at n = 49; costs all 64 readings", never "PAC controls per-draw risk".

**M2. A-H1 at towers A and B is largely built into the design.**
- At α = 0.02, `conf_K` takes the ⌈0.98(n+1)⌉-th smallest score, which is the **maximum** for both n = 49 and n = 98.
- Under exact exchangeability, a max-of-98 rule already gives miss ≤ about 1/99 ≈ 0.010, and lower with ties. So "below 0.01" at A and B is expected even with no shift.
- The source-scoring model is also weaker than the deployed model: it is pretrained on one tower (for target A, source B is scored by an E-only model trained on 856 samples), while the deployed model is pretrained on two. Source B's own conformal K is 33, against 7.7 locally.
- Defensible evidence that borrowed K fails:
  - **Tower E under-covers:** miss 0.054 [0.046, 0.062], 2.7× α, with P_split(miss > 0.04) = 0.59.
  - **At A and B, the readings cost:** about 42 readings vs about 15 locally. Present this as a cost, confounded with the source models, not as a coverage failure.
- The verdict still stands (it needs only ≥ 1 tower, and E qualifies alone). The wording should rest on E.

**M3. Limits of ONE.**
- In arm T, ONE is infeasible at A (n = 26) and E (n = 25), so K = all. "ONE costs no extra readings" holds only in arm R and at tower B in arm T.
- In arm R, ONE's literal reading spends 49 of the non-fit sequences on calibration. Its test sets are small: tower E has a median of about 93 requests over 7 sequences per split, and tower A about 600.
- B-H1 stands (E: 0.0189 ≤ 0.0214), but the per-split spread at E is wide (P(> 0.04) = 0.133).

### MINOR

- **m1. Arm choice for B-H2 and C-H1.** Judging them on arm R (the E1 primary arm) is reasonable. Neither verdict changes in arm T: PAC is 0.000 there, and P-C16 readings are 10.9–14.4.
- **m2. C-H1 fails on readings only.** P-C16 is more accurate than H-C16 in 4 of 5 scenarios (all but s7), but its mean readings are 11.1–14.5 vs 10. Fewer than 10 readings occurred in only 8.6% of splits.
  - Structurally, 4 + max-of-49 scores rarely falls below 10.
  - EX16 misses 2.5–16% against the best of 64, so C16 itself loses a lot.
- **m3. Floor-subtracted miss exceeds α everywhere** for STD and ONE (tower level 0.023–0.037; s4 0.040). It is descriptive only, but any claim of "≤ 2% miss" must name the raw-power definition.
- **m4. The `conf_eq` sanity check covers only splits 0–2 per arm.** My re-implementation covers it independently for 12 splits.
- **m5. Borrowed K is drawn once per split from arm-R source designs** and reused in arm T (Deviation 2). This is disclosed and harmless.
- **m6. Deviations 1–9 are all disclosed** and are the most literal readings. Copying the 16-head net (Deviation 7) follows E1's settings exactly; my independently written 16-head code gives identical K.

## 4. What may be claimed (development evidence, MEASURED, not confirmation)

1. **Borrowed K is unreliable in BM-Case1.**
   - At the small, shifted tower E it under-covers (miss 2.7× the target, 59% of draws above 2α).
   - Elsewhere it is very conservative (about 42 vs 15 readings).
   - A-H1 PASS, resting on E.
2. **Per-draw risk of the E1 primary.** In arm R, P_split(miss > 0.04) is 0.05–0.12 by tower. The 2% target holds on average, not on every draw.
3. **One sample per drive.** It removes the block-exchangeability caveat at no readings cost in arm R (B-H1 PASS). It needs at least 49 distinct calibration drives, so it is infeasible in arm T at A and E.
4. **PAC (β 0.04, δ 0.1) is not usable at n = 49.** It always reads all 64 beams. B-H2 "PASS" is vacuous and must not be cited as support.
5. **On a non-oversampled 16-beam codebook**, the conformal ML pipeline does not beat a 10-reading coarse search on readings (C-H1 FAIL, 0/5). The readings advantage seen in E1 should be presented as depending on the oversampled 64-beam codebook.
