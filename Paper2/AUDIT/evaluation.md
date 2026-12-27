# Audit: evaluation and research integrity (all reports)

Auditor role: senior reviewer, ICML / IEEE TWC standard. Read-only audit, 2026-12-22.
I did not open locked data (DeepSense 5, 6, 8, 9), College Ave values or the DeepMIMO test cities. Every
number below comes from committed summary files, code or git history.

## What I checked

- **Protocol before results.** I compared first-commit times of PROTOCOL vs code and results for every folder.
- **Reported vs file numbers.** I spot-checked more than 25 numbers against `summary.txt` files:
  - Week 5, 6, 7, 8 and 11;
  - L2;
  - G0, G1, G2-a and G2-c.
- **Locked-site access.** I searched all code for scenario loops and loaders.
- **Uncertainty.** I checked how SEs and bootstraps are computed and what unit they resample.
- **Overclaims.** I compared README.md, PROJECT.md, docs/STATUS_REPORT.md and paper/main.tex against the reports.

## Clean results (no action needed)

- **Week 8 one-shot was done properly.**
  - Protocol committed a753554 (00:21), then approval, then the metadata audit (00:25).
  - Code frozen fcefec3 (00:27). `frozen_commit.txt` matches.
  - Results committed bfbfb88 (00:34). The 383 s runtime fits that gap.
  - The diff from the frozen commit to the results commit touches no code.
  - After Week 8, no code loads scenarios 5, 8 or 9: `Week3/calibrate.load` asserts this, and `Letter/l2_runs.py` checks it too.
- **Weeks 5, 6, 7, 10–13, P0, L1, G0, G1, G2-a and G2-c** all have the protocol commit before the results commit.
- **Reported numbers match the files**, apart from two small range errors (finding 07). Checked:
  - Week 8: 8.8%, 26.4 vs 34.9, 13.4 vs 19.8, 11.8%;
  - L2 table;
  - G2-c: V 0.132, 0.212, 0.073, 0.100, 0.110; lists 39.2 / 41.5 / 40.0 / 39.7; "17 of 27 above bound"; the two C1 failures;
  - G2-a: 0.097, 0.104, 0.140, 0.068;
  - G1: 23% and 5%.

## Findings

### EVALUATION-01 (CRITICAL): the held-out site does not show that borrowed calibration is unsafe

**Evidence.** `Week8/summary.txt`, site 8/9, plain borrowed cutoff (`source_cp`):

| Budget | Ranker | Miss (SE) |
|---|---|---|
| 15 | lookup | 9.3% (0.4) |
| 15 | transfer | 7.7% (0.4) |
| 25 | lookup | 5.1% |
| 25 | transfer | 4.7% |

- All four cells are valid.
- The reweighted variant is also valid in 3 of 4 cells: 4.8%, 4.1% and 2.5%.
- Only one cell of eight fails: reweighted, lookup, budget 15, at 11.8% (SE 0.5).
- On scenario 5, plain borrowed is valid too (7.9% and 9.2%).

**Where it is overstated.**
- `paper/main.tex` Conclusion: "Borrowed calibration is not safe … as confirmed on a held-out measured site".
- `docs/STATUS_REPORT.md` §5: "Real-data finding (local calibration safe, borrowing unsafe) — Confirmed on dev towers and one locked site".
- `Week8/REPORT.md`: "Borrowed calibration was unsafe in one ranker". In fact no *plain* borrowed cell was unsafe.
- The D22 letter message rests on the same claim.

**What it changes.** The "borrowing is unsafe" half of the headline has held-out support from only 1 of 8 cells. The 26% figure and the "both directions" claim are development evidence from 3 towers only.

**Fix.** State it plainly:
- on the held-out site, borrowed cutoffs happened to be valid and used 9 fewer sweeps;
- the failure is shown only on development towers.

Then make the College Ave one-shot test the borrowed-failure claim (C4-type) as a primary hypothesis.

### EVALUATION-02 (MAJOR): "local calibration is not per-site safe" is a known identity, not a finding

**The arithmetic.** With n = 9, the split-conformal cutoff is the maximum of the 9 calibration scores, so the miss given one calibration draw is about Beta(1, 9). Then:
- P(miss > 0.20) = 0.8^9 = **0.134**;
- P(miss > 0.15) = 0.85^9 = **0.232**.

