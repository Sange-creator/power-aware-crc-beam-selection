## 2027-01-01 · G75 shared neural ranker

[SIMULATED only](Paper2/G75/REPORT.md). Same weights at 34 and 64 beams. Adaptive met the mean gate but fixed neural lists used fewer readings and missed less. No Boston test or paper edits.

## 2027-01-01 · Variable beam count feasibility

[G74](Paper2/G74/REPORT.md). Synthetic baseline works at 1, 7, 34 and 64 IDs. Boston has zero exact nominal ID sets and at most eight positive-coverage records in any six available raw episode files. No performance evaluation or paper changes.

## 2027-01-01 · Boston FLASH download and structural check

[ G73 ](Paper2/G73/REPORT.md). MEASURED, structural audit only. All 210 RF/GPS episode pairs and 179 available raw RF logs checked. No complete 64-sector sweeps. Excluded for unchanged G68 validation. No model scores.

> **2026-12-31 · Automatic stopping and next decision**

SIMULATED only. [G67](Paper2/G67/REPORT.md) failed three selection tests. [G68](Paper2/G68/REPORT.md) retained strict stopping for the first four beams and automatically chose a small relaxation later. [G69](Paper2/G69/REPORT.md) passed on 180 fresh draws at the same towers, saving 1.38% versus fixed 2% with misses rising from 1.451% to 1.523%. No extra sweeps. Keep fixed 2% as reference until a new measured location tests the frozen rule.

> **2026-12-31 · G66 automatic stopping diagnosis**

[Exploratory diagnosis](Paper2/G66/REPORT.md), protocol ddcaec2. SIMULATED: 5% passed by tower average, but 15 of 180 draws exceeded 10%. MEASURED: four corrected sites exceeded 10% on later drives. First-round stops accounted for 82.3% of the difference from 2%. The planned direction correction changed the outcome on scenario 41. Only existing traces and summaries were used.

> **2026-12-31 · Research priority (D127).**

IEEE OJ-COMS remains the target. The owner prioritizes automatic selection of the stopping level. The G61 rule chose 5%, which missed 11.8% in G62. The 2% setting missed 3.9%. The next proposed test should compare a frozen selector with that fixed baseline, including any extra sweeps in the cost. No new experiment has been run.

> **2026-12-31 · Draft 14 (D126).** [Validation](paper/unseen/REVIEW14.md), [14-page journal paper](paper/unseen/ojcoms/main.pdf), [four-page supplement](paper/unseen/supplement.pdf). The main analysis uses 1 recorded dB with corrected Site 6 comparisons. At half a recorded dB, the recalibrated 2% rule met the observed target at all six sites. On mixed drives the climbing list overtook the network on mean readings. A new measured location remains untested.

> **2026-12-30 · G65 half-dB sensitivity and reproducibility**

MEASURED exploratory. [G65](Paper2/G65/REPORT.md) recalibrated at half a recorded dB. The network at 2% misses 3.51% on later drives (worst 6.59%) with 11.98 readings. On mixed drives with local calibration the climbing list uses 7.07 readings, network 8.07, GP-EI 13.02. The network loses its mean reading advantage over the list. [Public checks](Paper2/G65/REPRODUCE.md) now run without recordings. The table generator rounds once for renewed GP-EI (9.7% vs 9.6%). Paper validation pending.

> **2026-12-30 · G64 Site 6 replay.**

MEASURED, exploratory. [G64](Paper2/G64/REPORT.md) reproduces G63. One-beam saving over BeamCount is 2.3% [−7.9, 11.2]. Pooled measured thresholds miss 18.6% in recorded order. Renewed network first costs less than unrenewed GP-EI at 13 requests per drive. Original outputs preserved. Independent validation pending.

