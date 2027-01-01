## 2027-01-02 | Validation of G64 to G75, draft 15

No new result. Codex's results G64 to G75 and draft 14 were checked again, G65 partly from the recordings with new code at two towers. No wrong number. Draft 15 adds three things draft 14 left out: at 0.5 dB the copied 2% network's lead over the fixed search falls from 30 to 7%, nothing was refitted for 0.5 dB, and the rule that chose 5% hid 15 of 180 simulated tasks above 10% (none at 2%). Still 14 pages plus 4. Not scored yet. [Review](../paper/unseen/REVIEW15.md).

## 2027-01-02 | Repository tidied

No new result. Codex's short front page and experiment index are merged. Earlier work (Week1 to Week20, BM, P0, Letter, archive, review, reviewer, two zip files) moved to `history/`. Links keep old scripts and frozen paths working. No result file changed.

## 2027-01-01 · G75 shared neural ranker

[SIMULATED only](../Paper2/G75/REPORT.md). Same weights at 34 and 64 beams. Adaptive met the mean gate but fixed neural lists used fewer readings and missed less. No Boston test or paper edits.

## 2027-01-01 · Variable beam count feasibility

[G74](../Paper2/G74/REPORT.md). Synthetic baseline works at 1, 7, 34 and 64 IDs. Boston has zero exact nominal ID sets and at most eight positive-coverage records in any six available raw episode files. No performance evaluation or paper changes.

## 2027-01-01 · Boston FLASH download and structural check

[ G73 ](../Paper2/G73/REPORT.md). MEASURED, structural audit only. All 210 RF/GPS episode pairs and 179 available raw RF logs checked. No complete 64-sector sweeps. Excluded for unchanged G68 validation. No model scores.

## 2026-12-31 | G67–G69 automatic stopping

SIMULATED only. [G67](../Paper2/G67/REPORT.md) failed three selection tests. [G68](../Paper2/G68/REPORT.md) retained strict stopping for the first four beams and automatically chose a small relaxation later. [G69](../Paper2/G69/REPORT.md) passed on 180 fresh draws at the same towers, saving 1.38% versus fixed 2% with misses rising from 1.451% to 1.523%. No extra sweeps. Keep fixed 2% as reference until a new measured location tests the frozen rule.

## 2026-12-31 | G66 automatic stopping diagnosis

[Exploratory diagnosis](../Paper2/G66/REPORT.md), protocol ddcaec2. SIMULATED: 5% passed by tower average, but 15 of 180 draws exceeded 10%. MEASURED: four corrected sites exceeded 10% on later drives. First-round stops accounted for 82.3% of the difference from 2%. The planned direction correction changed the outcome on scenario 41. Only existing traces and summaries were used.

## 2026-12-31 | OJ-COMS research priority (D127)

IEEE OJ-COMS remains the target. The owner prioritizes automatic selection of the stopping level. The G61 rule chose 5%, which missed 11.8% in G62. The 2% setting missed 3.9%. The next proposed test should compare a frozen selector with that fixed baseline, including any extra sweeps in the cost. No new experiment has been run.

## 2026-12-31 | Draft 14, validation of G64 and G65

[Review](../paper/unseen/REVIEW14.md), D126, E42 and E44. Incorporated corrected orientation and the half-dB sensitivity. The 2% level passes at both tolerances on later drives after recalibration. Reusing the original 1 dB cutoff fails at Site 5 under the stricter definition. The network loses its mean advantage over the climbing list at 0.5 dB. No new experiment.

## 2026-12-30 | G65 half-dB sensitivity and reproducibility

MEASURED exploratory. [G65](../Paper2/G65/REPORT.md) recalibrated at half a recorded dB. The network at 2% misses 3.51% on later drives (worst 6.59%) with 11.98 readings. On mixed drives with local calibration the climbing list uses 7.07 readings, network 8.07, GP-EI 13.02. The network loses its mean reading advantage over the list. [Public checks](../Paper2/G65/REPRODUCE.md) now run without recordings. The table generator rounds once for renewed GP-EI (9.7% vs 9.6%). Paper validation pending.

## 2026-12-30 | G64 Site 6 replay

MEASURED, exploratory. [G64](../Paper2/G64/REPORT.md) reproduces G63. One-beam saving over BeamCount is 2.3% [−7.9, 11.2]. Pooled measured thresholds miss 18.6% in recorded order. Renewed network first costs less than unrenewed GP-EI at 13 requests per drive. Original outputs preserved. Independent validation pending.

## 2026-12-30 | Draft 13: title, 14 pages, supplement

No new result. Draft 13: new title "Simulation-Trained Neural Beam Search for 5G mmWave: Transfer to Measured Sites With a Strict Stopping Rule" (D125, owner approved). The journal version now has 14 pages, the OJ-COMS limit from 1 February 2027. Controls, fewer sweeps, recorded order by site, time and rate moved to a 4-page supplement. No result changed and no number was dropped. Not scored yet. Checked by comparing every number and sentence of drafts 12 and 13. New `paper/unseen/build.py`.

## 2026-12-30 | Handover to Codex

No new result. Codex takes over experiments, code and data; the other agent validates results and drafts the paper (D124, [HANDOVER.md](../HANDOVER.md)).

## 2026-12-30 | New title

No new result. New title of the unseen-city paper: "Does a Beam Search Trained in Simulated Cities Know When to Stop? 5G mmWave Tests at Measured Sites" (D123, owner approved). It names what the paper now shows. The project and the repository keep their name.

## 2026-12-30 | Three reviews of draft 11, G63, draft 12

Three fresh reviewers scored draft 11: 6 and 5.5 of 10 for OJ-COMS (major revision), 4 and 3.5 for TWC (reject), and 7.5 for reproducibility with no wrong number found. Draft 12 answers what needs no new data. Site 6 was replayed with the right beam direction (G63): the saving falls to 17% over GP-EI and 21% over the best list, and one-round lists are now clearly cheaper when a round costs 14 readings. The paper now says that the threshold worked only when strict and that no rule for the level is confirmed. Open: a new measured place, length (17 pages), title. MEASURED, post hoc. The reviewers caught a false sentence in draft 11: it said the direction fault at Site 6 was noticed after the frozen test, but the protocol of G62 already names it. Corrected (E43). D122.

## 2026-12-30 | G62: one frozen test on scenario 41

[G62](../Paper2/G62/REPORT.md), MEASURED, rules and hashes pushed first. One frozen test on DeepSense scenario 41, fresh recordings on a used street, 47 m from the tower of Site 1: with the threshold copied at 2% the network missed 3.9% with 6.8 readings and met the primary mark. The 5% level failed (11.8%), 19 local passes gave 12.0%. With the mirrored beam order corrected, a planned side check, 1.4% and 3.7%. A new place is still untested. Marks: primary met, second failed, third met. Owner approved the run and the download of `resources.zip` (881 bytes, true tower position). Opening the DeepSense file list also started a 49.5 GB download of the whole scenario by accident; it is not needed. Draft 11 with a new section and table. D121, E42.

## 2026-12-29 | OJ-COMS chosen, journal version built

No new result. `paper/unseen/make_ojcoms.py` writes the paper into the official template: 16 pages. From 1 February 2027 the journal allows 14 (rule read on 25 December), so submit in January or cut. D120.

## 2026-12-29 | Title changed: 5G and the original theme

No new result. Title is now "Power-Aware Conformal Risk Control Under Deployment Shift: 5G mmWave Beam Search From Simulated Cities to New Sites" (D119). Checked against the owner's CV: goal and method match. The CV names ICTP 2027 as the venue, the records OJ-COMS: open.

## 2026-12-29 | G61 and draft 10: headline corrected

Three AI reviewers read draft 9: 6/10 for OJ-COMS and 4/10 for TWC from both scoring reviewers ([REVIEW9](../paper/unseen/REVIEW9.md)). [G61](../Paper2/G61/REPORT.md), MEASURED, exploratory: marks A and B met, C, D and E failed. The search trained in simulation works at the six used sites, and so does its stopping threshold if it is set with a margin. Copied at 10% it misses 12.7% (worst site 19.5%). Copied at 5% it misses 5.0% on mixed drives and 9.5% in recorded order (worst 12.2%) with 5.6 readings; at 2%, 2.2% (worst 4.2%) with 8.0. The threshold from 19 local users misses 18.1% in recorded order. The margin has no guarantee and was found after looking: it needs fresh drives. No speed gain. GP-EI needs the 1% level. Paper, title, cover letter and Zenodo text rewritten. D118, E41.

## 2026-12-29 | Draft 9: paper cut to one message

No new experiment. Main text about five pages (was about eleven with everything in it), 13 pages with appendices. New Theorem 1 covers the case without noise with a short proof; the general version is Theorem 2 in Appendix B. New `tab_main.tex` from stored G37, G39, G44, G46 results. Failed tests stay in the paper: main text for recorded order, the joint-pick condition and speed, appendices for the rest. Cover letter and Zenodo text rewritten to match. D117.

## 2026-12-29 | G60: one-round profile coverage, gate failed

SIMULATED, 100 s. [G60](../Paper2/G60/REPORT.md) tests the method of METHOD_STRATEGY.md on 15 development towers: 24.07 against 19.88 for the G55 trees (5% less was asked). Stopped, D116. Before this, G59 was rerun in a separate folder and gave the identical summary; Draft 8 numbers from it were checked.

## 2026-12-29 | Draft 8 and next-method strategy

[G59](../Paper2/G59/REPORT.md), exploratory measured accounting only, 0.3 s. At Q=10 the renewed network costs 28.96 with 10.86% misses and unrenewed GP-EI 28.01 with 8.90% misses. Zero of ten configurations pass both criteria. No new tuning. [Draft 8 reviews](../paper/unseen/REVIEW8.md) and [candidate decision rule](METHOD_STRATEGY.md). Retired the preliminary G54 plan without running after recognizing overlap with G55. Synthetic invariants only for the proposed rule. No new measured downloads or submission.

## 2026-12-29 | G56 to G58: what limits the search, batch sizes, open review findings

- [G56](../Paper2/G56/REPORT.md), MEASURED, exploratory. Of the cost at 14 (22 to 24), 15 cannot be avoided. Wrong batch size about 2, ranking at an unseen site about 3.7 readings, calibration from 19 users 1.3 to 1.8. Adaptive level: 12% kept at 5 of 6 sites by all methods tested, with more readings. Rounded reports cost almost nothing (5.57 against 5.48 readings). Repair of the G55 training defects: no effect (22.20 against 22.12).
- [G57](../Paper2/G57/REPORT.md), batch sizes chosen in SIMULATION, frozen, then MEASURED, exploratory. Network 22.54 against 22.70 for the tuned list: a tie. Primary mark **failed** (cheaper at 1 of 3 sites). Recorded order with renewal: 10.9% misses, mark met at 5 of 6. The tuned list misses 17.4%. Most of that gap is Site 4, with four later drives; without it 8.9% against 9.7%. Measured network runs 18 minutes.
- [G58](../Paper2/G58/REPORT.md), SIMULATED: training on whole batches gains 0.1, gate **failed**, stopped.
- E39: Site 2 repaired twice in recorded-order runs of G55, G56 and G57. Corrected and rerun. E40: a wrong first version of the rounding test. D114.

## 2026-12-29 | G55: one round, sized per request

[G55](../Paper2/G55/REPORT.md), MEASURED, exploratory, frozen run on used sites F, H, C (run 77 s, training 119 s). Cost at 14: 19.60 against 22.58 for the tuned one-round list, misses 10.07 against 9.11%. The mark for "beats" failed: modeled rate higher in 8 of 12 cases. Nearly all of the gain is at C. The planned second round failed twice (29.7 and 27.8 against 22.8 on A, B, E); one round was chosen after seeing those sites. D112.

After three [fresh reviews](../paper/unseen/REVIEW6.md) (5.5, 6.0, 7.0): recorded order (34 s) and timing (4 s) for the frozen methods. All one-round lists miss more than the network over time; the length per request stays within 12% at 1 of 6 sites. Draft 6 has one comparison table, 12 pages. D113.

Data search: no fresh fitting measured site. DeepSense 42 to 44 have no user position; an indoor 60 GHz set (arXiv 2605.05824, 350 positions, 63 x 63 sweeps in a 2 x 3.6 m area) is not a street site. Nothing was downloaded.

## 2026-12-29 | Draft 5 checked and pushed

Recomputed from the stored arrays: readings and cost at 14 for the three development sites, and the paired split interval of the mean gap (1.39, [0.75, 2.10] with another seed; paper 0.74 to 2.07). Rebuilt the paper in a scratch copy: 11 pages, no undefined references, no overfull boxes. G49 to G53 were not run again in full. G54 exists as a protocol only and was not run: it is a new method on used measured sites.

## 2026-12-29 | Draft 5 and fresh TWC review

- [G51](../Paper2/G51/REPORT.md) MEASURED exploratory, 20.5 s. Tuned a one-round kernel on the other two development sites. Primary check failed at all three. Mean cost at 14 was 24.21 for the network against 22.82. Added a conditional bootstrap after review. The mean rate across 12 settings has no independent replication interpretation.
- [G52](../Paper2/G52/REPORT.md) and [G53](../Paper2/G53/REPORT.md), M1 software replay, 3.0 and 2.7 s after imports. Both primary checks failed. Cached no-wait means including modeled readings were 2.22 vs 0.14 ms. The G52 harness gained a cache option and separate calibration fallback after its run. The development-only helper matched original G37 calibration rows for all 30 splits.
- [Fresh scores](../paper/unseen/REVIEW5.md), D111. Rebuilt 11 pages, synchronized release drafts. No new measured data, locked-site runs, radio test or publication.

