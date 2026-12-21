# L3 audit: MEASURED College Ave (DeepSense 32, 33, 34)

Run 2026-12-21. Scope: `Paper2/G2/PROTOCOL.md` §9 and `Letter/L1_PROTOCOL.md` (College Ave checks belong to L3). MEASURED data. Metadata only.

**Blinding kept.** Only these files were extracted: the scenario CSVs, `unit1/GPS_data/gps_location.txt`, `unit2/GPS_data/*`, and `scenario34/resources/scen_34_zoom.txt`. They went to `data/deepsense/extract/{32,33,34}/` (50 MB in total). The script reads only these columns: `index`, `seq_index`, `time_stamp`, `unit1_loc`, `unit2_loc`, and unit 2 GPS-quality fields (speed, number of satellites, fix type, HDOP, interpolated flag). No beam-index, beam-power, `unit1_max_pwr` or mmWave value was read, printed or used. No mmWave file was opened, not even with `wc`. No scenario 5, 6, 8 or 9 file was opened: their tower positions come from the recorded `Week8/audit.txt`.

Code: `Paper2/G2/l3_audit.py`. Output: `Paper2/G2/l3_audit.txt`. Runtime: about 3 s, plus about 10 min for `unzip -t`.

## 1. Archive integrity

| Zip | Size | Entries | `unzip -t` |
|---|---|---|---|
| scenario32.zip | 4.07 GB (10.6 GB unpacked) | 16,185 | No errors |
| scenario33.zip | 5.16 GB (13.2 GB unpacked) | 19,915 | No errors |
| scenario34_new.zip | 5.66 GB (14.8 GB unpacked) | 22,209 | No errors |

Each scenario has exactly one file per sample in each of camera, LiDAR, radar, mmWave and unit 2 GPS (3,235 / 3,981 / 4,439). Layout differences:
- Scenario 34 sits under a `scenario34/` folder.
- Scenario 34 has a `resources/` folder.
- The CSVs of 32 and 33 are named `scenarioNN_dev.csv`. They still contain every sample: the counts match the DeepSense pages.

## 2. Samples, columns, sequences

All three CSVs have the same 20 columns (names only): `index, unit1_rgb, unit1_pwr_60ghz, unit1_lidar, unit1_radar, unit1_loc, unit2_loc, unit1_beam, unit1_max_pwr, time_stamp, seq_index, unit2_spd_over_grnd_kmph, unit2_num_sats, unit2_altitude, unit2_geo_sep, unit2_mode_fix_type, unit2_pdop, unit2_hdop, unit2_vdop, unit2_interpolated_position`.

| Scen. | Rows | `index` range (missing values) | Sequences (ids) | Length min / median / max |
|---|---|---|---|---|
| 32 | 3,235 | 1–3507 (272) | 15 (1–17) | 104 / 184 / 405 |
| 33 | 3,981 | 1–4685 (704) | 18 (1–21) | 119 / 190 / 399 |
| 34 | 4,439 | 154–5107 (515) | 31 (2–35) | 77 / 130 / 374 |

- `index` is strictly increasing and `seq_index` never decreases in file order in all three. Some `index` values and sequence ids are missing: DeepSense removed rows and whole drives before publishing.
- Full per-sequence lengths are in `l3_audit.txt`.
- No unit 2 position is NaN. Unit 2 GPS is RTK-grade: fix type 3, 12 satellites, HDOP about 0.5.
- Rows flagged `unit2_interpolated_position`: 9.3% (32), 7.6% (33), 8.9% (34).
- **Beam count:** 64 beams, from the DeepSense pages as recorded in `docs/DATA.md` §6 (16-element array, oversampled codebook, testbed 5). This was not checked from data, as blinding requires. Testbed 5 is not testbed 1 (used for scenarios 1–9), so the codebook and power scale may differ. Checking them needs power values, which L4 will read.

## 3. Time of day and sampling

- `time_stamp` is clock time with no date:
  - 32: 01:22–01:51
  - 33: 04:09–04:45
  - 34: 06:36–07:27
- If these are UTC, local Tempe time (MST, UTC−7) is about 18:20 (32), 21:10 (33) and 23:40 (34). That fits the pages' labels (32 day or dusk, 33 and 34 night). The time zone is an assumption.
- All three were recorded the same evening or on separate days; this cannot be told without a date. Either way they are at different times.
- Frame interval: median 92–94 ms, so about 11 Hz. The 5th–95th percentile is 89–183 ms: some frames are dropped, and none of the gaps exceeds 1 s.
- Median step 0.26–0.39 m. Median speed 10 km/h (32), 10 km/h (33), 14 km/h (34).
- Timestamps exist here, unlike scenarios 1–9 (P0 C5), so an online replay can use real time order.

## 4. Towers and independence