> **2026-12-30 · Draft 13.** Draft 13: new title "Simulation-Trained Neural Beam Search for 5G mmWave: Transfer to Measured Sites With a Strict Stopping Rule" (D125, owner approved). The journal version now has 14 pages, the OJ-COMS limit from 1 February 2027. Controls, fewer sweeps, recorded order by site, time and rate moved to a 4-page supplement. No result changed and no number was dropped. Not scored yet. [Paper](paper/unseen/ojcoms/main.pdf), [supplement](paper/unseen/supplement.pdf).
>
> **2026-12-30 · Handover.** Codex runs experiments, code and data; the other agent validates and drafts the paper ([HANDOVER.md](HANDOVER.md), D124).
>
> **2026-12-30 · New title.** New title of the unseen-city paper: "Does a Beam Search Trained in Simulated Cities Know When to Stop? 5G mmWave Tests at Measured Sites" (D123, owner approved). It names what the paper now shows. The project and the repository keep their name.
>
> **2026-12-30 · Draft 12 after three reviews** ([scores](paper/unseen/REVIEW11.md), [G63](Paper2/G63/REPORT.md), D122). Three fresh reviewers scored draft 11: 6 and 5.5 of 10 for OJ-COMS (major revision), 4 and 3.5 for TWC (reject), and 7.5 for reproducibility with no wrong number found. Draft 12 answers what needs no new data. Site 6 was replayed with the right beam direction (G63): the saving falls to 17% over GP-EI and 21% over the best list, and one-round lists are now clearly cheaper when a round costs 14 readings. The paper now says that the threshold worked only when strict and that no rule for the level is confirmed. Open: a new measured place.
>
> **2026-12-30 · Frozen test passed at the 2% margin** ([G62](Paper2/G62/REPORT.md), D121, [draft 11](paper/unseen/main.pdf)). One frozen test on DeepSense scenario 41, fresh recordings on a used street, 47 m from the tower of Site 1: with the threshold copied at 2% the network missed 3.9% with 6.8 readings and met the primary mark. The 5% level failed (11.8%), 19 local passes gave 12.0%. With the mirrored beam order corrected, a planned side check, 1.4% and 3.7%. A new place is still untested.
>
> **2026-12-29 · Target: IEEE OJ-COMS** (D120). [Journal version](paper/unseen/ojcoms/main.pdf), 16 pages; submit before 1 February 2027. Owner's open points in the [checklist](paper/unseen/submission/CHECKLIST.md).
>
> **2026-12-29 · [Draft 10](paper/unseen/main.pdf): headline corrected** (D118, E41, [G61](Paper2/G61/REPORT.md)). "The threshold cannot be copied" was wrong. The search trained in simulation works at the six used sites, and so does its stopping threshold if it is set with a margin. Copied at 10% it misses 12.7% (worst site 19.5%). Copied at 5% it misses 5.0% on mixed drives and 9.5% in recorded order (worst 12.2%) with 5.6 readings; at 2%, 2.2% (worst 4.2%) with 8.0. The threshold from 19 local users misses 18.1% in recorded order. The margin has no guarantee and was found after looking: it needs fresh drives. No speed gain. **Next:** freeze the network and its margin, test once on fresh measured drives. Waits for the authors' details and approval.
>
> **2026-12-29 · [Draft 9](paper/unseen/main.pdf): one message** (D117). The search trained in simulation can be reused at a new site, its stopping threshold cannot. Main text about five pages, side results in appendices. Waits for the authors' details and approval.
>
> **2026-12-29 · The proposed one-round method failed its simulated gate** ([G60](Paper2/G60/REPORT.md), D116): cost 24.1 against 19.9 for the G55 trees. Stopped. The paper goes on with the transfer result only.
>
> **2026-12-29 · [Draft 8](paper/unseen/main.pdf) and [next method](docs/METHOD_STRATEGY.md).** At ten requests per drive in recorded order, GP-EI without renewal had lower cost and misses than the renewed network ([G59](Paper2/G59/REPORT.md)). No method passed the joint check. D114 remains active. New one-round proposal only, no measured tuning. [Fresh data screen](docs/FRESH_SITE_SCREEN.md).

> **2026-12-29 · Draft 7 of the [paper](paper/unseen/main.pdf), with [G56](Paper2/G56/REPORT.md) to [G58](Paper2/G58/REPORT.md) (D114).** The network read 4 beams per round whatever a round costs. With batch sizes chosen in simulation it ties the tuned list at 14 readings per round (22.5 against 22.7) but its primary mark failed. Over time it misses 10.9% against 17.4%, still 20.9% at Site 4. Most of that gap is Site 4, with four later drives; without it 8.9% against 9.7%. What limits it: 15 cost units nobody can avoid, a site never seen, and only 19 calibration users. **Next: a fresh measured site; more tuning on the used ones cannot prove anything.**

> **2026-12-29 · Draft 6 of the [paper](paper/unseen/main.pdf), with [G55](Paper2/G55/REPORT.md) (D112).** One round with a length per request costs 19.6 against 22.6 for the tuned list on used Sites 4 to 6. It does not count as beating the list: the rate mark failed (8 of 12 cases) and the gain rests on Site 6. In recorded order it misses more than the network. No fresh measured site was found. [Reviews](paper/unseen/REVIEW6.md).

> **2026-12-29 · [Draft 5](paper/unseen/main.pdf) and [fresh reviews](paper/unseen/REVIEW5.md).** At three development sites the independently tuned list wins on modeled rate at a 14-reading feedback cost and on software time ([G51–53](Paper2/G51/REPRODUCE.md)). The claim remains a saving in readings. The TWC reviewer recommends resubmission after stronger evidence. No fresh measured site or over-the-air validation. [Release checklist](paper/unseen/submission/CHECKLIST.md).

> **2026-12-29 · [Draft 4](paper/unseen/main.pdf) and [review](paper/unseen/REVIEW4.md).** Updating the beam order reduced readings at each of three development sites ([G50](Paper2/G50/REPORT.md)). Renewed network and GP-EI both exceeded 12% in some ten-drive windows at all four eligible sites ([G49](Paper2/G49/REPORT.md)). Both analyses are exploratory. Fresh measured confirmation, a separately optimized static competitor and end-to-end timing remain open. See the [release checklist](paper/unseen/submission/CHECKLIST.md).
>
> **2026-12-29 · Prior result after [G48](Paper2/G48/REPORT.md), D109.** The [11-page draft](paper/unseen/main.pdf) reports an 18% saving in readings against GP-EI with four beams per round on mixed drives. In recorded order the network missed up to 27.3% without renewal and 24.2% with one new sweep per drive. The implementation is too slow to realize the saving, and the modeled rate advantage depends on overhead.
>
> **Before release** both authors need to review the [overlap](paper/unseen/submission/OVERLAP.md) and [checklist](paper/unseen/submission/CHECKLIST.md). The journal remains undecided. Fresh measured validation and a study of misses over time remain open research questions. Earlier entries below describe prior drafts.

