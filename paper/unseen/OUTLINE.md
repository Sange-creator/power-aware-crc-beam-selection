# Outline: the unseen-city paper (version 2, 2026-12-27)

**Draft 1 of the paper: [main.pdf](main.pdf).**

The owner chose the **search method** as the story, not the neural network. Version 1 (network story) is in git history (commit 7a0c51c). Status words: **have** = committed result; **gap** = must be run, proved or read first. Every result is marked SIMULATED or MEASURED.

## 1. Message
> A beam search can be trained in simulated cities only and then used at a new site. How it searches carries over; when it stops does not. A threshold copied from simulation misses up to 28% at a measured site. Nineteen local users set the threshold again, so that misses average about 10%, and each user stops as soon as enough is known.

The searcher can be a neural network, a counted belief (BeamCount) or a Bayesian search from the literature (GP-UCB). The calibration is the same for both. The paper says when each is better.

**Title:** *Power-Aware Conformal Risk Control Under Deployment Shift* (the owner's). Suggested subtitle: *Simulation-Trained Beam Search with Local Stopping*.

**Venue:** by the rule set before G33: IEEE OJ-COMS, IEEE Access, ICC or Globecom. Not TWC, TCCN or ICML in this form.

**Separate from the OJ-COMS paper** (measured, position lookup, one length per site). It uses the same measured sites, so each paper must cite the other and state what is shared.

## 2. The method
1. **Train in simulation:** any search that picks the next beam from the readings so far and gives a miss chance after each round.
2. **At the new site:** 25 full sweeps as context, 19 users for calibration.
3. **Calibrate the whole search:** for each calibration user, the lowest score at which stopping would have been a miss. The threshold is the second smallest of 19.
4. **Per user:** search, stop below the threshold; otherwise full scan (without noise) or the calibrated fallback (with noise).

## 3. Claims

| # | Claim | Evidence | Weakest point | Status |
|---|---|---|---|---|
| C1 | The threshold does not carry over; 19 local users repair it | MEASURED [G37](../../Paper2/G37/REPORT.md): copied, worst site 13% to 32% depending on the search; local, at most 11.1%. SIMULATED [G32](../../Paper2/G32/REPORT.md): up to 18.5% against 10.4% | Exploratory, six used sites | have |
| C2 | Searches prepared only in simulation work at six measured sites. **Lead version (network, 4 beams per round, joint picks): 5.2 readings in 1.3 rounds, 27% below the best list [16, 37] and 18% below the best Bayesian search, GP-EI [14, 24], at 6 of 6 sites.** With 1 beam per round: network 3.9, BeamCount-64 4.1, GP-EI 5.5 | MEASURED [G37](../../Paper2/G37/REPORT.md), [G39](../../Paper2/G39/REPORT.md) | Used sites. The list is cheaper if a round costs more than about 6.4 readings (1.8 to 26 by site); with 1 beam per round 1.1 | have, limit in the abstract | **Correction E37: the list needs 3.3 rounds; its 6.4-reading limit is wrong, see ERRATA.**
| C3 | Stopping per user saves 20% to 36% against one length for all with the same search | MEASURED [G37](../../Paper2/G37/REPORT.md) | One length also misses less | have |
| C4 | With 256 narrow beams the network needs 16% to 21% fewer readings than GP-EI with 1 beam per round at 0 and 0.5 dB, and 10% fewer with 4 per round and joint picks at 0.5 dB (development). **No clear difference at 1 dB**; with independent picks it loses in Nepal | SIMULATED [G39](../../Paper2/G39/REPORT.md); the one-time test [G31](../../Paper2/G31/REPORT.md) compared only with BeamCount | Exploratory | have, reworded after G39 |
| C5 | With 64 beams and 1 beam per round the network brings no dependable gain over BeamCount-64 (5% [-6, 15]) | MEASURED [G37](../../Paper2/G37/REPORT.md) | | have, reported as a negative result |
| C7 | Varied training signals carry the search to real sites (41% more readings without them, only 10% more in simulation); the structure of the network does not matter at 64 beams | MEASURED [G38](../../Paper2/G38/REPORT.md) | One part at a time | have |
| C8 | The miss rate holds with 12 to 44 local sweeps; the lead over the best rival needs about 12 context sweeps | MEASURED [G40](../../Paper2/G40/REPORT.md) | Two of three marks failed; used sites | have, reported with the failed marks |
| C6 | A fallback that may fail, charged to the same 10%, removes most of the cost of noise | SIMULATED [STRESS_G30](../../Paper2/STRESS_G30/REPORT.md): 95 to 37 readings | Exploratory; labels need repeated scans, a cost that must be counted | have, repeat under protocol |

## 4. What is new, after reading
| Paper (depth) | What it already has | What it lacks for our question |
|---|---|---|
| Wafer inspection, Dekhovich et al., 2610.40421 (method section) | **Closest in structure:** learned choice of the next measurement and a conformal stopping rule per sample, calibrated along the policy's own path | 2,281 calibration samples; the authors say their final thresholds lose the exact finite-sample guarantee; no new site |
| BCEA, 2606.16667 (most of main text) | **States our principle:** calibrate the whole acquisition policy | Error among accepted answers; hundreds of cases |
| Learned Beam Refinement, 2612.12723 (helper, full HTML) | **Closest in beams:** learned next beam, stop per user pair from a corrected miss chance | "Calibrated" means a small trained network, no guarantee; same site; no reading noise; 445 pairs |
| Adaptive probing, 2603.24024 (helper, HTML) | Number of probes set per sweep, tested on DeepSense 43 after 42 and 44 | Number fixed before probing; temperature scaling only; no guarantee |
| ICPE, 2506.01876 (part) | Transformer that queries and stops in context | Not calibrated at the new site |
| Noisy twenty questions, 2601.16799 (helper, part) | Next beam from a belief, stop when the belief is sure | Needs a correct channel model; simulated |
| Chiu et al., 1812.07722 (helper, part) | Bayesian beam search with variable stopping | Needs a correct single-path model |
| SiGMA, 2611.20665 (helper, extracted summary) | **Trained in simulation, tested on measured DeepSense 3** | Twin of that same site; fixed scan; no guarantee |
| Digital-twin alignment, 2611.01107 (helper, part) | Beam subset per region from a twin | Fixed subset; simulated only |
| BeamCast, 2612.31604 (main text) | Unseen test cities | No stop per user, no guarantee |
| SCAN-BEST, 2503.13801; Deng et al., 2611.07306 | Conformal beam sets; 19 local samples | Set fixed before probing |
| Best-arm beam search, 2210.12625 (algorithm read), 2307.05023 (helper) | 2210.12625 stops at a set confidence; 2307.05023 has a fixed budget (E38) | Assumed reading model; no learning from other sites. Run as a rival in G35 |
| Bayesian optimisation over beams, 2512.00036 (read by a helper) | Expected improvement on measured indoor data, fixed budget | No prior from other sites, no calibrated stop. Its pick rule is our strongest rival, GP-EI (G39); its full procedure not run |

**We must not claim:** first conformal stopping, first learned beam search that stops per user, first simulation-to-measurement beam model, first unseen cities, a new conformal principle.

**We may claim, as far as we have read:** a beam search trained only in simulated cities, with its per-user stop calibrated by 19 users of the new site and an average miss guarantee, tested at several measured sites. Write "we are not aware of", not "first". The novelty is **modest**: a combination plus the evidence. The guarantee needs new users to be like the 19 calibration users.

**Why a guarantee on average?** With 19 users even zero failures leave 0.9^19 = 0.135 above 0.10, so a 90% confidence statement needs at least 22 users.

## 5. Sections
1. **Introduction.** What carries over and what does not (figure: misses per measured site, copied against local threshold).
2. **Related work.** Table above.
3. **Problem.** Beams, 1 dB target, readings and rounds, what a site must supply.
4. **Method.** The four steps; network and counted belief as two searchers.
5. **Guarantee.** Early error at most q/(n+1), fallback error in the same budget; what it does not promise.
6. **Measured sites.** C1, C2, C3, C5, with time cost beside readings.
7. **Unseen simulated cities.** C4, C6: when a network pays.
8. **Limits.** Rounds, used sites, labels under noise, cost of 44 local sweeps, average only.

## 6. Gaps, in this order
| # | Gap | How | Stop rule | Needs |
|---|---|---|---|---|
| 1 | **A published rival: done**, [G35](../../Paper2/G35/REPORT.md) | GP-UCB and 2PHT&S | C2 and C4 reworded | done |
| 1b | **Joint picks: done**, [G36](../../Paper2/G36/REPORT.md) | | Main mark failed (tie at 1 dB); clear gain on measured sites | done |
| 2 | **Ablations: done**, [G38](../../Paper2/G38/REPORT.md); three runs for every variant | | | |
| 2b | **Expected-improvement rival: done**, [G39](../../Paper2/G39/REPORT.md); **fewer local sweeps: done**, [G40](../../Paper2/G40/REPORT.md) | | | |
| 3 | Time model for both parts, including the 44 local sweeps | Stored traces | none | short |
| 4 | **Labels and context from noisy readings, cost counted: done**, [G41](../../Paper2/G41/REPORT.md) | Works at 0.5 dB; at 1 dB labels need 64 repeats | One mark failed, reported | done |
| 5 | **Theorem: written** in draft 1 | | | done |
| 6 | Reading: rest of SCAN-BEST and 1812.07722 (2512.00036 done) | | | short |
| 7 | Fresh confirmation, measured | None found. DeepSense scenario 41 failed the position audit: known street, 4 drives ([G42](../../Paper2/G42/AUDIT_REPORT.md), D100) | One run | **closed: stated as a limit in draft 2 (D101)** |
