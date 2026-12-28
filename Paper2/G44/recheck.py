"""Second computation of the primary arm from net.npz, without g44's scoring."""
import numpy as np
z = np.load("net.npz"); v = {g: z[g][:, :, :, 2].mean(axis=(0, 1)) for g in z.files}  # drive x (miss, readings, rounds)
m = {g: a[:, 0].mean() * 100 for g, a in v.items()}; m["C"] = (m.pop("C1") + m.pop("C2")) / 2
print({g: round(float(x), 2) for g, x in m.items()}, "at most 12%:", sum(x <= 12 for x in m.values()))
for g, a in v.items(): print(g, len(a), "later drives; share of drives with more than 30% misses", (a[:, 0] > .3).mean().round(2), "mean of first and second half", [round(float(100 * h[:, 0].mean()), 1) for h in np.array_split(a, 2)])
