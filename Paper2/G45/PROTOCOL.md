# G45 protocol: do many training cities help the search? (exploratory)

Written 2026-12-29 before any training or result (only one 100-step test run with seed 9, deleted). The owner approved: "Yes, test it". No download, no locked city.

## Why
The goal says "trained on many cities". The current search was trained on 24 and never on fewer.

## Found while preparing: Tempe was a training city
One of the 24 simulated training cities is Tempe, the city of the measured sites. Its three simulated towers stand 0.49 to 0.68 km from the College Ave tower (site C) and about 1.1 to 1.4 km from those of sites F and H. The draft says the search is trained in *other* cities and does not mention this. For the measured test that is not true. The simulated tests (Nepal, development cities) are not touched. **So all networks here are trained without Tempe.**

## Networks (64 beams, code and settings of G33 unchanged, 14,000 steps, three runs each)
| Name | Training cities | Towers |
|---|---|---|
| c3 | 3, another random choice for each run | 9 |
| c8 | 8, containing the 3 of the same run | 24 or fewer |
| **c23** | all but Tempe | 69 |
| c23one | the same 23, one random tower each | 23 |
| full | the stored networks with Tempe (24 cities) | 72 |

c23one against c8 separates more *cities* from more *towers*.

## Test
Design and code of G37 and G38: six used sites, MEASURED, 100 splits on mixed drives, 25 + 19 local sweeps, 4 joint picks per round, cut 0.05; and the simulated development towers.

## Marks (the rule of G38)
An effect counts if readings change by at least 10% on average **and** every run lies on the same side of every run of the other network. Anything else is "no clear effect".
1. **Main: c3 against c23, MEASURED.** Fewer cities must be clearly worse. If not, "trained on many cities" leaves the claims of the paper.
2. c8 against c23: is the gain used up by 8 cities?
3. **c23 against full:** did Tempe help? Whatever comes out, the paper must say that Tempe was a training city and give the c23 numbers for the measured sites.

**Expectation:** c3 a little worse (about 5 to 10%), c8 equal, Tempe without effect. The varied signals mattered more than the structure in G38, and they are the same here.

## Limits known now
The pick rule, the cut and the rivals were tuned on all 24 cities, Tempe included; this favours neither c23 nor full by much but helps c3 (it has seen little itself). Same number of steps for all, so c3 sees each tower more often. Three random choices of cities. All sites used before. About three hours on one machine.
