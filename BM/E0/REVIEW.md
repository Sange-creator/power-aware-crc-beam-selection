# E0 adversarial review (reviewer role, written 2026-12-22)

**What was reviewed:** `e0.py`, `summary.txt`, `results.csv.gz` and `run.log`, checked against `PROTOCOL.md` (commit f12bc28).
**Data:** MEASURED development scenarios 1, 2, 3, 4 and 7 only. All results are development evidence.
**Constraints kept:** no edits to the protocol or to `e0.py`, and no locked data was loaded.
**Scratch re-implementations** are in `/private/tmp/claude-501/s/825986092096/scratchpad/rev/`:
- `lookup_check.py` is independent code with its own loader, lookup ranker, score, conformal quantile, borrowed cutoff, SNR bins and arm-T split.
- `xfit.py` and `tT.py` re-wire the transfer cross-fit and arm T. They use `calibrate.pretrain` and `difficulty.profile` for model training, so they are not fully independent.
- `cmp.py` compares the re-implementations with E0, split by split.

## 1. Reproduction (independent numbers)

| Quantity | E0 | Reviewer |
|---|---|---|
| Lookup borrowed cutoffs, held A/B/E, seeds 0–2 | 35,35,35 / 31,32,33 / 37,37,37 | identical |
| Lookup LOC, arm R, n = 9: miss A/B/E | 0.092 / 0.095 / 0.090 | 0.0915 / 0.0950 / 0.0898 |
| Lookup LOC, arm R, n = 9: mean list size A/B/E | 35.7 / 37.6 / 32.8 | identical |
| Lookup BOR, arm R, n = 9: A/B/E | 0.093 / 0.137 / 0.048 | 0.0926 / 0.1366 / 0.0476 |
| Lookup LOC, arm T, n = 9: A/B/E | 0.092 / 0.108 / 0.086 | 0.0920 / 0.1083 / 0.0859 |
| Lookup LOC by SNR bin, arm R, n = 9: E (<3, 3–6, ≥6 dB) | 0.034 / 0.152 / 0.179 | 0.0341 / 0.1520 / 0.1794 |
| Lookup LOC ≥ 6 dB bin: A / B | 0.096 / 0.123 | 0.0956 / 0.1227 |
| Transfer cross-fitted cutoff, held A seed 0 / held B seed 0 | 34 / 25 | 34 / 25 |
| Transfer in-sample cutoff (the L2 bug) | 22 / 18 in L2 | 22 / 18 |
| Transfer LOC, B, first 300 splits: arm R / arm T | 0.0983 / 0.1417 | 0.0983 / 0.1417 |

**Per-split match:**
- Lookup (LOC-R, BOR-R, LOC-T): 30,000 scenario × split values all agree to within 1e-16.
- Transfer (300 splits × scenarios 3 and 4 × 2 arms): 1,200 values, also exact.

**CI check.** A sequence-only cluster bootstrap gives slightly narrower intervals than E0's two-level CI. No verdict changes:
- E, ≥6 dB: [0.158, 0.195]
- B, BOR: [0.130, 0.144]
- E, BOR: [0.043, 0.053]
- B, arm T, lookup: [0.098, 0.119]

## 2. Protocol compliance

- **F1 (cross-fitting) is applied.** Each source group is scored by a model pretrained on the other source group only. Asserts check for cross-fit leaks and target leaks. The target model is pretrained on both source groups, and the lookup ranker is unchanged.
- **F2 (floor rounding):** applied, and the floor identity is self-checked.
- **F3:** 2000 splits for both rankers.
- **F4:** two-level bootstrap with 1000 draws, plus an MC SE.
- **Arm T:**
  - Fit and calibration come only from the earliest ceil(N/2) sequences; testing uses all of the later sequences.
  - This is asserted in the code and was confirmed by re-implementation.
- **SNR bins:** peak over the sample's weakest beam, with cut points 3 and 6 dB. Correct.
- **Pass rules:** the H1–H5 code matches PROTOCOL §5 line by line. H1 needs at least one tower for each ranker; K2 triggers only if both rankers fail.
- **PAC:**
  - n = 9 gives no qualifying λ, so the list is all 64.
  - n = 19 allows one miss, which equals the 18th order statistic, the same as LOC.
  - Both match Bin(n, 0.2) with δ = 0.1.
- **Blinding guard:** `calibrate.load` and the `load` in `w6`, `w7` and `w12` are all wrapped. The wrapper is re-applied in the spawned workers, it is self-tested against 5, 6, 8 and 9, and the original `LOCKED` assert stays as a second layer. College Ave is not referenced anywhere. `strata.load` is not patched, but it is never called.

## 3. Issues

**FATAL:** none found.

**MAJOR (interpretation; the pass rules themselves are applied correctly)**

