# E17 protocol: does the letter's main comparison depend on our choices?

Written 2026-12-23 before the code. MEASURED DeepSense, 64 beams, all 11 scenarios used before, post hoc. Purpose: robustness for the letter, not a new claim.

**Lead comparison.** The letter leads with P-named (list accepts a beam within 1 dB) against N-APS (list must contain the named beam): same type of model, same ordering, same conformal rule. P-skip1 is second, because choosing the better of two after the fact would flatter us. Both keep their frozen settings (BM/E16/frozen.json).

**Varied one at a time** around the base (r = 0.25 m, target miss 10%, tolerance 1 dB), with sizes, coverage and the floor all recomputed as in E16 B1:
- radius r: 0.1, 0.5 m. The floor assumes the best-beam distribution barely changes within r; if it does change, the floor is too high.
- target miss: 5%, 20%
- tolerance: 0.5, 2 dB

**Reading, fixed now.** For each setting count scenarios where P-named is below the floor (upper end of the 95% interval of size / floor under 1). Base count: 8 of 11.
- Radius: "robust" only if the count is at least 6 of 11 at both radii. Otherwise the main sentence must name the radius.
- Target miss and tolerance: reported as they come, in one table, no pass mark. A tolerance or target at which the count drops under 6 is named in the letter.
- Check of the code: the base setting must reproduce E16 (8 and 9 of 11, same sizes).
