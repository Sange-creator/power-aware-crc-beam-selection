# G58 · Train the network to choose a whole batch

**SIMULATED, one training run. 2026-12-29. Gate failed, stopped.** Best cost at 14 on the 15 development towers: 21.51 after training on batches, 21.59 for the same run with the old rule. The gate asked for 21.28 or less. No measured run was made.

So the hand-made rule for joint picks was not the bottleneck. The size of the batch was (G56, G57). One run of 6,000 steps, continued from the old weights; training from scratch was not tried.
