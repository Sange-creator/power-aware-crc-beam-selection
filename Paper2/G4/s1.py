"""SIMULATED. S1: train one candidate on 11 cities and save it. python3 s1.py train <name> [steps]; python3 s1.py eval"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")  # before torch is imported
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G0"))
import d4_check as d4  # noqa: E402
import headroom as hr  # noqa: E402
from feats import B, BEAM, CITIES, K, OUT  # noqa: E402

DEVC = ("losangeles", "dallas", "austin", "denver")
VAL = ("sanfrancisco", "columbus")
TRAIN = tuple(c for c in CITIES if c not in DEVC + VAL)
CK = OUT.parent / "g4_models"
S, A, CTX = 4, .1, (0, 6, 25)
MIX = (0, .5, 1, 2, 4, 8)


def make(name):
    name = name.split("@")[0]  # name@seed
    import models as M
    import ray2
    return {"Ray2": ray2.Ray2, "Ray2-long": ray2.Ray2, "Ray2-nomap": lambda: ray2.Ray2(use_map=False), "Ray2-climb": lambda: ray2.Ray2(climb=True), "Ray2-climb-nomap": lambda: ray2.Ray2(climb=True, use_map=False), "Ray2-link": lambda: ray2.Ray2(link=True), "RayNet": M.RayNet, "RayNet-nomap": lambda: M.RayNet(use_map=False), "MapNet": M.MapNet, "UNet": M.UNet}[name]()


def splits(t, seed, n):
    """n random draws of one user per 10 m tile: up to 25 local sweeps, 19 calibration, up to 300 test."""
    o = []
    for s in range(n):
        g = np.random.default_rng([seed, s])
        p = g.permutation(len(t["tile"]))
        f = g.permutation(np.unique(t["tile"][p], return_index=True)[1])
        o.append((p[f[:25]], p[f[25:44]], p[f[44:344]]))
    return o


def simple(t, c, q):
    """Scores of the rules that need no training."""
    pt = -np.abs(BEAM[None] - t["ul"][q][:, None])
    if not len(c):
        return {"Point": pt, "Lookup": pt, "Hybrid": pt}
    lk = hr.lookup(t["xy"][c], t["P"][c], t["xy"][q])
    lk = lk + 1e-6 * pt
    return {"Point": pt, "Lookup": lk, "Hybrid": np.where((t["vis"][q] == 0)[:, None], pt + 1e3, lk)}


def table(P, pred, ends):
    """Read every 4th beam in the model's order, climb from the best so far: success and readings after k = 1..64 reads."""
    n, C = len(P), np.arange(0, K, S)
    r = np.arange(n)[:, None]
    pr = C[np.argsort(-pred[:, C], 1, kind="stable")]
    v = P[r, pr]
    bp = np.where(v == np.maximum.accumulate(v, 1), np.arange(len(C)), 0)
    b = pr[r, np.maximum.accumulate(bp, 1)]
    e = ends[r, b]
    lo, hi = np.maximum(np.minimum(b, e) - 1, 0), np.minimum(np.maximum(b, e) + 1, K - 1)
    when = np.empty((n, len(C)), int)
    when[r, pr // S] = np.arange(len(C))
    k = np.arange(len(C))
    ins = sum(((C[j] >= lo) & (C[j] <= hi) & (when[:, j:j + 1] <= k)).astype(int) for j in range(len(C)))
    return P[r, e] >= P.max(1, keepdims=True) * 10 ** -.1, k + 1 + hi - lo + 1 - ins


def judge(a):
    """One tower, one method: list of (P, ends, pred, ncal) per split -> mean miss, readings, fallback, rank90."""
    name, L, cap = a
    o = []
    for P, ends, pred, los, fm, fr in L:
        ok, rd = table(P, pred, ends)
        ks = hr.kstar(ok)
        ks = np.where(ks > cap, np.inf, ks)
        q = hr.quantile(ks[:19], A)
        te = slice(19, None)
        m, n, fb = (~ok[te, int(q) - 1], rd[te, int(q) - 1], 0) if np.isfinite(q) else (fm, fr, 1)
        rk = hr.first_good_rank(P[te], pred[te])
        top = pred[te].argmax(1) == P[te].argmax(1)
        l = los[te]
        o.append((m.mean(), n.mean(), fb, np.percentile(rk, 90), top[l].mean() if l.any() else np.nan, top[~l].mean() if (~l).any() else np.nan))
    return name, np.array(o)


def free(P):
    cal, te = np.arange(19), np.arange(19, len(P))
    s, r = d4.best_search(P, P, cal, te)[2]
    sc, rd = d4.search_obs(P[te], P[te], s, 0 if r == "climb" else r, climb=r == "climb")
    return ~sc, rd


def climb_ends(P):
    """Where steepest ascent from each beam stops."""
    st = np.stack([P, np.pad(P, ((0, 0), (1, 0)), constant_values=-1)[:, :-1], np.pad(P, ((0, 0), (0, 1)), constant_values=-1)[:, 1:]]).argmax(0)
    nx = np.arange(K) + np.array([0, -1, 1])[st]
    for _ in range(8):
        nx = np.take_along_axis(nx, nx, 1)
    return nx


def fr_(P):
    return free(P)


def evaluate(cities, nets, n=40, cap=None, seed=1, mix=None):
    """nets: name -> model. Returns {(tower, method, ctx): array splits x 6}, free search readings and the cap."""
    import models as M
    T = [M.load(c, i) for c in cities for i in range(3)]
    jobs, res = [], {}
    with ProcessPoolExecutor(4) as ex:
        SP = [splits(t, seed, n) for t in T]
        PP = [t["P"][np.r_[ca, te]].astype(float) for t, sp in zip(T, SP) for _, ca, te in sp]
        FR = list(ex.map(fr_, PP, chunksize=10))
        for t, sp, z in zip(T, SP, range(len(T))):
            res[t["name"], "Free search", -1] = np.array([(m.mean(), r.mean(), 0, 0, 0, 0) for m, r in FR[z * n:z * n + n]])
        cap = cap or int(np.mean([v[:, 1].mean() for v in res.values()]) - 3)
        for z, (t, sp) in enumerate(zip(T, SP)):
            for nc in CTX:
                D = {}
                for s, (c, ca, te) in enumerate(sp):
                    q = np.r_[ca, te]
                    P = PP[z * n + s]
                    E = climb_ends(P) if nc == CTX[0] else t["E"][s]
                    t.setdefault("E", []).append(E)
                    R = simple(t, c[:nc], q)
                    for nm, net in nets.items():
                        a = M.predict(net, t, q, c[:nc])
                        if nm.startswith("Ray"):
                            R[nm] = a
                            continue
                        a = a - np.log(np.exp(a - a.max(1, keepdims=True)).sum(1, keepdims=True)) - a.max(1, keepdims=True)
                        for w in (mix[nm] if mix else MIX) if nc else (0,):
                            R[f"{nm}+{w}"] = a + w * np.log(np.maximum(R["Lookup"], 1e-4)) if w else a
                    for k, v in R.items():
                        D.setdefault(k, []).append((P, E, v.astype(np.float32), t["los"][q], *FR[z * n + s]))
                jobs += [((t["name"], k, nc), ex.submit(judge, (k, v, cap))) for k, v in D.items()]
        for k, j in jobs:
            res[k] = j.result()[1]
    return res, cap


def show(res, cities):
    L = []
    for nc in (-1,) + CTX:
        for m in dict.fromkeys(k[1] for k in res if k[2] == nc):
            v = {c: np.nanmean([res[k].mean(0) if not np.isnan(res[k]).any() else np.nanmean(res[k], 0) for k in res if k[1:] == (m, nc) and k[0][0] == c], 0) for c in cities}
            a = np.nanmean(list(v.values()), 0)
            L.append(f"sweeps {max(nc, 0):2d} {m:16s} readings {a[1]:5.1f} [" + " ".join(f"{v[c][1]:5.1f}" for c in cities) + f"] miss {a[0]:.3f} fallback {a[2]:.2f} rank90 {a[3]:5.1f} top-1 LoS {a[4]:.2f} NLoS {a[5]:.2f}")
    return L


if __name__ == "__main__":
    import torch
    import models as M
    CK.mkdir(exist_ok=True)
    if sys.argv[1] == "train":
        nm, steps = sys.argv[2], int(sys.argv[3])
        t0 = time.time()
        seed = int(nm.split("@")[1]) if "@" in nm else 0
        torch.manual_seed(seed)
        kw = dict(T=8, n=32) if nm.startswith("Ray2") else {}  # more towers per step
        net = M.train(make(nm), [M.load(c, i) for c in TRAIN for i in range(3)], steps, seed=seed, log=250, **kw)
        torch.save(net.cpu().state_dict(), CK / f"s1_{nm}.pt")
        print(nm, "done", round(time.time() - t0), "s", flush=True)
    else:
        nets = {}
        pick = sys.argv[3].split(",") if len(sys.argv) > 3 else None
        for f in sorted(x for x in CK.glob("s1_*.pt") if not pick or x.stem[3:] in pick):
            nets[f.stem[3:]] = make(f.stem[3:])
            nets[f.stem[3:]].load_state_dict(torch.load(f, weights_only=True))
            nets[f.stem[3:]].to(M.DEV).eval()
        t0 = time.time()
        res, cap = evaluate(DEVC, nets, n=20)
        L = [f"S1 dev cities {DEVC}. SIMULATED. cap {cap}. {time.time() - t0:.0f} s"] + show(res, DEVC)
        (H / (sys.argv[2] if len(sys.argv) > 2 else "s1.txt")).write_text("\n".join(L) + "\n")
        print("\n".join(L))
