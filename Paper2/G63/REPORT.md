# G63: Site 6 with the right beam direction

MEASURED, post hoc, used site, 2026-12-30. [Protocol](PROTOCOL.md), [all numbers](summary.txt), [numbers for the text](more.txt).

**The sign rule works.** The sign seen in the 25 context sweeps turns the direction in every draw at both towers of Site 6 and in none at the other sites ([check.txt](check.txt)).

| Mean of six sites | Mirrored (old) | Right (new) |
|---|---|---|
| Network, local, mixed drives | 8.3%, 5.20 readings | 7.9%, 5.13 |
| GP-EI, local, mixed drives | 9.5%, 6.35 | 8.7%, 6.16 |
| Best list, mixed drives | 6.7%, 7.11 | 5.8%, 6.45 |
| Saving of the network over GP-EI / best list | 18% / 27% | 17% / 21% |
| Network copied 2%, recorded order | 2.2%, 8.03 | 2.4%, 7.91 |
| Network copied 5%, recorded order | 9.5%, 5.57 | 9.5%, 5.51 |
| Cost at 14 per round: network / tuned list | 22.5 / 22.7 | 22.4 / **21.0** |

**What changes.** The thresholds behave as before. The rivals gain more than the network. At 14 readings per round the tuned one-round list is now clearly cheaper (1.4 [0.3, 2.6], lower at five of six sites). The earlier "no clear difference" rested on the fault.

**Equal strictness.** In recorded order the local threshold misses 18.0% aimed at 10% and 11.7% aimed at 5%; the copied one 20.4 and 9.5%. Strictness helps more than the source. A local bound of 2% would need 49 users.

**Scenario 41, after the fact.** Strict local rule 6.1% with 6.8 readings, best list 10.4% with 12.5, fixed search 4.0% with 14.8. The frozen result of G62 is unchanged.

**Not played again:** BeamCount, GP-UCB, one beam per round, fewer sweeps, ablations, one-round rivals in recorded order, rates. The paper lists them.

Files: `g63.py`, `roll.py`, `fresh.py` (replays, about 5 minutes), `score.py`, `more.py` (stored outputs only).
