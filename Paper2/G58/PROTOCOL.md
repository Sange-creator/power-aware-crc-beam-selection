# G58 · Train the network to choose a whole batch

Written 2026-12-29, before any code was run and with G57 seen at sites A, B, E and F only (cost at 14: 21.6, 22.9, 24.5, 21.8; the tuned list 21.5, 23.6, 23.4, 19.7).

**Flaw.** The network of the paper trained with one beam per round. A batch is formed afterwards by a hand-made rule that lowers the score of neighbours.

**Change.** A new input marks beams already chosen in the current round and not yet answered. The network continues from its weights for 6,000 steps on the 72 SIMULATED training towers: first rounds of 3 to 9 beams, later ones of 2 to 6. Its choice is trained in every state in which neither the read nor the pending beams hold a good one, so it learns the next beam *given that the earlier ones fail*. Stop and served beam are trained only when all answers are in. Nothing measured is used.

**Gate, SIMULATED, one training run.** On the 15 development towers of G57, best cost at 14 over first sizes 4 to 8, later sizes 2, 4, 6 and the prices of G57 must be at least 0.5 below 21.78 (three-run mean of G57 with the old rule) and below the same run with the old rule. If not, stop; no measured run.

**If the gate is passed:** two more training runs, sizes frozen on the simulated towers from three runs, then once on all six measured sites, 100 splits, with the marks of G57. Exploratory, used sites.
