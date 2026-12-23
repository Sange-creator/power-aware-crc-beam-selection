"""E16b (PROTOCOL_GAPS.md): G1 floor comparison with 16 beams, MEASURED; G2 pair floor against the entropy floor, SIMULATED labels.
Run: python3 BM/E16/gaps.py"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import attacks
from e16 import A, HERE, s2
from stage1d import probs


def best_size(p):
    """Smallest average size with coverage 1-a: take the largest probabilities over all places."""
    q = np.sort(p.ravel())[::-1]
    c = np.cumsum(q) / len(p)
    k = np.searchsorted(c, 1 - A)
    return (k + (1 - A - (c[k - 1] if k else 0)) * len(p) / q[k]) / len(p)


def g2(s):
    xy, P, seq = s2.load(s)
    out = []
    for pw in (.7, 1.5, 3):
        p = probs(xy, P.argmax(1), xy, 15) ** pw
        p /= p.sum(1, keepdims=True)
        H = -(p * np.log(np.maximum(p, 1e-300))).sum(1).mean()
        h = -(A * np.log(A) + (1 - A) * np.log(1 - A))
        out.append((best_size(p), (1 - A) ** 2 / (p ** 2).sum(1).mean(), np.exp((H - h - A * np.log(64)) / (1 - A)) * (1 - A)))
    return s, out


if __name__ == "__main__":
    sc, L = s2.DEV + s2.FROZEN, ["E16b. G1 MEASURED, 16 beams, post hoc."]
    with ProcessPoolExecutor(4) as ex:
        for st in (0, 2):
            out = list(ex.map(attacks.one, sc, [st] * len(sc)))
            L.append(f"start {st}: list / fair floor below 1: " + ", ".join(f"{k} {sum(f[k][0] for _, f in out)}/11" for k in ("P-named", "P-skip1")))
            for s, (l, f) in zip(sc, out):
                L.append(f"  scenario {s}: " + "; ".join(x.strip().split(" dB  ")[0].replace("  ", " ") + " dB, ratio " + x.split("lists ")[1] for x in l[1:4]))
        L.append("G2 SIMULATED labels: true smallest size | pair floor | entropy floor (true entropy), for flat, medium, sharp labels")
        W = []
        for s, o in ex.map(g2, sc):
            L.append(f"  scenario {s}: " + "   ".join("{:.2f} | {:.2f} | {:.2f}".format(*x) for x in o))
            assert all(x[1] <= x[0] + 1e-9 and x[2] <= x[0] + 1e-9 for x in o)
            W += o
        W = np.array(W)
        L.append(f"pair floor is the tighter one in {(W[:, 1] > W[:, 2]).sum()}/{len(W)}; share of the true size reached: pair {np.median(W[:, 1] / W[:, 0]):.2f}, entropy {np.median(W[:, 2] / W[:, 0]):.2f} (medians)")
    (HERE / "gaps.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))
