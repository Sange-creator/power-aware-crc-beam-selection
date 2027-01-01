# Data register

Every dataset used or planned. Large data stays outside git (`data/`, `Week1/data/`); this file records where it came from so anyone can rebuild it.

## 1. DeepSense 6G scenarios 1–9 (MEASURED)

| Field | Value |
|---|---|
| Source | Code release of Morais and Alkhateeb, "Position Aided Beam Prediction in the Real World" (ICC 2023), built on DeepSense 6G |
| Get it | `git clone https://github.com/jmoraispk/Position-Beam-Prediction.git Week1/data` then `git -C Week1/data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf` |
| Location | `Week1/data/Gathered_data_DEV/` (.npy files) |
| Licence | CC BY-NC-SA 4.0. Cite the ICC 2023 article and the DeepSense 6G dataset article |
| Contents | Per sample: 64 beam powers at 60 GHz, unit-2 GPS (raw; calibrated for 3, 4, 8, 9), base-station GPS, sequence index. 22,828 samples in total |
| Sites | {1,2} one base station; {3,4} one; 5; 6; 7; {8,9} one |
| Status | 1, 2, 3, 4, 7 used for development. **5, 6, 8, 9 locked** |
| Known issues | Sequence IDs are grouping labels, not verified unique drives. Raw dB metric includes noise floor. Codebook and array facing not documented in our files. At sites A, B, E the recorded values fit amplitude better than power (G33, not checked against the DeepSense documentation); if so, 1 dB here is 2 dB in power |

## 2. WAIR-D (SIMULATED, planned)

| Field | Value |
|---|---|
| Source | Huangfu et al., "WAIR-D: Wireless AI Research Dataset", arXiv 2212.02159 (Huawei, Zhejiang University) |
| Download | mobileai-dataset.com (CAICT). `Wireless_AI_Research_Dataset.zip`, 9.27 GB, dated 2024-04-03. Account login likely needed |
| Location | `data/wair-d/` (gitignored). **Download blocked 2026-12-18**: FTP host 106.120.244.219 unreachable from here (ports 21, 22, 990 refused); website works |
| Licence | **Not formally stated.** Page asks to cite the source and follow Chinese IP law. Confirm publication use with mobileaidataset@caict.ac.cn |
| Contents (paper) | Scenario 1: 10,000 environments × 5 BS × 30 UEs; Scenario 2: 100 × 1 BS × 10,000 UEs. Per link: path delays, AoA, AoD, path responses at 2.6/6/28/60/100 GHz (`H_<cf>_G.npy`), `Info.npy`, `Path.npy`, `environment.png` map. BS 6 m, UE 1.5 m, omni. PyLayers on OpenStreetMap, 40+ cities |
| To verify on arrival | File sizes and checksums; whether path responses are complex (phase present); map image resolution and scale; licence text inside the zip/README |
| Planned use | Pretraining on many maps; development tests of few-sweep calibration. Never pooled with measured results |

## 3. OpenStreetMap snapshot, Durbar Marg, Kathmandu (MAP)

| Field | Value |
|---|---|
| Source | Overpass API query, buildings and highways in bbox (27.7060, 85.3130, 27.7160, 85.3230) |
| Snapshot | OSM base timestamp 2026-12-18T16:17:56Z |
| Location | `Sim/osm/kathmandu_durbar_marg.json` (1.6 MB, in git) |
| Licence | © OpenStreetMap contributors, ODbL. Attribution required |
| Notes | 2,164 buildings; only 10 with `height`, 108 with `building:levels` |

## 4. Sionna pilot output (SIMULATED)

| Field | Value |
|---|---|
| Made by | `Sim/pilot.py` (sionna-rt 2.2.1) |
| Location | `Sim/out/` (CSV, metadata JSON, scene meshes) |
| Status | Pilot only, one site, 20 positions. Not for claims |

## 5. DeepMIMO v4 (SIMULATED, candidate)

