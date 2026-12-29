"""PROTOCOL.md part 2. python3 open.py aci_net | aci_list | round | table"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G57"), str(P2 / "G55")]
import g57 as N  # noqa: E402

SITES, GAM = N.SITES, .05
SET = {"4 per round": (4, 4, .05), "sizes for 14": None}
SET["sizes for 14"] = tuple(json.load(open(P2 / "G57/FROZEN.json"))["net14"][k] for k in "abc")


def windows(g, d):
    """drive order, one new sweep per drive: context, calibration, test rows, newest sweep of this drive (scored after serving)"""
    import g44
    w = [x for i, x in enumerate(g44.sets(g, d)) if i % 4 == 2]
    return [(c, a, np.r_[t, w[i + 1][1][-1] if i + 1 < len(w) else t[0]], len(t)) for i, (c, a, t) in enumerate(w)]


def run_aci(items):
    """items per drive: (scores of 19 calibration users, serve(threshold) -> loss, readings of test users and of the newest sweep). Returns miss, readings per drive for fixed level and ACI."""
    out = []
    for g in (0., GAM):
        a, v = .1, []
        for C, serve in items:
            r = int(np.floor(20 * a + 1e-9))
            if r < 1:
                m, n, e = 0., 64., 0.
            else:
                d, k = serve(np.sort(C)[r - 1] if r <= 19 else np.inf)
                m, n, e = (d[:-1] > 1).mean(), k[:-1].mean(), float(d[-1] > 1)
            v.append((m, n))
            a += g * (.1 - e)
        out.append(v)
    return np.array(out)  # rule x drive x 2


def aci_net():
    import g44
    nets, pack, g36, h = N.nets()
    R, t0 = {}, time.time()
    for nm, (a, b, c) in SET.items():
        n = N.counts(a, b)
        for g in SITES:
            o = []
            for d in range(g44.draws(g)):
                S = windows(g, d)
                I = [[] for _ in nets]
                for i in range(0, len(S), 32):
                    B = []
                    for cx, ca, te, k in S[i:i + 32]:
                        t = g44.task(g, cx, ca, te)
                        q = np.r_[np.arange(20 + k), np.zeros(10 - k, int)]
                        B.append(pack(t | {x: t[x][q] for x in ("r", "a", "V", "dB")}))
                    for r, m in enumerate(nets):
                        L, W = N.full(m, g36, h, *N.stack(B), a, b)
                        for j, x in enumerate(S[i:i + 32]):
                            l, s = L[j][:20 + x[3]], W[j][:20 + x[3]] - c * n

                            def serve(lam, l=l, s=s):
                                go = s[19:] < lam
                                y, k = go.any(1), go.argmax(1)
                                return np.where(y, l[19:][np.arange(len(k)), k], 0.), np.where(y, n[k], 64.)
                            I[r].append((np.where(l[:19] > 1, s[:19], np.inf).min(1), serve))
                o.append([run_aci(x) for x in I])
            R[f"{nm}|{g}"] = np.array(o)
        print(nm, round(time.time() - t0), flush=True)
    np.savez(H / "aci_net.npz", **R)


def list_job(a):
    import order as O
    import g44
    g, d = a
    (m, h), k, G = O.load(g), O.kern(g), O.g51.G
    I = [[], [], []]
    for cx, ca, te, n in windows(g, d):
        t = g44.task(g, cx, ca, te)
        q, o = O.rank(m, h, t)
        T = G.site(g)["dB"][np.r_[ca, te]]
        o2 = O.g51.order(G.site(g), k, N.src(g), cx, np.r_[ca, te])
        for i, (oo, x) in enumerate(((o, t["dB"]), (o2, T))):
            best = np.maximum.accumulate(np.take_along_axis(x, oo, 1), 1)
            need = (best >= -1).argmax(1) + 1.

            def serve(lam, best=best):  # score is minus the length needed
                L = 1 if lam == np.inf else int(-lam)
                return -best[19:, L - 1], np.full(len(best) - 19, float(L))
            I[i].append((-need[:19], serve))
        best = np.maximum.accumulate(np.take_along_axis(t["dB"], o, 1), 1)
        bad = np.where(best >= -1, np.inf, q).min(1)

        def serve2(lam, best=best, q=q):
            ok = q[19:] < lam
            L = np.where(ok.any(1), ok.argmax(1) + 1, 64)
            return -best[19:][np.arange(len(L)), L - 1], L.astype(float)
        I[2].append((bad[:19], serve2))
    return np.array([run_aci(x) for x in I])


def aci_list():
    import g44
    J = [(g, d) for g in SITES for d in range(g44.draws(g))][::-1]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(list_job, J))
    np.savez(H / "aci_list.npz", **{g: np.stack([r for (x, _), r in zip(J, R) if x == g]) for g in SITES})


def rounded():
    """Reports: strongest read beam, named, in 1 dB; the others in 2 dB steps below it. 12 or 25 splits, one run."""
    import torch
    nets, pack, g36, h = N.nets()
    m, L = nets[0], []
    old = g36.choose

    def full(b, dB, V, a, bb, on):
        read, Ls, S, n = torch.zeros_like(dB, dtype=torch.bool), [], [], 0
        with torch.no_grad():
            while True:
                v = V * read
                if on and n:
                    top = v.max(-1, keepdim=True)[0]
                    tq = torch.floor(top)
                    q = (tq - 1 - 2 * torch.floor((top - v) / 2)).clamp(min=0)  # middle of the 2 dB step
                    v = torch.where(read, torch.where(v == top, tq, q), 0.)  # a report names its strongest beam
                z, s, y = m(dict(b, obs=read.float(), val=v))
                if n:
                    Ls.append(-dB.gather(2, y.argmax(-1, keepdim=True))[0, :, 0]), S.append(s[0])
                k = bb if n else a
                if n + k > N.T:
                    return torch.stack(Ls, -1).cpu().numpy(), torch.stack(S, -1).cpu().numpy().astype(float)
                read = old(torch.softmax(torch.where(read, -1e9, z), -1), read, k, h)
                n += k
    for nm, (a, b, c) in SET.items():
        for on in (False, True):
            v = {}
            for g in SITES:
                r = []
                for j in range(12 if g in "HB" else 25):
                    t, w = N.D.measured(g, N.src(g), j)
                    r.append(N.stats(*N.stop(*full(*pack(t), a, b, on), N.counts(a, b), c), w)[:7])
                v[g] = np.mean(r, 0)
            x = np.array([*(v[g] for g in SITES[:5]), (v["C1"] + v["C2"]) / 2])
            L.append(f"{nm:13s} {'rounded reports' if on else 'exact'}: readings {x[:, 0].round(1)} mean {x[:, 0].mean():.2f}, rounds {x[:, 1].mean():.2f}, misses {x[:, 2].round(1)} mean {x[:, 2].mean():.1f}, cost at 14 {x[:, 5].mean():.2f}")
            print(L[-1], flush=True)
    (H / "rounded.txt").write_text("MEASURED, exploratory, one training run, 12 to 25 splits per site\n" + "\n".join(L) + "\n")


def table():
    six = lambda f: np.array([*(f(g) for g in SITES[:5]), (f("C1") + f("C2")) / 2])  # noqa: E731
    n, l = np.load(H / "aci_net.npz"), np.load(H / "aci_list.npz")
    X = {f"network, {k}": six(lambda g: n[f"{k}|{g}"].mean((0, 1, 3))) for k in SET} | {k: six(lambda g: l[g][:, i].mean((0, 2))) for i, k in enumerate(("trees, common length", "tuned list", "trees, own length"))}
    L = ["MEASURED, exploratory, recorded order, one new sweep per drive"]
    for k, v in X.items():
        for i, r in enumerate(("fixed 10% level", "adaptive level")):
            L.append(f"{k:24s} {r:16s} misses {(100 * v[:, i, 0]).round(1)} mean {100 * v[:, i, 0].mean():.1f}, within 12% at {(v[:, i, 0] <= .12).sum()} of 6, readings {v[:, i, 1].round(1)} mean {v[:, i, 1].mean():.1f}")
    (H / "aci.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0 = time.time()
    {"aci_net": aci_net, "aci_list": aci_list, "round": rounded, "table": table}[sys.argv[1]]()
    print(sys.argv[1], round(time.time() - t0), "s")
