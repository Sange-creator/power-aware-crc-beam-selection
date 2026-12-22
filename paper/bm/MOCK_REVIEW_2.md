# Mock review 2: Reviewer 1, IEEE TMLCN

**Manuscript:** "Conformal Top-K Beam Prediction from Eight Measured Beams under Site Shift: A Measured Evaluation of Marginal Miss Control at Development mmWave Towers" (`paper/bm/DRAFT.md`, v1, 2026-12-22)
**Reviewer profile:** conformal prediction and 3GPP NR beam management. Strict.
**Date:** 2026-12-22. Read in this order: `BM/CLAIMS.md`, then `DRAFT.md`, then `NUMBERS.md`, then the `BM/E0`–`BM/E6` summary, REPORT and REVIEW files.

**Recommendation: Major revision.  Score: 5/10** (was 4/10 in mock review 1). The paper is now honest and well traced. It is not yet a journal contribution: the methods are standard, all measured evidence is development data on three towers, and the unseen-site confirmation (E4) has not been run.

---

## 1. Number audit (43 numbers checked, 1 mismatch, fixed)

Each number was checked against the source line, not against NUMBERS.md alone.

| # | Draft number (section) | Source | Result |
|---|---|---|---|
| 1 | Borrowed K tower E 0.0537 [0.0459, 0.0618] / 17.51 (Table I) | E6 summary L68 | match |
| 2 | Local K A 0.0147 / 15.71, B 0.0134 / 14.65, E 0.0189 / 20.86 (Table I) | E6 summary L65, L67, L69 | match |
| 3 | Borrowed A 41.80, B 42.58; +26.1 and +27.9 readings | E6 summary L64, L66 (derived) | match |
| 4 | P(miss > 0.04) borrowed E 0.589 | E6 summary L96 | match |
| 5 | Arm T borrowed E 0.0514 [0.0390, 0.0656] | E6 summary L74 | match |
| 6 | Per-draw P(> 2α): STD 0.080 / 0.046 / 0.116; ONE 0.075 / 0.061 / 0.133 (Table III) | E6 summary L92–93 | match |
| 7 | ONE 0.0141 / 0.0143 / 0.0189; bounds 0.0210 / 0.0209 / 0.0214; reads 15.76 / 14.61 / 21.00 | E6 summary L168–171 | match |
| 8 | Floor-subtracted 0.0235 / 0.0368 / 0.0336 | E6 summary L104, L108, L112 | match |
| 9 | PAC first feasible at n = 57; 0.96^49 = 0.135, 0.96^57 = 0.098 | E6 REVIEW L53; recomputed | match |
| 10 | Table VI, all 10 P-C16 / H-C16 cells | E6 summary L180–193 | match |
| 11 | EX16 vs best of 64: 2.5–16.2% | E6 summary L215 (0.0246–0.1620) | match |
| 12 | **Arm T ONE: "towers A and E have only 26 and 25 early drives"** (Sec. VI-B) | E6 summary L117, L125 (n_cal 26, 25); E5 summary L11, L21 (early half 32, 31) | **MISMATCH, fixed.** 26 and 25 are the early drives left after the 6 fit drives; the towers have 32 and 31 early drives |
| 13 | Tower-level primary 0.0147 / 0.0137 / 0.0196 (R); 0.0163 / 0.0111 / 0.0158 (T) | E1 summary L149 | match |
| 14 | E1-H5 s1 0.0220 vs 0.0214; s2–s7 values | E1 summary L143–148 | match |
| 15 | Table IV FIXK-8 vs C8 with CIs, all 5 scenarios | E1 summary L132–136 | match |
| 16 | Table V primary R and T rows, FIXK-8, C4, C8 (25 cells) | E1 summary L62–114 | match |
| 17 | 22–26% fewer, 4.3–5.3 fewer readings | derived from L62, L73, L84, L95 | match |
| 18 | Top-1 before fine-tune A 0.542–0.560, B 0.463–0.484, E 0.139–0.144 | E1 summary L9–11, L26–28, L43–45 | match |
| 19 | n = 19 at α = 0.02 → 64 readings | E1 summary L169 | match |
| 20 | 98–99% vs 90–94% hit rate | E1 REPORT L51; consistent with Table IV | match |
| 21 | Per-draw (E1 splits) 7% / 4% / 14% | E1 REPORT L62 | match |
| 22 | Table II, all 18 LOC/BOR/RW cells | E0 summary L16, L19–21, L24–25 | match |
| 23 | BOR CIs [0.129, 0.145], [0.042, 0.053], [0.054, 0.063], [0.138, 0.159] | E0 summary L263 | match |
| 24 | E0-H3 FAIL: B/transfer 0.145 [0.125, 0.168] | E0 summary L49, L265 | match |
| 25 | Share < 3 dB 3.7 / 4.1 / 9.8 / 21.9 / 53.4%; median pof 2.8 vs 8.5 dB | E0 summary L114–118 | match |
| 26 | SNR bins tower E 0.034 / 0.152 / 0.179; tower B ≥ 6 dB 0.123 | E0 summary L122–123 | match |
| 27 | Within 1 dB at s7: 17.8 raw, 4.8 floor-subtracted; ≥ 6 dB share 3.1% | E0 summary L118, L260 | match |
| 28 | Sequences 29 / 33 / 52 / 72 / 62 | E0 summary L7–11 | match |
| 29 | Table VII (censored), all 25 cells | E2 summary L260–270 | match |
| 30 | E2-H1 0.0009 / 0.0005 / 0.0015 | E2 summary L333–335 | match |
| 31 | E2-H2 +10.55 to +13.75 | E2 summary L337–341 | match |
| 32 | E2-H3 27.09–35.44 | E2 summary L343–347 | match |
| 33 | N4q1 amortised 17.90 / 17.93 / 17.47 / 17.47 / 23.51 | E2 summary L284, L295, L306, L317, L328 | match |
| 34 | E2-H4 arm T 0.0014 / 0.0005 / 0.0004 | E2 summary L349–351 | match |
| 35 | Table VIII, Mondrian / marginal miss and readings, all towers | E5 summary L443–445 | match |
| 36 | Worst true-SNR bin 0.0453 vs 0.0730, 0.0491 vs 0.0907, 0.1454 vs 0.1575 | E5 summary L422–424 | match |
| 37 | Fallback 60.2% (A O1), 95.7% (B O2) | E5 summary L443–444 | match |
| 38 | Largest judged bin 0.0822; E5-H4 max 0.0903 vs 0.15 | E5 summary L418, L438 | match |
| 39 | E5-H3 +9.09 to +18.64; n = 49: 12.40 vs 11.64, B fallback 26.2% | E5 summary L426–429, L449–450 | match |
| 40 | Tower E 99.6% in one observable bin | E5 summary L21 | match |
| 41 | Table X (SIMULATED) means; tower ranges 0.0099–0.0198, 0.0003–0.0945 | E3 summary L55, L65–66 | match |
| 42 | E3-H4 78.4%, floor −25 dB 51.0%, E3-H5 0.980, K5 5.9% | E3 summary L6, L8–9, L36 | match |
| 43 | Runtimes and checker counts (E0 30,000; E1 600/600; E2 8,400; E5 108; E6 5e-7) | E0–E6 REPORT L7–L12 | match |