| Field | Value |
|---|---|
| Source | DeepMIMO (Alkhateeb group, ASU), deepmimo.net; Python package `deepmimo` 4.0.5 |
| Get it | `dm.download('<scenario>')` then `dm.load('<scenario>')` |
| Licence | Software Apache-2.0; scenario data terms not stated. Cite arXiv 1902.06435 |
| Candidates | 20 US city scenarios at 28 GHz (`city_<n>_<city>_28`); 106 city scenarios at 3.5 GHz worldwide; `o1_60` synthetic street at 60 GHz |
| Ray tracer | Remcom Wireless InSite 3.3 |
| Location | `data/deepmimo/deepmimo_scenarios/<scenario>/` (gitignored); derived beams in `Sim/out/deepmimo/` |
| Status | 2026-12-18: `city_0_newyork_28` downloaded (31.9 MB zip, 188 MB unpacked) and checked: phase, angles, delays and building meshes present |
| Downloads | 2026-12-20: Chicago, Houston, Philadelphia, Santa Clara, San Francisco A (city_9), Columbus (≈192 MB zips; user approved) for G1-a. Test cities not downloaded |
| Downloads (G2) | 2026-12-22 (user approved "Yes, download"): the 9 remaining registry *train* cities Los Angeles (city_1), Miami (6), San Diego (7), Dallas (8), Austin (10), Fort Worth (12), Charlotte (14), Indianapolis (15), Denver (18) via `dm.download`. Zips total 749 MB for all 17 cities; `data/deepmimo` 3.7 GB. Beams built with `Paper2/G1/build.py <cities>` (2 min 53 s): 51 towers in total. The 27 new towers have not been analysed (only shape/finite checks), so they are fresh for G2-c. Test cities (16, 17, 19, Boston) still not downloaded |
| Downloads (earlier) | 2026-12-20: `city_4_phoenix_28` (36.6 MB zip, 208 MB unpacked; user approved) for G0-c |
| Inventory 2026-12-20 | 26 outdoor mmWave scenarios, 20 US cities (all US). New York: 3 BS at 6 m, 31,719 users each; LoS 11–18%, NLoS 36–37%, no path 45–53%. OSM in Nepal: footprints good (Pokhara 22k, Kathmandu 26k buildings), heights ≤ 5% tagged |
| To verify | Whether 28 GHz is close enough to DeepSense's 60 GHz; noise-floor matching; exact footprints (convex hull used now) |

## 6. DeepSense 6G scenarios 31–35 (MEASURED, candidate new unseen sites; not downloaded)

Checked 2026-12-19 on deepsense6g.net scenario pages (site renders with JavaScript; read in a browser).

| Scenario | Location (page) | Samples | Vehicle GPS | Testbed | Relation to 1–9 | Use |
|---|---|---|---|---|---|---|
| 31 | McAllister Ave, Tempe (day) | 7,012 | yes, RTK | 5 | Same street as 1/2 and 8/9: independence unknown until base-station GPS is read | Only if audit shows a new tower position far from all used towers |
| **32** | **College Ave, Tempe** (day) | 3,235 | yes, RTK | 5 | **Street not used in 1–9** | **Primary candidate** |
| **33** | **College Ave, Tempe** (night) | 3,981 | yes, RTK | 5 | Same street as 32 (maybe same tower) | **Candidate**, group with 32 if same tower |
| **34** | **College Ave, Tempe** (night) | 4,439 | yes, RTK | 5 | Same street as 32 | **Candidate**, group with 32 if same tower |
| 35 | Rural Road, Tempe (day) | 3,045 | yes, RTK | 1 | Same road as development site 3/4 | Likely not independent; audit |
| 13–15 | McAllister Ave / University Dr | 1,650 | **no** (unit 2 has no GPS) | 1 | — | Not usable (position is our input) |

