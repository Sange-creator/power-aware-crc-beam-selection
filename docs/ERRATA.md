# Errata and corrections (from the 2026-12-22 whole-project audit)

The audit ran across 8 areas, and an adversarial verifier checked every finding. Details are in
[Paper2/AUDIT/SYNTHESIS.md](../Paper2/AUDIT/SYNTHESIS.md); each finding is in `Paper2/AUDIT/<area>.md` and `<area>_verify.md`.

**Rule:** original reports are not rewritten. Each affected report now carries a dated correction note pointing here. Re-analyses needed to replace a number will be pre-registered as new experiments.

**What did not break:** no coding bug invalidates a conformal guarantee. Quantile indices, weighted conformal prediction, the G2 certificates and the G2 proofs were all checked and are correct.

## Retractions and rewordings

| ID | Claim (where) | Correction |
|---|---|---|
| E1 (C1) | "72–75% fewer beam readings than a full sweep" (`Week8/REPORT.md`); efficiency claims in `paper/main.tex` (abstract, line 187) | **Retracted as an efficiency claim.** Comparing against a full sweep is a strawman. A model-free coarse search (every 4th beam, then ±2) needs 20 readings with 0–0.5% misses on MEASURED dev (Week 12). That beats every conformal list on both readings and misses. List lengths are calibration statistics, not efficiency results. |
| E2 (M1) | "Borrowed calibration is unsafe" as a held-out result (`Week8/REPORT.md`, `paper/main.tex:224`, STATUS_REPORT) | On held-out site 8/9 the plain borrowed cutoff was **valid in all 4 cells** (0.093 / 0.077 / 0.051 / 0.047). Borrowed failure is shown on **development towers only**. |
| E3 (M2) | Within-site "validity PASS/CONFIRMED" in Weeks 5–13, L2, Week 8 C1, G2-c C5 | These checks **hold by construction** under within-site random splits, so they are sanity/code checks, not evidence. The per-site spread at n = 9 is the known Beta law (Vovk 2012; Wilks 1941): P(miss > 0.2) = 0.134, P(miss > 0.15) = 0.232. |
| E4 (M3) | L2 intervals and tower-E flag (`Letter/L2_REPORT.md`; P0 C3) | The sequence-only bootstrap over 100 fixed splits **under-covers (75–80%)**. Tower E's long-run local miss is about **9.3%, not 11.3%**. With a correct interval, H1 at E would likely fail its tolerance. |
| E5 (M4) | "All six pre-registered hypotheses confirmed" (L2, README, STATUS_REPORT) | L2 re-reads the **same random splits** as Weeks 5–6, with the E tolerance set after P0. It is a **consolidation, not a confirmation**. |
| E6 (M5) | Transfer-ranker "borrowed / reweighted unsafe" (L2 H2/H3, Week 5 H2, Week 7 H3, Week 8 C4) | Source scores were computed **in-sample** (the pretrained model saw the source rows). Cross-fitted, transfer A and E probably over-cover and B falls to about 0.14. The lookup-ranker results are unaffected. "Unsafe" then rests on lookup B and transfer B. |
| E7 (M6) | "Local calibration holds at all towers" (L2 claim 4); "site 7 is easy" (Weeks 12–13); Week 13 site-7 "−27% readings" | Much of the MEASURED data is near the noise floor (median peak-to-floor −0.4 dB at scenario 7). Local conformal misses **15.9%** on samples with a clear peak at scenario 7, and **14%** at scenario 4 (peak ≥ 6 dB). The marginal guarantee holds, but it hides an SNR-conditional failure. The site-7 readings win came with 11.7% vs 2.8% misses. |
| E8 (M10) | G2-c "per-site guarantee from 1–16 towers + 9 sweeps" | PC returns the local list in **80–92%** of runs at ε = 0.1. The lower violation rate comes mechanically from slightly longer lists. Any comparison must be at **matched length**. |
| E9 (M11, M12) | All G2-a / G2-c list, miss and V numbers; tower heterogeneity (ICC 0.58) | SIMULATED users below the −25 dB floor score as automatic hits: median 6.4% of users, maximum 42% (Columbus bs2). The "64 beams" are max-of-4 narrow beams from a 64-element array, not a 16-element codebook; on the true codebook q90 is up to 51% larger. All G2 numbers are **provisional** until rebuilt. The G2-c city-shift diagnosis is robust to both issues. |
| E10 (M13) | D4 / D4′ "bound valid in all 36 cases" (`Paper2/G0/D4_SKETCH.md`, D28) | **Withdrawn.** Assumption A1 (off-lobe reads carry no information) is false. A Bayesian sidelobe search needs fewer reads than the "lower bound" (3.75 / 5.28 / 7.76 vs 4.47 / 7.96 / 14.64 at N = 16 / 32 / 64). |
| E11 (M14) | Week 8 "CONFIRMED", "strongest real result", "arbitrary site shift" | Site 8/9 is **one held-out tower from the same campaign**, 115 m from dev tower 1/2. The 100 m independence rule was set after the coordinates were known. No site-level generalisation is claimed. College Ave is the first real cross-site test. |
| E12 (m4, m5) | "Product frontier", sharp/exact (`LIT_FRONTIER.md`, `REPORT_G2c.md`) | Scope it to the scale-free model or class A0. At M = 64 a scaled rule beats it (0.0559 < 0.0671). b_k is Wilks' (1941) tolerance-limit probability. Present it as a lemma with citations (Wilks; Krishnamoorthy & Mathew; Duchi et al.; Vovk). |
| E13 (m1) | Normalised (difficulty-aware) list length, Weeks 6–12, L2 | The code used `ceil(q·d)`; the exact rule is `floor(q·d)`. It is conservative: about +1 beam and about 1 pp lower miss. Week 8 lists are about 0.9 beam longer than needed. |
| E14 (m16) | "Scenario 6 unread" | Week 1 loops loaded shape and metadata for scenarios 5, 6, 8 and 9 (no beam analysis). The statement is literally false; disclosed here. |
| E15 (m18, m19) | README pre-registration wording; ranges "13–17%" and "up to 24%" | Weeks 1–4 and 9 were not pre-registered in the strict sense. The ranges should read 11.2–15.2% and 26.9%. |

