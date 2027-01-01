# Project Status Report

**Power-Aware Conformal Risk Control Under Deployment Shift**

Date: 2026-12-22 (updates to 2026-12-28 below). Written for a new collaborator, in plain language. Every number below
comes from a `REPORT.md` in the experiment folder named next to it (for example `Week8/`,
`Letter/`, `Paper2/G1/`).

> **Update 2027-01-02 (draft 15, newest):** Codex's results G64 to G75 and draft 14 were checked again, G65 partly from the recordings with new code at two towers. No wrong number. Draft 15 adds three things draft 14 left out: at 0.5 dB the copied 2% network's lead over the fixed search falls from 30 to 7%, nothing was refitted for 0.5 dB, and the rule that chose 5% hid 15 of 180 simulated tasks above 10% (none at 2%). Still 14 pages plus 4. Not scored yet.

> **Update 2026-12-30 (draft 13):** Draft 13: new title "Simulation-Trained Neural Beam Search for 5G mmWave: Transfer to Measured Sites With a Strict Stopping Rule" (D125, owner approved). The journal version now has 14 pages, the OJ-COMS limit from 1 February 2027. Controls, fewer sweeps, recorded order by site, time and rate moved to a 4-page supplement. No result changed and no number was dropped. Not scored yet.

> **Update 2026-12-30 (draft 12):** Three fresh reviewers scored draft 11: 6 and 5.5 of 10 for OJ-COMS (major revision), 4 and 3.5 for TWC (reject), and 7.5 for reproducibility with no wrong number found. Draft 12 answers what needs no new data. Site 6 was replayed with the right beam direction (G63): the saving falls to 17% over GP-EI and 21% over the best list, and one-round lists are now clearly cheaper when a round costs 14 readings. The paper now says that the threshold worked only when strict and that no rule for the level is confirmed. Open: a new measured place. See [G63](../Paper2/G63/REPORT.md).

> **Update 2026-12-30 (frozen test):** One frozen test on DeepSense scenario 41, fresh recordings on a used street, 47 m from the tower of Site 1: with the threshold copied at 2% the network missed 3.9% with 6.8 readings and met the primary mark. The 5% level failed (11.8%), 19 local passes gave 12.0%. With the mirrored beam order corrected, a planned side check, 1.4% and 3.7%. A new place is still untested. See [G62](../Paper2/G62/REPORT.md).

> **Update 2026-12-29 (headline corrected):** fresh reviewers doubted our claim that the stopping threshold cannot be copied from simulation. We tested it and the claim was wrong. The search trained in simulation works at the six used sites, and so does its stopping threshold if it is set with a margin. Copied at 10% it misses 12.7% (worst site 19.5%). Copied at 5% it misses 5.0% on mixed drives and 9.5% in recorded order (worst 12.2%) with 5.6 readings; at 2%, 2.2% (worst 4.2%) with 8.0. The threshold from 19 local users misses 18.1% in recorded order. The margin has no guarantee and was found after looking: it needs fresh drives. No speed gain. See [G61](../Paper2/G61/REPORT.md) and [draft 10](../paper/unseen/main.pdf).

> **Update 2026-12-29 (paper cut to one message; its claim about the threshold is withdrawn):** [draft 9](../paper/unseen/main.pdf) says one thing. A beam search trained in simulated cities can be reused at a new site, but its stopping threshold cannot: copied, it misses more than 10% at four of six used sites, up to 19.5%. Local sweeps repair this only while traffic stays alike. A new one-round method was tried in simulation and failed, 21% more costly than boosted trees ([G60](../Paper2/G60/REPORT.md)). No speed gain is claimed. Still open: a fresh measured site.

> **Update 2026-12-29 (batch sizes):** the search network used to read four beams per round whatever a round costs. With batch sizes chosen in simulation it ties the best simple list when a feedback round costs as much as 14 readings (22.5 against 22.7) on six used sites. It did not pass its own test, which asked for a win at two of three sites. Over time it misses 10.9% of requests against 17.4% for the list. Most of that gap is Site 4, with four later drives; without it 8.9% against 9.7%. A fresh measured site is still needed. See [G57](../Paper2/G57/REPORT.md) and [G56](../Paper2/G56/REPORT.md).

