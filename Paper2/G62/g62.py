"""PROTOCOL.md. python3 g62.py rehearse | net | gp | score   (net, gp and score need FROZEN)"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P2 = H.parent
RAW = P2.parent / "data/deepsense/raw41"
sys.path[1:1] = [str(P2 / "G61")]
import extra2 as X  # noqa: E402
import g61 as Q  # noqa: E402

G, NAME = Q.g44.G, "S41"
TOWER = tuple(float(v) for v in zipfile.ZipFile(RAW / "res/resources.zip").read("resources/static_pos_unit1.txt").split())


def passes():
    """positions only: rows, xy (north, east; m) and pass number"""
    import pandas as pd
    d = pd.read_csv(RAW / "scenario41.csv", usecols=["seq_index", "unit1_pwr1", "unit1_pwr2", "unit1_pwr3", "unit2_gps1_lat", "unit2_gps1_lon"])
    d = d[(d.seq_index > 1) & ~d.unit1_pwr1.duplicated()].reset_index(drop=True)
    xy = np.c_[(d.unit2_gps1_lat - TOWER[0]) * 111_320, (d.unit2_gps1_lon - TOWER[1]) * 111_320 * np.cos(np.radians(TOWER[0]))]
    b, s = np.degrees(np.arctan2(xy[:, 0], xy[:, 1])), d.seq_index.to_numpy()
    k = abs(b) <= 60
    p = np.cumsum(k & ~np.r_[False, k[:-1] & (s[1:] == s[:-1])]) - 1
    return d[k].reset_index(drop=True), xy[k], p[k], b[k]


def load(shift=0):
    d, xy, p, b = passes()
    assert p.max() == 47
    z = zipfile.ZipFile(RAW / "scenario41_pwr.zip.001")
    R = {j: np.array([z.read(f"scenario41/{f}").split() for f in d[f"unit1_pwr{j}"]], float) for j in (1, 2, 3)}
    k = (p < 6) & (abs(b) <= 15)
    m = {j: float(np.median(v[k].max(1))) for j, v in R.items()}
    j = max(m, key=m.get)
    P = R[j]
    assert P.shape[1] == 64 and np.isfinite(P).all()
    bad = P <= 0
    P = np.where(bad, P[p < 6][P[p < 6] > 0].min(), P)
    print("array", j, "median best power", m, "| rows", len(P), "| values not positive", int(bad.sum()))
    if shift:
        i, q = Q.g44.K.pairs(p, shift)
        return xy[q], P[i], p[i]
    return xy, P, p


def register(shift=0, flip=False):
    s2 = sys.modules["e17"].s2
    old = s2.load
    data = load(shift)
    s2.load = lambda i: data if i == 41 else old(i)
    G.SITES[NAME] = (41,)
    if flip:
        sl = G.slope
        G.slope = lambda src: -sl(src)


def traces(what, name, tag):
    Q.SITES, Q.H = (name,), H / tag
    Q.H.mkdir(exist_ok=True)
    getattr(Q, what)()


def rate(m, name, tag, L):
    """Misses, readings and rounds by rule, on the later passes"""
    runs = 3 if m == "net" else 1
    lam = X.levels(X.curve(P2 / ("G37/trace_net4_sim.npz" if m == "net" else "G39/trace_ei4_sim.npz"), runs, Q.CUT[m]), runs)[0]
    W = np.load(H / tag / f"{m}.npz")
    ok, s, n = W[f"ok_{name}"], Q.score_(W[f"p_{name}"], Q.CUT[m]), W[f"n_{name}"]
    w = np.arange(10)[None] < n[:, None]
    w = w / w.sum(1, keepdims=True)
    nd, o = Q.g44.draws(name), {}

    def play(th):
        v = Q.play(ok[:, :, 19:], s[:, :, 19:], th[..., None, None])
        v = np.concatenate([v, np.where(v[..., 1:] == 64, 13, v[..., 1:] / 4)], -1)
        return (v * w[:, None, :, None]).sum(2).reshape(nd, -1, 2, runs, 3)  # draw x pass x arm x run x 3
    o["local"] = play(np.sort(X.low(ok[:, :, :19], s[:, :, :19]), -1)[..., 1])
    for a in Q.LEV:
        o[a] = play(np.tile(np.array(lam[a])[None], (len(n), 1)))
    g = np.random.default_rng(62)
    for k, v in o.items():
        for arm, nm in enumerate(("first sweeps", "one new per pass")):
            x = v[:, :, arm]
            y = x[..., 0].mean((0, 2))  # by pass
            ci = np.percentile(y[g.integers(0, len(y), (4000, len(y)))].mean(1), [2.5, 97.5])
            t = x.mean((0, 1, 2))
            extra = ""
            if k != "local" and arm == 0:
                c = Q.play(ok[::len(n) // nd, :, :19], s[::len(n) // nd, :, :19], np.array(lam[k])[None, :, None, None])[..., 0]  # one user of passes 7 to 25
                extra = f" | all 42 later passes {100 * np.r_[c.mean((0, 1)), y].mean():.1f}"
            L.append(f"{m:4s}{k if k == 'local' else f'copied {100 * k:.0f}%':11s} {nm:17s} misses {100 * t[0]:.1f} [{100 * ci[0]:.1f}, {100 * ci[1]:.1f}] by run {(100 * x[..., 0].mean((0, 1))).round(1)} | readings {t[1]:.2f} rounds {t[2]:.2f}{extra}")
    return o


def frozen():
    want = json.loads((H / "FROZEN").read_text())
    for f, h in want.items():
        assert hashlib.sha256((P2.parent / f).read_bytes()).hexdigest() == h, f


def main(what, tag="main"):
    if what == "rehearse":
        d, xy, p, b = passes()
        print("passes", p.max() + 1, "rows", np.bincount(p).min(), "to", np.bincount(p).max(), "| by run", [len(np.unique(p[d.seq_index == i])) for i in (2, 3, 4)], "| range", np.hypot(*xy.T).min().round(), np.hypot(*xy.T).max().round())
        traces("net", "A", "rehearsal"), traces("gp", "A", "rehearsal")
        L = ["REHEARSAL on used Site 1"]
        rate("net", "A", "rehearsal", L), rate("gp", "A", "rehearsal", L)
        print("\n".join(L))
        return
    frozen()
    register(int(re.sub(r"\D", "", tag) or 0) * (-1 if "minus" in tag else 1), tag == "flip")
    if what in ("net", "gp"):
        return traces(what, NAME, tag)
    t = G.site(NAME)
    L = [f"MEASURED, scenario 41, one frozen run ({tag}). {len(t['r'])} rows, {t['d'].max() + 1} passes"]
    o = rate("net", NAME, tag, L)
    rate("gp", NAME, tag, L)
    f = lambda k: o[k][:, :, 0, :, 0].mean()  # noqa: E731
    for nm, v in (("PRIMARY 2% at most 10", f(.02) <= .1), ("SECOND 5% at most 10", f(.05) <= .1), ("THIRD 2% not above local", f(.02) <= f("local"))):
        L.append(f"MARK {nm}: {'MET' if v else 'FAILED'}")
    c = [x[0] for x in Q.g44.sets(NAME, 0)][0]
    L.append(f"slope used {G.slope(Q.g44.src(NAME)):.3f}, seen in the context sweeps of draw 0: correlation of beam and direction {np.corrcoef(t['y'][c], t['a'][c])[0, 1]:.2f}")
    by = 100 * o[.02][:, :, 0, :, 0].mean((0, 2)), 100 * o["local"][:, :, 0, :, 0].mean((0, 2))
    L.append(f"by pass 26 to 48, copied 2%: {by[0].round(0)}\n   local: {by[1].round(0)}")
    (H / f"{tag}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:])
