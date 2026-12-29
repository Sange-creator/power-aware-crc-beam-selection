"""PROTOCOL.md, frozen run, once. python3 frozen.py tune | run
tune: the G51 list for the new sites, chosen on A, B, E (each scored with the prior of the other two). run: F, H, C1, C2."""
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import g55c as M
import g51
import g37

NEW = ("F", "H", "C1", "C2")
G = g51.G


def tune():
    rng = np.random.default_rng(13)
    hs = [dict(G.draw(rng), up=False) for _ in range(300)]
    v = [[g51.length(G.site(g), h, g37.src(g), *g37.M.split6(g, 1300, j)[:2]) for h in hs] for g in M.DEV for j in range(20)]
    m = np.mean(v, 0)
    json.dump(dict(kernel=hs[int(m.argmin())], index=int(m.argmin()), length=float(m.min())), open(M.H / "list_all.json", "w"), indent=1)
    print(int(m.argmin()), m.min())


def base(a):
    g, js = a
    h, t, o = json.load(open(M.H / "list_all.json"))["kernel"], G.site(g), []
    for j in js:
        c, ca, te, w = g37.M.split6(g, 1301, j)
        k = g51.length(t, h, M.DEV, c, ca)
        d = -np.take_along_axis(t["dB"][te], g51.order(t, h, M.DEV, c, te)[:, :k], 1).max(1)
        z = np.load(M.P2 / f"G48/play_net4_{g}.npz")[str(j)].astype(float)
        o.append([M.stats(d, np.full(len(d), float(k)), np.ones(len(d)), w), np.mean([M.stats(x, r, b, w) for x, r, b in z], 0)])
    return np.array(o)


def run():
    assert not (M.H / "frozen.npz").exists(), "once"
    for f, s in json.load(open(M.H / "FROZEN.json")).items():
        assert hashlib.sha256(open(M.H / f, "rb").read()).hexdigest() == s, f
    R = {}
    for g in NEW:
        P = [range(k, 100, 4) for k in range(4)]
        with ProcessPoolExecutor(4, initializer=M._init, initargs=("V2", "all")) as ex:
            a = np.concatenate(list(ex.map(M._site, [("V2", g, M.DEV, p, "all") for p in P])))
            b = np.concatenate(list(ex.map(base, [(g, p) for p in P])))
        R[g] = np.concatenate([a, b], 1)
        print(g, flush=True)
    np.savez(M.H / "frozen.npz", **R)
    six = {"F": R["F"], "H": R["H"], "C": (R["C1"] + R["C2"]) / 2}
    nm = ("two rounds if needed", "MAIN one round, own length", "one round, common length", "G51 list, tuned on A B E", "network, 4 per round")
    L = ["MEASURED, frozen run on used sites F H C, exploratory. readings, rounds, miss %, loss, cost at 0, 14, 28"]
    for i, n in enumerate(nm):
        for g in (*six, "C1", "C2"):
            L.append(f"{g:2s} {n:28s} {(six | R)[g][:, i].mean(0)[:7].round(2)}")
        L.append(f"mean {n:26s} {np.mean([v[:, i].mean(0) for v in six.values()], 0)[:7].round(2)}")
    m = np.mean([v.mean(0) for v in six.values()], 0)
    for r, rho in enumerate((0, 14, 28)):
        L.append(f"rate of MAIN against the list, %, at {rho}: {(100 * (m[1, 7:] / m[3, 7:] - 1)).reshape(12, 3)[:, r].round(2)}")
    d = np.mean([v[:, 1, 5] - v[:, 3, 5] for v in six.values()], 0)
    ix = np.random.default_rng(55).integers(0, 100, (20000, 100))
    e = np.mean([v[:, 1, 2] for v in six.values()], 0)
    L.append(f"cost at 14, MAIN minus list: {d.mean():.2f}, splits redrawn {np.percentile(d[ix].mean(1), [2.5, 97.5]).round(2)}; misses {e.mean():.2f} SE {e.std() / 10:.2f}")
    (M.H / "frozen.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    t0 = time.time()
    {"tune": tune, "run": run}[sys.argv[1]]()
    print(round(time.time() - t0), "s")
