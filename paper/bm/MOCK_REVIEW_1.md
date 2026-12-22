# Mock review 1: Reviewer 2, IEEE TMLCN

**Paper:** "Conformal Top-K Beam Prediction at a New mmWave Cell: Per-Tower Miss Guarantees from Eight Measured Beams" (`paper/bm/DRAFT.md`, draft v0, 2026-12-22).
**Reviewer stance:** hostile but fair. I checked numbers against `paper/bm/NUMBERS.md`, `BM/CLAIMS.md` and `BM/E0`–`E5` REPORT and summary files.
**Date:** 2026-12-22. Mock review, internal only.

---

## Summary of the submission

A cell reads 8 of 64 beams (Set-B = every 8th beam). A small MLP ranks the other 56, and the cell reads the top K, with K set by split conformal calibration so that the 1 dB miss rate stays at or below α at each tower. The paper tests this on three DeepSense towers (scenarios 1, 2, 3, 4, 7; development data) and 51 simulated DeepMIMO towers. It also covers calibration from censored top-N reports (Lemma 1), drive-order shift, and observable-bin Mondrian calibration. The authors state clearly that the method does not beat a 20-reading coarse search on reliability. Any efficiency claim is limited to "given a calibrated cell". The one-shot confirmation on unseen data (E4) is a placeholder.

The paper is unusually honest. Failures are reported, pre-registration is used, and the "may not claim" list is respected. Still, the contribution in its current form is thin for a journal.

---

## 1. Number spot-check (26 numbers checked)

| # | Draft location | Draft value | Source (file, line) | Source value | Match |
|---|---|---|---|---|---|
| 1 | Abstract, VI-A | lookup BOR B 0.137, E 0.048 | E0 summary L19, L263 | 0.137, 0.048 | yes |
| 2 | Table I | transfer BOR A 0.058 [0.054, 0.063], B 0.148 [0.138, 0.159] | E0 summary L24 | same | yes |
| 3 | Table I | lookup RW 0.112 / 0.110 / 0.061 | E0 summary L20 | same | yes |
| 4 | VI-H | Tower E bins 0.034; 0.152 [0.142, 0.162]; 0.179 [0.146, 0.207] | E0 summary L123 | same | yes |
| 5 | V-A | shares < 3 dB 3.7 / 4.1 / 9.8 / 21.9 / 53.4% | E0 summary L114–118 | 0.037 … 0.534 | yes |
| 6 | VI-F | E0-H3 FAIL 0.145 [0.125, 0.168] | E0 summary L49, L265 | same (arm T, n = 9) | yes |
| 7 | IV-B | top-1 before fine-tune A 0.542–0.560, B 0.463–0.484, E 0.139–0.144 | E1 summary L9–11, L26–28, L43–45 | same | yes |
| 8 | V-A | tower sizes 5396/62, 3354/124, 856/62 | E1 summary L8, L25, L42 | same | yes |
| 9 | Table II | all FIXK-8 and C8 cells with CIs | E1 summary L132–136 | same | yes |
| 10 | Table III | primary R/T, FIXK-8, C4, C8 rows (25 cells) | E1 summary L62–114 | same | yes |
| 11 | VI-B | tower-level primary 0.0147 / 0.0137 / 0.0196; arm T 0.0163 / 0.0111 / 0.0158 | E1 summary L149 | same | yes |
| 12 | VI-B | s1 0.0220 vs bound 0.0214 | E1 summary L144 | same | yes |
| 13 | IV-C | n = 19, α = 0.02 gives 64 readings | E1 summary L169 | 64.0 | yes |
| 14 | VI-D | GEO 26.86–34.52 | E1 summary L126–130 | same | yes |
| 15 | VI-B, VIII | P(miss > 2α) 7% / 4% / 14% | E1 REPORT L62 | same | yes |
| 16 | Table IV | all FULL, N4q2, N2q1, N4q1, C4 cells | E2 summary L258–270 | same | yes |
| 17 | VI-G | E2-H1 0.0009 / 0.0005 / 0.0015 | E2 summary L333–335 | same | yes |
| 18 | VI-G | **E2-H2 "+10.63 to +13.75"** | E2 summary L337–341 | **+10.55 (s2) to +13.75** | **NO, fixed** |
| 19 | VI-G | E2-H3 27.09–35.44 | E2 summary L343–347 | 27.09 … 35.44 | yes |
| 20 | VI-G | N4q1 amortised 17.90 / 17.93 / 17.47 / 17.47; 23.51 | E2 summary L284, L295, L306, L317, L328 | same | yes |
| 21 | VI-F | E2-H4 arm T 0.0014 / 0.0005 / 0.0004 | E2 summary L349–351 | same | yes |
| 22 | IV-D, VI-G | 7,938,000 checks, 0 violations | E2 summary L40, L352 | same | yes |
| 23 | Table V | Mondrian/marginal miss and readings, worst bin, fallback 60.2% / 95.7% | E5 summary L28–53, L421–445 | same | yes |
| 24 | VI-I | +9.09 to +18.64; 12.40 vs 11.64; 26.2%; 99.6% | E5 summary L426–429, L449–450, L21 | same | yes |
| 25 | Table VII | 0.0148/18.0; 0.0175/17.3; 0.025; 0.008/20.0; 0.077/15.8; ranges 0.0099–0.0198, 0.0003–0.0945 | E3 summary L55, L65–66 | same | yes |
| 26 | VII | 5.9%; 78.4%; 0.980; 51.0% at −25 dB; within-1 dB 2.0; peak/median 20.7 dB | E3 summary L6–9, L36, L55 | same | yes |