## 2026-12-29 | Draft 4 and independent model reviews

Three fresh reviewers assessed the same draft before and after revision. See [scores and responses](../paper/unseen/REVIEW4.md). Corrected the rate equation to match the existing per-request zero floor, the low-cost method ranking, interpretation of the shift bound and recorded-order draw counts. Added the fallback repetition rule and separated the 10% target from the 12% tolerance.

- [G49](../Paper2/G49/REPORT.md), MEASURED, exploratory, 0.2 s. Saved drive means reveal ten-drive peaks of 25.7% for the renewed network and 22.3% for renewed GP-EI at Site 2. The fixed-search peak at Site 5 was 12.6%, falling to 10.25% in the post hoc matched-count check.
- [G50](../Paper2/G50/REPORT.md), MEASURED, exploratory, about 80 s. All three development sites needed fewer readings with updated order. Re-aggregated all 540 weighted split, model and policy cells. No tuning, new sites or confirmation. Both protocols preceded computation of the primary results.
- Rebuilt the 11-page paper and updated the release materials. No author attestations or external release.

## 2026-12-29 | G48 documentation and release checks

Recorded D109 and synchronized the project summary, both READMEs, author checklist and Zenodo description with the 11-page draft. Regenerated the rate table and both G48 summaries from stored results in a temporary directory. All three matched byte for byte. Extracted the 250-word description from the PDF. No new experiments or external release.

## 2026-12-29 | Compared the two manuscripts before release

Checked the shared baselines against both sets of tables. The means round to the same readings over 500 versus 100 splits, with slightly different miss rates. Added an [overlap note](../paper/unseen/submission/OVERLAP.md), revised the draft cover letter and flagged manuscript status for author confirmation. No experiments, manuscript changes or submissions.

## 2026-12-29 | Unseen-city paper: review answers applied, no new runs

- **Correction.** The limit of 19 readings per round, "computing included", was wrong: the one-round list needs no computing after its readings. With computing c and waiting w, the network is ahead only if 1.3c + 0.3w is below about 5.8. Paper and [G48 report](../Paper2/G48/REPORT.md) corrected.
- The abstract, introduction and conclusion now put the stopping rule and recorded order first, and give the cost of new sweeps (11.6 against 11.3 readings at ten requests), the round of 28 readings (no lead on average) and the whole range at 14 (-5.0 to +2.6%).
- Computed after the results from stored files (`paper/unseen/checks.py`): GP-EI with new sweeps misses 13.6% at one tower of Site 6, hidden by the mean of two towers. By t intervals the four-beam gain at 0.5 dB noise is 11% [0.1, 21.5] in the development cities and 12% [-2, 25] in Nepal, so it is not clear.
- New limits: no beam tracking tested, no one-round list ranked by the network, coarse 5G power reports, noise floor hides part of the loss, other programs open during the timing.
- Cut to stay at 11 pages: first-round misses and ROC area (16.5 against 20.8%, 0.85 against 0.75), the lead at 7 readings per round, why misses of the best list cost most, the step bound after Proposition 1, sites above the 10% target with renewal (network four, GP-EI three; see Table IV), share of the fallback with joint picks, the fixed search in Table V (still in Table VI). The numbers stay in `checks.txt` and the reports.
- Left open: a fresh measured site, misses over time, the three red marks.

## 2026-12-29 · Loop checked, abstract fixed, pushed
Checked the loop's edits and rebuilt the paper (11 pages, abstract 250 words; checks.py and figures.py reproduce). Abstract now says one tower is an exception for the Bayesian search. Final-round TWC-editor score 4/10, statistician 6, practitioner 5.5: not ready for TWC; a journal such as OJ-COMS fits. Open: overlap with the other manuscript, owner items in submission/CHECKLIST.md.

## 2026-12-29 | G48 and a further review round on the unseen-city paper

- G48 (MEASURED powers, rate from a MODEL, exploratory): loss of the served beam, computing time, BeamCount in recorded order. Results and failures in [REPORT](../Paper2/G48/REPORT.md). Added after the results: `g48.py extra` (rate against the best other search, share of users per round, recorded order without Site F), from stored files only.
- Paper: the rate is now compared with the best other search, not mainly with the fixed search. The network never leads with free rounds and gains at most 2.6% when a round costs 14 readings. Added: settings table, fixed search in the main table, 76% of users served after one round, the meaning of 1 dB, sharing of sweeps between users. The recorded-order gap to GP-EI rests mostly on Site 4 with four later drives; now stated.
- Left open: a fresh measured site, misses over time, the same network trained without simulated cities. The three red marks wait for the authors.

## 2026-12-29 | Agent review loop on the unseen-city paper: three rounds, 51 answers, no new runs

Reviewers attacked, a researcher checked each point against stored results, an executor edited; then a check of the edits by hand. Scores out of 10: editor 5, 5.5, 5.5 (major revision each time); number checker 6, 5.5, 6.5 (last: minor); newcomer 6 (first round only). No fatal finding; theorem, proof and main numbers held. The last round's edits were not reviewed again by an agent.

Real defects repaired:
- The ranges of the varied signals were chosen after looking at Sites 1 to 3. The paper now says so and gives the savings apart: 15% there, 21% at Sites 4 to 6.
- With one beam per round, and with no context sweeps, the simpler BeamCount is as good or better; now stated, with the 5.4 against 8.2 to 8.7 readings of G33 (before the scenario 3 repair).
- The price of renewed sweeps (64 readings each) was missing, and so was a description of the fixed search, the safest one in recorded order.
- Training was not described well enough to repeat. It is now, with a code statement; the weights of the three main 64-beam networks are added to the repository.
- Introduction shortened, contribution on page 1, advice on which search to use.

Left open: a fresh measured site, and misses over time.

## 2026-12-29 | G47: joint picks in the Nepal cities, run once; main mark MET

The owner set the rule of G36 and D93 aside for one run ("Yes, run it once"). [G47](../Paper2/G47/REPORT.md), SIMULATED, exploratory, protocol first. 0.5 dB: 16.8 readings against 19.0 for GP-EI, 12% fewer [5, 21], 15 of 18 towers. 1 dB: level (30.6 against 30.3), mark failed. In the paper with the broken rule stated.

## 2026-12-29 | G45: many cities are NOT needed; Tempe did not cause the gain

[G45](../Paper2/G45/REPORT.md), MEASURED, exploratory. Main mark failed: 3 cities need only 3.9% more readings than 23 (10% needed), so "trained on many cities" leaves the claims. Networks that never saw Tempe need 5.19 readings against 5.20, 18% fewer than GP-EI [13, 25]; three-city networks without any Arizona city 15% fewer [10, 21]. So the measured gain also holds in a city absent from training.

## 2026-12-29 | Repository made public

At the owner's request. Checked first: no secrets in any commit, no raw DeepSense files. README opens with the current state. Code under the MIT licence (owner's choice, 2026-12-29); datasets, map data and paper texts are excluded.

## 2026-12-29 | Title shortened; joint picks in Nepal not run

Title is now "Train in Simulated Cities, Stop With Local Data: Calibrated Beam Search at New mmWave Sites", keyword "5G beam management" added; no 5G or 6G in the title because no 5G system was tested. Considered running the frozen joint picks in the four Nepal cities to fill the gap in Table III. Not done: the protocol of G36 rules it out after its failed mark, and so does D93. Only the owner can lift that.

## 2026-12-29 | Draft 3 of the unseen-city paper, reviewed by four independent reviewers

New title and goal-first abstract, self-contained text, 5G framing, about 40 findings checked and applied. The largest: the best list was wrongly charged one feedback round (E37, [G46](../Paper2/G46/rounds.py), a recount of stored results, no protocol, no mark). The correction favours the search: fewer readings and fewer rounds. Failure counts made stricter (E38). Added close prior work (Jiang and Alkhateeb 2023, Sohrabi et al. 2021, Zhang et al. 2025, Cevik and Coleri 2026, AL-Fadhli). A second check of the corrected text found twelve more points, all applied: the sentence on our other manuscript wrongly said the simulated cities were only in this paper; the four-beam loss in Nepal, the noise-free sweeps behind the simulated gain (D98) and the safer GP-EI after renewal are now in the front matter; a third failed mark of G40 is reported. Release files in `paper/unseen/submission/`. G45 still training.

## 2026-12-29 | G45 started: number of training cities; Tempe found in the training set (E36)

Owner approved ("Yes, test it"). [Protocol](../Paper2/G45/PROTOCOL.md) pushed first. 3, 8 and 23 cities, three runs each, all without Tempe; 23 cities with one tower each as a control. While preparing it: simulated Tempe was a training city, although most measured sites are in Tempe. Draft corrected at once. No result yet.

## 2026-12-29 | Review against the main goal; drift stopped

The owner pointed out drift. [Review](GOAL_REVIEW_2026-12-29.md): unseen city reached in simulation; "many cities" never tested for the current search; few sweeps only partly shown; no fresh test possible without new data. Merger around stale calibration withdrawn (D104). 5G mmWave problem, not a 6G claim. No experiment run.

## 2026-12-29 | G44: renewed sweeps help, but the network still FAILS the time-order mark

Owner approved ("Yes, test it"). [G44](../Paper2/G44/REPORT.md), protocol committed first, MEASURED, exploratory. With one new sweep per drive the network keeps misses at 12% or less at 4 of 6 sites (2 without, **5 needed, failed**; site A by 0.2 points, F with 4 later drives). GP-EI 6 of 6 and the list 5 of 6 after renewal, no mark was set for them. By the rule written before, no claim that the network keeps its target over time (D103). Seen afterwards: the fewer beams a method reads, the more it goes stale (18% misses at 4.6 readings, 5% at 11.3). Draft corrected.

## 2026-12-29 | Hostile self-review; G43: the network BREAKS its target in time order

Owner asked for a harsh critique. [Review](HARSH_REVIEW_2026-12-29.md): do not submit yet. [G43](../Paper2/G43/REPORT.md), protocol first, MEASURED, exploratory: in drive order the network keeps the 10% target at 2 of 6 sites (worst 25.1%), GP-EI and the list at 3 (**mark failed**, 5 needed). At equal misses the saving over the list is 22% [9, 35], not 27%. Abstract, results, limits and conclusion of the unseen-city draft changed (D102).

## 2026-12-29 | Statements drafted for both papers; site distances added to the journal paper

Owner asked for drafts. Funding ("no external funding", to be confirmed by both authors) and an AI-use statement naming the tools and what they did are in both papers. The sentence that the authors reviewed the content stays marked in red until it is true. The contact e-mail is left open for the owner. The OJ-COMS paper now says in its limits that Sites 1, 4 and 5 stand 38 to 153 m apart and that five of six sites are in one part of one city; no number changed.

## 2026-12-29 | Unseen-city draft 2: the missing fresh site is stated as a limit

Owner chose "State the limit". [Draft 2](../paper/unseen/main.pdf), 6 pages: abstract, setup, limits and conclusion say that all six measured sites were used before, that no fresh site was found, and why scenario 41 was not used. New and more important: the towers of sites 1, 4 and 5 (A, F, H) are 38 to 153 m apart, and five of six sites lie within about 1.1 km, so the intervals are likely too narrow. Check added after the results: counting those three as one place, the network still needs 31% fewer readings than the best list (27% over six sites) and 17% fewer than GP-EI (18%), better at 4 of 4 places. No new experiment, no powers of scenario 41 read (D101).

## 2026-12-28 | G42 step 1: scenario 41 downloaded, FAILS as a new site; powers unread

Owner approved and signed in. Beam, position and index files taken (70 MB). [Audit](../Paper2/G42/AUDIT_REPORT.md) of positions only, marks fixed first. The cars drove on the street of sites 1/2, 5 and 8/9 (closest 15, 16 and 9 m from those towers), 700 to 1,000 m from the tower position printed on the page, which must be wrong (E35). Only 4 drives, 3 usable; 10 were needed. Not used as the confirming test (D100). The unseen-city paper still has no fresh measured site.

## 2026-12-28 | Search for a fresh measured site: one good candidate, nothing downloaded

Owner said "Yes, find data". Dataset pages read, no data file opened. **DeepSense scenario 41** fits best: a tower 187 m from the nearest used one, three arrays of 64 beams, 22,500 samples, GPS, drive numbers. It is the same city and the same type of radio, so it tests a new tower, not a new city. No public outdoor set from another city with all beams per spot was found. Two pages (5G BEAMS, Vienna) could not be read. [Table](DATA.md). Next: owner's approval and sign-in, position-only audit, frozen protocol, one run.

## 2026-12-28 | G41, calibration from noisy readings only: works at 0.5 dB, ONE MARK FAILED at 1 dB

Owner asked for the work to go on without questions. Protocol first, SIMULATED, exploratory, five used cities. Context sweeps are noisy and the 19 calibration users are labelled by repeated readings, all cost counted. Misses hold (8.9% at 0.5 dB, 5.8% at 1 dB). Readings with 16 repeats: 14.9 against 14.2 with true labels at 0.5 dB; **90 against 28 at 1 dB (failed)**; 64 repeats bring it to 34 for 14,900 more readings per site. **The lead over GP-EI at 0.5 dB, 4 per round, is no longer clear** (6% [-2, 14]). Separate recheck agrees. [Report](../Paper2/G41/REPORT.md); new paragraph in the draft, abstract toned down.

