# Week 3: multi-site source, bearing input, orientation calibration

Written before any Week 3 result.

## Idea

The best beam depends mainly on the car's angle as seen by the antenna array.
That angle is the GPS bearing from the base station minus the array's unknown
facing (yaw), possibly mirrored. So: learn one beam model on bearing and range
in the array's own frame, pooled over several sites, and at a new site estimate
only yaw and mirroring (144 candidates: 72 yaws in 5 degree steps, 2 mirror
states) from a few sweeps.

## Sites and splits

- Independent site groups (shared base station position): A = {1, 2},
  B = {3, 4}, E = {7}. Leave one group out: train on the other two, test on
  each scenario of the held-out group.
- Scenarios 5, 6, 8, 9 stay locked. The loader refuses them.
- This is still development data (A, B, E were used in Weeks 1 and 2).
- Calibrated GPS for 3 and 4. Target data split by whole sequences, 5 folds;
  pilots only from the other 4 folds.

## Source training (fixed in advance, no validation-based stopping)

- Per-source-scenario yaw and mirror are latent. The first source scenario is
  the reference frame. Train 1500 steps on it, then 3 rounds of: align each other
  source scenario by grid search on 400 random samples, train 1500 more steps on all.
- Network: inputs cos(bearing), sin(bearing), range/50 m; two hidden layers of 64; 64 outputs.
- Comparator source: same architecture on north/east metres / 30, 6000 steps on all sources.

## Methods at the target (same pilots for all)

Budgets 3, 5, 10, 25 sweeps; evenly spaced (main) and random.

- `lookup`: distance-weighted pilot lookup (Week 1 and 2 baseline).
- `nocal`: bearing model, no calibration.
- `calib` (**primary**): bearing model, yaw and mirror chosen by mean pilot loss.
- `calib_ft`: `calib` then last layer fine-tuned on pilots (600 steps, lr 0.01, from Week 2 selection).
- `scratch`: xy network trained on pilots only (200 steps, lr 0.01, from Week 2 selection).
- `xy_frozen`, `xy_ft`: multi-site xy source, frozen and fully fine-tuned (600 steps, lr 0.01).
- `selector`: leave-one-pilot-out choice between `calib` and `lookup`, ties to lookup.
- References (not deployable): `oracle_calib` (yaw and mirror from all non-test target data), `all_pool_lookup`.

## Metrics and decision

- Mean dB loss of the best of 8 recommended beams, per sequence then averaged.
  Also fraction above 1 dB and fraction where the best beam is among the 8.
- Paired difference versus `lookup`, bootstrap over sequences, per site group.
- **Gate 1 passes** if `calib` beats `lookup` by at least 0.3 dB, with the 95%
  interval excluding zero, at 10 evenly spaced sweeps, in at least 2 of the 3 groups.
- 3 source seeds.
