# G60 · Does choosing beams from whole predicted profiles shorten a one-round list?

SIMULATED only. Written 2026-12-29 before the code was run. It is the feasibility gate proposed in `docs/METHOD_STRATEGY.md` (D115). No measured site is opened and no network is trained.

**Question.** The boosted trees of G55 score each beam alone and cut the chance of neighbours by a fixed rule. The proposal ranks beams by how many whole predicted profiles they newly cover. Is its list shorter?

**Data.** The 15 development towers of G33 (five cities), 4 new draws each (seed 60), 25 context sweeps, 19 calibration users, 80 test users. These towers were used before for tuning, so this is a gate, not a confirmation.

**Arms, all one round, calibrated by the second smallest of 19.**
- T: G55 trees and settings (`m_V3_all`), own length. The rival. Also with one common length. These trees also saw measured sites A, B and E.
- M: the proposal's first version. Profiles are the 25 context sweeps moved with the direction, with extra shifts and dB noise, weighted by distance. Greedy coverage, own length.
- H: as M, with the profile weights pulled towards the per-beam chances of the trees.
- HT: order of H, length from the trees' length model.

**Settings.** 24 random settings per arm. Arm and setting are chosen on four cities and scored on the fifth, for each city in turn.

**Gate.** Cost = readings + 14. The chosen candidate must cost at least 5% less than T own length on average over the five held-out cities, with misses at most 10% on average. Otherwise the proposal stops here and no measured run is made. The score of each arm on its own is reported, whatever it shows.