**Outright mismatch:** one (row 18). I fixed it in DRAFT.md (see the fix log). `NUMBERS.md` L162 still says "+10.63 to +13.75" and should be corrected the same way. I did not edit it because this task allows fixes to DRAFT.md only.

**Imprecise but faithful to the cited REPORT.** These are not fixed, because each matches its cited source. A referee who recomputes them will still flag them.

- VI-D: "about 20–25% fewer readings". From the table, 20 − 15.66 = 4.34 (21.7%) and 20 − 14.71 = 5.29 (26.5%), so the range is **22–26%**. The phrase "4–5 fewer readings" is also slightly short of 5.29.
- VI-I: "Mondrian reads 2–2.5× more beams at A and B". The ratios are 29.69/11.97 = 2.48 at A and 21.90/11.80 = **1.86** at B, so the range is **1.9–2.5×**.
- VI-D: "position-based lists needed 33–38 beams". The E0 LOC list sizes in Table I range from **31.5 to 37.6**: transfer A is 31.5 and lookup E is 32.8.
- Table IV vs Table III: the "Full sweeps" row (s1 0.0228 / 15.55) differs from the E1 primary (0.0220 / 15.64) because E2 uses different splits (seed base 99,000). Say so in the caption, or a reader will see an inconsistency.
- Table VII: C8 uses 15.8 readings in simulation (some towers' refinement is clipped), not 16. Explain this.

## 2. Claims against the ledger (`BM/CLAIMS.md`)

No "May NOT claim" item is violated. The draft repeats the matched-reliability, probe-counting, fine-report, simulation-heterogeneity, true-SNR and rate disclaimers. The following items go beyond the "May claim" rows or sit at their edge:

1. **Title and framing: "at a New mmWave Cell", "Per-Tower Miss Guarantees".** None of the cells is new in the evidential sense: all are development data already examined. The guarantee is marginal and block-exchangeable, not per-draw. The title promises more than Claims 2 and 6 allow. Suggested title: "Conformal Top-K Beam Prediction from Eight Measured Beams: Per-Tower Marginal Miss Control on Measured mmWave Data".
2. **VI-D, GEO comparison (E1-H2).** This claim is not in the ledger, and the ledger says "anything not listed here may not be claimed". The draft labels it "outside the claims ledger", but it still makes the comparison. Either add it to the ledger as a claim (it passed 5/5 under pre-registration) or remove it.
3. **VI-H, E5 marginal-K extension of Claim 8.** The ledger lists only E0-H4 as evidence for Claim 8. Using E5 marginal-K bins (0.1575, 0.0907) as support for the BM-Case1 formulation is reasonable, but the ledger evidence should be updated to match.
4. **Contribution 9 wording.** "Keeps each observable bin within α + 0.03" is true only for bins holding at least 5% of test requests (the E5-H1 rule). The bins that were not judged happen to have miss 0, but the sentence should carry that qualifier.
5. **Contribution 2 / VI-B.** "Keeps the target per tower" is literally false at the scenario level for s1 (E1-H5 FAIL). The draft discloses this in VI-B, but the abstract and contributions do not. The tower-level vs scenario-level distinction belongs in the claim sentence.
6. **Abstract.** "Calibration … stays valid by construction" is fine. "0 violations in 7.9 million checks" is presented as evidence, but the lemma is a deterministic tautology given the code. A referee will call this padding (see Section 3).

## 3. Novelty: what a TMLCN referee would say

- **Conformal beam sets are not new.** SCAN-BEST already applies conformal risk control to an ε-suboptimal beam set, with shift handled by weighting. The Deng et al. ISIT-workshop paper does few-sample new-environment adaptation with conformal sets. Post-hoc and meta-learned conformal methods for wireless also exist. The method here is textbook split conformal on a "rank of first good beam" score. The contribution is therefore **empirical and evaluative, not methodological**. The paper should say this outright rather than list nine "contributions".
- **Lemma 1 is trivial.** A minimum over a subset is no smaller, and order statistics are monotone. It belongs in a remark, not a lemma, and the 7.9 M "checks" verify the code, not the mathematics.
- **BM-Case1 ordering vs coarse refinement is expected.** 3GPP TR 38.843 evaluations and many Set-B → Set-A papers already report high top-K accuracy from a measured subset. That a learned ranker beats a ±4 local refinement at 16 readings will not surprise a 3GPP-literate referee. The surprising part is the s7 failure, which the paper underexploits.
- **The headline efficiency result is negative.** The method does not beat C4 at matched reliability. With probes counted, the pre-registered censored variant loses. The only positive efficiency story is exploratory (N4q1), and its confirmation is pending. A referee will ask what an operator gains in practice. The honest answer, "a calibrated guarantee and per-site K", needs an operational argument: for example, which links break at 2% vs 0.3% miss.
- **Censored calibration still needs a 64-beam transmission sweep.** The UE can report its top-4 only if the base station transmitted all 64 beams. E2 counts each probe as 64 readings, so censoring reduces **feedback overhead, not beam readings**. The paper needs to say what is actually saved, such as uplink report bits or UE measurement load, and whether that matters.
- **Positioning against shift-aware conformal methods.** The paper's motivation is deployment shift, yet it uses purely local calibration and compares with no shift-aware method (weighted or likelihood-ratio CRC, multi-environment or hierarchical conformal). The only "shift" comparison is borrowed vs local in a deprecated formulation (E0).
- **Citations.** There are several `[CITE?]` placeholders, including 3GPP TR 38.843 (version and clause), Mondrian, Cauchois, Gibbs–Candès, the NR beam-management reference and the DeepSense-23 UAV conformal paper. Some arXiv IDs (2611.07306, 2609.26625, 2608.15500, 2608.07139, 2604.17984) must be verified before submission. A single wrong citation will damage credibility with this kind of referee.

## 4. Missing baselines and experiments a referee would demand

1. **Borrowed vs local K in the BM-Case1 formulation on measured data.** Claim 1 rests only on E0's position-based lists, a formulation the paper itself abandons. Neither E1, E2 nor E5 has a BOR arm (grep finds none). The paper's central "why calibrate locally" motivation is therefore not shown for the method it proposes. This is the most important gap. It can be run on development data as a new pre-registered experiment.
2. **Unseen-site confirmation (E4).** Without it, every measured number is development evidence. TMLCN will not accept a paper whose confirmation section is a placeholder.
3. **NR hierarchical baselines.** P1/P2/P3 with wide beams, and the "NR P1 → P2 and sidelobe search" that E0's REPORT promised for E1, are absent. C4 and C8 only stand in for these. Also test a **non-oversampled (orthogonal DFT) codebook**, since C4's strength comes from 4× oversampling.
4. **Training-conditional (PAC) control.** With P(miss > 2α) = 14% for one calibration draw at tower E, an operator gets one draw. A PAC / (ε, δ) variant, or a calibration-size curve for n, is needed.
5. **Shift-aware conformal baselines.** Weighted or likelihood-ratio CRC (SCAN-BEST style), adaptive conformal inference for online drift, and a fixed K chosen on source towers (the obvious engineering baseline) are missing.
6. **Ranker ablations.** Pretrain-only (no fine-tune), local-only training, and a stronger ranker (CNN or transformer from the Set-B → Set-A literature) are missing. B16 results exist in E1 but are not shown. A properly aligned GPS ablation is also missing; the current one is unfair by the authors' own account.
7. **KPI robustness.** The miss uses raw powers including the noise floor. At s7, 17.8 beams on average are within 1 dB (4.8 after floor subtraction), so the KPI is lenient near the floor. Report the floor-subtracted miss and the RSRP-loss distribution alongside it.
8. **Report errors.** Lemma 1 assumes error-free L1-RSRP. Add a noise or quantisation-error sensitivity study, since real reports carry roughly 1 dB measurement error, the same size as x.
9. **Drive-level exchangeability.** Calibrate with one sample per drive, or use a cluster-aware conformal rule, and show whether validity changes.
10. **Statistical framing of the 3-tower result.** With three towers, "too loose at one, too tight at another" is three data points. Give a sense of how often such a spread would arise by chance across towers, for example with a leave-one-scenario-out analysis.

## 5. Overall recommendation

**Recommendation: Major revision. In the current state (E4 placeholder), Reject and resubmit.**
**Score: 4 / 10** (methodological novelty 2/5, empirical rigour 4/5, significance 2/5, clarity 4/5).

Strengths: rigorous pre-registration, honest reporting of failures, splits by whole drives, independent reimplementation checks, careful separation of measured and simulated results, and a clear readings-based cost metric.

Weaknesses: no unseen-site evidence; methodological novelty is minimal; the key motivating claim (borrowed calibration fails) is not shown in the proposed formulation; the efficiency story is negative or conditional; the guarantee is marginal with large per-draw risk at the hardest tower; strong practical baselines are missing.

### The 5 most important fixes, ranked

1. **Run the E4 confirmation (owner approval needed) and rewrite the title and abstract around its outcome.** Until then, drop "New Cell" and "Guarantees" from the title.
2. **Show Claim 1 in the BM-Case1 formulation.** Add a pre-registered borrowed-K (and source-fixed-K) arm on measured data for B8 + MLP-B. If borrowed K is fine for BM-Case1, the paper's motivation changes and the authors must know that before submission.
3. **Fix the cost story.** State that censored calibration saves feedback, not beam transmissions. Add NR P1/P2/P3 (wide beams) and a non-oversampled codebook baseline. Give an operational reason why a calibrated 1–2% miss at about 15 readings beats about 0% at 20.
4. **Address per-draw risk and exchangeability.** Add a PAC or calibration-size analysis (P(miss > 2α) vs n) and a one-sample-per-drive calibration check. Report the floor-subtracted KPI next to the raw KPI.
5. **Reposition the novelty honestly and finish the related work.** Present the work as a measured evaluation study, demote Lemma 1 to a remark, add shift-aware conformal baselines or a stated reason for excluding them, resolve every `[CITE?]` and verify every arXiv ID. Correct the imprecise derived numbers (22–26% fewer readings, 1.9–2.5×, 31.5–37.6 beams) and fix NUMBERS.md L162.

---

## Fix log (edits made to DRAFT.md)

| # | Location | Before | After | Reason |
|---|---|---|---|---|
| 1 | Sec. VI-G, "Cost (pre-registered failures)" | "costs +10.63 to +13.75 readings over full sweeps" | "costs +10.55 to +13.75 readings over full sweeps" | `BM/E2/summary.txt` L337–341: the s2 difference is 10.55 (26.16 − 15.61), smaller than s1's 10.63. The E2 REPORT's "+10.6" also rounds from the wrong end. |

No other edits were made. `NUMBERS.md` L162 still carries the old range and should be updated by the owner. Nothing was committed.
