# Audit: problem formulation and approach ("are we doing the wrong thing?")

Auditor role: senior reviewer (ICML / IEEE TWC standard). Date 2026-12-22. Read-only audit.
Read: PROJECT.md, docs/STATUS_REPORT.md, docs/RESEARCH_PLAN.md, docs/PAPER2_PLAN.md, Week8/12/13 reports,
Paper2/G1/REPORT.md, Paper2/G2/REPORT.md, Paper2/G2/REPORT_G2c.md, docs/LITERATURE.md, P0/REPORT.md, Letter/L2_REPORT.md,
Week12/baselines.py. New numbers below are **MEASURED, development scenarios 1, 2, 3, 4, 7 only**, computed from
`Week1/data/Gathered_data_DEV/*_unit1_pwr_60ghz_*.npy` with scratch scripts outside the repo. No locked data was opened.

## Short answer

The statistics are mostly done carefully. The **problem being solved is not the one the field and the standard care about**,
and a top reviewer would see this in the first page:

1. A list of 26–40 of 64 beams at 10% miss is **dominated on both axes** by a 20-reading coarse-to-fine search with
   0–0.2% misses (our own Week 12). In 5G NR the coarse stage is the SSB sweep, which is broadcast anyway, so a user's extra
   cost for that search is only ~4 beams.
2. "Only a few full sweeps at a new site" is not what is scarce in a real network. The SSB sweep runs every 20 ms by default
   for every user. What is scarce: narrow-beam (CSI-RS) sweeps, user reports (at most 4 beams per report, quantised),
   and latency.
3. Much of the measured data is close to the noise floor. At site 7, 90% of samples have the best beam less than 3 dB above
   the floor. There, "within 1 dB of the best" mostly measures noise, not beam quality.
4. Borrowing across sites for a per-site guarantee assumes **sites are exchangeable**. Our own deployment-shift premise denies
   that, and G2-c failed for exactly this reason.

The parts that survive are strong and publishable when **re-posed in the standard 3GPP AI/ML beam-management frame**
(see the end of this file).

---

## APPROACH-01 (CRITICAL): the variable-length list is dominated by a trivial hierarchical search

- **Evidence (MEASURED, dev):**
  - Week12/REPORT.md, coarse search (`coarse4`): 20 readings per request, 0.1 / 0.2 / 0.0% misses.
  - Our conformal lists in the same report: 29.5 / 37.7 / 27.0 readings at 7.9–11.1% misses.
  - Week 13: the calibrated search does not beat source-tuned model-free search in 0 of 3 groups.
  - Week8/REPORT.md:20,32 (the "confirmed" headline): 26.4 vs 34.9 beams at 8.8% misses. That is still more readings
    than `coarse4`, with about 40× more misses.
  - Week8/REPORT.md:39 claims "72–75% fewer beam readings per request than a full sweep". Exhaustive search is a strawman
    baseline. No reviewer accepts it after hierarchical codebooks (802.11ad SLS→BRP; NR P1→P2→P3).
- **Recomputed now:**
  - `coarse4` misses: 0.2 / 0.0 / 0.3 / 0.0 / 0.0% (scenarios 1 / 2 / 3 / 4 / 7, raw).
  - Floor-subtracted: 0.5 / 0.1 / 0.5 / 0.3 / 0.1%.
  - So the dominance does not depend on the noise-floor convention.
- **Why it is structural, not a tuning issue:**
  - A list is non-adaptive: it never uses the powers it has already measured.
  - Any two-stage search uses them.
  - In NR, the coarse stage (P1 SSB sweep) is a common broadcast, already paid for every user. A user's marginal cost is
    only the P2 refinement, about 4 CSI-RS beams here.
- **Affects:**
  - Week 5–8 claims ("lists save beams", "26.4 vs 34.9");
  - L2 / letter wording;
  - every G2 list-length comparison (31–47 beams, G2 REPORT table; G2-c 39–44 beams).
  - The fact that list length differs between methods by 1–8 beams has no practical meaning when a 20-reading search with
    ~0% misses exists.
- **Fix:**
  - Drop "list length" as the efficiency metric.
  - Report beam-training overhead (readings, or time in OFDM symbols) for adaptive procedures.
  - Always include the NR-style hierarchical baseline: SSB-wide coarse stage, then CSI-RS refinement.
  - Remove or rewrite Week8 line 39.

