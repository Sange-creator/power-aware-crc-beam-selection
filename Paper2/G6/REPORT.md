# G6 report: 13 extra cities at 3.5 GHz did not help enough (SIMULATED)

Rules: [PROTOCOL.md](PROTOCOL.md) with amendment 1. Outputs: `feats_v1.txt` (before map repair), `feats.txt`, `dev_exact.txt`, `dev_gps3.txt`, `train.log`. 2026-12-23.

## Verdict: stage A failed, the five closed cities were not opened
Average readings over 6 and 25 sweeps, exact positions and 3 m error, 20 splits per tower:

| | Los Angeles | Dallas | Austin | Denver | Mean |
|---|---|---|---|---|---|
| Hybrid (untrained) | | | | | 33.4 |
| A0: 11 US cities | 27.1 | 33.9 | **24.1** | 31.5 | 29.2 |
| A1: + 13 new cities (30 sectors) | 26.1 | 33.2 | 25.3 | 31.1 | 28.9 |
| Saving | 3.7% | 2.3% | -5.1% | 1.2% | **0.8%** (2% needed) |

Fewer in 3 of 4 cities (met), mean saving 0.8% (not met). No stage B, no claim.

By setting: 6 sweeps 32.5 to 32.1 (exact) and 33.3 to 32.8 (3 m); 25 sweeps 24.9 to 24.8 and 25.9 to 26.0. Without local sweeps, outside the rule: 37.5 to 36.6 and 38.2 to 37.2.

## What we can and cannot say
- These scenes, added this way, do not clearly help. This is **not** evidence that more cities never help: in G4, going from 10 to 15 US cities at 28 GHz saved about 7% at 25 sweeps (another pair of test cities, one order of cities).
- Possible reasons, not separated by this experiment: 3.5 GHz instead of 28; no scattering in 10 of the 13 cities; few blocked users; building outlines without courtyards; same number of training steps for more data; development cities are all in the USA, so a benefit for other street layouts would not show.
- The difference is small against the spread between cities. No interval was computed.

## Limits
Rome was dropped and 12 of 42 sectors failed the map check, so 13 scenes were used, not 14. The map rule was added after seeing the broken maps, before any training.

## Advice
Do not add more of these scenes. Build training cities ourselves with one consistent setup: 28 GHz, scattering on, three towers, true building footprints from OpenStreetMap, and streets like those in Nepal and South Asia. The ray-tracing pipeline exists (`Sim/`). Check it first against DeepMIMO in one shared city, because our earlier checks of simulation against real measurements failed (Gate 0, 0b). The five closed cities remain unused for a later gate; Hybrid stays the method.