**M1. The H5 reference is mis-specified.** The value 0.134 = 0.8⁹ is P(true miss > 0.2) under Beta(1, 9). The per-split miss, however, is measured on finite test sets (14 and 18 units at A, and 37, 57 and 47 at the other scenarios).
- Simulating Beta(1, 9) plus binomial test noise gives an expected P(obs > 0.2) of 0.206 (n = 14), 0.173 (n = 18), and about 0.145 for the larger sets. That puts tower A at about 0.19.
- The observed values are 0.169 (A/lookup) and 0.175 (A/transfer), which is *consistent* with the Beta law.
- The protocol also does not say whether H5 is scored per ranker. On lookup alone, H5 passes.
- **Verdict:** the literal FAIL stands, but it carries no evidence against Vovk/Wilks. It must not be claimed as a "Beta-law mismatch".

**M2. H3 is "seq_index-order" drift, not proven time drift.**
- There is no `time_stamp`, so the order was not checked against time.
- The failure appears in 1 of 6 tower × ranker cells: B/transfer, 0.145 [0.125, 0.168]. B/lookup is 0.108, which passes.
- Late sequences may differ in route or position (spatial composition), not in time.
- **Verdict:** FAIL stands. Wording: "order-dependent shift at tower B (transfer ranker)".

**M3. The H4 PASS rests on a thin cell, and the bins show a bigger problem.**
- The ≥ 6 dB cell at E contains only **9 distinct sequences** (3% of E test samples). Per-sequence miss is consistent (8 of 9 sequences are between 0.15 and 0.21), so the PASS stands.
- The robust results are the 3–6 dB bin at E (0.152, 43% of samples) and the ≥ 6 dB bin at B (0.123; the CI excludes α).
- **Key consequence:** at E, 53% of samples are within 3 dB of the floor, where the miss is about 0.03, and a raw mean of 17.8 beams sits within 1 dB of the best. Marginal validity at E is largely "bought" by noise-dominated rows.
- This threatens the metric's meaning, not just H4.

**M4. Model-free coarse4 dominates (descriptive, outside the pass rules).**
- Coarse4 uses 20 readings with miss ≤ 0.002 at every tower.
- LOC-lookup lists use 33–38 beams at a miss of about 0.09.
- The "short lists" efficiency framing cannot be claimed as it stands.

**M5 (checked; not an issue). Could the transfer BOR over-coverage at A be an artifact of the weaker single-group cross-fit models?**
- At the target site, the 0.9-quantile is nearly the same whether the target is scored by single-group models or by the two-group model: A 25/26 vs 26; B 35/36 vs 34.
- The bias is therefore small, and the BOR direction claims stand.

**MINOR**
- **Seeds.** Source draws and pretrain seeds equal L2's, so the target transfer models are identical to L2's. "1000·tower" uses the scenario number, and an extra entropy word was added. All of this is disclosed, and it is defensible for comparability, but literally the protocol asks for seeds that differ from L2.
- **Bootstrap design.** The bootstrap is crossed (pigeonhole) rather than nested. The protocol wording is ambiguous, the deviation is disclosed, and it is conservative compared with a sequence-only bootstrap.
- **Guard relies on `assert`.** The guard and the original `LOCKED` check both disappear under `python -O`, and the locked `.npy` files sit in the same folder as the dev files. Use `raise` instead.
- **Arm T uses a fixed test set** (all late sequences), so its per-split spread is not comparable to arm R.
- **Limited scope of the BOR CI.** It does not carry source-side uncertainty beyond 3 seeds, and the lookup cutoff is deterministic per seed. "Per-site control" is shown on only 3 sites.
- **Records pending.** `REPORT.md` and the LOG, DECISIONS and ERRATA updates are not written yet.

## 4. Verdicts

| Hypothesis | E0 | Stands? |
|---|---|---|
| H1 (K2) | PASS | Yes (lookup B and E, transfer A and B; reproduced). K2 does not trigger. |
| H2 | PASS | Yes |
| H3 | FAIL (B/transfer) | Yes, as seq_index-order drift only |
| H4 | PASS (E) | Yes, but thin (9 sequences). Lead with the 3–6 dB bin at E and the ≥ 6 dB bin at B. |
| H5 | FAIL (A/transfer) | Literal yes; uninformative (M1) |

## 5. What may be claimed (development evidence; confirmation needs new unseen data)

**May be claimed:**
- Cross-fitted borrowed cutoffs miss the 10% target in both directions, at different towers, for both rankers.
- Local split conformal is marginally valid under random sequence splits.
- Under seq_index-forward splits, local validity degrades at tower B with the transfer ranker.
- Marginal coverage hides SNR heterogeneity: the miss is about 0.03 in the noise-dominated bins and 0.15–0.18 in the informative bins at E.
- The L2 in-sample transfer numbers are superseded.

**May not be claimed:**
- a Beta-law mismatch;
- time drift as such;
- that lists are efficient compared with coarse search.
