# Week 2 | Train on scenario 1, repair at new sites with a few sweeps

Rules were written first in PROTOCOL.md. Code: transfer.py (about 2.5 minutes on CPU). Raw rows: results.csv.gz. Summary: summary.txt. Selector choices: picks.csv. Scenarios 5, 6, 8 and 9 were never loaded here.

## Setup in one paragraph

A small network (2 inputs, two layers of 64, 64 outputs) learns GPS position to 64 beam powers on scenario 1 only. It then meets new roads (scenarios 3, 4, 7) where it gets 10 or 25 full sweeps and must recommend 8 beams. Everything is scored on whole held-out drives (5 folds). Three source-model seeds. Input is metres from the base station. A second version using per-site min-max positions is in summary.txt and tells the same story.

## Result: mean dB loss, 25 evenly spaced sweeps, metres input (lower is better)

| Method | Site 3 | Site 4 | Site 7 |
|---|---:|---:|---:|
| Frozen source model | 2.90 | 2.83 | 1.86 |
| Ignore GPS, best fixed 8 from pilots | 2.23 | 2.11 | 1.41 |
| Shift beam index | 3.23 | 3.09 | 1.72 |
| Affine, linear, two-centre repairs | 2.1–2.8 | 1.6–2.5 | 1.3–1.7 |
| Rotate/mirror GPS to fit pilots | 1.87 | **0.79** | 0.77 |
| Fine-tune last layer | 1.00 | 1.13 | 0.86 |
| Fine-tune everything | 0.93 | 1.07 | 0.76 |
| Train from scratch on pilots only | 1.02 | 1.21 | 0.84 |
| **Pilot lookup (no network)** | **0.90** | 1.09 | **0.69** |
| Selector (picks by leave-one-out) | 0.90 | 0.89 | 0.77 |
| Reference: lookup with all target drives | 0.38 | 0.53 | 0.25 |

## What this says

1. **The source model does not transfer.** Frozen, it is worse than ignoring GPS. Its loss on held-out drives of its own site was about 0.001 dB, so the failure is not training.
2. **Pretraining adds nothing visible.** Fine-tuning is within about 0.15 dB of training from scratch, and neither reliably beats plain lookup. Paired differences versus lookup across drives: fine-tune +0.03 to +0.07 dB worse on sites 3 and 7, −0.02 on site 4 (intervals touch zero there).
3. **Cheap index repairs fail.** Index shift, affine, linear and two-centre fixes are far worse than lookup. The error between sites is not a simple beam shift.
4. **Orientation is the one real repair.** Rotating or mirroring the input GPS to match the pilots cuts site 4 from 1.09 to 0.79 dB (about −0.3 dB, interval excludes zero) but is worse than lookup on site 3 (+1.0 dB) and no better on site 7. Sites 3 and 4 share a base station, so this is not two independent confirmations.
5. **The selector mostly copies lookup.** It beat lookup only where rotation helped (site 4). It never lost badly at 25 sweeps. At 10 sweeps it is worse on site 3 (+0.6 dB).
6. **Almost all the value is in where the sweeps are taken.** All-drive lookup (0.38 / 0.53 / 0.25 dB) is far better than 25 sweeps, so more target measurements matter more than any model trick.

## Honest limits

- Only two truly independent new sites (3 and 4 share a base station, and 7 is the second). That is far too few for a top venue.
- Source validation sequences sit on the same road as training sequences, so the 0.001 dB number says nothing about generalisation and the stopping point is poorly chosen. Fix by validating on a held-out road.
- Fine-tuning settings were chosen on scenario 2, which shares scenario 1's base station and may suit transfer poorly. No tuning on targets was done.
- Three seeds, one network size, one position input family. A stronger source (more sites, orientation-aware inputs) could change point 2.
- Loss is raw ratio including the noise floor, not the noise-subtracted published metric.
- Several design choices (rotation, selector) were added by me before seeing results, but the sites above are now used. Untouched confirmation sites: 5, 6, 8, 9.

## What this means for the paper

Current honest claim: on measured 60 GHz data, a handful of sweeps and a position lookup match fine-tuning and scratch training, and a model trained at one site gives no head start at another. That is a useful negative result, but a thin one. To make it a strong paper:

1. Train the source on several sites (1, 2, 5, 6 and the 8/9 group) and test on held-out sites, so "no head start" is not just one weak source.
2. Add a better source: orientation-aware input (angle and distance from the base station) so rotation is not needed.
3. Test on the untouched sites once, with settings frozen.
4. Add a second dataset (another measured or ray-traced one) before claiming anything general.
