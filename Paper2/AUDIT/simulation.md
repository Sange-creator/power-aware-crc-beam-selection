# Audit: simulation pipeline (SIMULATED data only)

Date: 2026-12-22. Read-only audit. Nothing in the repo was changed except that this file was added.
Scope: `Sim/deepmimo_check.py`, `Sim/noise_floor_fit.py`, `Paper2/G0/headroom.py`, `Paper2/G1/build.py`,
and the loaders in `Paper2/G2/g2a.py` and `Paper2/G2/g2c.py`.
Data opened: DeepMIMO train/val cities already built in `Sim/out/deepmimo/` (17 cities, 51 towers) and the raw
DeepMIMO scenarios of those same cities. I did not open any test city (16, 17, 19, boston), any locked DeepSense
scenario, or College Ave data. All checks ran from the scratchpad with system python3 or `Sim/.venv/bin/python`.

## What is correct (checked)

- **Angle conventions.** DeepMIMO v4 `aod_el` is the zenith angle (the Sionna and MATLAB converters write theta
  into it). So `u = sin(az - yaw) * sin(el)` is the right direction cosine for a horizontal ULA, and it matches
  DeepMIMO's own `_array_response_phase` (`sin(theta) sin(phi)`, kd = pi). For the strongest path of LoS users,
  `aod_az` matches the geometric bearing from tower to user to within 0.0003 deg at all 51 towers.
- **Array gain.** `array_gain` (Dirichlet form, `headroom.py:28`) equals the direct sum `sum_n exp(j pi n x)/sqrt(N)`
  to 1e-14. The peak gain is N at x = 0, and the average over u in [-1, 1] is exactly 1 (energy is kept). A single
  path at -45, 0, 17, 30 and 59 deg peaks at the nearest beam. Half-wavelength spacing; no grating lobes.
- **Units and phase.** `power` is in dBW (range -199 to -73 dBW). Taking `sqrt(10^(p/10)) * exp(j*phase)` and summing
  over paths is the DeepMIMO narrowband channel at the carrier (the same as its own generator with zero delay offset).
- **Array frame (G1).** `rot(yaw)` maps array to world, and `xy @ rot(yaw)` maps world to array. The map indexing
  [i = boresight x, j = left y] agrees with the `grid_sample` swap in `feasibility.py:80`.

## Findings

### SIMULATION-1 (MAJOR): the noise floor is 19 to 25 dB below the project's own fitted value

- Where: `Paper2/G0/headroom.py:18` (`NOISE_REL_DB main = -25`), `Paper2/G2/g2a.py:24` (`NOISE_DB = -25.0`),
  and `g2c.py:34` (copies it). Protocols: `Paper2/G0/PROTOCOL.md:30` and `Paper2/G2/PROTOCOL.md:32`.
- What is wrong: `Sim/noise_floor_fit.py` fitted the floor to the measured DeepSense dev scenarios. The result
  (`Sim/out/deepmimo/city_0_newyork_28/noise_floor_fit.json`, `docs/LOG.md:218`, `docs/SIM_PLAN.md:41`) is
  **-1 dB (range 0 to -6 dB)** below the median strongest beam. G0, G2-a and G2-c all use -25 dB. At -25 dB the
  simulated median peak/median ratio is about 22 dB. The measured value on DeepSense dev scenarios is 2.1 to 7.1 dB.
- Evidence (lookup ranker, 6 fit users, 90% quantile of the first-good-beam rank, 64 beams as in G2, 10 random fits):

| Tower | floor 0 | -6 | -15 | -25 (used) | -35 |
|---|---|---|---|---|---|
| New York bs0 | 18.6 | 21.4 | 22.4 | 22.8 | 22.9 |
| New York bs1 | 30.3 | 35.0 | 41.6 | 43.3 | 43.7 |
| Phoenix bs0 | 23.0 | 25.0 | 28.9 | 33.5 | 35.4 |
| Phoenix bs1 | 24.2 | 26.0 | 27.3 | 27.8 | 27.8 |

  Going from the fitted -6 dB to the -25 dB used makes lists **7% to 34% longer**. Going from -1 dB makes them up to 46% longer.
- What it affects: every list length in `Paper2/G2/REPORT.md` (for example the oracle list of 29.7 of 64 and
  SC-PAC lists of 31 to 43 of 64), the G2-c lists (about 40 of 64 against an oracle of 36.5) and the G0 headroom
  numbers. It also affects any comparison of simulated with measured list lengths (`g2c_real`).