> **Audit 2026-12-22:** a whole-project audit corrected several claims below (efficiency vs full sweep, "borrowed unsafe" on the held-out site, D4 bound, L2 "confirmed", G2 numbers provisional). See [ERRATA.md](ERRATA.md) and [Paper2/AUDIT/SYNTHESIS.md](../Paper2/AUDIT/SYNTHESIS.md).

> **Update 2026-12-23 (E11, newest lead):** the "best beam" label is itself unreliable. Two cars at the same spot get the same best beam only 18–41% of the time, so no position-only model can name it more than 42–64% of the time. Overlapping beams cause much of this: keeping 16 of the 64 beams raises the cap to 65–89% ([E12](../history/BM/E12/REPORT.md)). Today's commercial networks use wide beams, where the problem is much smaller ([E13](../history/BM/E13/REPORT.md)). This held in a frozen repeat on six more scenarios. Earlier method claims were withdrawn after E8–E10. See [E11](../history/BM/E11/REPORT.md).

> **Update 2026-12-23 (letter):** the letter is drafted (4 pages, [PDF](../paper/label/main.pdf)) as a study of limits. The original goal, a model for unseen cities, failed its first small test and is planned as the later journal paper.
>
> **Update 2026-12-23 (E16):** a list that must contain the exact best beam has a minimum length that no position-only model can beat. Accepting a beam within 1 dB gives lists below that minimum in 9 of 11 scenarios with 64 beams (4 of 11 with 16), for 0.1–0.45 dB. Our own new method failed its frozen test and was dropped. See [E16](../history/BM/E16/REPORT.md) and the [letter outline](../paper/label/OUTLINE.md).

> **Update 2026-12-23 (G4, main line again, simulated):** a new model for unseen cities needs 20.3 and 8.0 beam readings in San Francisco and Columbus, against 22.5 and 10.4 for the best untrained rule. It narrowly failed its gate (9.6% saving, 10% needed). See [G4](../Paper2/G4/REPORT.md) and the plain-language [full story](FULL_STORY.pdf).

> **Update 2026-12-25 (journal draft 3, newest):** the paper goes to IEEE OJ-COMS. The saving in beam readings is above zero at all six used sites, with 95% intervals, and learned rivals do not beat the simple lookup. The practical gain is smaller than the readings suggest: about 3% more link rate than a good fixed search at best, with more rounds of feedback. See [G27](../Paper2/G27/REPORT.md) and the [paper](../paper/journal/main.pdf).

> **Update 2026-12-27 (measured sites):** a version of the network for 64 beams, trained only in simulated cities, was run on the six measured sites, all used before. It needs 4.3 to 4.5 readings, the best rival (no neural network) 4.5, the best fixed list 7.8. So searching beam by beam helps on real data, but the network does not beat the simpler search there, and our main mark failed. See [G33](../Paper2/G33/REPORT.md).

> **Update 2026-12-28 (stronger rival, newest):** a second Bayesian search is our toughest rival so far. On the six measured sites, all used before, our network needs 5.2 readings, this rival 6.3 and the best list 7.1. In simulation the network is ahead with little noise and level at strong noise. Training with varied signals is what makes the network work on real streets; its special structure hardly matters. A site needs about 12 sweeps to describe it plus 9 or 19 to set the stop. When the station has only noisy readings to learn from, the miss target still holds; with strong noise it must repeat its calibration readings many times, and in simulation our lead over the toughest rival is then no longer clear. See [G38](../Paper2/G38/REPORT.md), [G39](../Paper2/G39/REPORT.md), [G40](../Paper2/G40/REPORT.md), [G41](../Paper2/G41/REPORT.md).

> **Update 2026-12-27 (first draft of the unseen-city paper):** the [draft](../paper/unseen/main.pdf) is written. While writing we found that the recent measured tests had used a recording with a known position fault. Repaired: the network needs 5.2 readings in 1.3 rounds, the Bayesian search 6.9, the best list 7.1. These replace the measured numbers in the updates below. See [G37](../Paper2/G37/REPORT.md).

> **Update 2026-12-27 (joint picks):** when the network chooses the four beams of a round together, it ties with the published Bayesian search at 1 dB noise in simulation (we needed a 10% lead, so this test failed). On the six measured sites, all used before, it needs 5.7 readings in 1.4 rounds, against 7.3 for the Bayesian search and 7.8 for the best fixed list. See [G36](../Paper2/G36/REPORT.md).