**What the reports show.** The observed values are exactly these:

| Source | Observed | Theory |
|---|---|---|
| G2-c simulated, ε = 0.1 | V = 0.132 | 0.134 |
| G2-c simulated, ε = 0.05 | V = 0.212 | 0.232 |
| Measured towers (`g2c_real_summary.txt`), ε = 0.1 | 0.120–0.150 | 0.134 |
| Measured towers, ε = 0.05 | 0.210–0.220 | 0.232 |

This is Vovk (2012) training-conditional behaviour. It needs no site shift.

**Where it is presented as evidence.** PROJECT.md: "local calibration not per-site safe (SIMULATED V 0.21; MEASURED 12–22% of splits)". It is also in REPORT_G2c "Can claim" and in the C5 PASS.

**Forking path.**
- G2-a H2 (the same claim at ε = 0.1) **failed** (V 0.097).
- G2-c then made two changes:
  - it pre-registered C5 at ε = 0.05, where G2-a had already shown V = 0.177 (docs/LOG.md, G2-a entry);
  - it switched calibration to i.i.d. tile draws, which is what makes M1 match the Beta law.
- So C5 was registered where its pass was already known.

**PC vs M1 is also mechanical.**
- For every (r, 1) cell, `pc_lambda` (g2c.py:90–104) returns max(q_(r), X_(n)).
- At n = 9, X_(9) is exactly M1.
- So PC ≥ M1 pointwise. "PC cut violations to 2–11.5% for 0.1–5.3 extra beams" is guaranteed by construction.

**Fix.**
- Present the local per-site failure as a known baseline property and cite Vovk.
- Compare PC against a local-only rule with the **same mean list length**, for example a higher local order statistic or local-PAC at matched δ. A bigger list always lowers V.

### EVALUATION-03 (MAJOR): "Six pre-registered letter hypotheses, all confirmed" re-reads known results

**Same random splits.**
- `Letter/l2_runs.py:178` uses `default_rng(1000*t + split)`.
- That is the seed used in Week 5 (`budget.py:104`) and Week 6 (`difficulty.py:139`).
- So the L2 numbers are the same draws. Example: tower E, local lookup, 0.113 in Week 5, Week 6 and L2.

**The hypotheses were known or set to pass before the run.**
- **H1** tolerance (upper ≤ α + 0.03 = 13%) was set right after P0 reported E at [10.1, 12.7]. L1_PROTOCOL cites this.
- **H2** ("unsafe somewhere and over-covering somewhere") restates P0/D24.
- **H4/H5** follow from the w∞ formula that L1 itself works out before the run.
- **H6** replicates Week 13.

**The interval misses the main source of spread.** `l2_runs.py:234` averages each sequence's miss over splits, then resamples sequences. It does not include the calibration-draw variance (the Beta(1, 9) spread, SD about 9%).

**Where it is overstated.**
- README table: "Letter | Six pre-registered letter claims | All six confirmed".
- STATUS_REPORT: "All six were confirmed".

**Fix.** Call L2 "consolidation of development results (same splits)". Do not count it as confirmation anywhere.

### EVALUATION-04 (MAJOR): the unit of inference is the site, but only 3 + 1 towers in one area exist

**What exists.**
- Every cross-site claim ("at a new site") rests on 3 development towers plus 1 locked tower, 8/9.
- From `Week8/audit.txt` and `Week1/audit.csv`, tower 8/9 is 115 m from development tower 1/2 and about 300 m from tower 3/4, in the same Tempe area and campaign.

**What the uncertainty measures.** All uncertainty is within-site:
- Monte Carlo SE over splits that reuse sequences (Weeks 5–8);
- a sequence bootstrap (L2).

None of it captures between-site variance. Results reported as "PASS by > 2 SE" (Week 8 C2/C3) hold for this one site only.

**The independence rule was set after the locations were known.**
- The 100 m rule labelled 8/9 independent (115 m) and scenario 5 not (39 m).
- It was set in Week 8, and all tower coordinates were already in `Week1/audit.csv` (see finding 08).

