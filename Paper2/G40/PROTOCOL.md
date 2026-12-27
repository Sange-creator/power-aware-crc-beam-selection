# G40 protocol: how many local sweeps does a new site need? (MEASURED, exploratory)

Written 2026-12-28 before any result. The project asks how to split **few** local sweeps between knowing the site (context) and calibrating the stop. The [draft](../../paper/unseen/main.tex) tests one split only, 25 + 19 = 44 sweeps. A reader who must take these sweeps will ask what happens with fewer. No training, no download, no locked city, no change to any method. All six sites were used before, so this is exploratory and decides nothing about the lead method.

## Design
- Sites, splits, repair and scoring of [G37](../G37/PROTOCOL.md): six sites, 100 splits, whole drives apart, target 10%, 64 beams.
- Context sweeps: **3, 6, 12, 25** (the first ones of the 25 in random order). The facing of the array and the noise floor come **only from these sweeps**. In G37 and in G33 (its runs with few sweeps) they always came from all 25; that would hide part of the cost. Zero sweeps is left out, because then nothing gives the facing.
- Calibration users: **9 or 19.** With 9 the threshold is the smallest failing score, with 19 the second smallest; both bound the average miss rate by 10%. For 9, the mean over 10 random choices of 9 of the 19 is taken.
- Methods: network with 4 beams per round and joint picks (three runs), GP-UCB with 4 per round, and the best list. Settings, stop models and cuts as they are; all were chosen for 25 sweeps, or for a varying number (network).
- The setting 25 + 19 must return the values of G37 (5.20, 6.86 and 7.12 readings).

## What is reported, with marks set now
1. Misses at most 10% plus two standard errors at every site for every setting of the network.
2. The network needs at least 10% fewer readings than the better of list and GP-UCB in **every** setting.
3. With 6 + 9 = 15 sweeps the network still needs fewer readings than the best list with all 44.
4. The price of fewer calibration users: the share of splits in which a site has more than 15% and more than 20% misses, for 9 and 19. No mark. The bound is an average, and fewer users make single sites less certain.

Failure of a mark is reported and changes the text, not the method.

## Addition after the first result, before this run, 2026-12-28
[G39](../G39/PROTOCOL.md) finished after this protocol was written: on the measured sites its GP-EI needs fewer readings than GP-UCB (6.35 against 6.86). By its rule 3 the stronger rival is always reported, so GP-EI with 4 per round is added here (`ei.py`, frozen settings, same inputs and scoring). The first scoring, against GP-UCB and the list, is kept as `summary.txt`; the new one is `summary_ei.txt`. The marks stay, with "better rival" now the best of list, GP-UCB and GP-EI.
