"""SIMULATED. Corrected calibration (PROTOCOL.md, amendment 1). python3 fixed.py <ny|gate> <"" or gps3>"""
import os
import sys

import numpy as np

if __name__ == "__main__":
    os.environ["G4_DAMAGE"] = sys.argv[2]
import g8
import s1

ORDER = np.array([int(f"{i:06b}"[::-1], 2) for i in range(64)]) * 4  # 0, 128, 64, 192, ...: gaps halve
SPREAD = np.full(256, -1e3)
SPREAD[ORDER] = -np.arange(64.)


def knob(P, pred, ends):
    ok, rd = s1.table(P, pred, ends)
    q = s1.hr.quantile(s1.hr.kstar(ok)[:19], s1.A)
    k = int(min(q, 64)) - 1
    return ~ok[19:, k], rd[19:, k], not np.isfinite(q)


def free(P):
    return knob(P, np.repeat(SPREAD[None], len(P), 0), s1.climb_ends(P))[:2]


def judge(a):
    name, L, _ = a
    o = []
    for P, ends, pred, los, *_ in L:
        m, n, bad = knob(P, pred, ends)
        l = los[19:]
        o.append((m.mean(), n.mean(), bad, np.percentile(s1.hr.first_good_rank(P[19:], pred[19:]), 90), m[l].mean() if l.any() else np.nan, m[~l].mean() if (~l).any() else np.nan))
    return name, np.array(o)


s1.fr_, s1.judge = free, judge

if __name__ == "__main__":
    import torch
    import models as M
    from r3 import Mean
    ny = sys.argv[1] == "ny"
    o = []
    for s in range(3):
        o.append(s1.make("Ray2"))
        o[-1].load_state_dict(torch.load(s1.CK / (f"g8_{s}.pt" if ny else f"s2_Ray2_15_{s}.pt"), weights_only=True))
    C = tuple(g8.NY) if ny else s1.VAL
    r, _ = s1.evaluate(C, {"Ray2": Mean(o).to(M.DEV).eval()}, n=100, cap=64, seed=3 if ny else 2)
    L = [f"Corrected calibration, {sys.argv[1]}, positions {sys.argv[2] or 'exact'}. SIMULATED. Last two columns: miss of visible and blocked users."]
    for ctx in ((6, 25), (25,), (6,), (0,)):
        for v in C:
            rd = lambda m, j=1: np.stack([np.mean([r[(v, i), m, c][:, j] for c in (ctx if m != "Free search" else (-1,))], 0) for i in range(3)])  # noqa: E731
            f, x = rd("Free search"), rd("Ray2")
            S = {m: rd(m) for m in ("Point", "Lookup", "Hybrid")}
            b = min(S, key=lambda m: S[m].mean())
            L.append(f"sweeps {ctx} {v}: Free {f.mean():.1f} Point {S['Point'].mean():.1f} Lookup {S['Lookup'].mean():.1f} Hybrid {S['Hybrid'].mean():.1f} Ray2 {x.mean():.1f} | Hybrid vs free {1 - S['Hybrid'].mean() / f.mean():+.1%}; Ray2 vs {b} {1 - x.mean() / S[b].mean():+.1%}, fewer at {(x.mean(1) < S[b].mean(1)).sum()}/3 | miss "
                     + " ".join(f"{m} {rd(m, 0).mean():.3f}" for m in ("Free search", "Hybrid", "Ray2")) + f" (limit {.1 + 2 * rd('Ray2', 0).std() / np.sqrt(rd('Ray2', 0).size):.3f})")
    L += ["  " + x for x in s1.show(r, C)]
    (g8.H / f"fixed_{sys.argv[1]}_{sys.argv[2] or 'exact'}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L[:1 + 4 * len(C)]))