- Content per sample: 64-beam receive power vector at 60 GHz (16-element array, oversampled codebook), unit 1 and unit 2 RTK GPS, sequence index, camera, LiDAR, radar. Fewer than 1% of power vectors contain NaNs (page says treat as zero).
- Licence: **CC BY-NC-ND 4.0** (scenarios 31–34 pages). Research use and publishing results is fine; do not redistribute modified data. Cite per the site's Paper Citation Matrix.
- Download: **sign-in required** on deepsense6g.net; one zip per scenario.
- **Downloaded by the user 2026-12-20:** `~/Downloads/scenario32.zip` (4.07 GB, sha256 0112209528545c78…), `scenario33.zip` (5.16 GB, ebd9d1fd996c279c…), `scenario34_new.zip` (5.66 GB, 220dccd7832f3111…). Symlinked into `data/deepsense/` (disk too full to copy). All pass `unzip -t`.
- **L3 audit (blind, 2026-12-22, `Paper2/G2/L3_AUDIT.md`):** 64 beams (testbed 5); 15/18/31 sequences; 32 and 33 share a mast, 34 is ~67 m away on the same street; ≥539 m from all towers of scenarios 1–9 → one independent site. Only CSVs and unit2 GPS extracted to `data/deepsense/extract/`; no beam/power values read. Status: **used once in E4 (2026-12-22, owner approved); no longer unseen, never tune on it**. Beam files extracted to `data/deepsense/extract/`; 0.94% of samples have missing beams, and their published best-beam labels point at a missing beam.
- Testbed 5 differs from testbed 1 used for 1–9 (hardware, beam codebook alignment may differ): a stronger shift test, but check codebook and power scale at audit.
- Plan: user downloads 32, 33, 34 (and 31, 35 for audit only) into `data/deepsense_new/`. Before any beam power is read: metadata audit (base-station GPS, distances to all used towers, sequence counts), then a confirmation protocol, frozen code, one run (as Week 8).
- Other measured datasets searched (2026-12-19): none found outside DeepSense with full 60 GHz sweeps and vehicle GPS that is openly downloadable.

## Data-quality note: GPS–beam alignment (P0, 2026-12-19)

Scenario 3 (calibrated GPS) is misaligned with its beam data by about 6 samples (≈ 6.5 m): Spearman between bearing and best beam rises from 0.80 to 0.96 when positions are shifted by −6 rows within sequences. Scenarios 1, 2, 4, 7: lags ≤ 2 m. Not corrected in Weeks 1–13 results; P0 shows the borrowed-cutoff finding survives correction. See `P0/REPORT.md`.

**Update 2026-12-24 (G21, G22):** all 11 used scenarios were audited. Only scenario 3 has a lag of more than 2.4 m. `Paper2/G22/lag.py` removes it; use this loader for new work with scenario 3 (E30).

**Scenario 6:** 915 rows from 12 drives . Opened once on 2026-12-24 for G26 (`Paper2/G26/REPORT.md`), **no longer unseen, never tune on it**. Positions `unit2_loc` (no calibrated file); lag +3 samples, 2.1 m, not corrected. Tower at least 539 m from all other used towers.

## Data-quality note: best-beam label (E11, 2026-12-23)

The recorded best beam is not repeatable: 18–41% agreement between drives within 0.25 m, 40–63% between sweeps 0.1 s apart for stopped cars at College Ave. Scenarios 5, 8, 9, 32, 33, 34 were read again for this measurement (frozen code, nothing tuned). Scenario 6 not read.

## Second-dataset candidates (2026-12-23, descriptions read, nothing downloaded)

| Dataset | What it has | Fit |
|---|---|---|
| Sacramento State, github.com/72784/MMWAVE-Dataset (arXiv 2512.00036) | 60 GHz lab, 56 spots, 19 x 36 beam pairs, 3 readings **averaged**; no licence stated | Needs the raw repeats; email drafted |
| Northeastern, Zenodo 15392076 (CC BY 4.0, 63.5 MB) | Commercial 5G in several US cities; processed files behind the figures, including RSRP differences between top beams | **Downloaded 2026-12-23** to `data/northeastern5g/` (gitignored; sha256 0c2bea2281c088c8…, publisher MD5 matches). No repeated sweeps or positions. Used in E13. Pickles: open only with `BM/E13/safe.py` |
| IIT Madras and Nokia, arXiv 2605.12453 | Commercial 5G, band n78 (below 6 GHz), up to 8 SSB beams per report, GPS | Data promised on acceptance, no link yet; not mmWave |
| Piraeus / Aegean, arXiv 2606.30023 | 26.5 GHz office corridor, measured | No public data link found |