## Review 3 (2026-12-22, exploratory evidence, [BM/REVIEW3/REVIEW.md](../history/BM/REVIEW3/REVIEW.md))

| ID | Claim (where) | Correction |
|---|---|---|
| E16 | "About 15 readings against 20" (E1, E3, E4, CLAIMS 4, draft) | C4 is not the best simple search. C5 and C6 need 17 readings at 0.1–0.7% misses at every measured tower. The claimed saving mostly disappears. **Suspended.** |
| E17 | "The ranking beats coarse search at equal readings" (E1-H3, E4 C-H2, CLAIMS 3, draft) | True against C8 as pre-registered. Reading every 4th beam (also 16 readings) ties it at College Ave (0.0079 / 0.0023 against 0.0086 / 0.0022) and beats it at tower E. It holds at dev towers A and B only. **Suspended as a general claim.** |
| E18 | The frozen method's 6-sweep fine-tuning (E1–E7) | It raises the top-8 miss at all three dev towers (0.0099 / 0.0040 / 0.0533 with, 0.0017 / 0.0006 / 0.0284 without). No ablation was run before. |
| E19 | Amortised readings and break-even (E2, E4, E7) | They count 49 calibration sweeps and leave out the 6 fit sweeps. Break-even with all 55 is about 560–650 requests against C4 and 1,500–2,500 against C5. |
| E20 | C-H1 and C-H3 as separate confirmations (E4) | The miss part of C-H3 follows from a miss of at most 0.02, because C4's miss cannot be negative. |
| E21 | "The network costs 7.5 more readings at tower E" (E8, outline) | True only for E8's network. With weak-signal training data, networks match the search there (E9: 12 readings, miss 0.0011). |
| E22 | "A 13-reading search works at every tower" (E8) | Depends on the grid start: four of six starts miss 2–5% at A and B (Review 4, S1). Three other 13-reading searches also work, with hindsight. |
| E23 | All replayed miss rates (every experiment) | Reading and truth come from the same recording. With 0.3–0.5 dB of independent reading noise, misses rise several-fold (Review 4, S2 and S7). |
| E24 | "Borrowed K is unsafe" as a general statement (Claim 1, Review 4 S8) | With 0.2 dB reading noise it fails the pre-set rule: unsafe at tower E only (E10). Say "failed at one of three towers". |