> **2026-12-29 · Two last results, newest.** Many training cities are not needed, and networks that never saw Tempe do equally well at the measured sites ([G45](Paper2/G45/REPORT.md), D105). With four jointly chosen beams the search also leads in the unseen Nepal cities at 0.5 dB, 12% fewer readings than GP-EI, level at 1 dB ([G47](Paper2/G47/REPORT.md), D106). Both are in the [paper](paper/unseen/main.pdf). **Open: only the owners' points in the [checklist](paper/unseen/submission/CHECKLIST.md).**

> **2026-12-29 · Draft 3 of the unseen-city paper.** [PDF](paper/unseen/main.pdf). Reviewed by four reviewers and corrected. Main correction (E37): the best list needs 3.3 feedback rounds, not one, so the search needs fewer readings and fewer rounds; statements below that the list is cheaper above some round cost are wrong. Open: the city-count result (G45), and the owner's points in the [checklist](paper/unseen/submission/CHECKLIST.md). Owner wants release by 1 January 2027.

> **2026-12-29 · Back to the main goal.** Goal: a model trained on many cities that finds good beams in an unseen city with few local sweeps, under conformal risk control. The "stale calibration" merger is withdrawn as drift (D104). [Review against the goal](docs/GOAL_REVIEW_2026-12-29.md). **Next step:** test whether many training cities help the current search (3, 8 or 24 cities). 5G mmWave problem, not a 6G claim.

> **2026-12-29 · Renewal is not enough for the network.** One new sweep per drive lifts it from 2 to 4 of 6 sites; 5 were required ([G44](Paper2/G44/REPORT.md), D103). GP-EI and the list hold better but read more. (The proposed merger was withdrawn, D104.)

> **2026-12-29 · STOP: do not submit yet.** In recorded drive order the unseen-city network keeps its 10% target at only 2 of 6 measured sites, worst 25% ([G43](Paper2/G43/REPORT.md)). Savings hold only on randomly mixed drives; 22% over the list at equal misses. [Harsh review](docs/HARSH_REVIEW_2026-12-29.md) proposes one merged paper (D102).

> **2026-12-28 · No fresh measured site yet.** DeepSense scenario 41 was downloaded and failed the position audit: same street as sites 1/2, 5 and 8/9, only 4 drives ([G42](Paper2/G42/AUDIT_REPORT.md), D100). Its powers are unread. Owner decided to state this as a limit: [draft 2](paper/unseen/main.pdf) does, and also says that five of the six used sites lie within 1.1 km (D101). This replaces any line below that names scenario 41 as the next test.

> **2026-12-28 · Stronger rival, ablations, fewer local sweeps.** MEASURED, exploratory, six used sites: the network needs 5.2 readings against 6.3 for the best Bayesian search (GP-EI, new) and 7.1 for the best list; **18% fewer than the best rival, not 24%** ([G39](Paper2/G39/REPORT.md)). SIMULATED with 256 beams: ahead at up to 0.5 dB noise, no clear difference at 1 dB. Varied training signals carry the search to real sites, the structure of the network hardly matters ([G38](Paper2/G38/REPORT.md)). At least 12 context sweeps are needed for the lead; the miss rate holds with fewer ([G40](Paper2/G40/REPORT.md)). With only noisy readings for calibration the miss target holds, but at 1 dB the labels need 64 repeats, and the simulated lead over GP-EI at 0.5 dB is no longer clear ([G41](Paper2/G41/REPORT.md)). [Draft](paper/unseen/main.pdf) updated. **Next decision (owner):** download DeepSense scenario 41 for one fresh measured test (new tower, same city; [search](docs/DATA.md)).

> **2026-12-27 · First draft of the unseen-city paper.** [PDF](paper/unseen/main.pdf), [guide](paper/unseen/README.md). Its measured numbers come from [G37](Paper2/G37/REPORT.md), which repairs a recording fault that G33 to G36 had missed (E34): network 5.2 readings in 1.3 rounds, GP-UCB 6.9, best list 7.1 in one round; copied threshold up to 19.5% misses, with 19 local users near or under 10%. **Measured numbers in the notes below are replaced by these.** Exploratory, six used sites. **Next:** network ablations, then a decision by the owner on a fresh site.

> **2026-12-27 · G36, joint picks, newest.** The network now chooses its four beams of a round together ([G36](Paper2/G36/REPORT.md)). SIMULATED: a tie with GP-UCB at 1 dB (main mark failed), 23% fewer readings at 0.5 dB. MEASURED, exploratory, six used sites: 5.7 readings in 1.4 rounds against 7.3 (GP-UCB) and 7.8 in one round (best list); the list is cheaper only if a round costs more than about 4.8 readings. The decision named in the G35 note below is settled. **Next decision (owner):** start the draft of the unseen-city paper.