**Fix applied** (logged in DRAFT.md CHANGES item 19): Sec. VI-B now reads "only 26 and 25 early drives left after the 6 fit drives (of 32 and 31 early drives)".

**Not fixed (not outright mismatches, for the authors):**
- NUMBERS.md labels tables inconsistently with the draft ("VI-C (Claim 3), Table II" should be Table IV; "All cells of Table IV" under VI-H should be Table VII). Bookkeeping only.
- Table I uses E6 local K (B 0.0134), while the abstract and Sec. VI-B use E1 (B 0.0137). Both are correct for their splits, and Sec. V-C explains this. A reader comparing Table I with the abstract will still trip on it; add a footnote to Table I.
- The E1-H5 "FAIL at s1" uses a bound α + 2·SE where SE is the Monte-Carlo SE over 1000 splits (0.0007). The two-level bootstrap CI at s1, [0.0176, 0.0273], contains 0.02. The paper reports both as if they say the same thing. State what each one measures (Sec. 2.3 below).

---

## 2. Statistical soundness

### 2.1 Exchangeability across drives: the guarantee is not what it says
The guarantee P(S > K) ≤ α needs the test score to be exchangeable with the calibration scores. The design breaks this in two ways the draft only partly names:

1. **Weighting mismatch.** Calibration takes ≤ 3 samples from each of ⌈n/3⌉ drives (or 1 per drive in ONE), so it samples drives roughly uniformly. The test set is *all* samples of the remaining drives, so test requests are weighted by drive length. Mean drive lengths differ a lot by tower (A ≈ 87, B ≈ 27, E ≈ 14 samples per drive), and probably within towers. If long drives have different score distributions (slow vehicles, a parked car near the floor), the calibration and test distributions differ. The guarantee then holds for "a random drive's random sample", not for "a random request", which is what the KPI averages. **Ask:** report the drive-length distribution per tower, and either weight calibration sampling by drive length or report test miss with equal weight per drive. Both are cheap reanalyses of existing results.
2. **Within-drive dependence.** Calling the ≤ 3-per-drive design "block-exchangeable" is fine, but no theorem is cited that gives P(S > K) ≤ α under block exchangeability when the test point is a single sample. ONE (1 per drive) is the clean design: exchangeable at the drive level if drives are i.i.d. ONE should be the primary design in the paper, with the standard design as a robustness check. E6 shows it costs nothing in arm R.
3. **Drives as i.i.d. units.** Sequence IDs are "grouping labels in the release, not verified unique drives" (Limitation 3). If two sequence IDs are the same pass, cross-drive splits leak. This should be checked (positions and start times overlapping), not just listed.

