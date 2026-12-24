# Journal paper outline, version 2 (2026-12-24)

> **Note 2026-12-24 (E30):** Site B here includes the 6.5 m recording lag of scenario 3. Repeated without it in G22 (`Paper2/G22/REPORT.md`).

> **Now a draft: [main.tex](main.tex), see [README](README.md).** Gap results: 2 rivals with local sweeps, C1 stands at 5 of 6 (G15). 3 fewer sweeps, 12 + 19 is enough at 4 of 6 (G16). 4 drive order, **target missed at 3 of 6**, repaired by rolling sweeps at 5 of 6 (G16, G17). 5 neural network on measured sites, dropped: two or three training sites would make it a straw man. 6 fresh site, open (G20 draft). 7 proof done. 8 reading, partly done. New: at 3 dB tolerance C1 fails (3 of 6, G19), and the position order is Va et al.'s in substance (G18). Numbers below are from before these results.

> **Changed after [G14](../../Paper2/G14/REPORT.md).** The stop rule for gap 1 was met: a copied length failed at 1 of 6 sites for Lookup. C3 is no longer a main claim. The title and introduction must not promise that calibration breaks under deployment shift.

Status words: **have** = committed result; **gap** = must be run, proved or read before submission. The claims in section 2 were chosen **after** seeing the results, on sites used before. They are candidates until gap 2 and gap 6 are closed.

## 1. The message

> At a new site, a base station can use vehicle position and a few local full sweeps to shorten its beam search, and use a few more to set the search length so that misses stay at or below a chosen target on average. On six measured 60 GHz sites this took fewer readings than a calibrated search without position at every site.

**Working title (proposed, owner decides):** *Position-Aided Beam Search With a Calibrated Miss Rate at New mmWave Sites: A Measured Six-Site Study*. The old title, Power-Aware Conformal Risk Control Under Deployment Shift, promised more than G14 supports.

**Kind of paper:** a method assembled from known parts, a guarantee, and a measured multi-site study. It does **not** offer a new predictor.

**Venue:** IEEE TCCN or TWC is the aim. With today's evidence it is not ready for either; IEEE TVT or an open-access journal is the fallback.

## 2. Claims and evidence

| # | Claim | Evidence | Weakest point | Status |
|---|---|---|---|---|
| C1 | Position plus 25 local sweeps shortens a calibrated search. Lookup needs 17 to 56% fewer readings, the kernel 17 to 63%, at 6 of 6 sites | [G13](../../Paper2/G13/REPORT.md), MEASURED | Pattern seen after the fact | have, exploratory |
| C2 | Local calibration with a full-scan fallback keeps the miss rate at or below the target on average | Theorem 1; mean misses 4.5 to 8.9% at a 10% target, G13 | Average over calibration draws only (section 4) | proof to write; numbers have |
| C3 | **Secondary, reported as found:** a length copied from other sites usually works (5 of 6 for Lookup), but can miss 27% at a site, and nothing at the site warns of it without local sweeps | [G14](../../Paper2/G14/REPORT.md), MEASURED | Site B has a known GPS lag; one bad site | **dropped as a main claim** |
| C4 | No single position method is best at all sites, and a neural network was not needed | G13; [G11](../../Paper2/G11/REPORT.md), SIMULATED | The network was not run on the measured sites in this design | have, worded narrowly |
| C5 | In two simulated unseen cities with blocked users the saving over a calibrated search without position is also present | G11: Pokhara 27.5 against 52.1, Biratnagar 36.9 against 61.1 readings of 256 | Simulated, cities opened more than once | have, supporting only |

**Lead method: Lookup.** It is the simplest, wins C1 at all six sites, and is close to the kernel on average (8.4 against 7.8 readings). The kernel is reported as a tuned alternative.

### Main table (MEASURED, 64 beams, 25 + 19 local sweeps, 10% target, mean readings)

| Site | No position, calibrated | Point | Lookup | Kernel | Best fixed search, picked with hindsight |
|---|---|---|---|---|---|
| A | 13.8 | 6.2 | 8.1 | 6.6 | 12.0 |
| B | 14.6 | 11.8 | 12.2 | 12.0 | **11.0** |
| E | 11.8 | 7.8 | 8.5 | 7.1 | 10.0 |
| F | 14.8 | 7.1 | 7.5 | 5.5 | 11.0 |
| H | 16.6 | 8.4 | 7.3 | 6.5 | 12.0 |
| C | 10.9 | 15.2 | 6.6 | 9.0 | 9.0 |

The last column is the hardest rival: the best of 925 searches chosen with the site's own answers. Lookup needs fewer readings than it at 5 of 6 sites, the kernel at 4 of 6, with one tie. At B it beats every position method. This column stays in the main table.

## 3. What we must not say
- "A new best model", "machine learning beats search", or "unseen sites". Every site here was used in earlier tests.
- "Borrowed settings are unsafe" as a general rule. Say "can fail", with the count.
- "Guaranteed at each site" without "on average over the calibration sweeps".
- "First". See section 6.
- Measured and simulated numbers in one average.

## 4. Sections