> **2026-12-27 · G35, published rivals, newest.** SIMULATED: a Bayesian search from the literature (GP-UCB), given our local sweeps and calibration, beats the network at 1 dB with 4 beams per round (Nepal 33.9 against 37.3 readings). **So "37% fewer than the best rival" in the notes below holds only against our own BeamCount (E33).** With 1 beam per round the network leads. MEASURED, exploratory: network and BeamCount-64 need 28% to 30% fewer readings than GP-UCB with 1 per round; with 4 per round GP-UCB is best ([G35](Paper2/G35/REPORT.md)). The search method stays the story, with three searchers. **Next decision (owner):** let the network choose its four beams jointly, or write the paper now.

> **2026-12-27 · Story chosen by the owner: the search method, newest.** Train a beam search in simulation, calibrate its stop with 19 local users, stop per user ([outline version 2](paper/unseen/OUTLINE.md)). MEASURED, exploratory ([G34](Paper2/G34/REPORT.md)): a threshold copied from simulation misses up to 28% at a site, local calibration at most 10.5%; stopping per user saves 26% to 33% of the readings. Limit: against the best list it pays only if a feedback round costs less than about one reading. **Next step:** compare with a published best-arm beam search. The decision named in the G33 note below is settled.

> **2026-12-27 · G33, MEASURED, exploratory, newest: main mark FAILED.** The search network for 64 beams, trained only in simulated cities, ties with the best rival at the six used DeepSense sites: 4.3 to 4.5 readings against 4.5 for BeamCount-64, which has no neural network ([G33](Paper2/G33/REPORT.md)). Both read about 42% fewer beams than the best list, with more rounds of feedback. The gain of the network is shown in simulation only (256 beams, noise). The decision named in the G31 note below is settled. **Next decision (owner):** which story the unseen-city paper tells.

> **2026-12-27 · Strict review, SIMULATED.** [Review](docs/STRICT_REVIEW.md): the claim survives a cheaper fallback and grows (37 against 68 readings in the Nepal cities, 45% fewer, exploratory, [stress test](Paper2/STRESS_G30/REPORT.md)). Weak points: nothing measured, calibration labels must be trusted and their cost counted, no published rival, no ablation.

> **2026-12-27 · G31, SIMULATED one-time test, PASSED, newest.** The frozen network ([G31](Paper2/G31/REPORT.md)), trained in other cities, needs 37% fewer readings than the best rival [26, 47] in four unseen Nepal cities at 1 dB noise, with 8.8% misses; it also wins with 6 or 0 local sweeps. This is the main goal, reached in simulation. Older methods had used these cities, and nothing is measured yet. The unseen-city paper is [outlined](paper/unseen/OUTLINE.md) after reading the closest papers. **Next decision (owner):** train a 16-antenna, 64-beam version in simulation and try it on the measured DeepSense sites (all used before, so exploratory). The decision named in the G30 note below is settled.

> **2026-12-26 · G30, SIMULATED development, newest.** A search network trained with reading noise ([G30](Paper2/G30/REPORT.md)) beats the best rival in all three training runs, also at 1 dB where the old one lost: 32% to 54% fewer readings with 4 per round, even if the rival picks its best setting afterwards. Misses average about 10% or less. **Next decision (owner):** freeze this method and test it once on the simulated Nepal cities. The G29 decision below is settled.

> **2026-12-26 · G29, SIMULATED development, exploratory.** A cheap trusted fallback ([G29](Paper2/G29/REPORT.md)) cuts the cost at 1 dB by 6 to 9 times. With it the network saves 17% to 31% against BeamCount at 0.5 dB, not 67% to 70%, and loses at 1 dB because it was trained without noise. **Next decision (owner):** resume training for a noise-aware model, or stay paused.

> **2026-12-26 · What we know.** [Week20](Week20/REPORT.md) supersedes the older G28 noisy comparisons. SIMULATED development only. At 0.5 dB the primary correction fails the neural efficiency screen, 196.104 vs 132.505 readings. Keep the independent-rank follow-up exploratory. [Measured journal alternative](paper/journal/revision/README.md) is separate.
>
> **Next research decision.** Define a defensible cap, terminal noise assumptions and a failure rule before another evaluation. Do not spend new sites on exploratory variants. D83 training pause retained.

> **2026-12-24 · MEASURED letter.** [WCL revision](paper/wcl/README.md) supersedes the previous letter for review. Median paired savings were 4–16 probes with 64 beams and zero with one decimated subset. Exploratory only.

> **2026-12-24 [Week19](Week19/REPORT.md), SIMULATED development.** The neural pre-calibration switch cost 5.18% more than always using nested Hybrid. Even a hindsight switch could save only 2.55% on these paired splits. Keep nested as the reference and investigate ordinary search costs before changing the model.

