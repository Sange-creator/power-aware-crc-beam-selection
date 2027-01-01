"""E14 kill test: power gained by averaging m sweeps before choosing a beam. MEASURED. Run: python3 BM/E14/e14.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E11"))
import stage1 as s1  # noqa: E402
import stage2 as s2  # noqa: E402

M, J = (1, 2, 3, 5), 3
L, small = ["E14. MEASURED, descriptive."], 0
for s in (2, 32, 33, 34):
    xy, P, seq = s2.load(s)
    ep, _ = s1.episodes(xy, seq)
    i = s1.runs(ep, max(M) + J)
    a = i + max(M)  # judging sweeps start here; the m sweeps end just before
    judge = np.mean([P[a + k] for k in range(J)], 0)
    r, best = np.arange(len(a)), judge.max(1)
    q = {m: judge[r, np.mean([P[a - k] for k in range(1, m + 1)], 0).argmax(1)] for m in M}
    L.append(f"scenario {s}: {len(a)} starts in {len(np.unique(ep[a]))} runs")
    for m in M:
        g = 10 * np.log10(q[m] / q[1])
        c = s1.cluster_ci(g, ep[a])
        L.append(f"  m={m}: gain over one sweep {c[0]:+.3f} dB [{c[1]:+.3f},{c[2]:+.3f}]; loss to judged best {(10 * np.log10(best / q[m])).mean():.3f} dB; within 1 dB {(q[m] >= best * 10 ** -.1).mean():.4f}")
    small += c[0] < .1
L.append(f"kill rule: m=5 gains under 0.1 dB in {small}/4 (3 needed) -> {'KILL' if small >= 3 else 'go on'}")
(HERE / "e14.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