> **Update 2026-12-27 (published rivals):** a Bayesian search from the literature, given the same local help as ours, needs fewer readings than our network in the main simulated setting (1 dB noise, 4 beams per round). The 37% saving in the next update holds only against our own earlier rival. With one beam per round the network is still ahead. See [G35](../Paper2/G35/REPORT.md).

> **Update 2026-12-27 (unseen-city test passed, simulated):** the frozen network was tested once in four Nepal cities it had never seen. It needs 37% fewer beam readings than the best rival at 1 dB noise and 46% fewer at 0.5 dB (4 readings per round), with misses below 10% on average. It is still a simulation. See [G31](../Paper2/G31/REPORT.md).

> **Update 2026-12-26 (unseen-city model, newest, simulated):** a network that chooses each next beam from the readings so far, trained with reading noise, needs 32% to 54% fewer readings than the best rival at 1 dB noise (4 readings per round, three training runs) with misses near or below 10%. These are development cities; the one-time test on unseen cities is still to come. See [G30](../Paper2/G30/REPORT.md).

## 1. The problem in plain words

A 5G/6G millimetre-wave (mmWave) base station sends its signal as a narrow beam. Our real
data has **64 possible beam directions**. The tower must find a good beam for each car. Trying
all 64 (a **full sweep**) takes time, so we want to try only a few.

- A **model** looks at the car's position and ranks the 64 beams from most to least likely.
- The tower tries the top few beams: a **list**.
- A **miss** means no beam in the list is within **1 dB** of the strongest beam.
- We want misses at or below a target, **α = 10%**, and lists as short as possible.

**Why this is hard:** a model and a list length learned at one site can be wrong at a
**new site** (different buildings, antenna facing a different way). At a new site we can
afford only a few full sweeps: for example 15 to 25.

**Our tool:** *conformal risk control*. You take a few full sweeps at the new site
("calibration"), see how far down the model's ranking the first good beam was, and set the
list length from that. Simple maths then guarantees the miss rate stays at or below 10% on
average, without trusting the model to be right.

**Research questions:**

1. Does the 10% guarantee survive a move to a new site?
2. How short can the lists be?
3. With only a few sweeps, how many should improve the model and how many should calibrate the list?

## 2. Data

| Data | What it is | Real or simulated | Used for |
|---|---|---|---|
| DeepSense 6G scenarios 1–9 | Real cars driving past real 60 GHz towers in Arizona, 64 beams, GPS | **Real** | All main results |
| DeepSense 32–34 (College Ave, Tempe) | New real street | **Real** | One-shot confirmation E4 (done 2026-12-22; no longer unseen) |
| DeepMIMO v4 cities | Ray-traced 28 GHz towers in 8 US cities | **Simulated** | Breadth tests at 128/256 beams |
| Sionna + OpenStreetMap | Our own ray tracing of real streets, including Kathmandu | **Simulated** | Realism checks (failed, see section 4) |

**Sites, not scenarios.** Some scenarios share one tower: {1,2}, {3,4}, {8,9}. Each pair counts
as one site.

**How data is split:**

- We split by **whole drives (sequences)**, never by random rows. Random rows would leak:
  neighbouring points of one drive look almost the same.
- **Development sites** (used freely while building methods): groups A = {1,2}, B = {3,4},
  E = {7}.
- **Locked sites:** {8,9} and 5 were opened **once** for the final confirmation (Week 8) and must
  never be tuned on. Scenario 6 was opened once on 2026-12-24 as a fresh site (12 drives) and is now used as well.
- At each test site the budget is **6 sweeps to adapt the model + 9 (or 19) sweeps to
  calibrate the list**. Everything else at that site is test data.
- **Simulated cities** are frozen in a list before any results ([Paper2/G1/CITIES.md](../Paper2/G1/CITIES.md)):
  - 27 training cities;
  - 4 validation cities;
  - 10 test cities, including Pokhara, still locked.

## 3. How we work (and why reviewers should trust it)

- **Protocol first.** Before every experiment we write `PROTOCOL.md`: the hypothesis, the
  method, the pass/fail rule. We commit it to git *before* running. If we find something after
  looking at results, we call it *exploratory*.
- **Kill rules.** Big plans have go/no-go gates written in advance. When a gate fails, we stop,
  even if we hoped otherwise (sections 4.6 and 4.7).
- **Failures are kept.** Old numbers are never overwritten silently.
- **Records:**
  - [LOG.md](LOG.md): every run.
  - [DECISIONS.md](DECISIONS.md): decisions D1–D31 with reasons.
  - [DATA.md](DATA.md): every dataset and its licence.
  - [LITERATURE.md](LITERATURE.md): related work.