## Derived maps and inputs for G4 (SIMULATED, 2026-12-23)

`Sim/out/deepmimo/<city>/g4_bs<i>_map.npy` (512 x 512 m height map, 2 m cells, `Paper2/G4/build_maps.py`) and `g4_bs<i>.npz` (inputs per user and beam pair, `Paper2/G4/feats.py`, 6 s). Gitignored, rebuilt from the 17 cities on disk. San Francisco and Columbus have now served in G1 and G4 and are no longer usable as a check.

## DeepMIMO 3.5 GHz city scenes for G6 (SIMULATED, 2026-12-23)

20 scenes `city_*_3p5` from the DeepMIMO v4 database (`deepmimo.download`), user approved, in `data/deepmimo/deepmimo_scenarios/` (gitignored, about 2 GB with zips). List, sizes and hashes: `Paper2/G6/downloads.txt`; split: `Paper2/G6/CITIES.md`. **Closed gate cities: Amsterdam, Bangkok, Santiago, Athens, Chennai.** Settings differ from the 28 GHz scenes, see `Paper2/G6/README.md`.

**Known defect (2026-12-23):** the DeepMIMO city scenes store each building as its convex outline (courtyards are lost). In Rome and Prague an outline covers the tower. Repair and map check: `Paper2/G6/PROTOCOL.md`, amendment 1. 30 of 42 training sectors usable, Rome none.

## OpenStreetMap snapshot, Queens, New York (MAP, 2026-12-23)

`Sim/osm/newyork_queens.json` (4.7 MB, map time 2026-12-23T11:32:06Z), 6,304 buildings, 6,284 with height; (c) OpenStreetMap contributors, ODbL. Covers the DeepMIMO tile `city_0_newyork_28`; shift in `Paper2/G7/osm_shift.json`. Sionna results: `Sim/out/g7/` (gitignored, rebuilt by `Paper2/G7/g7.py`).

## OpenStreetMap tiles for G9 (MAP, 2026-12-23)

15 tiles in `Sim/osm/g9/` (gitignored; sizes, map times and hashes in `Paper2/G9/downloads.txt`), (c) OpenStreetMap contributors, ODbL. Incomplete and not usable: Varanasi, Darjeeling (7% of the centre each). Biratnagar is used up as a check city (G9, 2026-12-23). Traced powers: `Sim/out/deepmimo/g9_*` (SIMULATED, gitignored, rebuilt by `Paper2/G9/build9.py`).

2026-12-23 — Week14/results.csv.gz contains derived SIMULATED Biratnagar split adjustments from G9 GPS3, seed 5. Input digests in Week14/summary.txt. Existing OSM provenance and release checks apply. No new external data.

2026-12-23 — figures/geography/scene.json derived from cached G9 Kathmandu and G10 Pokhara area 4 OSM snapshots, © OpenStreetMap contributors, ODbL. Simulated placements, no new observations.

2026-12-23 — Week15/original preserves G10 approval, script, protocol, map receipt, trace, areas and GPS3 summary. Cached simulated Sionna features, maps © OpenStreetMap contributors ODbL. Week15/inputs.txt and Week16/run.log record original hashes. Week17/run.log lists DeepSense development decoded arrays. BeamReview.zip includes reduced simulated data, derived statistics and new model weights only; DeepSense raw data excluded. Review rights before redistribution. New confirmation data still locked.

2026-12-23 — Week18, SIMULATED, Bharatpur and Butwal now spent. © OpenStreetMap contributors, ODbL. Snapshot records [Bharatpur](../history/Week18/bharatpur.json), [Butwal](../history/Week18/butwal.json). Scenes Sim/out/g18 and cached arrays Sim/out/deepmimo/g18_*; configuration and hashes in Week18. No field data.

## Pokhara (MAP and SIMULATED, 2026-12-23)

