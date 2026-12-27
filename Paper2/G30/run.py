"""SIMULATED development test (PROTOCOL.md). python3 run.py old | rival | net <name_seed[,name_seed]> : traces. python3 run.py score <net names, comma>"""
import importlib.util
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[1:1] = [str(H.parent / "G28"), str(H.parent / "G29")]
import g29  # noqa: E402

CITIES, N, K = g29.CITIES, 19, 256
SET = ((0., 1), (.5, 1), (1., 1), (.5, 4), (1., 4))
D_ERR = .002  # error budget of the fallback, fixed before the run
CUTS = (0, .02, .05, .1, .2)


def inputs(ci, tw, s):
    """Users, true powers and noise of Week20."""
    import data
    z = np.load(H.parent / f"G28/matched/{CITIES[ci]}_{tw}_{s:.1f}.npz")
    t = data.load(CITIES[ci], tw, "gps3")
    return t, z["cx"], z["q"], z["db"], np.maximum(z["db"] + t["pk"][z["q"], None] + z["noise"], 0).astype(np.float32)


def play(N_, t, cx, q, db, V, s, batch, T=72, nc=25):
    """Average of the networks N_; one array split x user x round of success and of the miss chance."""
    import torch
    from net import DEV, NC
    n, m = q.shape
    f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
    a = np.arcsin(np.clip(t["ul"], -1, 1))
    b = dict(r=f(t["r"][q]), ang=f(a[q]), cr=f(t["r"][cx]), cang=f(a[cx]), cd=f(t["dB"][cx]), cpk=f(t["pk"][cx]), m=(torch.arange(NC, device=DEV) < nc).float().expand(n, NC), noise=torch.full((n,), float(s), device=DEV))
    D, V = f(db), f(V)
    read, ok, sc = torch.zeros((n, m, K), dtype=torch.bool, device=DEV), [], []
    with torch.no_grad():
        for i in range(0, T + 1, batch):
            b["obs"], b["val"] = read.float(), V * read
            o = [g(b) for g in N_]
            if i:
                y = torch.stack([torch.softmax(x[2], -1) for x in o]).mean(0)
                ok.append(D.gather(2, y.argmax(-1, keepdim=True))[..., 0] >= -1)
                sc.append(torch.stack([torch.sigmoid(x[1]) for x in o]).mean(0))
            y = torch.stack([torch.softmax(torch.where(read, -1e9, x[0]), -1) for x in o]).mean(0)
            read.scatter_(2, torch.where(read, -1., y).topk(batch, -1)[1], True)
    return torch.stack(ok, -1).cpu().numpy(), torch.stack(sc, -1).cpu().numpy()


def nets(names):
    import torch
    from net import DEV, Search
    o = []
    for nm in names:
        f = H.parents[1] / f"Sim/out/g28_models/{nm}.pt"
        o.append(Search())
        o[-1].load_state_dict(torch.load(f, weights_only=True) if f.exists() else torch.load(f.with_suffix(".part"), weights_only=True)["ema"])
        o[-1].to(DEV).eval()
    return o


def traces(what, names=()):
    t0 = time.time()
    if what == "net":
        G, tag = nets(names), "+".join(names)
    if what == "rival":
        import kstop
        import rival
        h, m, tag = json.load(open(H / "tuned.json")), pickle.load(open(H / "count.pkl", "rb")), "rival"
    if what == "old":  # v1 and BeamCount without noise training, only the setting Week20 did not run
        import matched_rollouts as mr
        P = mr.policies()
        for ci, c in enumerate(CITIES):
            for tw in range(3):
                r = mr.rollout(c, tw, 1., *P, 4)
                np.savez(H / f"trace_old_{ci}_{tw}_1.0_4.npz", **{k: r[k] for k in ("net_ok", "net_p", "count_ok", "count_p")})
        return
    for s, b in SET:
        for ci in range(5):
            for tw in range(3):
                t, cx, q, db, V = inputs(ci, tw, s)
                if what == "net":
                    r = [play(G, t, cx[j:j + 4], q[j:j + 4], db[j:j + 4], V[j:j + 4], s, b) for j in (0, 4)]
                    ok, p = [np.concatenate(x) for x in zip(*r)]
                else:
                    r = [rival.run(h, t, cx[j], q[j], s, V=V[j], batch=b) for j in range(8)]
                    ok, F = [np.stack(x) for x in zip(*r)]
                    p = kstop.chance(m, F.reshape(-1, *F.shape[2:])).reshape(ok.shape)
                np.savez(H / f"trace_{tag}_{ci}_{tw}_{s}_{b}.npz", ok=ok, p=p)
        print(tag, s, b, f"{time.time() - t0:.0f} s", flush=True)