## 4. What has happened so far (in order)

### 4.1 Weeks 1–3: can a model trained elsewhere help? (Mostly no)

- **Week 1:** spread the few sweeps along the route; bunching them in one place is worse.
  We also found raw GPS was misleading; calibrated GPS must be used.
- **Weeks 2–3:** a model trained at other sites did **not** clearly beat a simple *local lookup*
  (use the nearest measured sweep). One hint: at only 3 sweeps, fine-tuning helped by 0.4–0.6 dB.
  We saw it after the fact, so it is labelled exploratory.

**Lesson:** GPS position alone cannot tell a model where the buildings are at a new site.

### 4.2 Weeks 4–7: the core method, variable-length lists with a guarantee

- **Week 5** (pre-registered), budget of 15 sweeps:
  - Local calibration keeps misses ≤ 10%.
  - A cutoff borrowed from other sites misses up to **26%**.
  - Power-aware scoring saves 13–18 beams.
  - The best split is 6 sweeps for the model + 9 for calibration.
  - Lists are still long: 30–40 of 64 beams.
- **Week 6:** *difficulty-aware* lists are 3–7 beams shorter at two of three site groups, with
  the guarantee intact.
- **Week 7:** a "smart reweighting" of borrowed calibration (SCAN-BEST style) still misses 12–20%.

### 4.3 Week 8: one-shot confirmation on a locked real site (passed)

The method was frozen first, then run once on locked site {8,9}:

- **8.8% misses** (target 10%);
- lists **26.4 vs 34.9 beams** compared with the plain method.

This is our strongest real result. It is one site, so we need a second unseen site
(College Ave).

### 4.4 Weeks 10–13: honest limits

- **Week 10:** the claim "better on hard requests" did **not** hold on new groups, so we
  dropped it. We now claim only *validity + shorter lists*.
- **Week 11:** guaranteeing each distance group separately works but costs about 40-beam
  lists. This is a stated trade-off.
- **Week 12:** a simple model-free **coarse-to-fine search** finds a good beam in about 20 readings
  with almost no misses. That beats every list on readings.
- **Week 13:** a calibrated search keeps the guarantee but does not save readings over
  model-free search. Per the pre-set rule, the paper moved to a short letter (decision D22).

### 4.5 P0 audit and Letter L1–L2 (passed)

**P0** checked our claims before any new theory:

- Results are robust to the 1 dB threshold and to the noise floor.
- Scenario 3 has about 6.5 m GPS lag (we test with and without a fix).
- A recent method, GHCP (Mallick et al.), covers part of our planned theory, so it became a
  baseline.

**L2** tested six pre-registered letter claims on the development towers. **All six were
confirmed,** in both the main run and the GPS-lag-fixed run:

- **Borrowed calibration fails in both directions.** It is unsafe (up to 23.9% misses) or
  wasteful (4.3% misses with needlessly long lists).
- **Reweighting** still reaches 19.4% misses.
- **GHCP** with only 2 source towers returns all 64 beams 100% of the time. It needs about 10
  towers to work.
- **Local calibration** holds the 10% target on average. With only 9 calibration sweeps it
  varies a lot from split to split (spread of about 11%), and we report that honestly.

### 4.6 Paper 2, gate G0: is a big simulated multi-city paper worth it? (Passed, with a twist)

**Plan** (approved, decision D25): train a map-aware model on many simulated cities at 128/256
beams, deploy it to an unseen city (Pokhara), add a lower-bound theorem ("D4"), and use the
real data as anchor.

- **Headroom (PASS).** At 256 beams, model-free search needs about 55 readings. A good model
  could need only 3–4. So there is room to win.
- **Theory D4 / D4′ (kill rule FAILED twice).** The bound is mathematically valid but 3–8 times
  looser than reality. Per the pre-set rule, theory becomes a supporting
  "characterisation" section, not the headline. Target venue: IEEE TCCN (decision D29).
- **New method candidate:** *guided adaptive search*. Probe a few beams in the model's order,
  then climb towards stronger power.

### 4.7 Paper 2, gate G1-a: can a map model aim well in an unseen city? (NO-GO)

We trained a map-aware neural network (building map + position, 3.9 M parameters, on the
laptop GPU) on 6 simulated cities. We tested it on 2 held-out cities (Columbus, San Francisco).

