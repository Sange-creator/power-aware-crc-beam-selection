"""MEASURED. Correction E37: feedback rounds of the "best list", and the same list without its climb (truly one round). Design, splits and settings of ../G37."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; P2 = H.parent
sys.path.insert(1, str(P2 / "G37"))
import g37  # noqa: E402  (repairs scenario 3)
M, G = g37.M, g37.M.G


def rounds(P, rank, q):
    """Round 1 reads q beams. Every later round reads the unread neighbours of the strongest beam so far; move while the power rises."""
    n = np.zeros(len(P))
    for i, (p, k) in enumerate(zip(P, rank)):
        seen = set(k[:q].tolist()); b = max(seen, key=lambda j: p[j]); n[i] = 1
        while True:
            N = {j for j in (b - 1, b + 1) if 0 <= j < 64}
            if N - seen: n[i] += 1; seen |= N
            w = max(N, key=lambda j: p[j])
            if p[w] <= p[b]: break
            b = w
    return n


def job(a):
    k, g, h, s = a
    t = G.site(g); src = g37.src(g) if g in M.DEV else M.DEV
    m, ca, te, w = M.split6(g, 1301, s)
    q = np.r_[ca, te]; P, E = t["P"][q], t["E"][q]
    R = G.ranking(G.kernel(h, src, t, m, q), h["stride"]); o = []
    for up in (True, False):
        x, y = G.safe(P, E, R, up)
        if up:  # list length back from the readings rule: smallest q whose calibration misses allow it
            v = np.take_along_axis(P[:19], R[:19], 1); b = np.take_along_axis(R[:19], np.maximum.accumulate(np.where(v == np.maximum.accumulate(v, 1), np.arange(64), 0), 1), 1)
            ok = np.take_along_axis(P[:19], np.take_along_axis(E[:19], b, 1), 1) >= P[:19].max(1, keepdims=True) * 10 ** -.1
            L = int(np.sort(np.where(ok, 0, np.arange(1, 65)).max(1) + 1)[17])
            r = rounds(P[19:], R[19:], L) if L <= 64 else np.ones(len(te))
        else: r = np.ones(len(te))
        o.append([(x * w).sum(), (y * w).sum(), (r * w).sum()])
    return o


if __name__ == "__main__":
    T = {"new": json.load(open(P2 / "G37/tuned.json")), "old": {k: v["kernel"] for k, v in json.load(open(P2 / "G13/tuned.json")).items()}}
    J = [(k, g, T[k][g if g in M.DEV else "final 6"], s) for k in T for g in g37.SITES for s in range(100)]
    with ProcessPoolExecutor(3) as ex: R = np.array(list(ex.map(job, J, chunksize=20))).reshape(2, 7, 100, 2, 3).mean(2)
    R = np.concatenate([R[:, :5], R[:, 5:].mean(1, keepdims=True)], 1); S = np.load(P2 / "G37/table.npz"); L = ["MEASURED. list, sites A B E F H C, 100 splits, 25 + 19 sweeps"]
    for i, k in enumerate(T):
        d = abs(R[i, :, 0, :2] - S[k].mean(1)[:, :2]).max()
        for j, u in enumerate(("with climb", "one round, no climb")):
            m = R[i, :, j]; L.append(f"{k} settings, {u}: readings {m[:, 1].round(1)} mean {m[:, 1].mean():.2f} | misses % {(100 * m[:, 0]).round(1)} mean {100 * m[:, 0].mean():.1f} | rounds {m[:, 2].round(2)} mean {m[:, 2].mean():.2f}" + (f" | largest difference from the stored G37 values {d:.1e}" if j == 0 else ""))
    np.savez(H / "rounds.npz", R=R); (H / "summary.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
