"""E9 cross-check: recompute misses and readings of the fixed-list picks with a plain loop. Shares no code with
compare.py; reads dev power files and saved reading orders directly. All samples, equal weight, so small
differences from summary.txt (split-weighted) are expected.
Run: python3 BM/E9/check.py"""
import glob
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SC = {"A": (1, 2), "B": (3, 4), "E": (7,)}
arm_r = (HERE / "summary.txt").read_text().split("=== Arm T")[0]
P = {g: np.concatenate([np.load(glob.glob(f"{HERE.parents[1]}/Week1/data/Gathered_data_DEV/scenario{i}_unit1_pwr_60ghz_1-*.npy")[0]) for i in s])
     for g, s in SC.items()}
done = set()
for g, block in re.findall(r"^([ABE]): check.*?\n(.*?)(?=^[ABE]: check|^Deployable)", arm_r, re.S | re.M):
    for name, k, miss in re.findall(r"(?:LEARNER|learner) ([^,|\n]+), K=(\d+):? miss ([\d.]+)", block):
        if name.startswith("LOCAL") or (g, name, k) in done:
            continue
        done.add((g, name, k))
        o = next(z[name] for z in map(np.load, sorted(glob.glob(f"{HERE}/scores/{g}_*.npz"))) if name in z.files)
        st, off = map(int, re.search(r"(\d+)/(\d)", name).groups())
        bad = 0
        for p, row in zip(P[g], o):
            read = list(range(off, 64, st)) + [int(b) for b in row[: int(k)]]
            assert len(set(read)) == len(read)
            bad += max(p[b] for b in read) < max(p) / 10 ** 0.1
        print(f"{g} {name} K={k}: miss {bad / len(P[g]):.4f} (summary {miss}), readings {len(range(off, 64, st)) + int(k)}, {bad} of {len(P[g])} samples")
