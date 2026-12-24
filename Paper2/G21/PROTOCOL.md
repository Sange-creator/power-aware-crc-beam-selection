# G21 protocol: what causes the drift? (MEASURED, diagnosis)

Written 2026-12-24 before any of these runs. G16 and G17 found that Lookup breaks its target in drive order at A, B and F, and called it drift. **Our own check P0 had shown that scenario 3 (first half of Site B) has positions about 6 samples (6.5 m) out of step with the beams, and scenario 4 has not.** The main finding of the paper could therefore be a fault of the recordings. Used sites; diagnosis, nothing is selected.

G17 code, Lookup, never refreshed and one sweep per drive, 100 draws. Limit 10% + 2 SE over drives.

1. **Lag removed at B:** scenario 3 with positions moved by the 6 samples of P0, samples without a partner dropped.
2. **One session only:** the same start (25 drives) and test inside one scenario: 1, 2, 3, 3 without lag, 4, 8, 9 (scenarios with at least 29 drives; 33 and 32 have too few).
3. **Constant offset between sessions** at A, B (lag removed) and H: the 2-D shift of the second session's positions, up to 8 m each way in 1 m steps, for which its sweeps agree best with a map from the first session (mean normalised power of the served beam by Lookup's top choice). An oracle that uses all sweeps of the second session, for diagnosis only. Then the never-refreshed test is repeated with the shift undone.

## Reading
- If B without lag stays within the limit when never refreshed, **the main example of drift is a recording fault, and the paper must say so and may not call it a change of the site.**
- If single sessions are within the limit and the offset of part 3 repairs the rest, the cause is a change between sessions that acts like a position offset (GPS reference, antenna mounting or lane), not a slow change of the propagation.
- If single sessions fail as well, drift within a session is real.

**Expectation, stated:** the lag explains a large part at B, not all. Within one session there is little drift.
