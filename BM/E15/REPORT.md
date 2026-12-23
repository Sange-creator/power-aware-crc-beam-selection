# E15 report: a published 82-90% top-1 does not contradict the ceiling, by its own description of the input

MEASURED, dev scenarios, exploratory. Rules: [PROTOCOL.md](PROTOCOL.md). Output: [e15.txt](e15.txt). 1 min 48 s.

**The threat.** Hashir, Memoona and Kim (IEEE Access 2025, 10.1109/ACCESS.2025.3626953), Table 3: 82.6-90.3% top-1 with 64 beams in scenarios 1-9. Our ceiling for position-only models is 42-64%.

**What their paper says.** Its input vector is x_t = [lat_t, lon_t, p_t,1, ..., p_t,N]: GPS **plus the received power of every beam**. Such a model has read the beams, so our ceiling does not apply to it. Another passage lists only a GPS sequence as input and a power vector as part of each sample, so the paper is not fully clear. It does not say how windows were split or whether the last step's power is hidden.

**Our test** (top-1, mean of 2 seeds, one small GRU, 20 steps):

| Scenario | Ceiling, upper end | GPS only, whole drives | GPS only, random windows | + past powers, whole drives | + current powers, whole drives |
|---|---|---|---|---|---|
| 1 | 0.667 | 0.344 | 0.417 | 0.566 | 0.669 |
| 2 | 0.651 | 0.376 | 0.492 | 0.547 | 0.676 |
| 3 | 0.513 | 0.305 | 0.348 | 0.532 | 0.645 |
| 4 | 0.468 | 0.205 | 0.260 | 0.428 | 0.638 |
| 7 | 0.505 | 0.183 | 0.190 | 0.236 | 0.502 |

- T1 (GPS sequence below the ceiling): 5 of 5.
- T2 (random windows with GPS only stay below 0.75): 5 of 5. Leakage between windows did not by itself reach the published level here.
- T3 (current powers add at least 0.10): 5 of 5, by 0.24 to 0.38.

**Limits.** Our GRU is weak: with GPS only it does worse than the nearest-neighbour model in E11, so T1 is mild evidence. No version reached 82-90%, so the published numbers are not reproduced. We can say only that the ceiling does not cover a model with that input. We do not know what the authors ran, and asking them is the fair next step before naming the paper in print.

**Also found.** The released code behind arXiv 2205.09054 shuffles single samples, not drives (`2-normalize_split_train_test_plot.py`, line 214). Its scores may therefore gain from neighbours in the same drive. They are still below our ceiling, but by our outline's rule they become a labelled side note.