> **2026-12-23 [Week18 confirmation](Week18/REPORT.md) completed, SIMULATED.** Joint gate failed. Bharatpur saved 5.62% with 8.48% misses, Butwal saved 12.97% with 9.21% misses. Both sites are spent. No neural comparison. Next investigate fallback frequency on development data only.

> **2026-12-23 current status, after E28.** [Week15](Week15/REPORT.md) preserves Pokhara's original GPS3 result. Its percentage marks survive an exhaustive fallback correction, unlike Biratnagar. Both cities are spent. [Week16](Week16/REPORT.md) tests a safe nested search on simulated development cities. Hybrid saves 27.7% over its safe coarse version; the new neural scorer failed its comparison. [Week17](Week17/REPORT.md) finds shorter lists but instability across measured drive partitions. Next proposed test is [Week18](Week18/PROTOCOL.md), frozen and locked pending approval. Historical instructions below are superseded by the city registry and CLAUDE.md.

> **2026-12-23 review supersedes older status below.** [E28](docs/ERRATA.md) and [Week14](Week14/REPORT.md) identify a G8–G10 fallback flaw. In the G9 simulation, charging a full fallback removes both percentage wins at the planned thresholds. Next decision proposed: validate a nested search with a safe terminal action on development data before retraining. Follow CLAUDE.md on spent sites. [Review](review/REPORT.md).

> **2026-12-22 audit:** read [docs/ERRATA.md](docs/ERRATA.md) and [Paper2/AUDIT/SYNTHESIS.md](Paper2/AUDIT/SYNTHESIS.md) first; several claims below are corrected.

# Power-Aware Conformal Risk Control Under Deployment Shift

**Current focus** — [Power-aware conformal risk control under deployment shift](Week4/REPORT.md). We now allow the beam list to grow or shrink and study how to split limited sweeps between learning the ranking and calibrating its size. The fixed eight-beam experiments below are the baseline.

**Direction update (2026-12-18)** — The model will see the site's building map, not only GPS. GPS alone cannot tell a model where buildings are at a new site, which is the likely reason transfer failed in Weeks 2–3. Plan: pretrain on many simulated layouts (Sionna ray tracing on OpenStreetMap buildings, including Kathmandu), deploy at real DeepSense sites with a few sweeps, and keep the miss-rate guarantee with conformal risk control. Real measured data remains the final test; simulated results are always labelled and never pooled with measured ones.

**What we are building** is a way to decide how to adapt a GPS-based wireless beam predictor at a new base station when only a few measurements are available.

## The problem in plain language

A base station can point its radio signal in 64 directions, called beams. Given a vehicle’s GPS position, our predictor recommends eight beams to try. At a new site, the antenna may face a different direction and buildings may reflect signals differently. The old recommendations can miss the strongest beam.

One **pilot sweep** measures all 64 beams at one location. If we can afford only three sweeps, should we reuse a model trained elsewhere? If we can afford 10 or 25, is a simple local map already good enough?

## What we compare

| Approach | What changes at the new site |
|---|---|
| Local lookup | Use nearby pilot measurements to recommend beams without training a model. |
| Recalibration | Correct the antenna direction and beam ordering while keeping the model weights fixed. |
| Fine-tuning | Update some existing model weights using the new measurements. |
| Retraining from scratch | Learn a new model using only the new site’s measurements. |

We give each approach the same measurement budget. On separate vehicle sequences, we measure how much signal power we lose by trying the recommended eight beams instead of searching all 64. **Lower loss in dB is better.** Zero means the eight included a strongest beam.

## What we know so far

- [Week 1](Week1/REPORT.md) studied where to collect measurements. Clustering them in one area can leave the rest of the route poorly represented.
- [Week 2](Week2/REPORT.md) found no clear advantage from transferring the single-site model over simple local lookup.
- [Week 3](Week3/REPORT.md) tested a model trained across sites. At 10 evenly spaced sweeps, recalibration alone missed the planned improvement of 0.3 dB over lookup in all three development groups.
- **The promising lead** came at just three evenly spaced sweeps. Recalibration followed by fine-tuning the last layer beat lookup by 0.37–0.64 dB across the three groups. We noticed this after reviewing the results, so it needs independent confirmation.