| City | Model-free search (readings / misses) | Map model + guided search | Saving | Needed |
|---|---|---|---|---|
| Columbus | 31.5 / 8.2% | 24.4 / 10.0% | 23% | 30% |
| San Francisco | 39.5 / 10.8% | 37.5 / 12.0% | 5% | 30% |

**Why it failed:**

- The model misses the best direction by 7–40° (median); about 2–5° is needed.
- A simple local lookup using 19 local sweeps saved 51% at Columbus. That beat the city model.
- Picking settings on the same 19 sweeps used for calibration nudged misses above 10%. Fix
  for any future method: use separate sweeps (9 + 10).

Per the pre-set rule, **scaling to 40–80 cities was stopped** (decision D31).

### 4.8 G2 (2026-12-21/22): per-site guarantees from K towers + n local sweeps

The user chose the strongest-paper path (decision D32). Four scoping agents checked the literature, the reviewer view, the data and the method:

- **A very close new paper exists.** Shafiei et al., arXiv 2612.30613 (18 Dec 2026), uses the same 1 dB rank score and a per-site guarantee, but at one simulated tower with no new-site test. Our novelty must be the **multi-site** question.

**G2-a** (protocol committed first; 24 SIMULATED towers; development evidence) tested a new rule, SC-PAC, that borrows from other towers to give a **per-site** guarantee:

- **Valid:** per-site violation 0.058–0.068 (target 0.1).
- **Not shorter** than plain local calibration at 9 sweeps. So, by the pre-set rule, **no efficiency claim**.
- **The main new finding is theory (proved):** a per-site guarantee needs roughly (1 − α − ε)^n / (K + 1) ≤ δ, a *product* of local sweeps and source towers. For example, 1 source tower plus 9 local sweeps is already enough. The novelty still has to be checked against the literature.
- **College Ave audit (blind):** intact, 64 sequences, at least 539 m from every earlier tower, so it is **independent**. Treat it as one site.

Details: [Paper2/G2/REPORT.md](../Paper2/G2/REPORT.md).

### 4.9 Audit and the new formulation, experiments E0–E5 (2026-12-22)

A 17-agent audit found that **coarse search (every 4th beam, then neighbours: 20 readings, about 0% misses) beats every beam list we had**. It also corrected several numbers ([ERRATA.md](ERRATA.md)). We adopted a new formulation that matches 3GPP's beam-prediction study (BM-Case1):

1. Read a fixed subset of beams (every 8th).
2. A small network ranks the rest.
3. Read the top K, with K set by conformal calibration.

Each experiment had its rules committed before code. An independent agent then reproduced the numbers.

- **E0, corrected re-analysis:** borrowing calibration from other towers still gives no per-site control (13.7–14.8% misses at one tower, 4.8–5.8% at others). Local calibration hides higher misses on clear-signal samples.
- **E1, the new method:**
  - About 15 readings at 1–2% misses.
  - At the same 16 readings it finds a good beam 98–99% of the time, against 90–94% for coarse search.
  - It does not beat the 20-reading coarse search on misses.
- **E2, calibration from phone reports (top-N beams):** stays safe. The pre-registered setting was too coarse (our design error) and failed the cost tests. So the saving holds **once a cell is calibrated**.
- **E3, rebuilt simulation, 51 towers:** confirms E1, with model ranking beating coarse search at 50/51 towers. But the towers no longer differ much, so the simulated "sites differ" claim is dropped (kill rule K5). The simulation is still too clean.
- **E4, one-shot College Ave confirmation (done, unseen real site):**
  - The 2% miss target held: 1.6% and 0.7% at the two towers. **Confirmed.**
  - At 16 readings our ranking missed 0.9% and 0.2%, against 2.2% and 1.3% for coarse search. **Confirmed.**
  - It used 15–16 readings instead of 20, with slightly more misses. The rule passed, but the statistics fall just short (p = 0.0505).
  - Calibrating from phone reports cost too much. **Failed**, as we predicted.
  - Two results narrow our claims: borrowed calibration worked at this site, and a fixed list of 8 did better than our calibrated list.
- **E5, calibration per signal-strength bin:** keeps each bin within the target, but costs 9–19 extra readings with 19 sweeps. It does not fix tower E's near-floor misses.

