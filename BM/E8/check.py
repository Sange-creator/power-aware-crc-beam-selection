"""E8 cross-check: plain per-sample loop for the winning searches, no shared code with e8.py. Reads dev files directly."""
import glob, math
import numpy as np

def search(p, start, step, k):
    grid = list(range(start, 64, step)); db = {j: 10 * math.log10(p[j]) for j in grid}
    n = max(range(len(grid)), key=lambda i: db[grid[i]]); est = grid[n]
    if 0 < n < len(grid) - 1:
        a, b, _ = np.polyfit([-1, 0, 1], [db[grid[n + d]] for d in (-1, 0, 1)], 2)
        if a < 0: est = grid[n] + step * (-b / (2 * a))
    extra = sorted((j for j in range(64) if j not in db), key=lambda j: (round(abs(j - est), 9), j))[:k]
    read = grid + extra
    return max(p[j] for j in read) < max(p) * 10 ** -0.1, len(read)

for g, sc in (("A", (1, 2)), ("B", (3, 4)), ("E", (7,))):
    P = np.concatenate([np.load(glob.glob(f"Week1/data/Gathered_data_DEV/scenario{i}_unit1_pwr_60ghz_1-*.npy")[0]) for i in sc])
    for a in ((1, 6, 2), (3, 8, 3), (0, 8, 3)):
        r = np.array([search(p, *a) for p in P])
        print(g, f"start {a[0]} step {a[1]} extra {a[2]}: miss {r[:, 0].mean():.4f} readings {r[:, 1].mean():.2f} (all samples)")