`Sim/osm/g9/pokhara.json` (13.9 MB, hash in `Paper2/G10/download.txt`), (c) OpenStreetMap contributors, ODbL; traced powers `Sim/out/deepmimo/g10_pokhara_*`; all gitignored. Opened once with approval (D67) and used up. Bharatpur and Butwal were opened in Week 18 with approval. The other seven test cities stay locked.

2026-12-24 — Week19 SIMULATED uses G9 GPS2 features only from 12 development cities. Container digests in Week19/INPUTS. indices.npy identifies context, calibration and test assignments; original OpenStreetMap attribution and ODbL apply. FallbackReview.zip contains reduced simulation features, not measured records.


## 2026-12-24 · Measured letter

paper/wcl/INPUTS identifies the exact processed files from entry 1 by SHA-256. Development scenarios 1, 2, 3, 4 and 7 only. No new measurements.

## Week20 | 2026-12-26 | SIMULATED only

Reused 15 development towers in Nairobi, Prague, Dhaka, San Francisco and Columbus, with G4 gps3 input arrays, G1 power references for the floor audit and the fixed G28 checkpoint, tree and priors. Derived traces, model fingerprints and site file hashes live in Paper2/G28/matched. See [provenance](../history/Week20/README.md) and [floor audit](../history/Week20/floors.csv). Eight paired splits per tower at 0, 0.5 and 1 dB plus a 0.5 dB four-probe sensitivity. No new data licence. Original upstream terms apply. Archives for private checking only. No new measured or external data.

## 2026-12-27 · G31, use of the simulated Nepal cities
Pokhara (areas 4, 5, 8), Biratnagar, Bharatpur and Butwal, 18 towers, 3 m position files, were used once for the test of the frozen search network ([G31](../Paper2/G31/REPORT.md)). They are used up for this method as well: no tuning on them. No download. The locked cities of `Paper2/G1/CITIES.md` stay closed.

## DeepSense scenario 41, downloaded 2026-12-28 (MEASURED, read once on 2026-12-30 in G62, now used up)
`data/deepsense/raw41/`, CC BY-NC-ND 4.0, not committed. `scenario41.csv` (sha256 a820629c...), `scenario41_gps.zip.001` (fea69914...), `scenario41_pwr.zip.001` (f6f9453f...), 70 MB. Camera files not taken. `resources.zip` (881 bytes, sha256 e81a3a91...) added on 2026-12-30: tower 33.419922, -111.929158. 22,500 rows, 4 drives, 20,456 distinct power files per array. **Failed the position audit as a new site** ([report](../Paper2/G42/AUDIT_REPORT.md)): same street as sites 1/2, 5 and 8/9, and too few drives. Read once under the frozen protocol of [G62](../Paper2/G62/PROTOCOL.md); do not tune on it.

## Search for a fresh measured site (2026-12-28; pages read before any download)

> Corrected the same day: the tower position and the distances given for scenario 41 below come from a wrong position on the public page (E35).

Owner asked for new measured data. Needed: received power of **all** beams at every spot, separate drives, user position, one fixed base station, a tower at least 100 m from every used tower.