## 2026-12-28 | G38 completed: three runs for every variant

The six extra 256-beam networks are trained and scored. SIMULATED, 1 dB, 4 per round: 27.1 readings for the full network, 117 without noise in training (+333% [258, 482]), 111 when the strongest reading is served (+310% [262, 387]), 36.8 without the noise level (+36% [26, 48]). At 0.5 dB +33%, +78%, +13%. All three matter by the rule fixed before; only "noise level at 0.5 dB" changed from undecided. [Report](../Paper2/G38/REPORT.md), table and text of the draft updated.

## 2026-12-28 | G38, G39, G40: what the network needs, a stronger rival, fewer local sweeps; draft updated

Owner approved the ablations ("Yes, run them") and asked for the next tasks to run overnight without questions. All exploratory, protocols first, used sites and cities only.
- [G38](../Paper2/G38/REPORT.md), one part left out at a time. MEASURED: without varied training signals 41% more readings [28, 58] (only 10% more in simulated towers); the two special parts of the network change 1% and 3%. SIMULATED at 1 dB, one run each: without noise in training, or serving the strongest reading, about 123 readings instead of 27; without the noise level 36. Two more runs each are being trained.
- [G39](../Paper2/G39/REPORT.md), expected-improvement rival (GP-EI). It is stronger than GP-UCB on average in every setting. MEASURED, 4 per round: network 5.2, GP-EI 6.3, **18% fewer [14, 24], 6 of 6 sites, mark met**. SIMULATED: network 10% to 21% fewer at 0 and 0.5 dB, **no clear difference at 1 dB**, and about a quarter more readings in Nepal with 4 per round (independent picks).
- [G40](../Paper2/G40/REPORT.md), MEASURED, fewer local sweeps. Misses hold at every budget. **Marks 2 and 3 failed:** the lead over the best rival is not clear with 3 context sweeps, and the network with 15 sweeps does not beat the list with 44. From 12 context sweeps on the lead is 18% to 23%.
- [Draft](../paper/unseen/main.pdf), now 6 pages: GP-EI is the reported rival, new section on ablations, new table on local sweeps.

## 2026-12-27 | G37, recording fault repaired in the search results; first draft of the unseen-city paper

Owner approved the draft ("Yes, write it"). While writing: G33 to G36 had used scenario 3 without the lag repair of G22 (E34). [G37](../Paper2/G37/REPORT.md), protocol first, MEASURED, exploratory, six used sites: network with 4 per round 5.2 readings in 1.3 rounds, GP-UCB 6.9, stronger list 7.1 (27% [16, 37] and 24% [21, 30] fewer). The copied threshold still fails, worst site 19.5% (28.4% before the repair). [Draft 1](../paper/unseen/main.pdf), 5 pages, with theorem, two figures, two tables. 2512.00036 read: it uses expected improvement, so it is not the source of our GP-UCB rival.

## 2026-12-27 | G36, joint picks: tie at 1 dB (MAIN MARK FAILED), clear gain on measured sites

Owner approved ("Yes, test it"). Same weights; the four beams of a round are now chosen with the earlier ones in mind, tuned on simulated training towers. [G36](../Paper2/G36/REPORT.md): SIMULATED 1 dB 27.1 against 27.3 for GP-UCB (10% needed, failed), 0.5 dB 14.1 against 18.3. MEASURED, exploratory, 4 per round: 5.7 readings in 1.4 rounds against 7.3 for GP-UCB and 7.8 in one round for the best list. The search now beats the list unless a round costs more than about 4.8 readings. Nepal not run, by the rule set before.

## 2026-12-27 | G35, published rivals: a Bayesian search beats the network in the main setting

Owner approved ("Yes, test it"). [G35](../Paper2/G35/REPORT.md), protocol first. GP-UCB with the same local sweeps, simulated tuning and calibration: SIMULATED 1 dB, 4 per round 27.3 readings against 32.8 for the network (development) and 33.9 against 37.3 (Nepal). **Marks 2 and 3 failed; the claim of 37% against the best rival is limited to our own rival (E33).** With 1 beam per round the network leads (Nepal 12% to 37%), and on MEASURED sites network and BeamCount-64 need 28% to 30% fewer readings than GP-UCB. The best-arm search 2PHT&S is far behind.

## 2026-12-27 | Search method chosen as the story; G34 and outline version 2

The owner chose the search method over the neural network. [G34](../Paper2/G34/REPORT.md), MEASURED, exploratory, protocol first: stopping per user needs 26% to 33% fewer readings than one length for all; a threshold copied from simulation misses up to 28% at a site, 19 local users bring the worst site to 10.5%; **but the search is cheaper than the best list only if a feedback round costs less than about one reading.** Novelty check: parts of the method exist (wafer inspection 2610.40421, learned refinement 2612.12723), the combination was not found. [Outline version 2](../paper/unseen/OUTLINE.md).

## 2026-12-27 | G33, search network on measured sites (exploratory), MAIN MARK FAILED

Owner approved ("Yes, train and try"). Three networks for 64 beams, trained in simulated cities only, were locked and run on the six used DeepSense sites. **Readings: network 4.47, 4.30, 4.30; BeamCount-64 (no neural network) 4.48; best list 7.77.** The saving over the best rival is 0.1% to 4.0%, 10% was needed. Misses stay near 10% at every site. Both searches read about 42% fewer beams than the best list, but use about 4.5 rounds instead of one. With 4 beams per round the network (8.3) beats BeamCount-64 (14.9) but not clearly the list (7.8 in one round). One repair before the lock (run without local sweeps). [Report](../Paper2/G33/REPORT.md).

## 2026-12-27 | Strict review and stress test of the search network (SIMULATED, exploratory)

User asked for a strict review of everything. [Review](STRICT_REVIEW.md): not ready for TWC or TCCN (nothing measured, no published rival, no ablation). [Stress test](../Paper2/STRESS_G30/REPORT.md), protocol first: with a **calibrated fallback** (its failures count in the same 10% budget) the network needs 37.3 readings against 68.1 in the Nepal cities at 1 dB, 4 per round, 45.2% fewer [41.3, 49.2], misses 8.7%; under the G31 rule 95.5 against 153.4 in the same recount. Runs 44% to 47%. Noisy local sweeps and wrong noise sizes do not break it (receiver noise: 28% to 30%). **Calibration labels from one noisy scan remove the whole saving at 1 dB.** Fresh clone could not rerun G31; [pack and check script](../history/reviewer/unseen/README.md) made, passes from a clean clone, pack not yet public. Training does not repeat from its seed. During this work the frozen protocol of G31 was overwritten by mistake for about a minute (in commit 3369d75, restored in fdb9d3d); all frozen hashes check.

## 2026-12-27 | Commit messages rewritten, all commit numbers changed

Owner's request: the project credits the owner only. A co-author line was removed from 208 commit messages. Content, author, date and order of all 210 commits are identical, but every commit number changed. Citations in reports and code were updated; [COMMIT_MAP.csv](COMMIT_MAP.csv) gives old and new numbers for logs, outputs, `Week8/frozen_commit.txt` and `review/`, which keep the old ones. A backup of the old history is on the owner's computer. Copies cloned earlier must be cloned again.

## 2026-12-27 | Reading, G32 and outline of the unseen-city paper

Owner approved ("Yes, read and outline"). Closest papers read ([list and depth](LITERATURE.md)): learned query-and-stop models (ICPE) and calibrating a whole stopping policy (BCEA) exist, and BeamCast already tests on unseen cities, so none of these may be claimed as new. The combination with calibration at the new site was not found elsewhere. **[G32](../Paper2/G32/REPORT.md), SIMULATED, exploratory:** a threshold copied from other cities misses up to 18.5% at a Nepal tower; with 19 local users the worst was 10.4%. [Outline](../paper/unseen/OUTLINE.md) written; first gap is measured data.

## 2026-12-27 | G31, one-time test in four unseen cities (SIMULATED), PASSED

Owner approved ("Yes, freeze and test"). The G30 network, frozen with hashes and protocol pushed first, was run once on 18 towers in Pokhara, Biratnagar, Bharatpur and Butwal. **All four marks met.** Main setting (1 dB, 4 per round): 95.4 readings against 151.3 for the best rival, 37.0% fewer [26.4, 46.5], 4 of 4 cities, misses 8.8%; the three training runs save 45%, 27% and 39%. At 0.5 dB, 4 per round 46.0% fewer; without noise 18.3%. With 6 or 0 local sweeps the saving stays near 35% to 38%. Separately written recheck agrees. Older methods had used these cities, so not a fully fresh confirmation; nothing measured. [Report](../Paper2/G31/REPORT.md).

## 2026-12-26 | G30, noise-aware search network (SIMULATED development)

The owner lifted the training pause ("Yes, train it"). Three training runs of a network that has seen reading noise, is told its size and chooses the beam it serves; BeamCount got the same help. **Main mark (1 dB, 4 per round) passed by all three runs:** 75.9, 111.8 and 79.5 readings against 191.5, saving 60%, 42% and 59%. At 0.5 dB with 4 per round 42% to 50%. **Mark 1 missed by runs 1 and 2:** 10.2% and 10.1% misses without noise; with calibration users redrawn 100 times the means are 9.9% to 10.1%, so this is chance (exploratory). If the rival may pick its best stopping setting afterwards, the main saving is 32% to 54%; quote that. No leak. Not a fresh test. [Report](../Paper2/G30/REPORT.md).

## 2026-12-26 | G29 and antenna-aware rival (SIMULATED development, exploratory)

- **Antenna-aware rival finished** (owner approved the side test). BeamBayes, a hand-written antenna model, found beams no faster than the kernel (9.9 against 9.6 readings on training towers) and was not taken further. BeamCount, a belief whose statistics are counted on training cities, first needed 15.5 readings with its tree stop, then 14.1 after better stop features; the network needs 10.7. That is 33% above the network, outside the 10% kill rule, so the network claim stays alive **without noise only**. BeamCount replaces KernelStop (20.4) as the main rival, and the old 48% saving becomes 25%.
- **Week20 (other agent) checked independently:** same numbers from new code, proof read, its tests pass.
- **[G29](../Paper2/G29/REPORT.md), cheap fallback:** one fresh scan, then repeats of the few beams near the top. Same bound, 1 dB cost down 6 to 9 times. With it for both methods the network saves 16.6% [-5.6, 35.3] at 0.5 dB (1 per round) and 31.0% [22.1, 37.9] (4 per round), not the 67% to 70% of Week20's follow-up. At 1 dB the network needs 90% more readings than BeamCount. Training stays paused.

## 2026-12-26 | Week20, SIMULATED development and measured manuscript review

Matched v1 vs BeamCount. At 0.5 dB v1 missed 4.607% but cost 48.00% more. Noiseless 24.62% savings reproduced. The 1 dB primary policy cost thousands of reads. Risk and cost accounting, randomized follow-up and paired batches are in [Week20](../history/Week20/REPORT.md). No training or new test sites. [Measured review draft](../paper/journal/revision/README.md) corrects retrospective alignment, noisy loss, uncertainty and target language. Original preserved.

## 2026-12-24 | Week19, simulated development
Initial tile check stopped at Paris before training. Amended test size to 94 everywhere. Trained nine MLPs and compared six other policies, 3,600 paired splits. Miss 9.01%, 34.49 reads vs nested 32.79. Hindsight saving bound 2.55% (exploratory). [Report](../history/Week19/REPORT.md). No external data opened.

## 2026-12-23 | Week18 SIMULATED external test
Approved and verified frozen sources. One OSM snapshot per city. Six towers passed eligibility. [Result](../history/Week18/REPORT.md) failed joint savings gate. Extracted NepalConfirmation.zip replay matched cached input hashes, all 1,200 split-method rows and accounting. Archive SHA256 d30413452329936b0e70546a4e6458ca8f4a9d6faee75dba62c4f02c747e1f7d.

## 2026-12-23 | E28 follow-up
- [Week15](../history/Week15/REPORT.md) post-hoc SIMULATED adjustment. 28/900 infinite Pokhara GPS3 splits. Cost rises 5.8824 for each rule. Corrected savings against Hybrid about 18.4%. G8 and G9 historical checks in history.txt.
- [Week16](../history/Week16/REPORT.md) SIMULATED dev. Nested Hybrid 31.59 vs safe coarse 43.71. New neural cost scorer fails. Sequential checks 336/336.
- [Week17](../history/Week17/REPORT.md) MEASURED development refits, five scenarios. P-named shorter on average but 10.67% misses in scenario 4. No external confirmation.
- Built a replay bundle and checked 5,780 rows in a separate extraction. Week18 protocol and code hashes frozen; no new city accessed.

# Research log

- **2026-12-23, independent review, E28.** [Checks](../history/review/check.txt) reproduce an infinite-cutoff failure. [Week14](../history/Week14/REPORT.md), SIMULATED G9 post-hoc, adds 20.776789 reads with exhaustive fallback. Both savings thresholds fail. Letter arithmetic checked from archived tables. No new locked tests or changes to frozen code.

Newest first. One entry per run, result, data change or decision. Each entry: what was done, result in one or two lines, where the files are, what it changed.

## 2026-12-19