## What still stands

- Borrowed calibration has **no per-site control**. On development towers it was unsafe for lookup B and transfer B; on the held-out site it was valid. Its direction is not predictable.
- Local calibration is **marginally valid**, but the **per-site** spread at 9 sweeps is large. This is known theory, confirmed on data.
- The G2-c **city-shift** finding: borrowing for a per-site guarantee broke when new cities differed from source cities. This is SIMULATED and robust to E9.
- The G2 certificates and proofs are correct as stated within their assumptions.

## Corrected numbers (E0, 2026-12-22, MEASURED dev, [BM/E0/REPORT.md](../history/BM/E0/REPORT.md))

- **E4:** tower E local miss is 0.090 (two-level CI [0.081, 0.099]), not 0.113.
- **E6:** cross-fitted transfer borrowed miss is 0.058 / 0.148 / 0.082 (A / B / E). It was 0.115 / 0.239 / 0.129 in-sample. It still misses α in both directions, so K2 does not trigger.
- **E7:** with lookup and local conformal, tower E misses 0.152 in the 3–6 dB bin and 0.179 in the ≥ 6 dB bin; tower B misses 0.123 in the ≥ 6 dB bin.
- **New:** under drive-order splits, tower B with the transfer ranker misses 0.145. This is an order-dependent shift, since there are no timestamps.
- **E25 (2026-12-23), E11:** the ceiling sqrt(R2) was credited only to Bayes-error work from soft labels. It is a loose form of the Cover-Hart (1967) nearest-neighbour bound. Numbers unchanged; the claim to novelty is limited to the measurement and the set-size use.
- **E26 (2026-12-23), E16:** "same model" was too strong. Named-beam and power-aware lists use the same type of model and rule, but neighbour settings were tuned separately for each goal. Numbers unchanged.
- **E27 (2026-12-23), G4 to G6 and the first run of G8:** the model-free search was chosen among several on the 19 calibration sweeps without the conformal correction, and lists longer than 43 reads were replaced by it on the same sweeps. The 10% guarantee does not cover these steps; true misses can be about 11 to 12%. Old numbers are kept as reported. Corrected runs: `Paper2/G8/fixed_*.txt`. The order of the methods is the same on the towers rerun (G4 gate towers and New York; the dev cities of G5 and G6 were not rerun).

**E28 (2026-12-23), G8 fixed.py and downstream G9/G10.** The earlier assurance about conformal code does not extend to the infinite cutoff clipped to 64 coarse starts. A terminal action may still miss. Free fallback is hardcoded to zero in the summary. [Reproduced counterexample](../history/review/check.txt), [G9 cost sensitivity](../history/Week14/REPORT.md). Retain historical numbers as empirical only. No G10 inference from G9.

**E28 follow-up, 2026-12-23.** [Week15](../history/Week15/REPORT.md) supersedes fixed.py efficiency and validity wording for GPS3 Pokhara and audited G8/G9 scenes. Archived code retains historical behavior; use [safe search](../history/Week16/search.py) for new work. Week17 addresses E17 fixed-fit intervals via a separate refit sensitivity and does not replace the historical estimand.

**E28 confirmed, 2026-12-24.** An independent recount in `Paper2/G11` gives the same extra cost (20.78 readings in Biratnagar, 5.88 in Pokhara). Verdicts: G9 savings marks no longer met (8.4% and 29.1%), G10 marks still met (18.4% and 41.4%). The G9 and G10 reports had been written without noticing E28; both now carry a correction.