### 2.2 Marginal vs per-draw: now honest, but the framing still leans marginal
The draft now states the guarantee is marginal and gives P(miss > 2α) = 5–12% per draw. That is the right fix. Remaining issues:
- At n = 49, α = 0.02, K is the **maximum** of 49 calibration scores. The marginal guarantee is then exactly 1/(n + 1) = 0.02 in expectation, and the per-draw miss follows a Beta(1, 49)-type law. The authors should give this closed form (miss of a draw ≈ Beta(n + 1 − k, k)), compare the observed per-draw distribution in Fig. 4 with it, and say whether drive clustering widens it. This turns Table III from an empirical curiosity into a check of the theory.
- The abstract's main sentence still says "local K holds the target". For an operator, the more useful statement is "with 49 sweeps, about 1 calibration in 10 gives more than twice the target". Lead with the per-draw number, or report the 90th-percentile per-draw miss (E6 summary L92: 0.0368 / 0.0315 / 0.0435), which is clearer than P(> 2α).
- PAC is "infeasible below n = 57". Say what the PAC rule would cost at n = 57–100 (a cheap extra run). Otherwise the reader cannot weigh 49 vs 57 sweeps.

### 2.3 What the error bars measure
Three kinds of uncertainty are mixed: (a) Monte-Carlo SE over 1000 splits (used in E1-H5, B-H1, E2-H1 bounds), (b) the two-level bootstrap over splits and sequences (the bracketed CIs), and (c) per-draw spread (Table III). Only (b) reflects finite data. The 1000 splits all reuse the same 62–124 drives, so (a) shrinks with the number of splits and not with the data; a pass rule "miss ≤ α + 2·SE_MC" gets stricter as more splits are run. Tell the reader that (a) tests the expectation of the procedure on *this* data set, and that (b) is the inferential interval. The s1 "FAIL" is a (a)-type failure that (b) does not confirm.

### 2.4 Multiple testing across hypotheses
The paper reports about 30 pre-registered hypotheses (E0-H1..H5, E1-H1..H5, E2-H1..H5, E3-H1..H5, E5-H1..H4, E6 A-H1, B-H1, B-H2, C-H1), several with per-scenario or per-tower sub-tests (e.g. E1-H3 "4 of 5"), with no family-wise or false-discovery control. Pre-registration protects against selective analysis, not against multiplicity. The headline claims each rest on one or two hypotheses, so the risk is moderate, but:
- State which hypotheses are **confirmatory** (the claims ledger rows) and which are descriptive, and apply Holm or Bonferroni within the confirmatory family. Most CIs (Table I tower E, Table IV s1–s4) are far from the boundary and survive any correction; the paper loses little and gains credibility.
- Claim 1 (borrowed K fails) is supported by A-H1 "3/3", but two of the three are partly mechanical (Sec. VI-A). It is effectively one tower (E). Say "1 of 3 towers, not explained by construction".
- E5-H2 PASS 3/3 is confounded by 1.9–2.5× readings at A and B. Count it as 1 informative tower (E) and that one barely moves (0.1575 → 0.1454).

