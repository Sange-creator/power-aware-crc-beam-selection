# G43 protocol: two checks a hostile reviewer would ask for (MEASURED, exploratory)

Written 2026-12-29 before any of these runs. No method, setting or weight changes. Six used sites, scenario 3 repaired (loader of G37). Scenarios 6 and 41 stay closed.

1. **Drive order.** Our journal paper found that its method breaks the 10% target in recorded order. The unseen-city paper has never shown this test for its own search. Design of G16 arm T: the first 25 drives by number give context (6 drives) and calibration (19), roles drawn at random 20 times; all later drives are the test. Searches: network with 4 joint picks (three training runs), GP-EI with 4 per round, the two tuned lists. *Kept* at a site: mean miss at most 10% + 2 points. **The paper's claim survives in time order only if the network keeps the target at 5 or more of 6 sites.** Otherwise the failure goes into abstract, results and limits.
   Expectation: fails at one to three sites, F (scenario 5) first.
2. **Same miss rate.** The list misses less than the network (6.7% against 8.3%), so part of the saving may only be slack. The list is also calibrated one rank looser (third largest need of 19) on the same 100 random splits. At each site the two versions are mixed until the list misses as often as the network. **The saving over the list stands if it stays at 10% or more.** If it does, the fair number is quoted beside 27%.

Limits known now: with a fixed split in time there are few test drives (F: 4), and the role draws share them, so no interval is given for check 1.