## APPROACH-02 (CRITICAL): the "few full sweeps at a new site" budget does not match how networks work

- **Standard practice:**
  - **P1 sweep:** in FR2, NR sweeps up to 64 SSB beams per burst. The default period is 20 ms. Every user sees it and
    reports its best beams.
  - **P2:** CSI-RS beams refine within the chosen sector.
  - **P3:** the user refines its own receive beam.
  - **Reports:** a beam report carries at most 4 beams (`nrofReportedRS` ≤ 4): absolute RSRP for the best beam and
    quantised differential RSRP for the others.
  - So at a new cell, coarse-level labels arrive by the thousand within minutes of switch-on.
  - What is really limited: (i) full *narrow-beam* sweeps (all of Set A on CSI-RS); (ii) report content (top-N only);
    (iii) latency and overhead per user.
- **Effect on our work:**
  - The project counts "n = 9 full 64-beam sweeps" as the scarce resource. This underpins:
    - the 6+9 budget split (Week 5);
    - Week 13's fallback problem ("one bad sweep in 9 makes the cutoff infinite");
    - the whole G2 product frontier (1−α−ε)^n/(K+1) ≤ δ, which matters only when n is about 5–15.
  - With 64 beams of the DeepSense width, the premise is hard to defend. At 256 narrow beams (DeepMIMO) it is more
    plausible, but there it should be stated as "few narrow-beam CSI-RS sweeps", not "few sweeps".
- **New fact (MEASURED, dev) that makes the realistic version interesting:**
  - The fraction of requests with **more than 4 beams within 1 dB** is 31 / 46 / 65 / 70 / 83% (scenarios 1 / 2 / 3 / 4 / 7).
  - A standard top-4 report therefore often does not reveal the full set of good beams.
  - So the calibration score (best rank of a good beam) can be bounded only from above, because reports are **censored**.
  - An upper bound keeps conformal validity (it is conservative). How much it costs is an open, standard-grounded question.
- **Fix:** model labels as what NR actually delivers:
  - periodic wide-beam (SSB) RSRP for all users;
  - censored top-N reports;
  - an occasional full narrow-beam probe at duty cycle p.
  - The scarce quantity becomes p (overhead), not n.

## APPROACH-03 (MAJOR): a large share of the measured labels is noise-floor dominated, so "1 dB miss" is not meaningful there

- **Evidence (MEASURED, dev):**
  - Method: floor = median per-sample weakest beam (as in P0/checks.py `floor_of`). Best-beam signal-to-floor ratio
    = (max − floor) / floor.

  | Scenario | median best-beam SNR | samples with SNR < 3 dB | beams within 1 dB, raw | beams within 1 dB, floor-subtracted |
  |---|---|---|---|---|
  | 1 | 7.9 dB | 12% | 4.8 | 3.4 |
  | 2 | 8.0 dB | 8% | 5.4 | 3.9 |
  | 3 | 2.8 dB | 53% | 5.9 | 3.8 |
  | 4 | 2.0 dB | 61% | 7.1 | 4.0 |
  | 7 | **−0.4 dB** | **90%** | **17.8** | 4.7 |

  - Max over all beams vs 10th-percentile beam: median 2.2 dB at site 7, 3.4–3.8 dB at sites 3 and 4.
  - The "17.8 good beams at site 7" quoted in Week 12/13 as the reason search is easy there is mostly a **noise artefact**.
- **Why P0 did not catch it:**
  - P0 §3 reports that validity "holds in all 6 variants" (raw vs floor-subtracted).
  - But split-conformal validity holds **by construction for any label definition**, so that check cannot fail.
  - It does not test whether the task is meaningful. It also does not test whether list lengths and readings comparisons are
    robust. Those are what change: at site 7 the good-beam count drops 4×.
- **Affects:**
  - Group E (site 7) results everywhere. Example: Week 13 exploratory "−27% readings at site 7", the only group where the
    calibrated search wins.
  - Group B results (sites 3 and 4, over half of samples within 3 dB of floor).
  - The miss rates quoted for these groups mix in outage-like samples where any beam gives near-zero rate.