**E29 (2026-12-24), G12:** the win of the kernel at site A rested on a rival with a poor search grid, picked by tuning on two sites. With a better grid the rival needs the same 6.3 readings. Outcome by protocol unchanged, meaning withdrawn for site A. See `Paper2/G13/REPORT.md`.

**E30 (2026-12-24), G12 to G19 and journal draft 1:** Site B was used with the 6-sample (6.5 m) position lag of scenario 3 that P0 had found on 2026-12-19. Draft 1 presented 29.2% misses at B as the site changing over time; about 70% of the excess over the target is this fault (`Paper2/G21`). Lookup's missing gain at B (12.2 against 11.4 readings) also comes from it (10.1 against 11.3 without the lag). The old numbers stand as results on the data as recorded. Corrected numbers: `Paper2/G22/REPORT.md`.


**E31 (2026-12-26), G28 SIMULATED.** One exhaustive noisy scan is not a safe terminal selection. The G28 noiseless order argument does not extend to noisy argmax. Previously reported unmatched noisy comparisons do not establish reliability. [Week20](../history/Week20/REPORT.md) pairs prefix observations, charges independent terminal repetitions, and preserves actual legacy errors for diagnosis. The 48% figure used an older baseline. The initial positive-noise efficiency result fails with the prespecified correction.

**E32 (2026-12-26), measured journal.** [Alternative draft](../paper/journal/revision/README.md) separates retrospective alignment, recorded and noisy loss, empirical target crossings, overlapping drive fits, acquisition and feedback costs. The former tolerance of two standard errors is a historical screen only. The old abstract and submission materials must not be used as a statement of the revised evidence.

**E33 (2026-12-27), G31 and STRESS_G30, SIMULATED.** "Best rival" there means the best rival we had built (BeamCount). The numbers stand, but a published Bayesian search with the same help ([G35](../Paper2/G35/REPORT.md)) needs fewer readings than the network in the main setting (33.9 against 37.3 in Nepal at 1 dB, 4 per round, calibrated fallback). The 37% and 45% savings may be quoted only as savings against BeamCount.

**E34 (2026-12-27), G33 to G36, MEASURED.** Scenario 3 (site B) was loaded without the 6-sample lag repair of G22 (see E30), which also changed the pointing slope at the other sites. Repaired in [G37](../Paper2/G37/REPORT.md): the conclusions stay, the numbers change (network 5.7 to 5.2 readings, list 7.8 to 7.1, GP-UCB 7.3 to 6.9; worst copied threshold of the network 28.4% to 19.5%). Use only the G37 values. Also: G35 named 2512.00036 as the source of the GP-UCB rival. That paper uses expected improvement, one reading at a time, from scratch at each place. The rival follows GP-UCB (0912.3995) with batches (1206.6402).

**E35 (2026-12-28), search for a fresh site, MEASURED.** The data register, the log and D99 said that scenario 41 stands 187 m from the nearest used tower. That used the position printed on the DeepSense page. The recorded car positions are 697 m or more from it and lie on the street of sites 1/2, 5 and 8/9 ([G42](../Paper2/G42/AUDIT_REPORT.md)). Scenario 41 is not a new place.

**E36 (2026-12-29), unseen-city paper, G33 to G44, MEASURED part.** One of the 24 simulated training cities is Tempe, the city of most measured sites. Its three simulated towers stand 0.49 to 0.68 km from College Ave (site C) and 1.1 to 1.4 km from sites F and H. The draft and reports spoke of training in other cities and did not say so. The measured numbers stand as numbers, but they test new towers, not an unseen city. The simulated tests in Nepal and the development cities are not affected. Networks without Tempe are trained in [G45](../Paper2/G45/PROTOCOL.md).