**2026-12-25, G28 started and paused (SIMULATED, development only).** The owner asked to return to the point where the project left its goal (after G11). New idea: a model that updates its ranking after every reading, with a calibrated stop per user. On five development cities it needs 10.7 readings against 25.5 for the kernel and 20.4 for the best rival, misses 8.9%. No leak found. The owner then paused training; the noise-aware run was stopped and is lost. A strict review names an antenna-aware search without training as the most dangerous untested rival, and feedback rounds as the second problem ([review](../Paper2/G28/REVIEW.md)). Test cities untouched by the model; position files for Bharatpur and Butwal (0 and 3 m error) were generated.

**2026-12-25, authors.** Given by the owner: Saange Tamang (main author), Sulav Kandel (co-author). Affiliation given: Paschimanchal Campus (institute, university and city added by the assistant; the full line was confirmed by the owner for both authors the same day). E-mail and funding still open.

**2026-12-25, OJ-COMS template.** With the owner's approval, the official template (IEEE_OJCOMS-template-LaTex_202401.zip, 1.0 MB, SHA-256 fc7adb1d…f6a) was downloaded from template-selector.ieee.org. `paper/journal/main.tex` now uses `IEEEoj.cls`: 7 pages, no change to results or text.

**2026-12-25, G27 and draft 3 (MEASURED, exploratory).** Three checks a referee would ask for, protocol first. (a) Jackknife intervals over drives: the saving of Lookup is above zero at 6 of 6 sites (Site 2: 4.5 to 16.6%); sites as random unit 16.6 to 38.6%. (b) Modeled link rate: against the chosen fixed search only +0.1 to +1.2% up to a 20% training share, about +3% at 50%; Lookup has a longer loss tail (1.84 against 0.99 dB) and 3.3 feedback rounds against 2.0, so its time advantage is gone if a round costs more than about 2.4 readings. (c) Learned rivals of Morais et al. on the same sweeps: 8.2 (vote) and 13.5 (network) with grid and climb, against 8.0. Paper: new link section, intervals, learned rivals, method figure; all quoted numbers checked by script. Journal chosen by the owner: IEEE OJ-COMS (D82). See `Paper2/G27/REPORT.md`.

- **2026-12-24, G26: scenario 6 opened once (MEASURED, fresh site; D81).** The owner repeated the approval. New design for 12 drives (each drive tested once, 44 sweeps from the other 11, leave-one-out), rehearsed on used sites, locked, then run. **Lookup 5.6 readings against 10.6 for the chosen fixed search (47% fewer), 3.1% misses. Both marks met.** The version with a proved guarantee: 6.7 readings, 5.2% misses. One site with 12 similar drives; time order not tested. [Report](../Paper2/G26/REPORT.md). Added to the paper as Section VI. No unread measured site is left on disk.

- **2026-12-24, G20 to G25 and journal draft 2 (MEASURED, six used sites, exploratory; D77 to D80, E30).** User approved opening scenario 6 and asked for the work to go on until the usage limit.
  - [G20](../Paper2/G20/REPORT.md): scenario 6 has only 12 drives, the frozen test needs 45. **Powers not read, test not run.**
  - [G21](../Paper2/G21/REPORT.md): most of the "drift" at B is the 6.5 m lag of scenario 3, known since P0 and overlooked in G12 to G19. Never-refreshed misses 29.2% as recorded, 15.5% without the lag.
  - [G22](../Paper2/G22/REPORT.md): everything quoted in the paper repeated with the lag removed. Lookup now saves 11 to 41% at 6 of 6 sites (B 11%); target missed without refresh at 2 of 6 (B, F); one sweep per vehicle keeps 5 of 6.
  - [G23](../Paper2/G23/REPORT.md): leave-one-drive-out calibration is 7% shorter in random splits, 18% when rolling, but has no proven guarantee.
  - [G24](../Paper2/G24/REPORT.md): keeping all old sweeps in the map is 9.4% shorter than the window and as safe; adaptive conformal inference needs more readings.
  - Sensitivity (G22 part d): with the best lag removed in every scenario the savings are 12 to 40% and the site counts do not change.
  - [G25](../Paper2/G25/REPORT.md): independent rebuild agrees on identical splits, but 100 splits were too few (means moved by up to 8%). **Tables I and II of the paper now use 500 splits; savings 11 to 37% instead of 11 to 41%.**
  - [Draft 2](../paper/journal/README.md) with [submission files](../paper/journal/submission/CHECKLIST.md).

- **2026-12-24, G15 to G19 and journal draft 1 (MEASURED, six used sites, exploratory; D76).** User asked for continued work without questions.
  - [G15](../Paper2/G15/REPORT.md): Lookup beats the best search without position that uses the same 44 sweeps at 5 of 6 sites (17 to 41% fewer readings, none at B). C1 stands.
  - [G16](../Paper2/G16/REPORT.md): 12 + 19 sweeps are enough at 4 sites; 0.5 dB reading noise is tolerated; **in drive order Lookup misses its 10% target at A (13%), B (23%) and F (17%)**.
  - [G17](../Paper2/G17/REPORT.md): rolling window with one sweep per drive keeps 5 of 6 sites within the limit (B 29% to 10.5%); F (4 later drives) fails.
  - [G18](../Paper2/G18/REPORT.md): position order of Va et al. is as good as Lookup; a calibrated position list without grid and climb (17 to 19 readings) loses to a fixed search (11.3).
  - [G19](../Paper2/G19/REPORT.md): refreshing map or calibration alone also repairs B; claim holds at 5% target and 0.5 dB, **fails at 3 dB (3 of 6)**.
  - [Draft](../paper/journal/README.md) with proof and number check. [G20](../Paper2/G20/PROTOCOL.md): protocol for scenario 6 drafted, not run, scenario not opened.

- **2026-12-24, G14 (MEASURED, six used sites, exploratory; D75).** Search length copied from five other sites against 19 local calibration sweeps. Lookup: copied fails at 1 of 6 sites (B, 26.8% misses at a 10% target), so by the stop rule the claim that copied settings fail is dropped as a main claim. Local fails at 0 of 6 for all four methods; copied at 1, 2, 2 and 1. [Report](../Paper2/G14/REPORT.md).

- **2026-12-24, journal outline (D74).** [Outline v1](../paper/journal/OUTLINE.md): lead method Lookup, five claims with evidence and weakest point, eight gaps, stop rules. New related work noted: Va et al. 2018 is close to our Lookup. No experiment was run.

- **2026-12-24, G13 (MEASURED, frozen repeat on used sites 5, 8/9, College Ave; D73, E29).** Kernel wins at 5 (5.5 against 7.1) and 8/9 (6.5 against 7.3), loses at College Ave (9.0 against 6.6 for Lookup); 0 of 3 wins at the development sites with the same design. No dependable edge of the kernel over simple calibrated rivals. Kernel and Lookup need 17 to 63% fewer readings than the calibrated model-free search at 6 of 6 sites, misses below 9%; a borrowed fixed search misses 23% at 8/9. [Report](../Paper2/G13/REPORT.md).

- **2026-12-24, G12 (MEASURED, development sites, D72).** Kernel method with safe calibrated search, 25 local + 19 calibration sweeps, 10% target. Readings kernel / best rival (Point): A 6.3 / 9.2, B 10.8 / 11.6, E 6.3 / 7.5; misses 5.3, 7.6, 7.1%. Win (10% fewer) at 2 of 3 sites: "it depends". With 6 sweeps 1 of 3. [Report](../Paper2/G12/REPORT.md).

- **2026-12-24, G11 (SIMULATED, D71): the network is not needed.** Kernel and GP rivals tuned on the 12 training cities, safe nested search for all. Pokhara, 25 sweeps: kernel 27.5, Ray2 27.7, GP 30.6, Hybrid 35.2, model-free 52.1 readings. Biratnagar: 36.9, 35.2, 41.1, 39.9, 61.1. E28 confirmed by recount; G9 fails its savings marks after the repair, G10 still passes. [Report](../Paper2/G11/REPORT.md). Week 19 report checked against its files: numbers match.

- **2026-12-23, G10 PASSED (SIMULATED, D67): the locked Pokhara test.** Frozen model of 12 cities, nine towers, 3 m error, 25 sweeps: 27.0 readings against Hybrid 34.4 (21.5% fewer [13.7, 30.4], 9/9 towers) and model-free 50.2 (46.2% fewer), miss 9.1%. Holds with 6 sweeps (18.0%) and with other height guesses (17.4%). Without sweeps no clear gain. The map adds only 3%, and US-trained weights do nearly as well. Three of nine grid points qualified, the minimum. [Report](../Paper2/G10/REPORT.md).

- **2026-12-23, G10 protocol written (D66), Pokhara still locked.** Frozen G9 model, one map file, up to four grid-chosen areas and 12 towers, marks fixed ([protocol](../Paper2/G10/PROTOCOL.md)). The code refuses to fetch or build without `APPROVED`. Checked on Biratnagar: G9 numbers repeat exactly. Break-even of the 25 local sweeps there: 297 requests per tower. A leftover shell of the first G8 run (idle for 4 h, no effect on results) was stopped.

- **2026-12-23, G9 result (SIMULATED, D65).** Frozen Ray2 (12 Sionna cities) tested once in unseen Biratnagar, 3 m position error, 25 sweeps: 31.8 readings against Hybrid 36.6 (13.1% fewer, 3/3 towers) and model-free 53.4 (40.4% fewer), miss 9.3%. One-city marks met; two-city gate inconclusive. 6 sweeps: 9.6% fewer, 2/3 towers. No sweeps: no gain. The map itself adds only 5.9% at 25 sweeps. User declined further downloads; amendment 2 withdrawn. [Report](../Paper2/G9/REPORT.md).

- **2026-12-23, G9 on hold (SIMULATED, D64).** Sionna-only set: 12 training cities traced (36 towers, most users blocked at 27 of them; Varanasi dropped, map incomplete), Ray2 with and without map trained (three seeds each) and frozen (`Paper2/G9/FROZEN`). Gate city Darjeeling fails the map rule (7% of the centre mapped, 15% needed), so the gate would be inconclusive. Biratnagar was not traced. Amendment 2 proposes a replacement in a fixed order (Thimphu, Gangtok, Dharan), waiting for approval.

- **2026-12-23, G8 (SIMULATED, D63).** Model trained on 16 DeepMIMO cities without New York, tested on New York in Sionna and in DeepMIMO. First run: readings order held in Sionna, misses over the limit (12.3 / 11.5%, limit 10.7%), so not passed. Cause: flaw in our calibration since G4 (E27). Corrected, post hoc: Ray2 35.8 readings against Hybrid 43.6 in Sionna (17.9% fewer), 33.2 against 39.4 in DeepMIMO (15.7%), 3 of 3 towers, misses 9 to 10%. G4 gate towers corrected: 10.3% and 23.0% saving; the G4 verdict (failed) stays. Report: `Paper2/G8/REPORT.md`.

- **2026-12-23, G7 failed (SIMULATED against SIMULATED, D62).** Sionna against DeepMIMO on the same New York tile: line of sight 99.7% equal, visible users 90.6% within 1 dB, **blocked users 23.1%** (40% needed; Lookup 42%). OSM footprints match DeepMIMO's buildings to 0.08 m (median). Not chance: Sionna agrees with itself for 96.5%. DeepMIMO's scene files hold simplified outlines, not the traced walls. Setup errors found and repaired before the full runs: missing pavements, ground material, one reflection too many. Kathmandu not built. Report: `Paper2/G7/REPORT.md`.

- **2026-12-23, G6 stage A failed (SIMULATED, D61).** Adding 13 DeepMIMO 3.5 GHz cities (30 sectors) to the 11 US training cities saves 0.8% readings on the dev cities (28.9 against 29.2; 2% needed). The five closed gate cities were not opened. Found on the way: DeepMIMO stores buildings as convex outlines, which broke the maps of Rome and parts of other European scenes; repaired by amendment 1 before training. Report: `Paper2/G6/REPORT.md`.

- **2026-12-23, G5 and G6 data (SIMULATED, D60).** G5: training Ray2 with position errors passes its rule on the dev cities. At 3 m error 29.6 readings against 33.8 for Hybrid (12.4% fewer) and 31.2 for the old Ray2; exact positions cost 0.5%. G6: 20 DeepMIMO 3.5 GHz city scenes downloaded (user approved), split fixed first: 1 frequency check, 14 training, 5 closed gate cities. New York check: the 3.5 GHz best beam is within 1 dB at 28 GHz for 75 to 92% of blocked users. Concern: 11 of the 14 training scenes have one tower and no scattering, so few blocked users have signal. See `Paper2/G5/REPORT.md`, `Paper2/G6/README.md`.

- **2026-12-23, G4 complete (SIMULATED, D59).** Three design rounds on four dev cities, recipe frozen, one gate run on San Francisco and Columbus. Learned Ray2 average: 20.3 / 8.0 readings; untrained Hybrid rule 22.5 / 10.4; model-free search 42.0 / 34.6. **Gate P2 fails** (9.6% in San Francisco, 10% needed), P1 and P3 pass, P4 fails. Afterwards: 3 / 6 / 10 / 15 training cities give 18.1 / 17.8 / 16.3 / 15.2 readings; a 3 m GPS error removes the model's advantage; missing buildings and unknown heights hardly matter. Report: `Paper2/G4/REPORT.md`.

- **2026-12-23, plain-language report and first G4 result (SIMULATED).** `docs/FULL_STORY.md` and PDF explain the whole project for a non-specialist. G4 stage S1 is partly done: RayNet (first version, 11 training cities) needs 38.8 readings on the four dev cities with 25 local sweeps, against 28.4 for the untrained rule "point if visible, else lookup", 32.0 for lookup and 46.6 for the model-free search (`Paper2/G4/s1_partial.txt`). It gains little from local sweeps (41.4 to 38.8), cause unknown. MapNet, U-Net and the no-map version are still training. No conclusion about S1 yet.