- **E6–E7 (questions from mock reviewers):**
  - Borrowed or pooled calibration under-protects tower E (5.4% and 2.9% misses vs the 2% target).
  - The guarantee holds on average over calibration draws, not on every draw: 5–12% of draws exceed 4% misses.
  - The readings saving needs an oversampled codebook and full-sweep calibration. With realistic report noise, lists grow to 40–57 beams.
- **Paper draft:** [paper/bm/DRAFT.md](../paper/bm/DRAFT.md), with two mock reviews (4/10, then 5/10, both major revision). Their biggest ask, running E4, is now done.

- **Review 3 (strict review with new tests): the draft is not ready to submit.**
  - Simple searches we had never tried need 17 readings with almost no misses, so most of our saving disappears.
  - At College Ave, reading every 4th beam does as well as our network at 16 readings.
  - Tuning the network on 6 local sweeps makes it worse. Without tuning it needs only 11–12 readings at towers A and B: our best lead, not yet confirmed.
  - Full review: [BM/REVIEW3/REVIEW.md](../history/BM/REVIEW3/REVIEW.md).
- **E8 (2026-12-23), untuned network against the best of 925 simple searches: failed at all three towers.**
  - With a calibrated list it saved 1.0 and 1.8 beam readings at towers A and B (2 were needed) and used 7.5 more at tower E. With a fixed list it saves about 3 at A and B, and still loses at E.
  - A 13-reading search with a classical curve-fitting trick misses 1.0%, 0.2% and 0.1%, with no training or calibration.
  - By the rule set in advance, the next step is an honest paper on this negative result.

What may and may not be claimed: [BM/CLAIMS.md](../history/BM/CLAIMS.md).

## 5. Is it good enough? Honest assessment

| Aspect | Good enough? | Comment |
|---|---|---|
| Real-data finding (local calibration safe, borrowing unsafe) | **Yes** | Confirmed on dev towers and one locked site, many baselines |
| Number of independent real test sites | **Not yet** | Two: {8,9} (older method) and College Ave (current method). Both are DeepSense |
| Method novelty | **Medium** | Conformal lists are known; the new parts are the shift study, budget split and baselines |
| Theory | **Supporting only** | Valid bound but loose; not a headline |
| Big map model | **No** | Failed its gate |
| Simulation realism | **Not claimed** | Gates 0 and 0b failed; simulation is labelled breadth only |
| Per-site method (G2-a) | **Valid, not more efficient** | Theory (product frontier) is the stronger part |
| BM-Case1 method (E1–E5) | **Promising** | **In doubt after Review 3.** Stronger simple searches remove most of the gain |
| Paper text | **Draft** | `paper/bm/DRAFT.md`; figures, citations and LaTeX still to do |

## 6. Hardware and run time

- Everything so far ran on **one Apple M1 laptop (8 GB RAM)**.
- Real-data experiments run on the CPU in seconds to minutes.
- The map model trained on the M1 GPU: about 7.5 minutes for the whole G1-a check.
- No cluster is needed for the current directions. A large map model (not recommended now)
  would need a proper GPU (24 GB or more).

## 7. What to do next

