# G12 protocol: the kernel method on real recordings (MEASURED, development sites)

Written 2026-12-24, before any kernel or safe-search result on measured data. Seen while planning: number of drives, ranges, and that the best beam falls by about 0.64 per degree at most scenarios.

**Question.** Does the kernel method of G11, with a safe calibrated search, need fewer readings on measured data than searches that need no training and no local sweeps?

**Data.** DeepSense development sites only: A (scenarios 1, 2), B (3, 4), E (7); 64 beams, 60 GHz. All used many times before, so this is **development evidence, not confirmation**. Scenarios 5, 6, 8, 9 and College Ave are not loaded. Simulated data is not used: the 12 cities have 256 beams at 28 GHz, and simulated and measured results are not mixed. What is tested is the method, learned again from the other two measured sites.

**Prior expectation, stated:** little or no gain. Earlier tests (E8 to E10) found simple searches of 11 to 13 readings hard to beat here, at a stricter 2% target.

## Set-up
- **Unit: one drive.** 100 random splits per site: 25 drives give one local sweep each, 19 others one calibration sweep each, the rest are test drives (18 at A and E, 80 at B), up to 10 random samples per drive, every drive with equal weight.
- Target: at most 10% misses (no read beam within 1 dB of the best), as in the city tests. 19 calibration sweeps, one length for all, all 64 beams read if no safe length exists.
- The site's pointing direction is not known, so every method that uses position estimates it from the 25 local sweeps (median offset, slope from the other two sites).
- **Kernel:** as in G11 (distance weights, turning, smoothing, prior beam pattern), without map input, which these data do not have. **Search options, open to every calibrated method:** first grid of every 1st, 2nd, 4th or 8th beam, then the beams between; with or without climbing from the best.
- **Tuning for each site uses only the other two sites** (300 random settings for the kernel, all 8 search options for the others, 20 splits); for a tuning site the prior comes from the third site.

## Rivals
1. **Simple search:** the 925 fixed searches of E8, no sweeps, no calibration. Used: the one with the fewest readings among those with at most 10% misses at both other sites. Also shown: the best one picked with hindsight at the site itself, which nobody could do in practice.
2. **Calibrated searches:** model-free order, Point, Lookup.

**The rival** at a site is the one with the fewest readings among all of these (simple search: the practical one) with misses at most 10% + 2 SE there.

## Decision
A site is a **win** if the kernel needs at least 10% fewer readings than the rival, and its own misses are at most 10% + 2 SE (SE over splits).

| Outcome | What we say |
|---|---|
| Win at 3 of 3 | The method also helps on measured data; next is a fresh measured test |
| Win at 1 or 2 | It depends on the site; reported site by site, no general claim |
| No win | On these measured sites the method brings nothing over a simple search. The city result stays a simulation result, for 256 narrow beams and blocked users |

Reported besides: readings including the 44 local sweeps, 6 instead of 25 local sweeps, the hindsight search. Ranges over splits are not confidence intervals, because splits share drives.

## Limits known now
Three sites, mostly clear view, wide overlapping beams. One recorded sweep serves as both reading and truth. Drives of one site may share cars and hours.