- **Fix:**
  - Report an SNR-conditioned analysis: exclude samples, or treat them as outage, below an SNR threshold (e.g. 5 dB).
  - Use floor-subtracted powers for the readings and length comparisons, not only for validity.
  - State the SNR distribution of each site in the data section.

## APPROACH-04 (MAJOR): objective is a binary 1 dB miss; reviewers expect overhead vs achieved SNR/rate

- **What the standard uses:**
  - The 1 dB rule is aligned with 3GPP, which is good. Rel-18/19 AI/ML beam management (TR 38.843; RAN4 KPI-1) uses
    "best RSRP among top-K predicted ≥ genie best − x dB".
  - But 3GPP evaluates it for **x = 1, 2, 3 dB and K = 1…5**.
  - It reports it **together with**:
    - the average L1-RSRP difference to the genie beam;
    - the measurement/reporting **overhead reduction** (|Set B| vs |Set A|).
  - The beam-alignment literature (802.11ad/ay, NR) judges methods by **effective spectral efficiency**:
    (1 − T_train / T_frame) · log2(1 + SNR).
- **Problem:**
  - Conformal control of P(miss) bounds nothing about miss *magnitude*. A miss can be 1.1 dB or 20 dB.
  - The project title says "power-aware", but the controlled loss is binary.
  - Lists of K = 26–40 are far outside 3GPP's evaluated K ≤ 5. In 3GPP terms our lists amount to an overhead *increase*,
    since |Set B| + K > |Set A| / 2.
- **Fix:**
  - Use CRC on a bounded continuous loss, for example min(power loss in dB, L), or the tail P(loss > 3 dB).
  - Report effective rate vs overhead curves.
  - Present the 1 dB miss as KPI-1 at x = 1 with K small.

## APPROACH-05 (MAJOR): the per-site guarantee by borrowing needs site exchangeability, which the paper's own premise denies

- **Evidence:**
  - G2-c C1 FAIL (REPORT_G2c.md): fresh cities are harder (oracle list 36.5 vs 30.9). The target ranks above its sources
    more often than chance allows (0.776 vs 0.706).
  - V exceeds the bound in 17 of 27 cells.
  - Under an exchangeable leave-one-out design it holds.
  - So the method works exactly when there is no deployment shift. That is the paper's title condition, inverted.
- **Novelty of the theory:**
  - The frontier (1−α−ε)^n/(K+1) ≤ δ is the classical Vovk training-conditional term (1−α−ε)^n, multiplied by the 1/(K+1)
    chance that an exchangeable target ranks first among K+1 sites.
  - Sanity check: at α+ε = 0.2, δ = 0.1, local-only needs 0.8^n ≤ 0.1, so n ≥ 11, which matches G2's "11 sweeps".
  - A reviewer at ICML will see this as a direct combination. GHCP (Mallick et al. 2608.15500) and Lee–Barber–Willett
    already cover hierarchical few-sample groups.
- **Operator view:**
  - Per-cell KPIs are indeed what operators track, so a per-site guarantee is the right *kind* of target.
  - But "P(site miss > 20%) ≤ 10%" at a 1 dB miss is not an operational KPI.
  - Operators act on beam-failure / RLF rate and throughput, and they monitor continuously (3GPP model monitoring), rather
    than certify once at commissioning.
- **Fix:**
  - Either drop the borrowing step (local PAC from local data only, which is classical), or make shift explicit: a robust
    margin, or a site-similarity test.
  - The online, monitoring-style guarantee (D3 in RESEARCH_PLAN: probes at duty cycle p, ACI-style update, censored
    feedback) fits both operator practice and the shift premise better than a one-shot certificate.

## APPROACH-06 (MAJOR): the input (GPS position at the gNB) is not what standard beam management uses, and Set-B input is the stronger, standard baseline

- **What the standard uses:**
  - BM-Case1 (TR 38.843) predicts Set A (narrow beams) from **measured RSRPs of a subset Set B** (e.g. wide SSB beams, or every
    4th beam).
  - BM-Case2 predicts from past measurements.
  - Position is at most auxiliary. A UE's GPS fix is not part of NR beam reporting.