def load(m, ci, tw, s, b):
    if m in ("v1", "BeamCount"):
        k = "net" if m == "v1" else "count"
        f = H / f"trace_old_{ci}_{tw}_1.0_4.npz" if (s, b) == (1., 4) else H.parent / "G28/matched" / ("batch4" if b == 4 else "") / f"{CITIES[ci]}_{tw}_{s:.1f}.npz"
        z = np.load(f)
        return z[k + "_ok"], z[k + "_p"]
    z = np.load(H / f"trace_{m}_{ci}_{tw}_{s}_{b}.npz")
    return z["ok"], z["p"]


def tower(a):
    """method x cut x (readings, miss, fallback, rounds), mean over splits; last method: no search."""
    M, ci, tw, s, b = a
    db = np.load(H.parent / f"G28/matched/{CITIES[ci]}_{tw}_0.5.npz")["db"].astype(float)
    o = np.zeros((8, len(M) + 1, len(CUTS), 4))
    for j in range(8):
        D = db[j, N:]
        if s:
            F = g29.shortlist(D, s, D_ERR / 2, D_ERR / 2, np.random.default_rng([33, ci, tw, j]))[:2]
            no = g29.shortlist(D, s, .05, .05, np.random.default_rng([34, ci, tw, j]))[:2]
        else:
            F = no = (np.zeros(len(D), bool), np.full(len(D), K))
        o[j, -1] = no[1].mean(), no[0].mean(), 1, 2 if s else 1
        for q, m in enumerate(M):
            ok, p = [x[j] for x in load(m, ci, tw, s, b)]
            p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
            T = ok.shape[1]
            for c, cut in enumerate(CUTS):
                sc = np.log(p / (1 - p)) - cut * b * np.arange(1, T + 1)
                for rank, w in ((1, D_ERR / .05), (2, 1 - D_ERR / .05)) if s else ((2, 1.),):
                    k = g29.early(ok, sc, rank)
                    hit = ok[N:][np.arange(len(k)), np.maximum(k, 1) - 1]
                    f = k == 0
                    o[j, q, c] += w * np.array([np.where(f, F[1] + (T * b if s else 0), k * b).mean(), np.where(f, F[0], ~hit).mean(), f.mean(), np.where(f, T + (2 if s else 1), k).mean()])
    return o.mean(0)


def score(names):
    M = ["v1", "BeamCount", "rival", *names]
    pick = [CUTS.index(.05 if m in ("BeamCount", "rival") else .1) for m in M] + [0]
    g, L, R = np.random.default_rng(0), [f"G30. SIMULATED development, 15 towers, 8 splits, error budget {D_ERR}. Readings (misses) fallback share, rounds"], {}
    with ProcessPoolExecutor(4) as ex:
        for s, b in SET:
            X = np.stack(list(ex.map(tower, [(M, c, t, s, b) for c in range(5) for t in range(3)]))).reshape(5, 3, len(M) + 1, len(CUTS), 4)
            Y = np.stack([X[:, :, q, c] for q, c in enumerate(pick)], 2)
            m = Y.mean((0, 1))
            R[f"{s}_{b}"] = X
            L.append(f"\nnoise {s} dB, {b} per round")
            old = min((1, 2), key=lambda q: m[q, 0])
            for q, nm in enumerate(M + ["no search"]):
                x = f"{ {'rival': 'BeamCount with noise'}.get(nm, nm):22s} {m[q, 0]:6.1f} ({m[q, 1]:.3f}) {m[q, 2]:.3f} {m[q, 3]:4.1f}  towers over 10% {(Y[:, :, q, 1] > .1).sum():2d}  by city " + " ".join(f"{v:.1f}" for v in Y[:, :, q, 0].mean(1))
                if nm in names:
                    B = []
                    for _ in range(4000):
                        y = Y[g.integers(0, 5, 5)[:, None], g.integers(0, 3, (5, 3))][:, :, :, 0].mean((0, 1))
                        B.append(1 - y[q] / y[old])
                    c = Y[..., 0].mean(1)
                    x += f" | against best rival ({(M[old])}): {1 - m[q, 0] / m[old, 0]:.1%} [{np.quantile(B, .025):.1%}, {np.quantile(B, .975):.1%}], cities {(c[:, q] < c[:, old]).sum()}/5, towers {(Y[:, :, q, 0] < Y[:, :, old, 0]).sum()}/15"
                L.append(x)
            L.append("   other cuts " + str(CUTS) + ": " + "; ".join(f"{nm} " + " ".join(f"{v:.1f}" for v in X[:, :, q, :, 0].mean((0, 1))) for q, nm in enumerate(M)))
    np.savez_compressed(H / "result.npz", names=M, **R)
    (H / "summary.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2].split(",") if len(sys.argv) > 2 else [])
    else:
        traces(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else ())