### 2026-12-23 Letter drafted; E17 robustness (MEASURED, post hoc) — paper/label, BM/E17
- Full 4-page draft: [paper/label/main.pdf](../paper/label/main.pdf), framed as a study of limits, as the user asked. Every quoted number is recomputed by `check_numbers.py`.
- Lead comparison is now P-named (8 of 11 below the floor), not the better of two variants (P-skip1, 9 of 11).
- E17: 8 of 11 at matching radius 0.1, 0.25 and 0.5 m. But 4 of 11 at a 5% miss target or 0.5 dB tolerance. Plain-loop recomputation matched for scenario 7.
- Reading: SCAN-BEST (v1) and the entropy-bound paper have no floor of this kind. A Rényi bound by Sason and Verdú implies ours for fixed list length, so the mathematics is credited to them.

### 2026-12-23 E16 beam lists against the named-beam floor (MEASURED; dev, frozen run, post hoc checks) — BM/E16
- New covering method (P-cover) **failed** its frozen test (F3: 1 of 6, 4 needed; 17.4 beams at scenario 5) and is dropped.
- Simple power-aware lists are 2.0–4.7 times shorter than named-beam lists with the same type of model and rule, and shorter than any named-beam list could be in 9 of 11 scenarios (P-skip1; post hoc). Price 0.10–0.45 dB.
- Near-optimal conformal beam sets are prior work (SCAN-BEST, Shafiei; AL-Fadhli et al. on DeepSense in preparation). The floor was not found elsewhere so far. Ceiling credited to Cover–Hart 1967 (E25).
- E16b: with 16 beams power-aware lists are below the floor in only 4 of 11 (needed 6), so the message is limited to closely spaced beams. The pair floor is tighter than a Fano entropy floor in 33 of 33 simulated cases (77% against 58% of the true size).
- Letter outline rewritten around the floor.

### 2026-12-23 E14 kill test and E15 check of a published result above our ceiling (MEASURED, exploratory) — BM/E14, BM/E15
- E14: averaging 5 sweeps gains at most 0.03 dB over one (stopped cars). Method "sweep again or accept" killed by the pre-set rule; prior work is crowded too. Trusting one sweep costs under 0.05 dB.
- E15: an IEEE Access 2025 paper reports 82–90% top-1 against our 42–64% ceiling. Its stated input includes all beam powers, so the ceiling does not cover it. GPS-only sequences stayed below the ceiling in 5 of 5 dev scenarios. Published numbers not reproduced.
- Released code of arXiv 2205.09054 splits by random sample; its scores become a side note.
- Letter outline written: paper/label/OUTLINE.md.

### 2026-12-23 E13 beam gaps in commercial 5G (MEASURED, descriptive) — BM/E13
- Northeastern dataset downloaded (owner approved). Best and second-best SSB beam are within 1 dB in 11–23% of reports, median gap 2.8–4.0 dB; DeepSense with 64 beams: 95–100% and 0.05–0.21 dB.
- Outcome "mixed" by the pre-set rule. The label problem is mainly one of narrow, closely spaced beams. No repeated sweeps in this data, so it is not the second dataset we need.

### 2026-12-23 E12 label ceiling with wider beam spacing (MEASURED, descriptive) — BM/E12
- Ceiling on position-only top-1 rises from 0.42–0.64 (64 beams) to 0.65–0.89 (16 beams). Q1–Q4 held in 11 of 11, but Q2's bar was easy. Overlap is a major cause; what remains matters at scenarios 3, 4, 7, 8, 9 and hardly at 1, 32–34.
- Correction to E11's wording: power is stable for stopped cars, not between drives (within 1 dB 0.55–0.97).
- Prior work: no measured or derived ceiling found in four more papers (some only partly read). Dataset search: see DATA.md. Email to the Sacramento authors drafted, not sent.

### 2026-12-23 E11 how reliable is the best-beam label? (MEASURED; dev exploratory, then frozen repeat) — BM/E11
- Two drives at the same spot name the same best beam in only 18–41% of cases. No position-only model can exceed 42–64% top-1 (11 scenarios); published networks are all below this.
- Frozen predictions on 5, 8, 9, 32–34: P1–P4 hold in 6 of 6; P5 in 2 of 3 (scenario 33: 98.8%, needed 99%).
- Stopped cars at College Ave: sweeps 0.1 s apart agree in 40–63%, so even camera, lidar or radar is capped at 63–80% there. The named beam is still within 1 dB 98.8–99.5% of the time.
- Any 90% set for the named beam needs at least 2.0–4.6 beams on average, whatever the model. Four attacks passed.

### 2026-12-23 E10 borrowed against local calibration with reading noise (MEASURED dev + added noise) — BM/E10
- N0: noise estimate 0.18 / 0.26 / 0.09 dB → primary 0.2 dB.
- Outcome 4: H1 holds (local calibration safe), H2 fails (borrowing unsafe at E only), H3 fails (22.4 readings at E). Our prediction that one-sweep calibration breaks was wrong at 0.2 dB, right at 0.5 dB.
- A 13-reading untrained search misses less with fewer readings at all three towers.
- Check 2 failed at 0.5 dB because of the read-everything fallback; explained and reported as a departure from the protocol.

### 2026-12-23 E10 protocol written, not run — BM/E10/PROTOCOL.md
- Borrowed against local list length with noisy readings: three practical calibration rules (one sweep, two sweeps, added noise), 24 networks, noise size estimated from the data first, four outcomes fixed.
- Corrects Review 4: equally noisy calibration does not by itself guarantee the true miss rate.

### 2026-12-23 Review 4 (EXPLORATORY) — BM/REVIEW4
- Verdict: reject, stop the evaluation paper. Reading noise of 0.3 dB pushes the best all-round network over 2% at all towers; 3 readings are 0.13% of airtime; the grid start matters; the claim changed three times on the same towers.
- S8, the original question: borrowed list length over target for 35 of 57 learners at E, 16 of 45 at A, 1 of 43 at B; calibrated worst miss 0.023.
- Advice: return to borrowed against local calibration, add reading noise, read prior work, find new sites.

### 2026-12-23 E9 stronger learners (MEASURED dev; one group pretrained on SIMULATED) — BM/E9
- Outcome 2, "it depends": at the 2% target networks save 3 / 2 / 0 readings at A / B / E. E8's loss at E was a training problem.
- Binding rule gave +16 at A, an artefact at zero misses; at-target comparison added after the smoke run, before full results.
- Training took 54 min, not the 10–15 estimated.

### 2026-12-23 E9 protocol written, not run — BM/E9/PROTOCOL.md
- 62 learners (sizes, goals, augmentation, sequential, trees, simulated pretraining, local adaptation) against the same 925 searches; fixed and calibrated lists; three outcomes fixed in advance.
- Found while writing: E8's network with a fixed list of 2 saves 3 readings at A and B (10 against 13). Notes added to the E8 report and the outline. Tower E decides E9.

### 2026-12-23 Outline of the evaluation paper — paper/eval/OUTLINE.md
- One message, letter length. Main gap: only one small network was tested (G1), which could overturn the message. Prior-work check was quick and inconclusive; nothing with the same message found.
- Order: prior work and stronger learners first, then beam overlap and noise, then one unseen test (scenario 6, needs owner approval).

### 2026-12-23 E8 untuned ranker vs best simple search (MEASURED dev) — BM/E8
- Gate FAIL at all towers: saving +1.01 / +1.84 / −7.48 readings (A / B / E), 2 needed. H2 validity PASS, H3 drive order FAIL. Expected pass at A and B was wrong.
- Winner: every 6th beam from index 1 plus parabola interpolation plus 2 beams = 13 readings, miss 0.0097 / 0.0018 / 0.0011, no training or calibration (best of 925 on the same data; classical trick).
- Network far better at 9–12 readings at A and B, far worse at E. Post-gate check with shifted grids: same conclusion.
- Decision per protocol: no general method claim; next is a negative evaluation paper.

### 2026-12-22 Review 3: five strict reviewers + supervisor, with stress tests (EXPLORATORY) — BM/REVIEW3
- Verdict: do not submit (3–4/10). New model-free baselines: C5/C6 (17 readings) miss 0.1–0.7% at all five towers; 14-reading binary search beats P at tower E and is level with it at College Ave; every-4th-beam grid ties F8 at College Ave.
- The 6-sweep fine-tuning hurts at all dev towers. Without it, conformal K needs 12.2 / 10.9 / 18.4 readings (A / B / E) instead of 16.1 / 14.4 / 20.6: best current lead, needs its own protocol and new data.
- College Ave power looks compressed (12–13 beams within 1 dB for the strongest signals). Naive beam trackers did not work well.
- Claims 3 and 4 suspended; ERRATA E16–E20. College Ave use here was post hoc and descriptive.

### 2026-12-22 E4 one-shot confirmation on College Ave (MEASURED, unseen; owner approved) — BM/E4
- Order: final protocol fcf2863 → reviewed, frozen code 340562d → beam files extracted, data checks → one run → raw output committed abd7273 → independent recompute (108,000/108,000 rows match).
- C-H1 validity CONFIRMED: miss 0.0156 / 0.0074 (CA1 / CA2), target 0.02. C-H2 ranking beats coarse at 16 readings CONFIRMED: 0.0086 vs 0.0216, 0.0022 vs 0.0125. C-H3 trade-off passed (15.3 / 16.0 readings) but Holm p 0.0505, not statistically established. C-H4 phone reports FAIL (26.1 / 22.9 amortised), as expected. C-H5, C-H6 PASS.
- Weakening results: borrowed K was valid here; fixed top-8 missed less than conformal K; coarse search is no worse in mean loss; arm T is within one session.
- Draft changes before any beam data: missing-beam rule (documented NaNs would have aborted the draft), fit-sweep contradiction, SE and p-value definitions.
- Correction: scenarios 32–34 have 11,655 samples, not 10,655 as in the 2026-12-19 entry below (adding error).

### 2026-12-22 E7 report noise, pooled baseline, overhead (MEASURED dev) — BM/E7
- A-H1 PASS but via near-exhaustive lists: σ=2 dB report noise → 39.5/51.2/57.0 readings (A/B/E), miss ≈0; noisy reports mis-certify 43–59% of sweeps, lemma broken 6–8%. B-H1 PASS 2/3: POOL A/B over-read (~33–35), E under-covers 0.029. Overhead: LOCAL < C4 only s1–s4 with H ≥ 2000.
- Ledger: noisy-report calibration safe but not cheap; pooling ≠ per-site control. E4 C-H4 expected to fail (stated before data).

### 2026-12-22 Draft v1 + mock review 2; E4 draft revised (no College Ave beam data read)
- Draft v1: E6 added, overclaims removed, Lemma→Remark, recomputed numbers. Mock review 2 (TMLCN R1): 5/10 major revision; 43 numbers checked, 1 wording fix.
- E4 draft: arm T made feasible (first 23 drives early; old 50% rule gave 16–17 < 23); confirmatory family C-H1..H3 with Holm-adjusted bootstrap p; C-H4 labelled hypothetical 1 dB reports; floor-subtracted, per-draw, ONE, per-drive weighting descriptive.

### 2026-12-22 Mock review 2 (TMLCN Reviewer 1) — paper/bm/MOCK_REVIEW_2.md
- 5/10, major revision. 43 numbers checked against E0–E6 summary/REPORT/REVIEW; 1 wording mismatch fixed in DRAFT Sec. VI-B (arm-T ONE: 26/25 are early drives left after 6 fit drives, of 32/31). Logged as DRAFT CHANGES item 19.
- Top asks: run E4; make ONE primary and check drive-length weighting / exchangeability; confirmatory vs descriptive hypotheses with Holm; 3GPP overhead model, 2 dB standard reports cannot certify 1 dB, floor-subtracted KPI co-primary; one shift-aware baseline (multi-environment CP).

### 2026-12-22 E6 reviewer asks (MEASURED dev) — BM/E6
- A-H1 PASS: BM-Case1 borrowed K under-covers tower E (0.054, 2.7× α), over-reads A/B (~42 vs ~15). B-H1 PASS: one sample per drive valid, no extra cost (arm R). B-H2 vacuous (our error: PAC needs n≥57). Per-draw P(miss>0.04) 5–12%. C-H1 FAIL 0/5: on 16-beam codebook network needs 11–14.5 vs coarse 10 readings (but 1.2–1.6% vs 4.8–7.6% miss s1–s4).
- Claims ledger updated: efficiency only for oversampled codebook; average-not-per-draw guarantee.

### 2026-12-22 Paper draft (BM-Case1) and mock review 1 — paper/bm/
- DRAFT.md written from BM/CLAIMS.md; every number traced in NUMBERS.md; E4 placeholders. Mock review (TMLCN Reviewer 2): 4/10, major revision; 26 numbers checked, 1 mismatch fixed (E2-H2 range +10.55).
- Top asks: run E4; borrowed-K failure in the BM-Case1 setting on measured data; non-oversampled codebook baseline; per-draw risk / one-sample-per-drive calibration; novelty positioning. Next: E6 protocol for the measured-data asks.