- Fix: rerun with the floor drawn per tower from [0, -6] dB, as `SIM_PLAN.md` already proposes. Keep -25 dB as a
  sensitivity check. Or state clearly that -25 dB is a high-SNR stress setting that does not match DeepSense.

### SIMULATION-2 (MAJOR): users with no coverage count as easy hits

- Where: `g2a.py:62-67` and `g2c.py:158-162`. The floor is added and then
  `G = P >= pmax * GOOD` is computed for every user who has any path.
- What is wrong: the DeepMIMO grid covers deep shadow (the spread of the strongest beam from p5 to p95 is 40 to
  104 dB per tower). A user whose clean peak is below the floor has a flat profile: all 64 beams are within 1 dB.
  Such a user scores rank 1 under any ranker, so it can never be a miss. Physically this user has no link at all,
  and in a real system it would be an outage, not a success.
- Evidence (64 beams as in G2, floor -25 dB, all 51 built towers): the share of users with all 64 beams "good" has
  a median of 6.4% and a maximum of **42%** (Columbus bs2). Chicago bs2 is 35% and Philadelphia bs1 is 34%. The share
  with SNR below 0 dB has a median of 9.2% and a maximum of 44%. If these users are removed, the 90% list grows by
  **+40%** at Columbus bs2 (19.2 to 26.9), +18% at Chicago bs2 and +17% at Philadelphia bs1, and by about 1% at
  towers that have few such users.
- What it affects: per-tower miss rates and lists in G2-a and G2-c, and the size of the between-tower
  heterogeneity, including the ICC of 0.58 in `REVIEW.md:52`. Part of the spread between towers comes from how
  many "free" users each tower has, not from beam physics. Columbus is a G2-a validation city.
- Fix: drop users with clean SNR below a threshold (for example 0 or 5 dB), or count them as outage. Report the
  share removed per tower.

### SIMULATION-3 (MAJOR): the "64 beams" are not a real 64-beam codebook

- Where: `g2a.py:55` and `g2c.py:157`: `P64 = P256.reshape(n, 64, 4).max(2)`, where P256 comes from a
  **64-element** array (`build.py:26`, `N_ANT = 64`).
- What is wrong: each of the 64 "beams" is the best of 4 narrow 64-element beams. Its power is the full
  64-element gain (18 dB), at the best of 4 directions. No single physical beam gives this. To get that power you
  must read 4 narrow beams, or you must already know which one is best. So a list of L "beams" stands for 4L
  physical readings, or for a gain the hardware cannot deliver. DeepSense (`docs/DATA.md:78`) uses a 16-element
  array with 64 oversampled beams. The matching simulated codebook already exists: G0's R64 (`headroom.py:16`,
  16 antennas, 64 beams), computed for the same users.
- Evidence (same users, floor -25 dB, lookup ranker, 90% list length):

| | max-of-4 (used) | real 16-element 64-beam |
|---|---|---|
| New York bs0 | 22.8 | 21.4 |
| New York bs1 | 43.3 | 34.7 |
| New York bs2 | 36.2 | 35.9 |
| Phoenix bs0 | 33.5 | 20.1 |
| Phoenix bs1 | 27.8 | 26.1 |
| Phoenix bs2 | 38.5 | 33.6 |
| **Mean** | **33.7** | **28.6** |

  The max-of-4 codebook gives lists 18% longer on average and up to 67% longer (Phoenix bs0). It also spreads
  towers more (22.8 to 43.3, against 20.1 to 35.9). The median number of beams within 1 dB is 1 to 2 with max-of-4,
  against 2 to 5 with the real codebook. DeepSense measures 4 to 6.
- What it affects: every "64 beams" number in G2-a and G2-c (the primary setting), and any claim that the 64-beam
  simulation stands in for the 64-beam DeepSense hardware.
- Fix: build a 16-element, 64-beam codebook per tower (one line in `build.py`: `array_gain(b64 - u, 16)`), and use
  it as the primary setting. Keep max-of-4 only as a labelled "oracle 4-way local refinement" variant.

### SIMULATION-4 (MAJOR): the array direction rule points some towers away from their coverage

- Where: `build.py:73` and `headroom.py:50`. `yaw` is the bearing to the centroid of all users with a path
  (all 360 deg). Users are then kept if they sit within +-60 deg of that bearing (`build.py:74-75`), and paths
  with |rel| > 90 deg are zeroed (`build.py:83`).
