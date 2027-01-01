"""E10 step N0: upper estimate of reading noise from near-stationary consecutive samples. Rules: PROTOCOL.md section 2.
Run: python3 BM/E10/n0.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E8"))
from e8 import e1  # noqa: E402

L, est = ["E10 N0. MEASURED dev data. Upper estimate of reading noise (movement still included)."], []
for g in e1.TOWERS:
    D, X = [], []
    for i in e1.GROUPS[g]:
        xy, P, seq = e1.guarded_load(i)[:3]
        xy, P = np.asarray(xy, float), np.asarray(P, float)
        assert np.ptp(xy, 0).max() > 5, "positions are not in metres"
        same = np.flatnonzero(seq[1:] == seq[:-1])
        D.append(np.hypot(*(xy[same + 1] - xy[same]).T[:2]))
        X += [(P[k], P[k + 1]) for k in same]
    D = np.concatenate(D)
    use = np.flatnonzero(D <= 0.2)
    if len(use) < 100:
        use = np.argsort(D, kind="stable")[:100]
    r = []
    for k in use:
        a, b = X[k]
        m = (a >= a.max() * 10 ** -0.6) & (b >= b.max() * 10 ** -0.6)
        if m.sum() >= 2:
            d = 10 * np.log10(b[m] / a[m])
            r.append((d - np.median(d)) / np.sqrt(2))
    r = np.concatenate(r)
    est.append(1.48 * np.median(np.abs(r)))
    L.append(f"{g}: {len(use)} of {len(D)} pairs, largest movement {D[use].max():.2f} m, {len(r)} beam differences; sigma0 {est[-1]:.3f} dB (plain sd {r.std():.3f})")
med = float(np.median(est))
primary = next((s for s in (0.1, 0.2, 0.3, 0.5) if med <= s), 0.5)
L.append(f"median {med:.3f} dB -> PRIMARY SIGMA {primary} dB" + ("; ABOVE 0.5: a 1 dB target cannot be checked with this data" if med > 0.5 else ""))
(HERE / "n0.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
