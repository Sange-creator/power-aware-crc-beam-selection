"""E10 main run: borrowed against local list length under computer-added reading noise. Rules: BM/E10/PROTOCOL.md.
MEASURED dev towers. Saves per-job counts; stats.py makes the tests.
Run: python3 BM/E10/e10.py   (E10_SMOKE=<dir>: beams shuffled within every sample, 20 training steps, output in <dir>)"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SMOKE = os.environ.get("E10_SMOKE")
if SMOKE:
    os.environ["E9_STEPS"] = "20"
sys.path.insert(0, str(HERE.parent / "E9"))
import learners as L9  # noqa: E402
import torch  # noqa: E402
from learners import e1, e8  # noqa: E402

OUT = Path(SMOKE) if SMOKE else HERE / "scores"
SIG, DRAWS, SPL, SEED, N = (0.0, 0.1, 0.2, 0.3, 0.5), 10, 500, 152_000, 49
ALPHAS, TOLS = (0.02, 0.05, 0.10), (1, 2, 3)
RULES = ("C0", "C1", "C2", "C3", "C3 half", "C3 double")
if SMOKE:
    _tower = e8.tower

    def _shuffled(g):
        P, sc, key = _tower(g)
        return np.random.default_rng(1).permuted(P, axis=1), sc, key
    e8.tower = _shuffled


def noisy(P, sd, *seed):
    return P * 10 ** (np.random.default_rng([SEED, *seed]).normal(0, sd, P.shape) / 10) if sd else P


def served_beams(V, B, order):
    """Beam that looks best in V after the grid plus K = 0..M further reads. Shape (n, M + 1)."""
    r = np.arange(len(V))
    b0 = B[V[:, B].argmax(1)]
    seq = np.concatenate([b0[:, None], order.astype(int)], 1)
    v = V[r[:, None], seq]
    new = np.ones_like(v, bool)
    new[:, 1:] = v[:, 1:] > np.maximum.accumulate(v, 1)[:, :-1]
    pos = np.maximum.accumulate(np.where(new, np.arange(v.shape[1]), 0), 1)
    return seq[r[:, None], pos]


def misses(R, b, tol):
    return R[np.arange(len(R))[:, None], b] < R.max(1, keepdims=True) * 10 ** (-tol / 10)


def safe_score(m):
    """One more than the largest K that is a miss, 0 if none (protocol section 4)."""
    k = m.shape[1]
    return np.where(m.any(1), k - m[:, ::-1].argmax(1), 0)


def job(a):
    g, pat = a
    path = OUT / f"{g}_{pat.replace('/', '-')}.npz"
    if path.exists():
        return a, 0.0
    t0 = time.time()
    torch.set_num_threads(1)
    P, sc, key = e8.tower(g)
    gi, pi = e1.TOWERS.index(g), list(L9.PAT).index(pat)
    B, nonB = L9.grid(pat)
    M, S = len(nonB), L9.sources(g)
    rank = {f"{pat} 2x128 {goal}{' aug' if aug else ''}": (lambda V, ns=ns: L9.order_of(sum(L9.predict(ns, V, B)), nonB))
            for goal in L9.GOALS for aug in (0, 1)
            for ns in [[L9.train(S, B, "2x128", goal, aug, s) for s in L9.SEEDS]]}
    if pat in ("6/1", "8/3"):
        rank[f"interp {pat}"] = lambda V: nonB[e8.interp_order(V, B, nonB)]
    drives = np.unique(key)
    col, nd = np.searchsorted(drives, key), len(drives)
    des = {}
    for ai, arm in enumerate(e1.ARMS):
        for s in range(SPL):
            cal, te = e1.designs(key, None, drives, L9.early_of(sc, key), np.random.default_rng([SEED + s, gi, ai]), arm)[1][N]
            des[ai, s] = cal, np.unique(col[te])
    T = np.zeros((2, SPL, nd), np.uint8)
    for (ai, s), (_, d) in des.items():
        T[ai, s, d] = 1
    names = list(rank)
    # miss counts per learner, sigma, draw, tolerance, K, drive; the last tolerance slot = 1 dB judged on the own sweep (C1's view)
    C = np.zeros((len(names), len(SIG), DRAWS, 4, M + 1, nd), np.uint16)
    loss = np.zeros((len(names), len(SIG), M + 1))
    K = np.zeros((len(names), len(SIG), len(RULES), len(TOLS), len(ALPHAS), 2, SPL), np.uint8)

    def count(m):
        return np.stack([np.bincount(col[m[:, k]], minlength=nd) for k in range(m.shape[1])])
    for si, sd in enumerate(SIG):
        nd_ = DRAWS if sd else 1
        W = [noisy(P, sd, gi, si, d) for d in range(nd_)]
        X = {f: [noisy(w, sd * f, gi, si, d, 1, int(2 * f)) for d, w in enumerate(W)] for f in (1, 0.5, 2)} if sd else {}
        for li, n in enumerate(names):
            sco = np.zeros((len(RULES), len(TOLS), nd_, len(P)), int)
            for d in range(nd_):
                b = served_beams(W[d], B, rank[n](W[d]))
                loss[li, si] += (10 * np.log10(P.max(1, keepdims=True) / P[np.arange(len(P))[:, None], b])).mean(0) / nd_
                for ti, tol in enumerate(TOLS):
                    m = misses(P, b, tol)
                    C[li, si, d, ti] = count(m)
                    own = misses(W[d], b, tol)
                    if ti == 0:
                        C[li, si, d, 3] = count(own)
                    sco[0, ti, d], sco[1, ti, d] = safe_score(m), safe_score(own)
                    sco[2, ti, d] = safe_score(misses(W[(d + 3) % nd_], b, tol))
                for ri, f in ((3, 1), (4, 0.5), (5, 2)):
                    b3 = served_beams(X[f][d], B, rank[n](X[f][d])) if sd else b
                    for ti, tol in enumerate(TOLS):
                        sco[ri, ti, d] = safe_score(misses(W[d], b3, tol))
            for (ai, s), (cal, _) in des.items():
                for ri in range(len(RULES)):
                    for ti in range(len(TOLS)):
                        srt = sco[ri, ti, s % nd_, cal]
                        for qi, al in enumerate(ALPHAS):
                            K[li, si, ri, ti, qi, ai, s] = min(e1.conf_K(srt, al, M), M)
        if not sd:
            C[:, si, 1:] = C[:, si, :1]
    D = dict(names=np.array(names), C=C, K=K, T=T, cnt=np.bincount(col, minlength=nd), loss=loss, nB=len(B))
    if pat == "8/3":  # untrained references under the same noise: every 4th beam then +-2, and the 13-reading search
        J, ref = np.arange(64)[None], np.zeros((2, len(SIG), DRAWS, nd), int)
        G4 = np.arange(0, 64, 4)
        G6, n6 = L9.grid("6/1")
        for si, sd in enumerate(SIG):
            for d in range(DRAWS):
                V = noisy(P, sd, gi, si, d)
                m4 = np.isin(np.arange(64), G4)[None] | (np.abs(J - G4[V[:, G4].argmax(1)][:, None]) <= 2)
                b4 = np.where(m4, V, 0).argmax(1)
                b6 = served_beams(V, G6, n6[e8.interp_order(V, G6, n6)])[:, 2]
                for q, b in enumerate((b4, b6)):
                    ref[q, si, d] = np.bincount(col[misses(P, b[:, None], 1)[:, 0]], minlength=nd)
        D["ref"] = ref
    np.savez_compressed(path, **D)
    return a, time.time() - t0


JOBS = [(g, p) for g in e1.TOWERS for p in L9.PAT]


def self_check():
    rng = np.random.default_rng(0)
    P, B, nonB = rng.random((50, 64)), *L9.grid("8/3")
    V, o = noisy(P, 1.0, 9), np.stack([rng.permutation(nonB) for _ in range(50)])
    b = served_beams(V, B, o)
    for i in range(50):
        for k in (0, 1, 7, 56):
            read = list(B) + list(o[i, :k])
            assert b[i, k] == max(read, key=lambda j: V[i, j])
    m = misses(P, b, 1)
    s = safe_score(m)
    for i in range(50):
        assert s[i] == max([k + 1 for k in range(57) if m[i, k]], default=0)
    m0 = misses(P, served_beams(P, B, o), 1)  # without noise the score is E8's score
    assert np.array_equal(safe_score(m0), m0.sum(1))


if __name__ == "__main__":
    self_check()
    OUT.mkdir(exist_ok=True, parents=True)
    t0 = time.time()
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        for f in as_completed([ex.submit(job, a) for a in JOBS]):
            a, dt = f.result()
            print(f"{time.time() - t0:6.0f} s  {'/'.join(a)}  {dt:.0f} s", flush=True)
