"""Review 3 stress tests (EXPLORATORY). Rules: BM/REVIEW3/PROTOCOL.md. Run: python3 BM/REVIEW3/stress.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E4"))
import e4  # noqa: E402  (brings e1 and its guard)

e1 = e4.e1
B, NONB = e4.B, e4.NONB
SPL = 200


def boot(miss, seq, reads=None, n=2000):
    """Drive-level bootstrap interval for a per-sample mean."""
    u, c = np.unique(seq, return_inverse=True)
    m, k = np.bincount(c, weights=miss), np.bincount(c)
    r = np.random.default_rng(0).integers(0, len(u), (n, len(u)))
    return np.percentile(m[r].sum(1) / k[r].sum(1), [2.5, 97.5])


# ---------------------------------------------------------------- A
class Reader:
    def __init__(self, p):
        self.p, self.seen = p, set()

    def read(self, js):
        self.seen.update(int(j) for j in js if 0 <= j < 64)

    def best(self):
        return max(sorted(self.seen), key=lambda j: self.p[j])


def coarse(p, stride, half):
    r = Reader(p)
    r.read(range(0, 64, stride))
    b = r.best()
    r.read(range(b - half, b + half + 1))
    return r


def binary(p, climb):
    r = Reader(p)
    r.read(B)
    for h in (4, 2, 1):
        b = r.best()
        r.read((b - h, b + h))
    while climb:
        b, n = r.best(), len(r.seen)
        r.read((b - 1, b + 1))
        if len(r.seen) == n:
            break
    return r


def track(P, seq, half):
    sv, rd = np.empty(len(P)), np.empty(len(P))
    prev = None
    for i, p in enumerate(P):
        if i == 0 or seq[i] != seq[i - 1]:
            r = coarse(p, 4, 2)
        else:
            r = Reader(p)
            r.read(range(prev - half, prev + half + 1))
            if p[r.best()] < sv[i - 1] * 10 ** -0.3:
                keep = r.seen
                r = coarse(p, 4, 2)
                r.seen |= keep
        prev = r.best()
        sv[i], rd[i] = p[prev], len(r.seen)
    return sv, rd


def part_a(name, D):
    P, seq = D["power"], D["seq_key"]
    thr = P.max(1) * 10 ** -0.1
    fns = {"BIN": lambda p: binary(p, False), "BIN-CLIMB": lambda p: binary(p, True), "C5": lambda p: coarse(p, 5, 2),
           "C6": lambda p: coarse(p, 6, 3), "C4": lambda p: coarse(p, 4, 2), "C8": lambda p: coarse(p, 8, 4)}
    out = []
    groups = [(name, np.ones(len(P), bool))]
    if len(np.unique(D["scen_of"])) > 1:
        groups += [(f"  s{s}", D["scen_of"] == s) for s in np.unique(D["scen_of"])]
    res = {}
    for k, f in fns.items():
        rs = [f(p) for p in P]
        res[k] = np.array([p[r.best()] for p, r in zip(P, rs)]), np.array([len(r.seen) for r in rs])
    for h in (1, 2):
        res[f"TRACK{h}"] = track(P, seq, h)
    fl = P.min(1)
    for g, sel in groups:
        for k, (sv, rd) in res.items():
            m = sv < thr
            lo, hi = boot(m[sel], seq[sel])
            sub = (sv - fl) < (P.max(1) - fl) * 10 ** -0.1
            loss = 10 * np.log10(P.max(1) / sv)
            out.append(f"A {g:5s} {k:9s} miss {m[sel].mean():.4f} [{lo:.4f},{hi:.4f}] reads {rd[sel].mean():5.2f} "
                       f"(max {rd[sel].max():.0f}) loss {loss[sel].mean():.3f} dB floor-sub {sub[sel].mean():.4f}")
    return out


# ---------------------------------------------------------------- B
def part_b(g):
    torch.set_num_threads(1)
    T = e4.dev_tower(g)
    P, key, drives = T["power"], T["seq_key"], T["drives"]
    src = np.concatenate([e4.dev_tower(h)["power"] for h in e4.DEV if h != g])
    feats, heads, _ = e4.pretrain_feats(src, P)
    y, thr = P.argmax(1), P.max(1) * 10 ** -0.1
    des = [e1.designs(key, None, drives, None, np.random.default_rng([777_000 + s, e4.DEV.index(g)]), "R") for s in range(SPL)]
    fit6 = np.stack([d[0] for d in des])
    fit55 = np.stack([np.r_[d[0], d[1][49][0]] for d in des])
    W6, W55 = e4.finetune(feats, heads, fit6, y), e4.finetune(feats, heads, fit55, y)
    X = e1.inputs(P, None, B, False)
    XB = 10 * np.log10(P[:, B] / P[:, B].max(1, keepdims=True))
    U = P / P.max(1, keepdims=True)
    acc = {k: np.zeros(2) for k in ("BASE", "NO-FT", "FT55", "LOCAL55", "KNN55")}
    for s in range(SPL):
        te = des[s][1][49][1]
        F = feats[s % 3][te]
        W0, b0 = (a.numpy() for a in heads[s % 3])
        sc = {"BASE": F @ W6[0][s] + W6[1][s], "NO-FT": F @ W0 + b0, "FT55": F @ W55[0][s] + W55[1][s]}
        c = fit55[s]
        nn = np.argsort(((XB[te][:, None] - XB[c][None]) ** 2).sum(2), 1)[:, :5]
        sc["KNN55"] = U[c][nn].mean(1)
        if s < 60:  # from-scratch training is slow: first 60 splits, 600 steps
            m = e1.pretrain(X[c], y[c], s % 3, steps=600)
            with torch.no_grad():
                sc["LOCAL55"] = m(torch.tensor(X[te])).numpy()
        for k, v in sc.items():
            o = np.argsort(-v[:, NONB], 1, kind="stable")
            cm = e1.served_curve(P[te], B, NONB, o)
            acc[k] += (cm[:, 8] < thr[te]).sum(), len(te)
    return [f"B {g} top-8 miss (16 readings): " + ", ".join(f"{k} {a[0] / a[1]:.4f}" for k, a in acc.items())]


# ---------------------------------------------------------------- C
def part_c(name, D):
    P, seq = D["power"], D["seq_key"]
    pk, a = P.max(1), P.argmax(1)
    w1, w3 = (P >= pk[:, None] * 10 ** -0.1).sum(1), (P >= pk[:, None] * 10 ** -0.3).sum(1)
    pof = 10 * np.log10(pk / P.min(1))
    out = [f"C {name}: peak power max {pk.max():.3f}, share of peaks within 2% of it {(pk > 0.98 * pk.max()).mean():.4f}"]
    for lo, hi in ((0, 3), (3, 6), (6, 9), (9, 30)):
        s = (pof >= lo) & (pof < hi)
        if s.sum() > 50:
            out.append(f"C {name} peak/floor {lo}-{hi} dB: share {s.mean():.3f}, beams within 1 dB median {np.median(w1[s]):.0f}, "
                       f"within 3 dB median {np.median(w3[s]):.0f}")
    q = np.quantile(pk, [.5, .75, .9])
    hi = pof >= 6
    for lab, s in (("low half", pk < q[0]), ("50-75%", (pk >= q[0]) & (pk < q[1])), ("75-90%", (pk >= q[1]) & (pk < q[2])), ("top 10%", pk >= q[2])):
        t = s & hi
        if t.sum() > 30:
            out.append(f"C {name} peak power {lab}, peak/floor >= 6 dB: n {t.sum()}, mean beams within 1 dB {w1[t].mean():.2f}, 3 dB {w3[t].mean():.2f}")
    same = seq[1:] == seq[:-1]
    far = np.abs(np.arange(64)[None] - a[1:, None]) > 16
    d = 10 * np.log10(P[1:] / P[:-1])
    nz = d[same][far[same]]
    old = P[1:][np.arange(len(a) - 1), a[:-1]]
    out.append(f"C {name} consecutive samples: far-beam change sd {nz.std():.3f} dB (single reading ~{nz.std() / 2 ** .5:.3f}); previous best "
               f"still within 1 dB {(old >= pk[1:] * 10 ** -0.1)[same].mean():.4f}; best index moves > 2 in {(np.abs(np.diff(a))[same] > 2).mean():.4f}")
    return out


def job(a):
    kind, g = a
    if kind == "B":
        return part_b(g)
    D = e4.dev_tower(g) if g in e4.DEV else e4.ca_tower(g)
    return part_a(g, D) + part_c(g, D)


def main():
    p = np.exp(-0.5 * ((np.arange(64) - 21) / 3.0) ** 2) + 0.01
    r = binary(p, False)
    assert r.best() == 21 and len(r.seen) <= 14 and coarse(p, 4, 2).best() == 21
    jobs = [("B", "A"), ("B", "B"), ("B", "E")] + [("AC", g) for g in ("A", "B", "E", "CA1", "CA2")]
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        L = [x for r in ex.map(job, jobs) for x in r]
    L += ["", "D break-even requests vs C4 (20 readings): H* = n(64-R)/(20-R), n = 49 (as reported) / 55 (all local sweeps) / 6 (F8, R=16)"]
    for lab, R in (("dev s1-s4 typical", 15.2), ("CA1", 15.27), ("CA2", 15.95)):
        L.append(f"D {lab} R {R}: {49 * (64 - R) / (20 - R):.0f} / {55 * (64 - R) / (20 - R):.0f} / {6 * 48 / 4:.0f}")
    txt = "EXPLORATORY stress tests, Review 3. A, B, E = dev; CA1, CA2 = College Ave, post hoc descriptive.\n" + "\n".join(L) + "\n"
    (HERE / "stress.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
