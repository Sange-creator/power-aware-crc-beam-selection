# E11 attacks on the result (written after stage 2, before running them)

- **A1 brute force:** recompute R_2 at 0.25 m with plain loops, no shared code. Must match to 1e-9.
- **A2 is the limit ever too low?** Keep the real positions and drives, invent a known label law p_y(x) (smoothed from the real labels), draw labels, and compare the computed limit with the best possible accuracy E[max p]. The limit must not be below it by more than 0.01 on average in any scenario.
- **A3 noise or slow change?** In stopped episodes, agreement at 1, 2, 3, 5, 10 samples apart. Flat = noise. Steady fall = the scene or car moved, and a sensor could see part of it. Repeat with a stricter 0.01 m step.
- **A4 mechanism:** how close is the runner-up beam, and how much does the dB gap between the two change from sweep to sweep?
