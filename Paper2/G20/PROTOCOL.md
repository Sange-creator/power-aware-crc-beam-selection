# G20 protocol: one-shot test on scenario 6 (MEASURED). DRAFT, NOT APPROVED, NOT RUN

Written 2026-12-24. **Scenario 6 has not been opened, not even its row or drive count.** Running this needs the owner's explicit yes. After the run scenario 6 is used up.

**Why.** All claims of the [journal draft](../../paper/journal/main.tex) were formed on six used sites. This is the only measured site on disk that is still unread.

## Step 0, before any power is read
Read only the drive numbers. The rolling design needs 25 start drives. If fewer than 20 drives would remain for the test, the result is reported as **undecided**, whatever it shows. Scenario 5 (4 later drives) showed why.

## Frozen
Lookup, chosen fixed search and fixed order exactly as in `Paper2/G17/rolling.py`, one sweep per drive, 10% target, 1 dB, 25 + 19 sweeps, 100 draws, seed 1700. The chosen fixed search uses the six used sites for its estimate. No setting may change. The code needs one new entry (scenario 6) and a lock file with hashes before it may read the powers.

## Hypotheses, in this order
1. **Safe:** Lookup's mean miss over later drives is at most 10% + 2 SE (over drives).
2. **Shorter:** at least 10% fewer readings than the chosen fixed search, both with one sweep per drive, and the lower end of the 95% block bootstrap interval above zero.
3. **Stale (secondary):** without refresh, Lookup misses more than with it.

| Result | What the paper says |
|---|---|
| 1 and 2 hold | Confirmed at one fresh site |
| Only 1 | Safe there, saving not confirmed |
| 1 fails | The rolling method failed its only fresh test; this goes into the abstract |

Random splits as in G15 are reported as secondary. The kernel is shown for information.

## Limits known now
One site cannot confirm a claim about sites in general. At six used sites the method failed at Site 4 and saved nothing at Site 2 in random splits, so a failure is a real possibility.
