# G14 protocol: copied against local calibration on six used real sites (MEASURED)

Written 2026-12-24, approved by the user ("Yes, test it"), before any copied length was computed for these methods. Gap 1 of the [journal outline](../../paper/journal/OUTLINE.md). Already known: the G13 results with local lengths, so site B is known to need the longest lists.

**Question.** If a new site takes its search length from other sites instead of 19 local calibration sweeps, does the miss rate still stay at 10%?

**Data.** The six sites of G13: A, B, E, F (scenario 5), H (8, 9), C (College Ave, towers C1 and C2). All used before, so this is **exploratory evidence, not confirmation**. Scenario 6 stays closed. Each site in turn is the new one and the other five are the sources; C1 and C2 are never source and target for each other.

**No method setting is chosen here.** First grid, climbing and kernel settings are those frozen in G13 (the same at all sites). F, H and C serve as sources of a length for other sites, which is the procedure under test, and nothing is selected from the outcome. For a source site the kernel prior and the slope come from the development sites other than the source and the target.

## Compared
Same splits as G13 (seed 1301, 100 per tower): 25 local sweeps from 6 drives order the beams. Then the length is:
1. **Local:** 19 calibration sweeps, as in G13.
2. **Copied, primary:** at each source site the method is run as if new (20 splits, seed 1400, its own 25 local sweeps, all other drives scored). The length is the smallest that succeeds for 90% of the source requests, sites weighted equally.
3. **Copied, more sweeps in the map:** as 2, but the new site also puts the 19 saved sweeps into its map (44 in all). Same cost as local.
4. **Copied, cautious:** the largest of the five source sites' own 90% lengths.

Methods: **Lookup (lead)**, Point, Kernel, and the search without position (Free). For context the fixed search: fewest readings among the 925 with at most 10% misses at all five other sites.

## Decision (stop rule taken from the outline)
A copied length **fails** at a site if its mean miss is above 10% + 2 SE over splits. For C the mean of the two towers counts.

| Lookup, copied primary, fails at | What we do |
|---|---|
| 2 or more of 6 sites | C3 stays a main claim, worded "can fail", with the count |
| 0 or 1 | **C3 is dropped as a main claim; title and introduction change** |

Reported besides: the count for the other methods and for versions 3 and 4, readings, and the share of splits with more than 20% misses for local and copied. If the cautious version never fails and is not more than 10% longer than local on average, we say so: then copying with care is a real alternative to local calibration.

**Expectation, stated:** failure at B, because the other sites need shorter lists. Unsure about a second site.

## Checks before the run
The new code gives the same result as G13's search for the local length; the local numbers of G13 are reproduced; a hand-made case for the pooled length.

## Limits known now
Six sites from one dataset family; five sources share the target's codebook. SE over splits ignores that splits share drives, which makes "fails" easier to reach. F has 4 test drives per split.