### 2.5 Development data and the denominator of "new site"
All measured evidence comes from scenarios already examined during development, and "new tower" means held out from pretraining. With three towers, Claim 1 is three data points, and Claim 5 is one. MLP hyperparameters were chosen by the implementer on the same data (Limitation 10). This is correctly disclosed, but it means **no claim in the paper is yet confirmatory on unseen data**. E4 is a hard requirement for TMLCN, not a nice-to-have.

---

## 3. Overclaiming

The draft is much better than v0. Remaining spots:

1. **Title** promises "under Site Shift". The only site-shift evidence of a coverage failure is one tower (E) under borrowed K, and the local method is not shift-aware. "under Site Shift" suggests the method *handles* shift; it only *recalibrates* at each site. Suggest "...with Per-Site Recalibration: A Measured Evaluation on Three Development Towers".
2. **Abstract, last sentence:** "on a 16-beam codebook the method is more reliable" — only in 4 of 5 scenarios (worse at s7: 0.0163 vs 0.0046). Add "in four of five scenarios".
3. **Finding 6 / Claim 6 "survives drive-order shift"**: arm T is ordering by `seq_index`, which is a file order. Without timestamps there is no evidence it is a shift at all; arm T may be another random split. Report whether arm T score distributions actually differ from arm R (e.g. a KS test on calibration vs test scores in arm T). If they do not differ, Claim 6 is untested, not passed.
4. **Finding 7 "calibration from censored reports stays valid"**: it is valid because, at the pre-registered primary, the score degenerates to "rank of the best beam", which costs 10–14 extra readings. The finding should read "stays valid but, with 3GPP-standard 2 dB differential steps, only by reducing to top-1 reports" (see 4.2).
5. **Sec. VI-C "Model ordering beats coarse refinement"**: the C8 baseline (every 8th beam then ±4) is a weak local search on an oversampled codebook; the 3GPP literature already shows Set-B → Set-A prediction beating this. The draft admits this. Drop the word "beats" from the section title, or present it as a sanity check.
6. **Sec. VII, "What replicates"**: simulated towers are i.i.d. users with a floor 35 dB too low. "Replicates" is too strong for a simulator the authors themselves call not DeepSense-like. Use "is consistent in a high-SNR simulator".

---

## 4. 3GPP beam-management points

1. **What a "reading" costs.** In NR, Set-B is typically SSB-based (P1), broadcast cell-wide and shared by all UEs; the top-K refinement is per-UE CSI-RS (P2). Counting 8 Set-B readings per request overstates the method's cost if Set-B is SSB, and understates C4's cost if its first stage is not shared. State the overhead model (per-UE CSI-RS resources and their periodicity), or count only per-UE resources.
2. **Report quantisation.** Rel-15/16 group-based L1-RSRP reporting uses a 7-bit absolute RSRP for the strongest beam and a **4-bit differential with a 2 dB step** for the others. So q = 2 dB is the standard format, not a design slip: under the standard report a 1 dB KPI cannot certify any beam but the best. That is a real finding about the 1 dB KPI and the standard report, and it should be stated as such rather than only as a protocol error. The exploratory q = 1 dB variant is non-standard; say so.
3. **KPI definition.** TR 38.843 reports top-1 / top-K accuracy and "top-1 beam with 1 dB margin" on L1-RSRP, and Tx-Rx beam pairs. The paper uses Tx beams only, on raw powers that include the noise floor, and at the low-SNR tower 17.8 beams are within 1 dB on average. The floor-subtracted miss is above α at every tower (0.024–0.037). This makes the 0.02 guarantee partly an artefact of a lenient KPI near the floor. Either make the floor-subtracted KPI the primary and recalibrate on it (conformal works for any score), or give equal weight to both.
4. **Measurement error.** L1-RSRP has ±several dB measurement error in RAN4 requirements. Calibration scores are computed from the same measured powers as the KPI, so error affects both, but the censored-report argument (Remark 1) breaks as soon as reports carry error. A sensitivity run with Gaussian report noise is cheap.
5. **Missing P1/P2/P3 baseline.** Coarse search on narrow beams stands in for hierarchical wide-to-narrow search. Without wide-beam data this is unavoidable, but say clearly that C4's 20 readings would likely be fewer with wide beams, which further weakens the readings argument.