- **Our own data agree:**
  - Week 12 exploratory (Week12/exploratory_coarse_cp.py: calibrate how many of the 16 coarse beams to measure, then refine
    ±2) gives 13–17 readings at 1.7–3.8% misses, the only efficiency win on measured data.
  - Recomputed: the best of every 4th beam is alone within 1 dB of the best in 84–98% of requests (scenarios 1–7:
    miss 16.2 / 5.4 / 6.4 / 4.8 / 2.5%).
  - Weeks 2–3 and G1 show position and map models transfer poorly (7–40° error). RSRP-of-Set-B features are largely
    site-invariant (beam-pattern physics), so this input sidesteps the transfer failure.
- **Fix:** make Set-B measurements the primary input, with position optional, and the GPS-only ranker an ablation.

---

## Proposed reformulation (most likely to be publishable at TWC/JSAC, with an ICML-style theory core possible)

**Title idea:** *Distribution-free reliability for AI/ML beam management at a new cell: calibrating Set-B→Set-A prediction
with censored reports.*

1. **Setting (3GPP BM-Case1, spatial):**
   - Measure Set B: wide SSB beams, or a sub-sampled codebook (already broadcast).
   - A model predicts a top-K set of Set A narrow beams to probe with CSI-RS.
   - K(x) is calibrated by conformal risk control on the RAN4 KPI-1 loss (best probed within x dB of genie), and on a
     bounded RSRP-loss version.
2. **What is scarce (realistic):**
   - Labels come from (a) censored top-N user reports (N ≤ 4), free and plentiful;
   - and (b) occasional full Set-A probes at duty cycle p, costly.
   - Questions:
     - Does calibration from censored reports stay valid? An upper-bound score is conservative.
     - What does censoring cost?
     - What probe rate p keeps the per-cell KPI under drift? This is online CRC with partial feedback; cite OCPQ
       2608.07139 and Ge et al. ICML 2025, and differentiate.
   - Most of this is new for beams and testable on our measured data. Censoring can be simulated exactly from full sweeps:
     31–83% of requests have more than 4 good beams, so censoring bites.
3. **Metrics:** KPI-1 at x = 1 / 2 / 3 dB; average RSRP loss; overhead (|Set B| + K, in symbols); effective spectral
   efficiency; per-cell KPI over time. Use an SNR-conditioned analysis and floor-subtracted powers.
4. **Baselines (all standard):**
   - exhaustive sweep;
   - NR P1→P2 hierarchical, fixed K;
   - `coarse4` / `coarse8`;
   - Set-B top-K with K tuned on source cells (the borrowed cutoff, which our data show fails: 12–22%);
   - SCAN-BEST-style weighted CRC;
   - GHCP;
   - Deng et al. 2611.07306 few-shot ICL conformal.
5. **Results we already own that transfer directly:**
   - borrowed calibration fails under site shift in both directions (L2, P0 intervals);
   - local calibration holds (Week 8 locked site);
   - calibrated coarse+refine saves 15–35% readings vs `coarse4` (Week 12 exploratory, needs pre-registration).
   - At 256 beams (DeepMIMO, SIMULATED) the headroom is larger (G0: model-free about 55 readings).
6. **Confirmation:** College Ave (one site), pre-registered, frozen code.

**What to stop:** list-length comparisons at 64 beams; the "few full sweeps" framing; borrowing-based per-site certificates
without a shift term; GPS-only rankers as the main model.

## Sources checked (standard practice)
- NR beam management P1/P2/P3, SSB sweep up to 64 beams in FR2: https://platform.commit.tu-berlin.de/en/book/mimo/chapter/ch22/section/s04
- 3GPP AI/ML BM KPIs (Top-K within x dB, Set A/Set B): https://arxiv.org/pdf/2404.15326 ; https://arxiv.org/pdf/2309.10575 ; RAN4 draft "Observations on simulation result for BM" (3gpp.org FTP)
- DeepSense challenge metrics (top-k / DBA; power loss advocated): https://arxiv.org/pdf/2209.07519 ; https://arxiv.org/pdf/2601.01033
- Training-conditional / PAC conformal (Vovk), Bian & Barber: https://arxiv.org/pdf/2411.11824 ; https://ar5iv.labs.arxiv.org/html/2205.03647
