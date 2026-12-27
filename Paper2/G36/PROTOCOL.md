# G36 protocol: the network picks its four beams jointly (SIMULATED development; MEASURED, exploratory)

Written 2026-12-27 before any result. The owner approved: "Yes, test it". Gap 1b of the [outline](../../paper/unseen/OUTLINE.md). No training, no download: the weights of G30 (v3_0 to v3_2) and G33 (g33_0 to g33_2) are used as they are.

## Question
With 4 beams per round the network took its four highest beams, often neighbours that tell the same. [G35](../G35/REPORT.md) lost to GP-UCB there. Does the network win if each further beam of a round is chosen with the earlier ones in mind?

## Rule
Let p be the network's score of the unread beams (softmax), raised to the power t. Take the highest beam b, multiply p by 1 - c exp(-(d/w)^2 / 2), with d the distance to b, and repeat until four are chosen. c = 0 is the old rule. The stop output is unchanged and calibrated as before.

## Tuning
c, w and t by random search on SIMULATED **training** towers only: the same towers, users and noise (0.5 and 1 dB) as for the GP in G35 with 256 beams, and the G33 training tasks with 64 beams. Objective: mean readings until a good beam would be served, capped at 48, mean over the three networks. One rule for all three. The old rule is among the candidates.

## Tests
- **SIMULATED development cities**, 256 beams, 4 per round at 0.5 and 1 dB, scored exactly as in G35 (same users, noise, fallback, redraws; network at cut 0.1, GP-UCB at its best cut).
- **MEASURED**, six used sites, 64 beams, 4 per round, cut 0.05 as in G33. No marks, exploratory.

## Marks
1. **Main, 1 dB:** the mean of the three networks needs at least 10% fewer readings than GP-UCB.
2. Misses at most 10% on average in both settings.

If mark 1 is met, the Nepal cities are run once after a freeze. If not, the network is recommended for one beam per round only, and no further picking rule is tried on these cities. The result is reported either way.