---

## 5. Clarity

- The paper mixes two formulations (E0 position-based lists at α = 0.10, n = 9; BM-Case1 top-K at α = 0.02, n = 49) and a third α for Mondrian (0.10, n = 19). Readers will lose track. Move E0 (Table II, Sec. VI-I) into one "earlier formulation" subsection or an appendix, and keep the main text on BM-Case1 at α = 0.02.
- Twelve result subsections with caveats in each read as a lab notebook. Group them as: (i) validity (VI-A, B, G, H), (ii) cost (VI-C, D, E, F), (iii) conditional coverage (VI-I, J).
- The "[E1 summary]" style brackets are good for internal tracing but must become citations to a public artefact (code and per-split CSVs) before submission.
- Define "development tower" and "new tower" once, in Sec. I, and use them consistently.

---

## 6. Novelty

The method is standard split conformal on a "rank of first good beam" score, with standard Mondrian and standard training-conditional variants. Remark 1 is elementary. The draft now says this. What remains is an **evaluation**: measured multi-tower data, splits by drive, costs in beam readings, borrowed-calibration and coarse-search baselines, per-draw risk, censored reports. That is useful to the TMLCN audience, but an evaluation paper is judged on breadth and on an unseen test. With three development towers, one campaign family and E4 not run, the evaluation is not yet strong enough. The most novel and practically relevant results are negative ones (no readings gain without oversampling; standard 2 dB reports cannot certify 1 dB; per-draw risk at 49 sweeps; observable bins do not reveal the near-floor problem). Frame the paper around these.

The comparison with shift-aware conformal methods (weighted, multi-environment, hierarchical) is missing and the reason given (needs likelihood ratios or many environments) is fair for weighted CP, but **multi-environment split conformal** (Duchi et al.) and a simple **hierarchical / pooled-plus-local** rule can be run with three towers and would answer "is local-only calibration the right baseline?".

---

## 7. Top-5 fixes (in order)

1. **Run E4** on College Ave exactly as frozen, report all six hypotheses pass or fail. Without it no claim is confirmatory. (Needs owner approval of the protocol.)
2. **Fix the exchangeability gap:** make ONE (one sample per drive) the primary calibration design; report test miss weighted per drive as well as per request; report drive-length distributions; check that sequence IDs are distinct drives. Give the Beta law for the per-draw miss at K = max score and overlay it on Fig. 4.
3. **Separate confirmatory from descriptive hypotheses** and apply Holm within the confirmatory family; explain Monte-Carlo SE vs bootstrap CI; restate Claim 1 as "1 of 3 towers not explained by construction".
4. **Recast the 3GPP framing:** define the per-UE overhead model (SSB vs CSI-RS); state that standard 2 dB differential reports cannot certify a 1 dB KPI; add a report-error sensitivity run; promote the floor-subtracted KPI to co-primary.
5. **Add one shift-aware baseline** that works with three towers (multi-environment split conformal or pooled-plus-local), and reframe title and abstract around per-site recalibration and the negative findings (Sec. 3, items 1–4).

---

## 8. Minor

- Sec. IV-C: "With α = 0.02 this needs n = 49": also say that any n in 49–98 gives K = max score, so extra sweeps up to 98 buy nothing at this α except a tighter per-draw spread.
- Sec. V-B, E3 row: "200 splits per tower" vs 1000 elsewhere; say why.
- Sec. VII: the C8 15.8 vs 16 readings TODO must be resolved before submission.
- Table VI: add EX16's miss vs best of 64 as a row; it is the key number for "C16 itself loses a lot".
- Related work: four arXiv IDs are marked "to verify"; resolve all `[CITE?]` before submission.

## Change log for this review

- `paper/bm/DRAFT.md` Sec. VI-B: corrected the "26 and 25 early drives" wording (number 12 above). Logged as CHANGES item 19 in the draft. No other edits to the draft.