Unit 1 (base station) positions, from `unit1/GPS_data/gps_location.txt`. There is one file per scenario, and every row points to it.

| Pair | Tower distance |
|---|---|
| 32–33 | **5.3 m** (same mast; GPS jitter or a remount) |
| 32–34 | **68.3 m** |
| 33–34 | **66.2 m** |

- **Distance to earlier towers.** The nearest is scenario 6 (locked, still unread), at 539–570 m. Then 1/2 at 680–721 m, 5 at 657–695 m, 8/9 at 761–807 m, 3/4 at 1.05–1.09 km and 7 at about 19.7 km. **College Ave is independent of every development and locked site** under the ≥100 m rule (Week 8 and Week 9).
- **Vehicle geometry**, in metres from tower 32:
  - Drives 32 and 33 run north of the tower over a 0–54 m stretch (bearing about 20–30° from north, range 10–53 m).
  - In 34 the tower is 68 m further north. Every drive is south of it (100% of positions), range 11–99 m, bearing about 156°.
  - 98% of 34's positions lie north of tower 32, on the same stretch of street that 32 and 33 cover.
  - So **34 looks at the same street segment from the opposite end**. It has a different tower position, an opposite viewing direction and a different time.

## 5. GPS lag

- **The P0 method cannot be run blind.** P0 measures the GPS–beam lag as the shift that maximises the Spearman correlation between bearing and best-beam index (`P0/exploratory_lag.py`). That needs the `unit1_beam` labels, which L3 may not read (see Deviations).
- What can be checked from positions alone is that the GPS track agrees with itself.
- **Self-consistency check.** The script compares speed computed from position steps and timestamps with the reported speed over ground, shifting one against the other by −10 to +10 samples within each drive:

  | Scen. | Best shift | Spearman at best | Spearman at 0 |
  |---|---|---|---|
  | 32 | −2 | 0.972 | 0.958 |
  | 33 | −2 | 0.961 | 0.955 |
  | 34 | −2 | 0.957 | 0.949 |

  - The −2 shift is the same in all three. It equals about 0.18 s, or 0.5–0.8 m at these speeds.
  - It most likely comes from how the GPS receiver filters speed, not from a problem in the positions.
  - It says **nothing** about GPS–beam alignment.
- **Conclusion.** The GPS is dense and clean, with no sign of the kind of artefact seen in scenario 3. A GPS–beam lag of the P0 type has to be estimated inside L4, when labels are opened. This should be pre-registered in the L4 protocol as a reported diagnostic, not a correction: the main run uses the data as published, as L2 did.

## 6. Can College Ave serve as an independent site?

- **Yes, against everything used so far.** Its towers are at least 539 m from all towers of scenarios 1–9.
- It is on a street not used before, it uses a different testbed (5 rather than 1), and it has RTK GPS on both units.
- **Within College Ave, the scenarios are not independent of each other:**
  - 32 and 33 share a mast (5 m apart) and the same drive stretch.
  - 34 is 66–68 m away, under the 100 m rule, and covers the same street segment from the other side.
  - All three use the same testbed, so the same hardware and codebook.
- **Caveats:**
  - Testbed 5 may differ in codebook and power scale. This is a real shift, but L4 must check it.
  - 64 sequences in all is a small calibration budget.
  - DeepSense removed some rows, so `index` has gaps. Use `seq_index` and keep row order.

## 7. Recommendation for L4 grouping

- **Treat College Ave as one site, with three sub-scenarios.** This applies the project rule ("scenarios sharing a base station are one site") together with the Week 8 rule (< 100 m means the same site).
- Never train or fit on one of 32, 33, 34 and test on another as if they were independent.
- Calibration splits run over whole sequences of the pooled site: 15 + 18 + 31 = 64 sequences.
- Pre-register per-scenario breakdowns (32 day, 33 night, 34 opposite view) as descriptive only.
- The headline should report the pooled College Ave site, with a sequence-level bootstrap.
- A two-group variant, {32, 33} against {34}, is defensible on geometry (opposite viewing direction, 68 m apart). It must not be counted as a second independent site. If used at all, it is a pre-declared sensitivity analysis.

## Deviations

1. **GPS lag (protocol §9, "GPS lag from positions and bearing only").** Read literally, this cannot reproduce P0's estimate, because P0 needs beam labels. I ran the only label-free version: a check of the GPS track against itself (§5). The GPS–beam lag is deferred to L4 as a pre-registered diagnostic.
2. **Beam count.** Taken from the documentation in `docs/DATA.md` (64). No mmWave file was opened, not even with `wc -l`.
3. **Locked-site towers.** The tower coordinates of 5, 6, 8 and 9 were taken from the existing `Week8/audit.txt`. Those scenarios' files were not reopened.
4. **Time zone.** Reading `time_stamp` as UTC is an assumption. The files contain no date.
