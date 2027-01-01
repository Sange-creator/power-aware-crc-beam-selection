"""E12 check: 16-beam R2 by plain loops for scenarios 7 and 5. Run: python3 BM/E12/check.py"""
import re

import numpy as np

from e12 import HERE, s2

t = (HERE / "e12.txt").read_text()
for s in (7, 5):
    xy, P, seq = s2.load(s)
    tot = []
    for o in range(4):
        y, v = P[:, o::4].argmax(1), []
        for i in range(len(y)):
            j = np.flatnonzero((((xy - xy[i]) ** 2).sum(1) <= .0625) & (seq != seq[i]))
            if len(j):
                v.append(np.mean([(y[j[seq[j] == q]] == y[i]).mean() for q in np.unique(seq[j])]))
        tot.append(np.mean(v))
    r = float(re.search(rf"scenario {s}\n(?:.*\n){{2}}  16 beams: R2 ([\d.]+)", t)[1])
    print(s, round(np.mean(tot), 3), r, "match" if abs(np.mean(tot) - r) < 6e-4 else "MISMATCH")