**Fix.**
- Say "one held-out tower in the same campaign, 115 m from a training tower".
- Make no site-level generalisation claim.
- Treat College Ave (a different campaign) as the first real test of the site-shift claim.

### EVALUATION-05 (MAJOR): the planned G2-d design was chosen after seeing G2-c

**Each change follows a failure.** The G2-d changes in REPORT_G2c "Next" and D35 each answer something seen in G2-c:
- leave-one-city-out over all 17 cities (the exploratory all-51 pooled analysis passed);
- averaging over sweep draws (the shared draw put V "at the bound");
- a multiplicity-aware C1 (two narrow failures).

**The hypothesis gets redefined.**
- The exchangeable design removes the city-group shift that caused the failure.
- That shift is the paper's subject.

**The same data are reused.**
- G2-d would run on the same 51 towers.
- On those towers, the exploratory all-51 pooled analysis already showed the pass.

**Fix.**
- Label G2-d on these towers as development.
- Fix C1, including its multiplicity rule, before any confirmation.
- Keep the shifted-target arm as a **primary** hypothesis.
- Make the only confirmatory test the locked DeepMIMO test cities and College Ave.

### EVALUATION-06 (MINOR): README overstates pre-registration

README says "Every experiment folder has a PROTOCOL.md committed before the run". In fact:
- **Week 2 and Week 3:** the protocol came in the same commit as code and results (07316c0, edcbf87).
- **Week 1, Week 4 and Week 9:** there is no protocol. The Week 4 pilot ("added outside this session") produced the borrowed-failure hypothesis.
- **P0:** the protocol commit came only 2 min 35 s before 245 lines of code, results and report.
- **L1 → L2:** 9 min 49 s, including two runs of about 4 min each.

Commit order cannot prove that code did not exist before the protocol commit.

The paper's own claim covers Weeks 5–8, and those check out.

**Fix.** Reword the README. Commit protocol and code in separate commits, with a dry-run log.

### EVALUATION-07 (MINOR): hard-request claims remain after D18, and two ranges are wrong

- **PROJECT.md:42 and Week8/REPORT.md** ("hard requests better served") still claim the hard-request result.
  - C3 groups requests by `X[test,1]` (confirm.py:101), which is log(1 + distance to the nearest fit sweep).
  - That is an input of d(x), so C3 is circular. The paper footnotes this; PROJECT.md does not.
- **Week 7 shifts misses to other strata.** At E with lookup, near-third misses rise from 4.7% to 12.5% (Week7/summary.txt).
- **Range errors:**
  - PROJECT.md "13–17% on hardest third": actual at budget 15 is 11.2–15.2%.
  - README "up to 24%" vs Week 5 "up to 26%": the file says 26.9%.

### EVALUATION-08 (MINOR): locked-site data was loaded before the lock

- `Week1/measured.py:5–9` loops `for i in range(1,10)`.
- It loads power, positions and sequence index for scenarios 5, 6, 8 and 9, checks them, and writes sequence counts and tower coordinates to `Week1/audit.csv`.
- No beam analysis was run on them.
- But Week 8 set its eligibility thresholds (≥ 20 / ≥ 30 sequences) and independence radius (100 m) with these counts and coordinates already known.
- "Never used for any choice" should be "power values never analysed; metadata seen in Week 1".

### EVALUATION-09 (MINOR): the paper's budget rule conflicts with Paper 2

- The paper's rule is "spend ⌈1/α⌉ − 1 = 9 sweeps on calibration, the rest on the ranker".
- That is optimal only for the marginal list length.
- Paper 2's own numbers show that n = 9 gives the worst per-site reliability (V 0.13 / 0.21 vs 0.07 / 0.17 at n = 19).
- A combined paper must state which criterion the rule optimises.

## Bottom line

**Overall, records are clean.** Pre-registration was mostly honoured, reported numbers match the files, and the Week 8 one-shot is clean.

**Three things a top-venue reviewer would reject on:**
1. The headline "borrowing is unsafe" is not supported on the only held-out site.
2. The per-site failure of local conformal is the Beta(1, 9) law, which is known.
3. "Confirmed" labels (L2, the G2-d plan) rest on re-used development data.