### 2026-12-22 E5 SNR-Mondrian BM-Case1 (MEASURED dev) — BM/E5
- Per-observable-bin K (Set-B spread <6/6–12/≥12 dB), α .10, n 19. 83 s; checker matched 108 split-settings exactly.
- H1/K3 PASS (bins ≤ α+0.03) but via conservative max-score/fallback rule (fallback 60% A-O1, 96% B-O2). H2 PASS 3/3 but confounded by 2–2.5× readings; tower E 3–6 dB true bin still .145. H3 FAIL 1/5 (+9–19 readings s1–s4). H4 PASS.
- No true-SNR control claim; tower E near-floor failure stays a limitation.

### 2026-12-22 E3 simulation rebuild + BM-Case1 on 51 SIMULATED towers — BM/E3
- Fixes: 16-element 64-beam codebook, 6-candidate yaw, per-tower floor U[-6,0] dB vs median peak, 0 dB coverage cut. 15.7 min; checker rebuilt 240 users' beams and 30 pipeline numbers exactly.
- H1 PASS at edge (2 beams within 1 dB) but floor reference ~35 dB too low (checker M1) → high-SNR stress test, not DeepSense-like. H2 FAIL → **K5 triggers**: drop sim heterogeneity claims (borrowed >4% at 3/51 towers, all 7 settings). H3 PASS (local miss 0.010–0.020 every tower). H4 PASS 78% (<20 readings, miss ≤ C4+0.02). H5 PASS 50/51 (fixed top-8 beats C8).
- Fine-tune on 6 users lowers top-1 0.59→0.22 (frozen E1 settings; limitation).

### 2026-12-22 E2 censored-report calibration (MEASURED dev) — BM/E2
- Calibrate E1's K from top-N reports with q-dB differential RSRP; probes amortised over H requests. 1.8 min; independent check 8,400/8,400 rows.
- H1 PASS (miss 0.05–0.15%), H2 FAIL 0/5 (+10.6–13.8 readings), H3 FAIL 0/5 (27–35 amortised vs C4 20), H4 PASS, H5 PASS (0 violations in 7.9M).
- Protocol design error: primary q=2 dB > x=1 dB certifies only the best beam (= top-1). Exploratory: top-4 with ≤1 dB resolution → 16.3–16.8 readings, ~17.5–18 amortised at H=2000 (s1–s4); s7 loses. Pre-registered decision applies: efficiency claim limited to "given a calibrated cell".

### 2026-12-22 E1 conformal BM-Case1 top-K (MEASURED dev) — BM/E1
- B8 + NN (cross-tower pretrain, 6-sweep fine-tune) + conformal K (n=49, α=0.02): miss 0.9–2.2% at 14.7–15.7 readings (s1–s4), 2.0% at 21 readings (s7). C4: ~0% at 20; C8: 6–10% at 16. NN fixed top-8 at 16 readings: 0.3–1.4% (s1–s4).
- H1/K1 PASS 4/5 (K1 not triggered) but margin = α: no "matched-KPI win" claim; honest trade = ~20–25% fewer readings for 1–2% misses. H2 PASS 5/5, H3 PASS 4/5, H4 PASS 5/5, H5 FAIL s1 (per-tower guarantee).
- Independent check matched 600/600 numbers. Next: E2 censored calibration.

### 2026-12-22 E0 corrections re-analysis (MEASURED dev) — BM/E0
- Fixes: cross-fit, floor rounding, 2000 splits, two-level CI; new seeds. 13.4 min. Independent check reproduced 30,000 values.
- H1/K2 PASS: borrowed misses α both ways for both rankers (lookup B .137, E .048; transfer A .058, B .148). H2 PASS (sanity). H3 FAIL: order-forward tower B transfer .145. H4 PASS thin (E ≥6 dB .179, 3% of samples). H5 FAIL uninformative (mis-specified reference).
- Coarse4 0–0.2% miss at 20 readings beats all lists. Next: E1 (BM-Case1, kill rule K1).

### 2026-12-22 Whole-project audit (17 agents: 8 auditors, 8 verifiers, 1 synthesis)
- 48 findings, all confirmed or partly confirmed by verifiers: 1 CRITICAL, 14 MAJOR (deduplicated), 21 MINOR. No bug breaks a conformal guarantee.
- CRITICAL: conformal lists dominated by coarse-to-fine search on readings and misses (MEASURED dev).
- Errata E1–E15 in `docs/ERRATA.md`; correction notes added to 13 reports; README/STATUS/PROJECT flagged. Files: `Paper2/AUDIT/`.
- Recommended reformulation and venue odds in SYNTHESIS §5 (awaiting user decision).

### 2026-12-22 G2-c product certificate (SIMULATED 51 towers + MEASURED dev, descriptive)
- C1 FAIL (2/27 cells beyond bound+2SE; 17/27 point estimates above bound), C2 PASS, C3 FAIL, C4 PASS (by construction), C5 PASS (local conformal V 0.212 at ε=0.05).
- Diagnosis (exploratory): source-rank term inflated because 9 fresh cities are harder (oracle 36.5 vs 30.9 beams); all-51 exchangeable pooling within bound; city permutation p=0.07.
- MEASURED dev towers (K=2, n=9): local conformal exceeds β in 12–22% of splits on all 3 towers; PC 2–11.5% for +0.1–5.3 beams. Descriptive.
- Files: Paper2/G2/g2c*.py, g2c*_summary.txt, REPORT_G2c.md, REVIEW_G2c.md. Decision D35.

### 2026-12-22 DeepMIMO extension: 9 more train cities (SIMULATED)
- User approved. Downloaded city_1, 6, 7, 8, 10, 12, 14, 15, 18 (28 GHz); built 256-beam files with `Paper2/G1/build.py` (now takes extra city names as arguments). 51 towers in 17 cities. New towers unanalysed (fresh for G2-c). Disk 17 GB free.

### 2026-12-22 G2-a run (SIMULATED, 24 towers, development) + theory + College Ave L3
- `Paper2/G2/g2a.py`, 150 s. Primary (64 beams, lookup, ε=0.1, δ=0.1, K=21): SC-PAC per-site violation 0.058–0.068, lists 31–43; local conformal n=9: V 0.097, list 35.8; borrowed V 0.104; one-point-per-tower V 0.140; site-CRC V ≤ 0.013, lists 45–50.
- Verdicts: H1 PASS (weak), H2 FAIL (borderline), H3 FAIL, H4 FAIL, H5 PASS (by construction), H6 PASS → valid, not efficient (D33).
- ε=0.05 (descriptive): local conformal V 0.177, borrowed 0.181, SC-PAC 0.057 (43.9 beams).
- Theory (`theory.md`): Theorems A, B proved (credited, not new); A3 refuted; product frontier (1−α−ε)^n/(K+1) ≤ δ proved (scale-free), sharpness at M=64 open.
- Adversarial review (`REVIEW.md`): independent reimplementation matched 2,520/2,520 rows; no FATAL; major limits: city clustering, tile vs user weighting, low-power H1 rule.
- College Ave L3 (`L3_AUDIT.md`): blind audit, one independent site, 64 sequences.

### 2026-12-21 G2 scoping (4 parallel agents) and G2 protocol
- Scoping notes in `Paper2/G2/scoping/` (literature, reviewer, data, method). All exploratory; data note used the 24 simulated dev towers (SIMULATED).
- Key: Shafiei, Zhou, Zeng arXiv 2612.30613 (18 Dec 2026, verified) uses the same 1 dB rank score with a single-site PAC rule, simulated, one tower, no shift. Per-site guarantees across towers remain open.
- Data: per-tower 90% score quantile varies 10-16x across 24 towers; pooled borrowing valid on average but 10-13 of 24 towers under-cover (worst 22-30%). Local n=9: miss > 0.15 in ~18% of draws.
- Protocol `Paper2/G2/PROTOCOL.md` committed before code (D32).
- College Ave zips (scenario32/33/34_new, user-downloaded) linked into `data/deepsense/` (no copy: disk 96% full). All three pass `unzip -t`; counts 3235/3981/4439 match pages. Contents not read.

### 2026-12-20 Collaborator onboarding: README, status report, GitHub
- Rewrote `README.md` (status, project tree, experiment table, rules, setup, data sources).
- Added `docs/STATUS_REPORT.md` and `docs/STATUS_REPORT.pdf` (plain-language: what was done, splits, hardware, honest assessment, next steps, how to collaborate); PDF built by `docs/build_status_pdf.py` (headless Chrome, no extra packages).
- Repository pushed to a private GitHub repository for a collaborator. No data pushed (`data/`, `Week1/data/` stay gitignored). No results changed.

### 2026-12-20 G1-a map-model feasibility check (SIMULATED, DeepMIMO R256): NO-GO
- Downloaded 6 DeepMIMO cities (~192 MB, approved). `Paper2/G1/build.py`, `feasibility.py`.
- Map CNN (3.86 M params) trained on 18 towers / 6 cities (179k users); tested on San Francisco A and Columbus.
- Guided search with fine-tuned map model saves 23% (Columbus) and 5% with miss 12.0% (San Francisco) vs model-free search → NO-GO (needed ≥30% both).
- Model direction error median 7–40° (needs ~2–5°); map beats position-only; local lookup on 19 sweeps saves 51% at Columbus.
- Miss slippage when structure/fallback chosen on the same 19 sweeps (10.8–12.0% at San Francisco).
- Per protocol: scaling stopped; decision returns to user.

### 2026-12-20 G1 started (D29: TCCN): city registry frozen, G1 protocol written
- `Paper2/G1/CITIES.md` (hash in D30): 21 DeepMIMO + 20 Sionna/OSM cities by layout class; Pokhara + 9 others locked as test.
- `Paper2/G1/PROTOCOL.md`: G1-a map-model feasibility check (6 DM train → San Francisco A, Columbus; R256; GO if ≥30% fewer readings than model-free search at both val cities and beats position-only), method fix (capped score + model-free fallback), downloads listed.
- Waiting: approval to download 6 DeepMIMO cities (~210 MB).

### 2026-12-20 G0-a D4′ check: kill rule FAIL again → D4 becomes characterisation; TCCN target (pre-registered outcome)
- Pre-registration 80d94f1, code `Paper2/G0/d4p_check.py`.
- Guided adaptive search / B′ = 3.1–7.6 (no cell ≤ 3) → FAIL. B′ valid everywhere (P4′ PASS). P2′ holds: guided search keeps its saving flat as beams narrow (σ=5°: 0.46→0.40) while list loses ground (0.54→0.82).
- Guided adaptive search beats calibrated list at σ ≥ 2°, N ≥ 32 (256 beams, σ=5°: 14.9 vs 31 readings).
- Problem: with n_cal = 19 its k* score has heavy tail → infinite cutoffs, 29–157 readings. Needs bounded/normalised score.
- Week-3 gate per plan: headroom PASS, theory FAIL → reframe branch.

### 2026-12-20 G0-a D4 sketch + numerical check: kill rule FAIL as stated
- Statement/predictions committed first (049c91d). Check `Paper2/G0/d4_check.py`.
- Kill rule fails: model-free search/bound 2.7–3.4; model bound ~1 reading (overlap double-counting) → ratio up to 44. P4 holds (bound valid, never beaten).
- P2 false: for fixed angular error, the fraction saved by a calibrated list shrinks with narrower beams (σ=5°: 0.54→0.88 synthetic; 0.49→0.82 DeepMIMO); adaptive search grows only 1.6×/doubling.
- Findings: model must reach σ ≲ 2–3° at 256 beams; method should be model-guided adaptive search with conformal stopping; synthetic matches DeepMIMO.
- Next: D4′ (union-measure bound + refinement term; adaptive achievability), pre-registered before checking.

### 2026-12-20 G0-c headroom pilot (SIMULATED, DeepMIMO New York + Phoenix): gate PASS, with sanity flag explained
- Downloaded `city_4_phoenix_28` (36.6 MB, user approved).
- Coarse calibrated search 18/32/55 readings at 64/128/256 beams; near-perfect model (σ=2 dB) 3–4; headroom 0.87–0.93 at 128/256 → PASS.
- Sanity flag: 64-beam headroom 0.85, not small. Explained: P0 on DeepSense also had 50–70% oracle ceiling; P0 failed on achievability. Protocol expectation was mis-stated; disclosed.
- Realistic position-only lookup is worse than coarse search, more so at narrow beams; crude 8 dB-error oracle still saves 27–55%. Main risk = achievability of a map model.
- Week 13 coarse-first search falls back 41–97% at narrow beams; Paper 2 method must be model-first.
- Files: `Paper2/G0/` (headroom.py, results.csv.gz, summary.txt, run.log, REPORT.md).

### 2026-12-20 G0 started (D25 approved): D4 literature first pass, inventory, headroom-pilot protocol
- D4 bound in our form (α miss guarantee × oversampling × model spread) not found; ingredients exist (noisy 20 questions / Fano, Tsiligkaridis et al. 2014). Risk medium.
- New closest competitor for C2: Deng et al. arXiv 2611.07306 (few-shot conformal beam sets, 128 beams, QuaDRiGa simulated) — baseline + cite.
- DeepMIMO: 20 US cities at 28 GHz (all US); New York has 3 BS, LoS 11–18%, NLoS 36–37%, no path 45–53%.
- OSM: Pokhara 22,076 buildings (1.1% with height), Kathmandu 25,940 (5.1%); heights needed from Google Open Buildings.
- G0-c protocol (narrow-beam headroom pilot, New York + Phoenix) written before code: `Paper2/G0/PROTOCOL.md`. Phoenix download awaits approval.
- Files: `Paper2/G0/INVENTORY.md`.