**E37 (2026-12-29), G33 to G37 and the unseen-city paper, MEASURED.** The "best list" was charged one feedback round. Its 7.1 readings include a climb from the strongest beam to the local peak, which depends on the first readings and needs further rounds: 3.3 rounds in total on average ([G46](../Paper2/G46/summary.txt), readings and misses equal to the stored G37 values). Every statement that the list becomes cheaper above a certain round cost (6.4 readings in G37, 4.8 in G36, about one in G34) is wrong and must not be used. Replacement: the network with 4 beams per round needs fewer readings and fewer rounds than this list. The same list without the climb truly needs one round, but 11.0 readings (7.8% misses); it is cheaper on average only if a round costs more than about 19 readings (5 to 36 by site). Its settings were not tuned again without the climb. The savings in readings (27%, 22% at equal misses) are unchanged. Found by the reviewers of draft 3.

**E38 (2026-12-29), unseen-city paper, wording.** Draft 2 said the target failed in recorded order at four of six sites. Four is the count against the looser limit of 12%; against the 10% target it is five of six, and four with renewed sweeps. Draft 2 also said Ghatak (2307.05023) stops at a set confidence; that paper uses a fixed budget. Site 6 is two towers, each with its own sweeps, which was not stated.

**E39 (2026-12-29), G55 to G57, recorded order, MEASURED.** `../G22/lag.py` and `../G37/g37.py` each repair the time shift of scenario 3. Scripts that loaded both repaired it twice, so Site 2 had 2,731 instead of 3,042 users. Affected: recorded-order results of Site 2 in G55 (Amendment 2), G56 and G57, and the recorded-order columns of the new table in draft 6. Mixed-drive results, G44 and G48 are not affected. Two marks changed: trees with common length and the network of G57 now keep 12% at 5 of 6 sites, was 4. Old outputs: `Paper2/G57/lag_twice/`. Both scripts now check the number of users.

**E40 (2026-12-29), G56, rounded reports, MEASURED.** The first version gave near ties the same value, so the network could not tell which beam was strongest and needed about 50 readings. A 5G report names it. Repeated with the strongest beam named: 5.57 readings. Never published. Old output: `Paper2/G56/rounded_unnamed.txt`.

**E41 (2026-12-29), wrong conclusion, MEASURED.** G32, G34, G37, G38 and drafts 1 to 9 concluded that the stopping threshold cannot be copied from simulation and that local calibration is needed. Their numbers stand, but they tested only the 10% level. Copied at 5 or 2% the threshold holds for the network on mixed drives, and in recorded order it misses less than 19 local users ([G61](../Paper2/G61/REPORT.md)). Not tested in the Nepal cities.

**E42 (2026-12-30), direction input at College Ave (Site 6), MEASURED.** Beam numbers run the other way there (own slope +0.55 and +0.66, slope used -0.64). All searches with a direction input, at least G33 to G61, were told mirrored directions at Site 6. The reported numbers are what the method did as defined, and rivals had the same input; readings there are probably too high. Not rerun, because the site is used. Found in G62, where scenario 41 has the same property. The paper states it.

**E42, follow-up (2026-12-30).** Site 6 was replayed with the right direction in G63. Main-table changes: network 5.2 to 5.1 readings, GP-EI 6.3 to 6.2, best list 7.1 to 6.5; savings 18 to 17% and 27 to 21%; cost at 14 per round 22.5 against 22.7 becomes 22.4 against 21.0, so "no clear difference" to the tuned list was wrong.

**E43 (2026-12-30), draft 11, false timing.** Appendix C said the mirrored direction at Site 6 was noticed only after the frozen test. It was noticed before the test on the same day, and the protocol of G62 names it. Draft 12 says so. Found by a reviewer.

**E44 (2026-12-31), draft 13, averaging rounded percentages.** Renewed GP-EI in the main table averaged site misses already rounded to one decimal place. The full-precision mean is 9.65569%, printed as 9.7% in draft 14 instead of 9.6%. The site count and decisions are unchanged.

**E42, second follow-up (2026-12-31).** G64 repairs the remaining standard measured comparisons for both Site 6 towers. The one-beam advantage over BeamCount falls from 5.0% to 2.3%, and mean later-drive misses with thresholds pooled from other measured towers rise from 17.4% to 18.6%. The renewed chosen network first costs less than unrenewed GP-EI at 13 requests per drive. The adaptive-level column and the 56/224 cost example retain their original orientation and carry explicit labels.
