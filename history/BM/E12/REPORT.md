# E12 report: wider beam spacing raises the label ceiling a lot, but does not remove it

MEASURED DeepSense, 11 scenarios, none unseen, nothing tuned. Rules: [PROTOCOL.md](PROTOCOL.md). Output: [e12.txt](e12.txt). About 30 seconds.

| Scenario | Ceiling, 64 beams | 32 | **16 (primary)** | 8 | Our position model at 16 | Smallest 90% set at 16 |
|---|---|---|---|---|---|---|
| 1 | 0.639 | 0.777 | **0.893** | 0.935 | 0.859 | 1.01 |
| 2 | 0.596 | 0.700 | **0.836** | 0.906 | 0.767 | 1.16 |
| 3 | 0.464 | 0.553 | **0.681** | 0.806 | 0.571 | 1.75 |
| 4 | 0.420 | 0.521 | **0.648** | 0.769 | 0.492 | 1.93 |
| 5 | 0.601 | 0.716 | **0.840** | 0.894 | 0.746 | 1.15 |
| 7 | 0.447 | 0.541 | **0.692** | 0.816 | 0.568 | 1.69 |
| 8 | 0.558 | 0.658 | **0.755** | 0.844 | 0.676 | 1.42 |
| 9 | 0.508 | 0.604 | **0.736** | 0.836 | 0.653 | 1.50 |
| 32 | 0.605 | 0.774 | **0.873** | 0.899 | 0.843 | 1.06 |
| 33 | 0.602 | 0.759 | **0.879** | 0.910 | 0.838 | 1.05 |
| 34 | 0.588 | 0.748 | **0.891** | 0.933 | 0.840 | 1.02 |

All four predictions held in 11 of 11 scenarios (Q1 to Q4). A plain-loop recomputation matched for scenarios 5 and 7.

## Honest reading

- **Overlap causes much of the effect.** From 64 to 16 beams the ceiling rises from 0.42-0.64 to 0.65-0.89. Q2's bar of 0.95 was easy to pass, so passing it is weak evidence.
- **What remains depends on the site.** At scenarios 1, 32, 33 and 34 the 90% set floor is about one beam, so the ceiling hardly matters with 16 beams. At 3, 4, 7, 8 and 9 it still matters (0.65-0.76).
- **The price of wider spacing is small on average:** 0.13 to 0.53 dB of power at 16 beams, 0.42 to 1.55 dB at 8.
- **Judging by power does not fix everything.** Between two drives at the same spot, the named beam is within 1 dB only 0.55 to 0.89 of the time in scenarios 1-9 (64 beams), against 0.95-0.97 at College Ave. E11's "power is stable" is true for stopped cars, not between drives. The remainder is real difference between passes or GPS and clock error, which this test cannot separate.
- The published scenario 1 values (0.556 / 0.713 / 0.862 / 0.902) lie below our ceilings (0.639 / 0.777 / 0.893 / 0.935) at every codebook size.

## Limits

Dropping beams is not the same as measuring with a codebook designed for 16 beams: each kept beam has the original shape. Same dataset and area as E11.