| Dataset | What the page says | Fit |
|---|---|---|
| **DeepSense scenario 41** (first choice) | South McAllister Ave., Tempe, day. 60 GHz, **three** 16-element arrays (left, front, right) with 64 beams each, all powers stored; 22,500 samples at 10 per second; vehicle GPS; sequence index per drive. Tower 33.427675, -111.930482. CC BY-NC-ND 4.0. Sign-in needed; beam, GPS and camera files can be taken separately | **Best.** Nearest used tower: scenario 6, 187 m; all others 559 m or more. Same city and same type of radio as before: a new tower, not a new city. Number of drives not stated |
| DeepSense scenario 23 (stress test) | Drone, Thude Park, Chandler. 60 GHz, 64 beams, 11,387 samples, GPS. Array lies on a table and faces the sky | New town, but a drone in open air is another problem than a street user. Report apart, never as the main test |
| DeepSense scenario 31 (reserve) | McAllister Ave., 7,012 samples, 64 beams, GPS | Tower position not on the page; may stand near a used tower |
| DeepSense scenario 35 | Rural Road, 3,045 samples; best beam only a few dB above noise | Same road as scenarios 3 and 4, weak signal. Audit first |
| DeepSense 13 to 15 | 64 beams, no user position | Not usable |
| DeepSense 36 to 39 | Car to car | No fixed base station |
| FLASH (Northeastern) | 60 GHz Talon routers, 34 irregular sectors, GPS once per second, 31,923 samples | Other beam shapes than our network was trained for; whether every sector is stored each time is not stated |
| COSMOS, West Harlem, 28 GHz (arXiv 2503.11876) | Rotating 10-degree horn, more than 3,000 links outdoors | Would be a real new city. **No public outdoor files found**; the linked NIST set (submission 131) is outdoor to indoor and needs an agreement |
| NSF POWDER, 28 GHz (Zenodo 7178597, CC BY 4.0, 28.9 GB) | Beam-steered drives in urban and suburban areas | A full sweep per position is not stated |
| TalTech, 26 GHz (10.48726/p1hk3-ve652) | Commercial 5G, position, beam index | Restricted; seems to hold detected beams only |
| 5G BEAMS (Minnesota), Vienna drive tests (arXiv 2603.02638) | Commercial 5G | Pages could not be read; not judged |

**Seen before the test:** the web pages of scenarios 31 and 41 show the best beam and its power for the first rows of drive 1, and the page of 35 for its first rows. Leave drive 1 out of any test on these scenarios. Do not read other power values before a protocol is frozen.

## 2026-12-29 · Draft 5 eligibility review

G51–53 used development sites A, B and E only. No new dataset was added. [Scenario 31](https://www.deepsense6g.net/scenarios/Scenarios%2030-39/scenario-31) is also on McAllister Ave and the download requires sign-in. Independent location and drive count remain unverified. The published [Scenario 35](https://www.deepsense6g.net/scenarios/Scenarios%2030-39/scenario-35) base coordinates (33.41766367, −111.9265825) are about 75 m from the Site 2 coordinates in G42, below the 100 m screen. Scenario 41 still fails the [prior audit](../Paper2/G42/AUDIT_REPORT.md). No reserve power files opened.

## 2026-12-29 · Search for fresh measured sites, second pass (descriptions only, nothing downloaded)

The full DeepSense scenario list ends at 44. Scenarios 42 to 44 are indoor sensing recordings without user position. NSF POWDER 28 GHz (Zenodo 7178597) steers a horn mechanically and stores no reading of every beam. An indoor 60 GHz set ([arXiv 2605.05824](https://arxiv.org/abs/2605.05824), IEEE DataPort 10.21227/bv69-n602) has 350 positions with 63 x 63 sweeps in one 1.95 x 3.60 m area; beams form a 21 x 3 grid. It is not a street site. No set found can confirm the method.

[29 December supplementary site screen](FRESH_SITE_SCREEN.md) covers Yokohama, Sacramento, FLASH and V2X-SenseComm. No new measured files were used.

## G69 · SIMULATED development resampling, 2026-12-31

Derived from existing G33 development tower files under Sim/out/g33,
with the same source licence terms. No new maps or recordings.
Paper2/G69/check.py generates 180 tasks from seeds [69, tower, draw].
Paper2/G69/traces.npz holds per-user success and stopping scores for
three networks and twelve rounds. Repeat with the G33 models, G36 rule
and G68 frozen thresholds. Reused locations limit generalization.

## 2027-01-01 · Boston FLASH

[G73](../Paper2/G73/REPORT.md). Approved selective download to ignored data/flash_boston, 421 processed members plus 179 raw RF logs. Northeastern repository, in copyright. No redistribution. Structural inspection only, incompatible with unchanged 64-beam validation.

G74 reused G73 raw RF logs only for coverage counts. No new files obtained. See [report](../Paper2/G74/REPORT.md).

G75 uses the existing simulated G33 cache only. Paired 34-direction subset and original 64 directions. See [split and checkpoints](../Paper2/G75/frozen.json). No new downloads.
