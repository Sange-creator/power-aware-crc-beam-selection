"""Simulated towers with the signal model of PROTOCOL.md (64 beams, 16 antennas) and the measured sites in the same form. No torch."""
import sys
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
OUT = H.parents[1] / "Sim/out/g33"
K, NC, NCAL = 64, 25, 19
DEVC = ("g9_nairobi", "g9_prague", "g9_dhaka", "sanfrancisco", "columbus")
STEP = 90 / 63  # degrees per beam


def names(dev):
    """Training towers, or the held-out development towers. Varanasi was dropped in G9 (only 7% of its centre has mapped buildings)."""
    o = []
    for f in sorted(OUT.glob("*_[0-2].npz")):
        c = f.stem[:-2]
        if c != "g9_varanasi" and (c in DEVC) == dev and len(np.load(f)["tile"]) >= 200:
            o.append(f.stem)
    return o


def raw(n):
    z = np.load(OUT / f"{n}.npz")
    t = {k: z[k] for k in ("xy", "tile", "los")} | dict(name=n, h=max(float(z["h"]) - 1.5, 0))
    t["P"] = z["P"] / np.median(z["P"].max(1))
    return t


def signal(g):
    s = np.exp(g.uniform(np.log(.12), np.log(1.25)))
    return dict(g=.5 if g.random() < .5 else g.uniform(.4, 1), n=10 ** (-g.uniform(3, 30) / 10), e=g.uniform(0, .1), scale=s, sig=g.choice([0, 2, 3, 5]) * (1 if s > .6 else .3),
                slope=1 + g.normal(0, .08), off=g.normal(0, 2))


def view(t, g):
    """Half the time only users in line of sight, as along the measured roads, if the tower has enough of them."""
    k = np.flatnonzero(t["los"])
    if g.random() < .5 and len(np.unique(t["tile"][k])) >= 60:
        return {x: v[k] if x in ("xy", "tile", "los", "P") else v for x, v in t.items()}
    return t


def record(t, s, g):
    """Recorded values in dB over the floor, and position as told: distance (m), direction (degrees)."""
    n = s["n"] * np.maximum(1 + s["e"] * g.standard_normal(t["P"].shape), .3)
    R = 10 * s["g"] * np.log10((t["P"] + n) / s["n"])
    xy = t["xy"] + g.normal(0, 1, t["xy"].shape) * s["sig"] / s["scale"]
    r = np.hypot(*xy.T)
    a = np.degrees(np.arcsin(np.clip(xy[:, 1] / np.hypot(r, t["h"]), -1, 1))) * s["slope"] + s["off"]
    return R.astype(np.float32), (r * s["scale"]).astype(np.float32), a.astype(np.float32)


def pick(t, g, nc=NC, nt=300):
    """One user per tile: local sweeps, calibration, test."""
    p = g.permutation(len(t["tile"]))
    f = g.permutation(np.unique(t["tile"][p], return_index=True)[1])
    return p[f[:nc]], p[f[NC:NC + NCAL]], p[f[NC + NCAL:NC + NCAL + nt]]


def task(t, seed, nc=NC, nt=150):
    """One simulated task: r, a, V (dB over the floor told) of local sweeps c and users q (first 19 calibrate)."""
    g = np.random.default_rng(seed)
    t, s = view(t, g), signal(g)
    R, r, a = record(t, s, g)
    c, ca, te = pick(t, g, nc, nt)
    return form(R, r, a, c, np.r_[ca, te])


def form(R, r, a, c, q):
    f = R[c].min() if len(c) else 0.
    return dict(r=r[q], a=a[q], V=np.maximum(R[q] - f, 0), dB=R[q] - R[q].max(1, keepdims=True), cr=r[c], ca=a[c], cV=np.maximum(R[c] - f, 0))


def measured(g, src, s, nc=NC, G=None):
    """Site g, split s of G13, in the same form; and the weights of the test samples."""
    sys.path[:0] = [str(H.parent / d) for d in ("G13", "G12")]
    import real2 as M
    t = M.G.site(g)
    c, ca, te, w = M.split6(g, 1301, s)
    a = (M.G.aim(t, c, M.G.slope(src)) - 31.5) * STEP  # facing from all 25 sweeps
    R = 10 * np.log10(t["P"])
    return form(R - R[c].min(), t["r"], a, c[:nc], np.r_[ca, te]), w  # facing and floor always from the 25 sweeps


def stop(ok, p, cut, batch=1, full=K):
    """Calibrated stop, rank 2 of 19. Misses, readings, rounds of the test users."""
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    n = np.arange(1, ok.shape[1] + 1)
    s = np.log(p / (1 - p)) - cut * batch * n
    lam = np.sort(np.where(ok[:NCAL], np.inf, s[:NCAL]).min(1))[1]
    go = s[NCAL:] < lam
    k = np.where(go.any(1), go.argmax(1), -1)
    miss = np.where(k < 0, False, ~ok[NCAL:][np.arange(len(k)), k])
    return miss, np.where(k < 0, full, (k + 1) * batch), np.where(k < 0, full // batch, k + 1)
