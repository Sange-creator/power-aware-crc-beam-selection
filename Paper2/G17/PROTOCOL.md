# G17 protocol: keeping the local sweeps fresh (MEASURED)

Written 2026-12-24, after G16 showed that Lookup misses its target in drive order at A, B and F, and before any refreshed run. The repair was designed because of that result, on the same data, so this is **exploratory method development**. Scenario 6 stays closed.

## Method: rolling sweeps
Drives arrive by number. The first 6 give 25 local sweeps for the map and the next 19 one calibration sweep each. After that, every k-th drive gives one full sweep at a random moment. A new sweep enters the calibration window, which always holds the latest 19. The oldest of these moves to the map, which always holds the latest 25. A sweep is used only for later drives. For each new drive the length is set again. Every request in between uses Lookup as before. This is a sliding-window form of conformal calibration, a known idea; there is **no finite-sample guarantee under drift**.

- k = 1, 2, 4 and never. 100 draws of the sampled moments. **Primary: k = 1.**
- The rivals (chosen fixed search, Free) are run in the same rolling way and also without refresh. The better of all of them per site, within the limit, is the rival.

## Marks
- **Repaired:** Lookup's mean miss at most 10% + 2 SE at 5 or more of 6 sites. SE is taken **over test drives**, since the draws share them.
- **Still useful:** at those sites at least 10% fewer readings than the rival, at 4 or more of 6 sites, refresh sweeps not counted.
- **Price:** the number of requests between two refresh sweeps from which Lookup is cheaper than the rival: 64 / (readings saved). Rolling rivals also pay for refresh, but are treated as free of it.

| Outcome | What we say |
|---|---|
| Both marks at k = 1 | Local sweeps go stale; one sweep per passing vehicle keeps the target and most of the gain |
| Repaired only | Position is not worth its upkeep on these sites |
| Not repaired | **Position-aided calibrated search is not safe over time here.** That becomes the main result, and C1 holds only without drift |

**Expectation, stated:** improvement at A; B doubtful, because its misses rise steadily; F undecidable with 4 later drives.