000000. **Newest (2026-12-24, second draft of the journal paper):** we found that most of the failure over time at site B came from a fault in one recording (positions 6.5 m out of step with the beams), which our own audit had shown earlier. With it removed, position plus 44 local measurements needs 11 to 37% fewer beam readings than the best search without position at all six real sites. Without new measurements the 10% target is still missed at two of six sites; one new measurement per car keeps it at five. **Then we opened the last unread real site, scenario 6, once, with rules fixed before: 47% fewer readings than the best search without position, 3.1% misses. Both marks were met** ([report](../Paper2/G26/REPORT.md)). It has only 12 drives, so it does not show how long the measurements stay useful. Next: the owner fills in the [submission checklist](../paper/journal/submission/CHECKLIST.md) ([draft](../paper/journal/README.md)).
00000. **Before that (first draft, corrected by the entry above):** on six real sites, car position plus 44 local measurements needs 17 to 41% fewer beam readings than the best search without position at five sites, and none fewer at one. The local measurements go stale: tested in time order, misses rose to 29% at one site; one new measurement per car brought them back to 10.5%. With a loose 3 dB tolerance the advantage holds at only three sites. All sites were used before ([draft](../paper/journal/README.md)). Next: the owner decides on one test at the unread site, scenario 6.
0000. **Before that (2026-12-24, copied settings):** a search length copied from other sites kept the 10% target at five of six real sites, but missed 27% at the sixth. We had fixed in advance that two failures were needed, so "copied settings fail" is no longer a main claim and the title must change ([report](../Paper2/G14/REPORT.md)). Next: stronger rivals that also use local sweeps.
000. **Before that (2026-12-24, six real sites):** the kernel method is not reliably better than simpler position methods. But using position and a few local sweeps with our safety rule needs fewer beam readings than searching without them at all six sites, with misses below 9%. A fixed search borrowed from other sites missed 23% at one site ([report](../Paper2/G13/REPORT.md)). The [journal paper is outlined](../paper/journal/OUTLINE.md). 
00. **Before that (site A was later corrected, see the report above):** the kernel method needs fewer beam readings than the best rival at two of three real development sites (32% and 15% fewer) and about the same at the third (7% fewer), with 5 to 8% misses ([report](../Paper2/G12/REPORT.md)). Next: the same frozen settings on three more real sites.
0. **Newest (2026-12-24, simulated): a classical method does as well as our neural network.** A kernel method tuned on the same 12 cities needs 27.5 beam readings in Pokhara, the network 27.7, the best simple rule 35.2 ([report](../Paper2/G11/REPORT.md)). So the network is not needed; learning from many cities still helps. A flaw in our calibration (E28) was also repaired: the network's saving over the simple rule is 18.4% in Pokhara (was 21.5%, still passed) and 8.4% in Biratnagar (was 13%, **no longer passed**). **Older text, before the repair:** the unseen-city model was trained on 12 cities and tested once in Biratnagar. It needs 13% fewer beam readings than the best simple rule, with 9.3% misses ([report](../Paper2/G9/REPORT.md)). One city is not enough for a general claim. The older points below remain for the letter and the records.
1. Scenario 6: opened once on 2026-12-24, test passed.
2. **Owner decision (newest):** Review 4 advises stopping the evaluation paper and returning to the original question: is a list length borrowed from other sites safe? See [BM/REVIEW4/REVIEW.md](../history/BM/REVIEW4/REVIEW.md). E9 has been run: networks save 3 / 2 / 0 readings at A / B / E. The user chose to return to the original question; that noise test has been run ([BM/E10/REPORT.md](../history/BM/E10/REPORT.md)). Local calibration is safe, borrowing fails at one of three towers, and a simple search still does better. The data supports no main claim any more. Choice now: a technical report, or new measured sites. The next lines describe the stopped plan.
   Evaluation paper: outline ready in [paper/eval/OUTLINE.md](../paper/eval/OUTLINE.md). Before writing, settle prior work and test stronger learned models, because either can stop the paper. That test is E9 ([report](../history/BM/E9/REPORT.md)), and it did stop the paper.
3. **Write the paper** around [BM/CLAIMS.md](../history/BM/CLAIMS.md). Target IEEE TMLCN, or WCL for a short version. Then run three mock reviews.

## 8. How to collaborate on this repository

1. Read this report, then [PROJECT.md](../PROJECT.md) and [CLAUDE.md](../CLAUDE.md) (the rules).
2. Do not open locked data: DeepSense 5, 6, 8, 9 and the simulated test cities.
3. For a new experiment:
   - Make a folder.
   - Write `PROTOCOL.md` and commit it first.
   - Then write the code and run it.
   - Write `REPORT.md`.
   - Add entries to `docs/LOG.md` and `docs/DECISIONS.md`.
4. Data is not in git. Get it as described in the README and [DATA.md](DATA.md).
5. Keep real and simulated results apart, and label simulated ones.

## 9. Glossary

- **Beam:** one direction the tower can point its signal.
- **Full sweep:** measure all beams at one spot. It is expensive, so we count them.
- **Miss:** no tried beam within 1 dB of the best beam.
- **α (alpha):** target miss rate, here 10%.
- **Conformal calibration:** set the list length from a few local sweeps so misses stay ≤ α.
- **Borrowed calibration:** use a list length learned at other sites. Shown to be unsafe.
- **Local lookup:** recommend beams from the nearest measured sweeps. No training.
- **GHCP:** a recent method that pools calibration across many towers. It needs about 10 or more.
- **Guided search:** try beams in the model's order, then climb towards stronger power.
- **Pre-registration / protocol:** written plan and pass/fail rule, committed before running.
- **TCCN / TWC / WCL:** IEEE journals: Cognitive Communications and Networking, Wireless
  Communications (journals), and Wireless Communications Letters (short papers).