### Paper 2 strategic plan proposed (docs/PAPER2_PLAN.md) — approved 2026-12-19 (D25)
- User direction: one big TCCN/TWC paper; train on many cities so a new city (Pokhara) does better; fold L2 measured results in.
- Plan: C1 D4 lower bound; C2 multi-city map-aware pretraining + few-shot calibrated search at unseen cities (SIMULATED, ≥10 held-out cities incl. Pokhara, locked); C3 measured anchor (L2 + College Ave).
- Answer to "huge cities?": diversity of cities/layouts matters, not city size; tiles from 40–80 cities, scaling curve decides "enough".
- Gates at weeks 3 (D4 novelty + ≥30% headroom at 128/256 beams), 6, 10; letter is fallback.

### L1/L2: final development runs for the letter — all 6 hypotheses confirmed (main + scenario 3 lag-corrected)
- Local calibration valid both rankers, all towers. Borrowed cutoffs unsafe in 4 cells (up to 23.9%) and over-covering in 1 (4.3%); direction flips with ranker and with scenario 3 lag correction. Reweighting unsafe in 3 cells (up to 19.4%).
- GHCP all-64 at K=2 (w_inf ≈ 0.45 > α), as predicted; GHCP-16 valid but longer (39–41 vs 30–38). Site-level borrowing needs about 1/α towers.
- Search: source-tuned searches miss up to 21.8%; calibrated search fallback 45–67% at A; every-4th search 20 readings ≤ 0.2%.
- Group E: per-split miss SD 11.3%, mean 11.3% (1.2 MC SE above 10%); within Beta(1,9) chance.
- Files: `Letter/` (protocol 7e9198a, l2_runs.py, L2_REPORT.md).

### Plan after P0 written (RESEARCH_PLAN §9)
- Weaknesses W1–W8 updated; letter steps L1–L6 (about 3–4 weeks, College Ave one-shot in L4 with final ranker training); big model training not needed for the letter, only in journal step J2 if D4 passes.

### P0 checks (pre-registered audits, dev sites) — claims robust; big training gate fails; scenario 3 GPS lag
- Literature: GHCP covers D2 (dropped; GHCP becomes a letter baseline); OCPQ covers D3 (deferred). Ge/Yang semi-bandit feedback is stronger than ours.
- C1: scenario 3 GPS–beam misalignment about 6.5 m (Spearman 0.80 → 0.96 at lag −6); others ≤ 2 m. One-way "12.2 m" not supported (consistent if it meant ±6.1 m).
- C2: local calibration holds in all 6 tolerance/noise-floor variants; borrowed cutoff fails (>α+2SE) only in group B (11.9–14.5%), over-covers in A/E. Exploratory: B failure survives removing scenario 3 (12.6%) or lag-correcting it (13.1%).
- C3: sequence bootstrap CIs; group E local miss 11.3% [10.1, 12.7] is a flag to show in the letter.
- C4: D7 (big training) gate FAIL: a ranker would need top-1 0.5–0.9 (lookup 0.23–0.44) to beat free search by 20%.
- C5: file order consistent with time in all 5 scenarios.
- Files: `P0/` (protocol a41985e, checks.py, REPORT.md, exploratory_lag.py).

### P0 approved; letter first (plan revision §8)
- User (pasted direction): approve P0 only; IEEE WCL letter is Deliverable 1 (weeks 1–3, College Ave one-shot before submission); D4 gate only after the letter; NeurIPS/ICML only if a general theorem emerges.
- Verified via arXiv API: OCPQ (2608.07139, Skalse/Pona/Simeone/Paoletti), GHCP (2608.15500, Mallick/Tchetgen Tchetgen/Dobriban/Lee), Ge et al. ICML 2025 (2405.13268), Yang/Kim/Park (2604.17984). **GHCP overlaps D2 and OCPQ overlaps D3 at their core**; remaining novelty must be beam-specific. Added to LITERATURE.md; full reads pending.
- The stated "S3 residual 12.2 m GPS lag" is not in our records: to be measured in P0.

### Research plan rewritten reviewer-first — proposal
- User: plan must be reviewer-proof and aim at NeurIPS/ICML/TWC; acknowledged planning faults (baselines late, no data-sufficiency plan, simulation before realism check).
- `docs/RESEARCH_PLAN.md`: process rules, reviewer view (assets A1–A4, weaknesses W1–W7), six candidate directions (D1 jackknife+ few-shot; D2 site+sample hierarchical calibration; D3 online calibration with sparse full-sweep probes; D4 lower bound on readings; D5 label-free impossibility + sweep placement; D6 WILDS; D7 big model training gated by headroom check), data gate, baselines, phases P0–P5 with gates, threat list.
- Nothing run. Next on approval: P0 audit (literature, data, time order, headroom).

### Week 13: conformal coarse-to-fine search — guarantee holds, no readings win (pre-registered, dev)
- H1 PASS (≤10% misses everywhere). **H2 NOT CONFIRMED (0/3):** at 6+9 lookup, 34.4/25.8/10.2 readings vs source-tuned model-free search 12/14/14. Cause: 45%/27% full-sweep fallbacks (structure chosen on source fails at full coverage ~12%; one such request among 9 calibration sweeps → infinite cutoff). H3 1/3; H4 CONFIRMED; H5 CONFIRMED (source-tuned top-k misses 11.6–21.8%).
- Source-tuned model-free search also breaks under shift: 12.3% misses at group A.
- Exploratory (stride 4 only): fallbacks 0–12%, readings 12.9/18.2/10.2 = +7%/+30%/−27% vs model-free. Still no clear win.
- Decision rule triggered: write the letter (Option 2). Runtime 338 s. Files: `Week13/`.

### Week 13 protocol drafted: conformal coarse-to-fine search — approved by user
- Target set by user: IEEE TWC (NeurIPS/ICML only if a general theorem emerges). Guarantee moves from the list to the search.
- `conf_search`: source-chosen stride/radius, source-learned difficulty, target-only calibration of a monotonised search score; validity for n ≥ 9 under any shift. Primary H2: ≥30% fewer readings than the best source-tuned model-free search at ≤10% misses (6+9, lookup, 2 of 3 groups).
- Approved ("Approve and run"); protocol committed before code. Files: `Week13/PROTOCOL.md`.

### Gate 0b: fairer simulation realism check — FAILED (pre-registered, not blind)
- Ceiling-relative R (simulated ±2-beam agreement ÷ measured nearest-neighbour agreement), height/span leave-one-tower-out. Ray-traced R = 0.39 / 0.56 / 0.70 (Tempe 1–2, Tempe 3–4, Chandler 7); needed ≥0.90 at 2 of 3 and ≥0.80 at all: **FAIL**. Geometry only 0.82 / 0.96 / 0.70: also FAIL.
- Exploratory: LoS path carries 98–99.6% of simulated power, so reflections are irrelevant; ray tracing equals geometry at the right yaw (99.5%); failures on scenarios 2 and 4 are wrong mirrored yaw fits from poorly fitting calibration sequences; Chandler is a shared shortfall.
- Consequence: no further gate variants on these routes (per protocol). Simulation realism cannot be certified with available measured data; simulation stays a labelled stress test. Runtime 391 s. Files: `Sim/gate0b/`.

### Gate 0b protocol drafted (simulation realism, fairer bar) — approved by user
- User asked to rerun Gate 0. Same test would be rule-shopping, so a new protocol: bar relative to measured nearest-neighbour ceiling (R = A_sim/A_ceil), height/span fitted leave-one-tower-out with fixed tie rule, pass if R >= 0.90 at 2 of 3 towers and >= 0.80 at all 3.
- Labelled not blind (designed after Gate 0 diagnosis). Cannot test reflections (LoS routes). If it fails: no more gate variants on these routes.
- Approved by user ("Approve and run"); protocol committed before code. Files: `Sim/gate0b/PROTOCOL.md`.

### Week 12: baselines — model-free coarse search beats all lists (pre-registered, dev sites)
- H1 PASS (APS/RAPS valid); H2 CONFIRMED (ours 3-9 beams shorter than APS/RAPS in A and E).
- **H3 NOT CONFIRMED: every-4th-beam + refine ±2 (20 readings, no model) misses 0-0.2%.** Codebook ~4x oversampled; 5-18 beams within 1 dB per request. Smoke run saw this before the full run; hypotheses unchanged.
- Ablation: distance-to-fit-sweep feature carries most of d(x)'s gain. α sensitivity as expected.
- Exploratory: conformal over 16 coarse beams + refine = 13-17 readings at 2-4% misses (vs 20).
- Per protocol: paper must drop the "fewer readings" practical claim and reframe. Paper expansion on hold pending user decision.

### Week 11: per-group (Mondrian) calibration by range — trade-off (pre-registered, dev sites)
- Near/far halves by tower distance; calibrate each half. 6 min.
- H1 PASS (each half 3.4-7.6% at 6+19). H2 CONFIRMED all groups, both rankers (worst group 16.8-22.7% -> 11.0-15.9%). H3 NOT CONFIRMED (lists 39-46 vs 20-32 beams).
- Per protocol: report as a trade-off; paper discussion updated. At 6+9 it gives 64 beams.
- Files: `Week11/`.

### Week 10: hard-request benefit does not hold on independent groups (pre-registered, dev sites)
- Groups not used by d(x): strongest-beam power, off-axis angle, day/night. 5 min.
- H1 CONFIRMED: one fixed length misses 13-21% on some groups (strongest-signal third at site 7: 20%).
- H2, H3 NOT CONFIRMED: difficulty-aware lists do not lower weak-signal or worst-group misses. H4 FAIL: group B weak-signal misses rise 4.9% -> 10.5%.
- Per protocol: paper drops "serves hard requests better"; far-from-sweep result labelled built-in; Table on independent groups added; limitation stated. Normalised-conformal citations added (review point 2).
- Files: `Week10/`.

### Internal review of paper draft v0
- `paper/REVIEW.md`: TCCN/TWC 4/10 now (major revision or reject), WCL 5.5, ICC 6. Main gaps: hard-request stratum uses the method's own feature (distance to fit sweep), so C3 is partly circular; method is normalised split conformal (uncited); no adaptive-set, Mondrian or beam-search baselines; one independent site; too short.
- Plan: fix on dev sites first, freeze, then confirm on College Ave (32–34).

### Search for new unseen measured data
- DeepSense site lists 40+ scenarios. Vehicle-to-tower with vehicle GPS and 64-beam sweeps: 31 (McAllister Ave), 32–34 (College Ave, new street), 35 (Rural Road = site 3/4 road). 13–15 have no vehicle GPS.
- Best candidate: 32–34 on College Ave (10,655 samples, testbed 5). Licence CC BY-NC-ND 4.0. Sign-in needed to download; user to download. Details in `docs/DATA.md` §6.
- No non-DeepSense open measured dataset with full sweeps + GPS found.

### References verified
- All 12 arXiv references checked against arXiv API metadata; fixed SCAN-BEST author (Binpu Shi), few-shot paper title/authors/venue, ML-WCP title, Tosi et al. authors/title, Post-hoc CP first names. DeepSense: Commun. Mag. 61(9):122-128, doi 10.1109/MCOM.006.2200730. Morais: ICC 2023 pp. 1824-1829. CRC: ICLR 2024.
- SCAN-BEST read from TeX source: weighted CRC with classifier weights; one simulated indoor room (73 GHz, Remcom), shift = LoS ratio within the room. Our weighted baseline matches its mechanism; related-work text made precise; unverified "19 samples" claim removed from paper.

### Paper draft v0
- `paper/main.tex` (IEEEtran, 4 pages), `refs.bib`, three figures from committed results (`paper/figures.py`). Compiles with tectonic. Open items in `paper/README.md` (authors, reference checks, SCAN-BEST full read, venue).

### Week 8: CONFIRMED on locked site 8/9 (one-shot)
- Approved protocol (D16); audit first (0dc63bb): 8/9 independent and eligible; 5 is 39 m from a development tower (separate analysis); 6 has 12 sequences (scarcity case, not loaded). Code frozen at fcefec3. 6 min.
- Sites 8/9, lookup, 6+9: misses 8.8%; lists 26.4 vs 34.9 beams; far-third misses 13.4% vs 19.8%; SCAN-BEST-style weighted cutoff 11.8% misses. C1–C3 PASS, C4 YES: **CONFIRMED** (single site).
- Budget 25: 16–18 beams at ≤10% misses. Locked sites now used.
- Files: `Week8/`.

### Week 8 confirmation protocol drafted (locked sites untouched)
- `Week8/PROTOCOL.md`: frozen recipe (lookup ranker, difficulty-aware power-aware conformal, 6 fit + 9 calibration), eligibility audit first, criteria C1–C4, reporting rules. Awaiting user approval; no locked data read.

### Week 7: hard vs easy requests; SCAN-BEST-style weighted calibration (measured, dev)
- Protocol committed first (63d3e14). 8 min.
- H1 PASS. H2a CONFIRMED: one fixed length misses 13–17% on the far third of requests. H2b CONFIRMED in all 3 groups and both rankers: difficulty-aware brings the far third to 6–10%.
- H3 CONFIRMED: feature-weighted source calibration (SCAN-BEST style) still misses 12–20% with the transfer ranker; weighting does not fix site shift.
- Files: `Week7/`.