- [Week 5](Week5/REPORT.md) (pre-registered): with a fixed budget of 15 sweeps, local power-aware conformal lists keep the 10% miss target; a cutoff carried over from other sites misses up to 26%; power-aware scoring saves 13–18 beams; spending 6 sweeps on the ranking and 9 on calibration gives the shortest lists. Lists are still 30–40 of 64 beams.
- [Week 6](Week6/REPORT.md) (pre-registered): difficulty-aware lists (difficulty learned at other sites, guarantee from the new site's 9 sweeps) are 3–7 beams shorter at two of three site groups with the 10% guarantee intact; budget 25 gives 17–31 beams.
- [Week 7](Week7/REPORT.md) (pre-registered): a fixed list length misses 13–17% on the hardest third of requests; difficulty-aware lists bring that to 6–10% in all groups. SCAN-BEST-style feature reweighting of borrowed calibration still misses 12–20%.
- [Gate 0](Sim/gate0/REPORT.md) (pre-registered): Sionna twins of DeepSense development sites failed the realism bar; simulation is used only as a labelled stress test. The fairer [Gate 0b](Sim/gate0b/REPORT.md) (ceiling-relative) also failed: these line-of-sight routes cannot certify a ray tracer, so realism is not claimed.

## Next research decision

**2026-12-25, G28 (paused by the owner, SIMULATED, development only): [review](Paper2/G28/REVIEW.md).** Back to the original goal. A model that learns from each reading and stops per user needs 10.7 readings in unseen development cities against 20.4 for the best rival. Before more training: test an antenna-aware search without training, and compare readings against feedback rounds.

**2026-12-25, journal draft 3 (current): [paper/journal](paper/journal/README.md)**, for IEEE OJ-COMS (D82). Added: 95% intervals (saving above zero at 6 of 6 sites), learned rivals (none beats Lookup), and a rate model: against the fixed search position adds only about 3% rate even when full scans take half the time, and Lookup needs more feedback rounds (3.3 against 2.0) ([G27](Paper2/G27/REPORT.md)). **Next: owner items in the [checklist](paper/journal/submission/CHECKLIST.md).** The paper is in the official OJ-COMS template.

**2026-12-24, journal draft 2: [paper/journal](paper/journal/README.md)** (D77 to D79, MEASURED, six used sites, exploratory). With a known recording lag removed (E30), position plus 44 local sweeps saves 11 to 37% of the readings at 6 of 6 sites against the best search without position (G22). Without new sweeps the target is missed at 2 of 6 sites; one sweep per vehicle keeps 5 of 6, best with all old sweeps kept in the map (G24). **Scenario 6, opened once as a fresh site (12 drives), confirmed the saving: 47% fewer readings, 3.1% misses ([G26](Paper2/G26/REPORT.md), D81).** The missing piece for a top journal is more than one fresh site.

**2026-12-24, journal draft 1 (replaced by draft 2, see E30): [paper/journal](paper/journal/README.md)** (D76, MEASURED, six used sites, exploratory). Position plus local sweeps saves 17 to 41% of the readings at 5 of 6 sites against the best search without position (G15), only with a first grid and a climb (G18), at 1 dB but not at 3 dB tolerance (G19). Local sweeps go stale: in drive order the target is missed at 3 of 6 sites (G16), and a rolling window repairs it at 5 of 6 (G17). **Decision for the owner: open scenario 6 for one frozen test ([G20 draft](Paper2/G20/PROTOCOL.md)), yes or no.** It has not been opened.

**2026-12-24, G14 (MEASURED, used sites): [copied against local calibration](Paper2/G14/REPORT.md).** For Lookup a length copied from other sites fails at 1 of 6 sites (26.8% misses at B) and works at five. By the stop rule this is no longer a main claim, and the title changes (D75). Local calibration failed at none. Next proposal: gap 2, rivals that also use the 44 local sweeps, which decides whether claim C1 and the journal paper survive.

**2026-12-24, G13 (MEASURED, used sites): [frozen repeat](Paper2/G13/REPORT.md).** The kernel wins at 2 of 3 further sites but has no dependable edge over simple calibrated rivals (G12's win at site A was an artefact, E29). What holds at all six real sites: position plus local sweeps plus safe calibration needs 17 to 63% fewer readings than the calibrated model-free search, with misses below 9%. A fixed search borrowed from other sites missed 23% at one site. The [journal paper is outlined](paper/journal/OUTLINE.md) (D74), with Lookup as lead method. Next proposal: gap 1, copied against local calibration on the six used sites.

**2026-12-24, G12 (MEASURED development sites): the kernel method [wins at 2 of 3 real sites](Paper2/G12/REPORT.md)** (6.3 / 10.8 / 6.3 readings against 9.2 / 11.6 / 7.5 for the best rival, misses 5 to 8%). "It depends on the site." Next proposal: freeze the settings and repeat on sites 5, 8/9 and College Ave, which are used but were never seen by this method.

**2026-12-24, G11 (current, SIMULATED): [a tuned kernel method matches the network](Paper2/G11/REPORT.md)** in Pokhara (27.5 against 27.7 readings), so the claim that a network helps is withdrawn (D71). Learning widths and beam patterns from 12 cities still beats the simple rules. The G9 and G10 entries below carry the E28 flaw: corrected savings against Hybrid are 8.4% (marks not met) and 18.4% (met).

**2026-12-23, G10 (main result so far, SIMULATED): the locked Pokhara test [passed](Paper2/G10/REPORT.md).** 21.5% fewer readings than the best untrained rule, 9 of 9 towers, 9.1% misses, with 25 local sweeps. The map adds only 3%. Next: a tuned classical rival that also uses the local sweeps, then the journal paper.

**2026-12-23, G9 (current lead, SIMULATED):** a model trained on 12 Sionna cities, frozen, then tested once in [unseen Biratnagar](Paper2/G9/REPORT.md): 13% fewer readings than the best simple rule at 25 local sweeps, 9.3% misses. One city only; the planned two-city gate is inconclusive. Gain needs local sweeps, and the map adds little. [Pokhara protocol](Paper2/G10/PROTOCOL.md) written; decision needed: approve it and its one map download.

**2026-12-23, G5/G6 (SIMULATED):** training with GPS errors [works on the dev cities](Paper2/G5/REPORT.md). 20 more city scenes are on disk, five of them [closed for a new gate](Paper2/G6/README.md). **G6 result:** the extra cities [did not help enough](Paper2/G6/REPORT.md) (0.8%, 2% needed); closed cities stay closed. Advice: build own 28 GHz cities. **G7:** [Sionna and DeepMIMO disagree](Paper2/G7/REPORT.md) on the beam for about three of four blocked users on the same streets; Kathmandu not built yet. **G8:** [the order of the methods is the same in both simulators](Paper2/G8/REPORT.md) after a repair of our calibration (E27); a Sionna-only city set is proposed.

**2026-12-23, G4 (main line again, SIMULATED):** [the unseen-city model](Paper2/G4/REPORT.md) beats every rival but missed its gate (9.6% against the untrained Hybrid rule in San Francisco; 10% needed). Hybrid is the method for now. Next: train with GPS errors and many more cities, then a new gate on unused cities.

**2026-12-23, E11 (current lead):** [the best-beam label itself is unreliable](BM/E11/REPORT.md). Two drives at the same spot agree on it 18–41% of the time, which caps every position-only model at 42–64% top-1 and forces large sets for the named beam. Overlapping beams cause much of it: with 16 beams the cap is 65–89% ([E12](BM/E12/REPORT.md)). In commercial 5G with wide beams the best beam usually stands out ([E13](BM/E13/REPORT.md)). The closest papers were checked: power-based metrics are already proposed (MILCOM 2024), a measured ceiling was not found. Latest: power-aware lists are shorter than any named-beam list could be in 9 of 11 scenarios with 64 beams, 4 of 11 with 16 ([E16](BM/E16/REPORT.md)); our own covering method failed and was dropped. Now: [letter draft](paper/label/main.pdf) ([source](paper/label/main.tex), D58), a study of limits; the unseen-city model stays the goal of the later journal paper. [Outline](paper/label/OUTLINE.md); a "sweep again" method was tested and dropped ([E14](BM/E14/REPORT.md)).

**2026-12-19: reviewer-driven [research plan](docs/RESEARCH_PLAN.md); P0 approved, WCL letter is Deliverable 1 (D23)**. [P0 report](P0/REPORT.md): headline claims robust to tolerance/noise floor; borrowed cutoffs unreliable in both directions; big model training gate failed on this hardware; GHCP/OCPQ cover D2/D3; scenario 3 has ≈6.5 m GPS lag. [L2](Letter/L2_REPORT.md): all six letter hypotheses confirmed on dev towers (borrowed unreliable in both directions; GHCP degenerates at K=2). Next: L3 (College Ave audit) when data arrives. **Approved (D25): one big TCCN/TWC paper — [docs/PAPER2_PLAN.md](docs/PAPER2_PLAN.md). Now in G0 (kill tests, weeks 1–3): D4 not found in first literature pass; closest competitor Deng et al. 2611.07306; headroom pilot PASS at 128/256 beams ([Paper2/G0/REPORT.md](Paper2/G0/REPORT.md)); main risk now = can a map model reach near-oracle quality. D4 as first stated failed its kill rule (valid but loose; lists lose ground at narrow beams) — [D4_SKETCH](Paper2/G0/D4_SKETCH.md). D4′ also failed its kill rule (bound valid, 3–8× loose) → per pre-registered rule D4 becomes characterisation and target is TCCN (D28); guided adaptive search is the method candidate but needs a bounded score for 19-sweep calibration. User chose TCCN (D29). **G1 started:** cities frozen ([Paper2/G1/CITIES.md](Paper2/G1/CITIES.md)), feasibility-check protocol written; **G1-a result: NO-GO** ([Paper2/G1/REPORT.md](Paper2/G1/REPORT.md)): map model too inaccurate in unseen cities (7–40° error); scaling stopped (D31). **User decision needed on direction.** → D32 (2026-12-21): site-calibration paper. **G2-a** ([Paper2/G2/REPORT.md](Paper2/G2/REPORT.md)): per-site rule SC-PAC valid but not shorter than local calibration (D33); proved product frontier (1−α−ε)^n/(K+1) ≤ δ is the new theory candidate; College Ave downloaded and audited blind (one independent site). Literature: frontier PARTLY KNOWN (product + lower bound not found). **G2-c** ([REPORT_G2c](Paper2/G2/REPORT_G2c.md)): product certificate failed its pre-registered validity test narrowly on shifted fresh cities (D35); local calibration not per-site safe (SIMULATED V 0.21; MEASURED 12–22% of splits). Then whole-project audit (D36, docs/ERRATA.md) → reformulation adopted (D37): conformal top-K for 3GPP BM-Case1, new work in `BM/`. **E0** ([BM/E0/REPORT.md](BM/E0/REPORT.md)): corrected numbers; borrowed lacks per-site control (K2 not triggered); SNR-conditional and order-shift failures of local calibration; coarse4 dominates lists. **E1** ([BM/E1/REPORT.md](BM/E1/REPORT.md)): 8 measured beams + small NN + conformal K reach 1–2% miss at ~15 readings (coarse 16-reading search 6–10%; 20-reading search ~0%); K1 not triggered; calibration's value is per-site adaptation. **E2** ([BM/E2/REPORT.md](BM/E2/REPORT.md)): calibration from top-N reports stays valid; pre-registered primary was degenerate (our error) and failed cost tests → efficiency claim limited to "given a calibrated cell"; fine-report variant promising but exploratory. **E3** ([BM/E3/REPORT.md](BM/E3/REPORT.md), SIMULATED 51 towers): E1 trade-off and model-beats-coarse replicate; K5 triggered (sim heterogeneity claims dropped); sim still too clean. **E5** ([BM/E5/REPORT.md](BM/E5/REPORT.md)): per-bin control holds but costly at n=19; tower E near-floor failure not fixed. **E4** College Ave one-shot DONE ([BM/E4/REPORT.md](BM/E4/REPORT.md)): validity and ranking gain confirmed; readings trade-off passed but p = 0.0505; phone-report calibration failed; borrowed K was valid there and fixed top-8 beat conformal K. **E6/E7** (reviewer asks): borrowed and pooled K fail at tower E in BM-Case1; guarantee is average-over-draws (per-draw 5–12% > 2α); readings saving needs oversampled codebook and full-sweep calibration (noisy reports → 40–57 readings). Paper draft v1 + 2 mock reviews in `paper/bm/`. **Review 3** ([BM/REVIEW3/REVIEW.md](BM/REVIEW3/REVIEW.md)): DO NOT SUBMIT; simple searches at 14–17 readings remove most of the gain, fine-tuning hurts, untuned ranker looked like the best lead. **E8** ([BM/E8/REPORT.md](BM/E8/REPORT.md)): it failed its gate at all dev towers; a 13-reading interpolation search wins. Next per protocol: negative evaluation paper, outlined in [paper/eval/OUTLINE.md](paper/eval/OUTLINE.md); first gaps are prior work and stronger learners. **E9** ([report](BM/E9/REPORT.md)): "it depends", so that paper is stopped. **Review 4** ([review](BM/REVIEW4/REVIEW.md)): return to the original question, borrowed against local calibration, with reading noise added. **E10** ([report](BM/E10/REPORT.md)): local calibration survives noise, but borrowing is unsafe at one tower only, and a simple search is better at all three. No main claim is left on this data. User decision needed: technical report, or new measured sites.: P0 audit of literature, data, time order and headroom before any new method; candidate theories D1–D5 each gated by novelty and feasibility.

**2026-12-19: CONFIRMED on locked site 8/9** ([Week8 report](Week8/REPORT.md)): 8.8% misses, lists 26.4 vs 34.9 beams, hard-request misses 13.4% vs 19.8% (single independent site). Next: write the paper; optional new unseen data for multi-site confirmation.

**2026-12-19, Week 10:** on groups the method does not use, difficulty-aware lists do not lower worst-group misses (one fixed length misses up to 20% in some groups; ours too). Claim narrowed to validity + shorter lists (D18). **Week 11:** per-group calibration by tower distance cuts worst-group misses (to 11–16%) but needs 6+19 sweeps and about 40-beam lists: a stated trade-off. College Ave (DeepSense 32–34) downloading for a second confirmation site.

**2026-12-19, Week 12 and target (D21):** model-free coarse search (20 readings, about 0% misses) beats every conformal list on readings. Target is now IEEE TWC: a guaranteed coarse-to-fine search ([Week 13 protocol](Week13/PROTOCOL.md), approved), a budget-split theorem, and College Ave as a second real site. If Week 13 does not beat source-tuned model-free search by 30%, fall back to a WCL letter. **[Week 13](Week13/REPORT.md): guarantee holds for searches, but no readings win; the decision rule moves the paper to the letter (D22).** Source-tuned searches miss up to 12–22% at a new site.


Test whether a model trained elsewhere helps most when measurements are scarce, and when local lookup becomes sufficient. Agree on the primary comparison, success threshold and analysis before evaluating new sites. A reliable decision rule remains the goal.

## Records

Research log: [docs/LOG.md](docs/LOG.md). Decisions: [docs/DECISIONS.md](docs/DECISIONS.md). Data: [docs/DATA.md](docs/DATA.md). Related work: [docs/LITERATURE.md](docs/LITERATURE.md). Agent rules: [CLAUDE.md](CLAUDE.md).

## Before changing code or running experiments

1. Read the [current protocol](Week3/PROTOCOL.md) and [results](Week3/REPORT.md). The [README](README.md) covers setup and data sources.
2. Keep DeepSense scenarios **5, 6, 8 and 9 locked** until the confirmation protocol is finalized. Keep sequences separate and group scenarios that share a base station.
3. Preserve prior results and report failed comparisons. Label simulations separately from measured DeepSense data.