| # | Section | Content | Status |
|---|---|---|---|
| I | Introduction | A new site has no data. Reading 64 beams for every car is slow. Position and a few local sweeps shorten the search; a few more give a miss rate that holds on average | write |
| II | Problem | One request, readings, power, a miss = no read beam within 1 dB of the best. Site shift. What a local full sweep costs | write |
| III | Method | (a) order the beams by position and 25 local sweeps, (b) read an even grid first, then fill, (c) climb to a stronger neighbour, (d) set the length on 19 other sweeps, (e) read all beams if no length is safe | have, code in G12 and G13 |
| IV | Guarantee | Theorem 1: if the 19 calibration requests and the new request are exchangeable, the miss probability is at most 10%. Holds for any beam order and any dependence on other sites. Then its limits | **gap 7** |
| V | Measured study | Main table; misses; settings copied from other sites; number of sweeps; break-even; drive order; reading noise | partly, gaps 1 to 4 |
| VI | Simulated cities | Pokhara and Biratnagar, 256 beams, blocked users, labelled as simulation | have |
| VII | Limits | All of section 7 | write |

**Limit of the guarantee, to be printed in section IV.** 19 sweeps give 10% on average over calibration draws. For one given draw the true miss rate can be higher: in the worst case it exceeds 10% with probability 0.42 and 20% with probability 0.08 (Beta(2, 18)). Exchangeability needs separate drives and no drift in time.

**Figures.** (1) The method in one picture. (2) Readings per site for each method. (3) Miss rate per site, local against copied settings. (4) Readings against number of local sweeps, with the break-even. (5) Simulated cities.

## 5. Gaps, in order

| # | What | Why a reviewer will ask | Data |
|---|---|---|---|
| 1 | Copied against local calibration | **Done, G14. Claim C3 dropped** | – |
| **2 (next)** | Stronger rivals on the same 44 sweeps: a fixed search **chosen and calibrated locally**; weighted calibration as in SCAN-BEST; the few-shot in-context method (2611.07306) if it can be reproduced; probability-ranked lists from Va et al. | The search without position is one design. A fair rival may use the local sweeps too | On disk |
| 3 | Fewer sweeps: 6, 10, 25 local; 9, 19, 39 for calibration (9 is the smallest number that allows a 10% target) | 44 sweeps cost 2,816 readings. Lookup repays them after about 300 to 1,130 requests against the search without position, and 600 to 1,880 against the hindsight search (never at B) | On disk |
| 4 | Calibrate on early drives, test on later ones; add 0.2 to 0.5 dB reading noise | Random splits hide drift. One recording is both reading and truth (E23) | On disk; time order is known only where stamps exist |
| 5 | The neural network in the same measured design | C4 needs it | On disk |
| **6** | **One fresh measured site, one shot, rules frozen first** | All claims were formed on used data | Scenario 6 is unread, one site. **Owner's decision.** Is its drive count enough? Check only that first |
| 7 | Write and check the proof, including the fallback and the climb | Error E28 was in exactly this step | – |
| 8 | Read in full: published SCAN-BEST, 2611.07306, 2504.09310, Va et al. 2018, AL-Fadhli et al. code | Novelty | – |

**Stop rule, fixed now.** If in gap 1 copied calibration goes over 10% + 2 SE at fewer than two of six sites for the lead method, C3 is dropped as a main claim and the title and introduction change. If in gap 2 a locally calibrated search without position matches Lookup (less than 10% saving) at three or more sites, C1 is dropped and there is no journal paper in this form.

## 6. Related work: what is taken

| Work | Already does | Left for us |
|---|---|---|
| Va, Choi et al., IEEE TVT 2018 (arXiv 1705.05942) | Candidate beams from a position database, chosen by a power-loss probability; ray-traced channels. **Our Lookup is close to this** | Calibrated length, measured sites. Seen as a search summary only |
| SCAN-BEST, IEEE TCCN 2026 (2503.13801) | Conformal risk control for a near-best beam set, with weights for shift | Real change of site, measured data, position input, readings counted against simple searches |
| Deng et al. (2611.07306) | Few-shot conformal beam sets from 19 samples in a new environment, simulated | Near-best target, measured data, search cost |
| Conformal calibration for wireless AI (2504.09310) | Reviews calibration before, during and after deployment, with a beam-set example. Seen as a search summary only | To be read |
| AL-Fadhli et al. (code only) | Conformal near-best sets on DeepSense | New-site question. **Closest on data; may appear before us** |

What remains new, if the gaps close: a measured study across six sites of what a new site must pay for a calibrated beam search, and how often settings copied from elsewhere would have done. The search for related work was quick and does not establish novelty.

## 7. Limits to print
- Six sites from one dataset family, 60 GHz, wide overlapping beams, mostly clear view.
- All sites used before; C1 was noticed after the results.
- Site F has 4 test drives per split, the College Ave towers 8 and 6.
- Overlapping splits; ranges are not confidence intervals.
- Power is a raw ratio that includes the noise floor.

## 8. Failures reported in the paper or its supplement
Neural network advantage withdrawn (G11). Biratnagar savings marks missed after a correction (E28). Kernel win at site A was an artefact of a badly tuned rival (E29). Kernel has no dependable edge (G13).

The letter in [`paper/label`](../label/README.md) stays a separate paper about limits of the best-beam label. No table or claim is shared.