### Week 6: difficulty-aware list lengths (measured, dev)
- Protocol committed first (765d229). List length k(x) = ceil(q·d(x)); d learned on source sites only from label-free features; q from target calibration only, so the target guarantee is unchanged. 10 min.
- H1 PASS (all methods ≤10% misses). H2 primary CONFIRMED: 3–7 beams shorter than one fixed length at 6+9 in groups A and E, both rankers; no change in B. H3 (adjacent-beam windows) NOT CONFIRMED.
- Best so far: budget 25 (16+9) difficulty-aware, 17–31 beams at ≤10% misses. Distance to nearest fit sweep is the main difficulty signal.
- Files: `Week6/`.

## 2026-12-18

### Gate 0: Sionna twins of DeepSense dev sites — FAILED (pre-registered)
- Protocol committed first (73a9111). OSM around Tempe ×2 and Chandler towers; Sionna 60 GHz, LoS + 3 reflections; measured car positions; height/span fitted on scenario 1, yaw/mirror per scenario on first 30% of sequences.
- Within ±2 beams on test scenarios 2, 3, 4, 7: 0.07, 0.35, 0.08, 0.43 (needed ≥0.60 on 3 of 4): **FAIL**. Plain line-of-sight geometry: 0.42, 0.41, 0.53, 0.45.
- Exploratory diagnosis: reflections change nothing (LoS-only equal); height 2 m vs 8 m tied on scenario 1 and the tie broke the wrong way; even measured nearest-neighbour beams agree only 0.41–0.88 within ±2, so the bar was above the measurement ceiling.
- Consequence (per D11): no realism claim for simulation; it stays a labelled stress-test tool. Cost measured: about 8 s per 800 positions at depth 3 on the M1.
- Files: `Sim/gate0/` (PROTOCOL, gate0.py, diagnose.py, REPORT, results).

### Week 5: budget split between ranking and calibration (measured, dev)
- Protocol committed first (9c6dcdc). 100 splits per scenario, budgets 15 and 25, lookup vs transfer ranker, 5 list rules. 21 min.
- H1 PASS (local power-aware conformal holds 10%); H2 CONFIRMED (source cutoff up to 26% misses); H3 CONFIRMED (power-aware 13–18 beams shorter than exact-best); H4: 6 fit + 9 calibration best in 5 of 6 cells; H5 CONFIRMED in A and B, reversed in E.
- Lists still 30–40 of 64 beams: the gap the new method must close. Files: `Week5/`.

### Kathmandu ray tracing: strength assessed
- Google Open Buildings 2.5D Temporal covers Nepal with building heights (2016–2023); added to `docs/SIM_PLAN.md` §5b with materials, blockers and sensitivity plan. Not downloaded.

### Simulation plan drafted (`docs/SIM_PLAN.md`, awaiting approval)
- Roles: pretrain map ranker; many-site test of the guarantee; stress tests. Not final evidence.
- Gate 0 first: Sionna twins of DeepSense dev sites (Tempe towers 33.42035,−111.92915 and 33.41821,−111.92610; Chandler 33.25875,−111.85918) compared with measured beams.
- Size: pretraining ladder 10/30/100/300 sites; 30 dev sites; 150 held-out test sites (Pokhara among held-out cities), about 1,000 road points each.
- Tower placement: rule-based poles along roads; OpenCelliD macro sites only as a variant (Nepal has no commercial 5G or mmWave yet).

### Noise floor matched to DeepSense (SIMULATED side)
- Measured, dev scenarios 1, 2, 3, 4, 7 only: median peak/median 7.1, 6.7, 3.5, 3.1, 2.1 dB; beams within 1 dB of best 4–6; adjacent corr 0.92–0.94. Strongest beam varies only 3.6–7.1 dB (p90/p10) across samples; weakest beam is almost constant (0.2–0.8 dB), i.e. a flat receiver floor.
- New York grid at 28 GHz: strongest beam varies 71 dB across users. With one constant floor the median can be matched but the shape cannot (at −1 dB: 33% of users pure noise, p90 24 dB).
- Fix: keep only users whose strongest beam is within 10 dB of the site's 95th-percentile level (4,885 of about 48,000 user-BS links; nearly all line of sight, like DeepSense routes). Then floors from 0 to −6 dB below the median strongest beam reproduce the measured range of sites (−6 dB ≈ scenarios 1–2, about −1 dB ≈ 3–4, 0 dB ≈ 7). No users fully flat. Adjacent corr 0.90 (measured 0.92–0.94). Upper tail still sharper than measured (p90 about 14 vs 9 dB at −6 dB).
- Proposal (not yet decided): during pretraining draw the floor per simulated site from 0 to −6 dB rather than one value.
- Files: `Sim/noise_floor_fit.py` (new), `Sim/deepmimo_check.py` (now saves clean powers; floor via `NOISE_REL_DB`), `Sim/out/deepmimo/city_0_newyork_28/noise_floor_fit.json`.
- Limit: fitted on one city at 28 GHz. Selection rule and floor range chosen after looking at dev data; exploratory.

### DeepMIMO sample downloaded and checked: city_0_newyork_28 (SIMULATED)
- Download 31.9 MB zip, 188 MB unpacked, about 10 s. In `data/deepmimo/` (gitignored).
- Contents confirmed: per path power, **phase**, AoD/AoA azimuth and elevation, delay, interactions; up to 25 paths per user; LoS flag; 3 BSs at 6 m; 31,719 grid points (2.5 m) at 28 GHz; scene with 282 building meshes plus terrain.
- `Sim/deepmimo_check.py` (new): rasterises buildings into a 1 m height map (footprint = convex hull of each mesh, an approximation), applies our 16-element, 64-beam ±60° codebook, BS faces the centre of its served users. About 50 s.
- Result: about half the grid has any path (rest inside buildings or blocked). Inside ±60°: 37–58% of users; LoS 19–34%. Adjacent-beam correlation 0.90–0.91 (DeepSense 0.92–0.94). Peak/median 17.6–20.8 dB with a −25 dB relative floor (DeepSense 2–8 dB): the floor assumption, not the scene, sets this number; must be matched to DeepSense before use.
- Outputs: `Sim/out/deepmimo/city_0_newyork_28/` (height map, per-BS beam powers, meta.json).
- Verdict: DeepMIMO supplies what map-input pretraining needs (map, phase, angles). Open issues: 28 vs 60 GHz, noise-floor matching, grid users vs road users, convex-hull footprints.

### DeepMIMO catalogue checked (no scenario downloaded)
- Python package `deepmimo` 4.0.5 installed in `Sim/.venv`. Public catalogue (deepmimo.net/api/scenarios): 233 entries, about 200 city-related.
- 106 city scenarios at 3.5 GHz worldwide; **20 US city scenarios at 28 GHz** (e.g. `city_0_newyork_28`: Wireless InSite, 3 BSs at 6 m, about 17,000 active users on a 2.5 m grid at 2 m, up to 3 reflections, 1 diffraction, 1 scattering); `o1_60` is a synthetic two-street scene at 60 GHz (18 BSs, 1.18 M users).
- Scene geometry is listed per scenario (objects, faces), so building maps should be recoverable. Users are on grids everywhere, not only roads.
- Software licence Apache-2.0; no separate data licence found; cite arXiv 1902.06435. Download size not shown.
- Not yet verified: per-path phase and angles in v4 files, map export, file size. Needs one small scenario download.

### WAIR-D download blocked
- User reports the 9.3 GB download does not start. The page lists FTP host 106.120.244.219, path `/公共用户下载/Wireless_AI_Research`.
- From this machine the host refuses connections on ports 21, 22, 990, 2121 and 8021, while the website itself (port 443) works. Likely the FTP server is down, restricted by network, or opened only after login. Not resolved.
- Options logged: email CAICT (mobileaidataset@caict.ac.cn), DeepMIMO v4 (Python download, 150+ scenarios incl. city scenarios; frequency and map availability unverified), our own Sionna generator.

### WAIR-D download page checked
- Host: China Academy of Information and Communications Technology (mobileai-dataset.com). One zip, `Wireless_AI_Research_Dataset.zip`, 9.27 GB, dated 2024-04-03. FTP address hidden, likely needs a login.
- No formal licence: page asks users to cite the source and follow Chinese IP law. To confirm publication use by email (mobileaidataset@caict.ac.cn).
- User is downloading. Target location: `data/wair-d/` (gitignored). See `docs/DATA.md`.

### WAIR-D paper read (arXiv 2212.02159)
- 60 GHz included; per-path delay, AoA, AoD and responses stored, so our own 64-beam codebook can be applied. Map image plus scale per environment.
- Scenario 1: 10,000 environments × 5 BS × 30 UEs. Scenario 2: 100 environments × 1 BS × 10,000 UEs. BS 6 m, UE 1.5 m, omni antennas, UEs dropped randomly (not on roads). PyLayers ray tracing. No measurement validation.
- The paper already shows pretraining on 1,000 maps then few-step fine-tuning for beam prediction. So map-based transfer alone is not our novelty (see `docs/DECISIONS.md`).

### Literature: how simulations were built
- DeepMIMO and ViWi (Wireless InSite), WAIR-D (PyLayers on OpenStreetMap, 10,000 environments), Sionna with OpenStreetMap, Tosi et al. (Wireless InSite, 54 gNBs), 3GPP TR 38.843 (statistical TR 38.901 models; map-based hybrid option proposed). Details in `docs/LITERATURE.md`.

### Sionna pilot, Durbar Marg, Kathmandu (SIMULATED)
- Sionna RT 2.2.1 installed in `Sim/.venv`; runs on the M1 GPU (variant `metal_ad_mono_polarized`). ITU brick and ground materials are undefined at 60 GHz; concrete used.
- OpenStreetMap snapshot (2026-12-18T16:17:56Z) of about 1 km around Durbar Marg: 2,162 buildings, 315 roads. 2,046 buildings had no height and were set to 9 m.
- One hypothetical tower beside Durbar Marg facing the road; 20 positions; LoS plus up to 2 reflections; 64 beams from a 16-element ULA over ±60°. About 25 s.
- Geometry check passed (best beam follows car direction; offsets explained by tower height). All positions LoS; half outside the ±60° codebook. Adjacent-beam correlation 0.89 (DeepSense 0.92–0.94); peak/median 9–18 dB depending on assumed noise floor (DeepSense 2–8 dB).
- Files: `Sim/pilot.py`, `Sim/osm/`, `Sim/out/`, `Sim/README.md`.

### Decision: add site map as model input
- GPS alone cannot tell the model where buildings are at a new site, the likely reason transfer failed in Weeks 2–3. See `docs/DECISIONS.md` D6.

### Venue and literature review
- Closest work: SCAN-BEST (IEEE TCCN; conformal risk control, suboptimality guarantee, weighted CRC for shift, simulated), few-shot ICL + conformal (arXiv 2611.07306, simulated), post-hoc conformal (arXiv 2609.26625, simulated), meta-learned weighted CP (arXiv 2501.14566).
- Target: IEEE TCCN or TWC first; NeurIPS only with a theorem. Optional 6-page ICTP 2027 paper (deadline 2027-02-01) from Weeks 2–3, keeping the conformal work separate. See `docs/DECISIONS.md`.

### Title set
- "Power-Aware Conformal Risk Control Under Deployment Shift" (user decision). `PROJECT.md`, `README.md` updated.

### Week 4 pilot (added outside this session; read 2026-12-18)
- Variable-length lists via split conformal on scenarios 3 and 7, 3-sweep lookup ranker. With 19 local calibration sweeps: 8.8% and 9.0% misses (target 10%); lists 39.5 and 31.1 beams. Reusing the other site's cutoff: 20.9% misses at site 3. Files: `Week4/`.

### Week 3: multi-site bearing model with yaw/mirror calibration
- Protocol first (`Week3/PROTOCOL.md`). Leave one site group out over {1,2}, {3,4}, {7}; 3 seeds; about 7 min.
- Pre-registered Gate 1 (beat lookup by 0.3 dB at 10 even sweeps in 2 of 3 groups): **FAILED**.
- Exploratory: calibrate-then-fine-tune beats lookup at 3 sweeps in all groups (−0.37, −0.64, −0.42 dB). Shared-model ceiling with perfect calibration: 1.74 / 1.34 / 0.86 dB. Files: `Week3/`.

### Repo tidy and first commit
- Old synthetic work moved to `archive/`; README, requirements, .gitignore added. Archived scripts rerun to identical outputs. Commit `07316c0`, tag `v0-exploration`.

### Supervisor review
- `SUPERVISOR_REVIEW.md`: verdict, 12 reviewer-level problems, thesis options, gated plan.

### Week 2: train on scenario 1, adapt at 3, 4, 7
- Rules in `Week2/PROTOCOL.md`. Frozen source worse than ignoring GPS; fine-tuning ≈ scratch ≈ pilot lookup; only GPS rotation helped (site 4). About 2.5 min. Files: `Week2/`.

### Week 1 GPS fix
- Scenario 3 used raw GPS; authors' code uses calibrated GPS for 3, 4, 8, 9. Fixed and rerun. Gap filling no longer beats even spacing. Old results kept in `Week1/raw_gps/`.

## Before 2026-12-18
- Discovery05, Discovery07 (D07), selector study: synthetic, see `archive/`. Week 1 measured pilot-placement study. Discovery01–04 are missing and must not be cited.

2026-12-23 — Geography figure in figures/geography, derived from existing G9/G10 OSM inputs and deterministic planning only. No evaluation or change to frozen runs.


## 2026-12-24 · Measured letter

Replaced the earlier measured-letter inference in a separate paper/wcl draft. Replayed 500 paired refits per scenario, 248 drive deletions and ranking sensitivity. Both tables matched. No locked data or external submission.