- What is wrong: when coverage surrounds the tower, the centroid can fall in a direction that is mostly blocked.
  The kept users are then served mainly by paths behind the array, and those paths are deleted.
- Evidence (raw DeepMIMO paths, share of kept users whose strongest path leaves from behind the array):
  - Phoenix bs0: **81%**. Only 2.1% of kept users are LoS, while the tower has 2,227 LoS users elsewhere. The map
    cell at the tower is a 17.3 m building, so the convex-hull footprint swallows the tower.
  - Los Angeles bs0: 54%.
  - Columbus bs1: 30%.
  - Denver bs1: 24%.
  - The other 47 towers: 0 to 14%.
  - Phoenix bs0 and Columbus bs1 are G2-a towers. Los Angeles bs0 and Denver bs1 are G2-c fresh towers.
- What it affects: these towers are artefacts (almost all NLoS, long lists). They take part in "worst-tower"
  violations and in the heterogeneity claims. Phoenix bs0 also needs the second-longest 64-beam list in the
  SIMULATION-3 table.
- Fix: choose the yaw that maximises the front-half power (or LoS count) over 3 to 6 candidate directions, or use
  a 3-sector tower (3 x 120 deg). Report the behind-array power share per tower.

### SIMULATION-5 (MINOR, G1 only): many users lie outside the map patch

- Where: `build.py:27` (`PATCH, RES = 128, 2.0` gives a 256 m patch, +-128 m around the tower), and
  `feasibility.py:81` (`padding_mode="zeros"`).
- Evidence: the share of kept users outside the patch has a median of about 0.17 across the 51 towers, and a
  maximum of **0.55** (Columbus bs2). It is 0.40 at Santa Clara bs0 and 0.26 at San Francisco bs1 and bs2. For these
  users the outer ray samples read zeros, the same value as "no building".
- What it affects: the G1-a map-model NO-GO (`Paper2/G1/REPORT.md:17`), above all at the validation cities
  San Francisco and Columbus. The NO-GO cannot be read as "maps do not help" until the patch covers the users. The
  protocol's own listed fix (256 x 256) was never tried because the verdict was NO-GO, not WEAK.
- Also: 1% to 16% of users sit on a building pixel (convex-hull fill). Map heights in `build.py:55` are relative
  (max - min), but in `deepmimo_check.py:48` they are absolute. These are minor.

### SIMULATION-6 (MINOR): single-frequency coherent sum against wideband measured power

- Where: `build.py:88`, `headroom.py:66` and `deepmimo_check.py:68`. Paths are summed coherently at one frequency.
- Evidence (Phoenix bs0, real 16-element 64-beam codebook): the coherent and the power-sum (wideband-like) beam
  profiles pick the same best beam for 79% of users. The coherent best beam is within 1 dB under the power sum for
  97.5% of users. Neighbours 1 m apart agree on the best beam (+-1) 0.90 of the time with the coherent sum and 0.93
  with the power sum.
- What it affects: it adds small-scale fading that measured wideband power averages out. This makes the
  position-based ranker a little weaker and the lists a little longer. The effect is small next to SIMULATION-1 to 3.
- Fix: say so in the paper, or average over subcarriers (the OFDM channel from DeepMIMO) to match the bandwidth.

### Smaller notes (not counted as findings)

- The noise median is taken over all users before the no-path users are dropped. This is already noted in
  `REVIEW_G2c.md:37`.
- There is no element pattern. The cut is a hard one at +-90 deg, with full gain up to the cut.
- 28 GHz against 60 GHz: the beam pattern is in wavelength units, so only propagation changes. This is already
  listed in `PAPER2_PLAN.md:184`.
- `noise_floor_fit.py` fits on users within 10 dB of p95 (nearly all LoS), but G0 and G2 then apply a floor to all
  users with no such selection. Even if the fitted floor were used, the user populations would still differ
  (see SIMULATION-2).

## Reproduction

The scripts are in the session scratchpad (not in the repo):

- `chk2.py`: floor and codebook table.
- `chk3.py`: array-gain unit tests, behind-array share, coherent against power sum.
- `chk4.py`: angle convention and yaw per tower.
- `chk5.py`: effect of dropping users with no coverage.

Runtime is a few minutes in total on the M1.
