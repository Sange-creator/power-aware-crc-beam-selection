"""SIMULATED. Towers, users, scene and beam powers of one city (PROTOCOL.md). Sim/.venv/bin/python build9.py <city> [plan]   plan: no tracing"""
import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import shapely

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "G7"), str(H.parent / "G1"), str(H)]
import build  # noqa: E402
import city as C  # noqa: E402
import g7  # noqa: E402

OUT = C.ROOT / "Sim/out/deepmimo"
GATE = {c for c, r in C.TILES.items() if r["use"] == "gate"}
HT, RADIUS = 6., 200.


def known(city):
    return [z for g, z in C.load(city)[0] if z is not None]


def heights(city, B, g):
    pool = [z for _, z in B if z is not None]
    if len(pool) < 30:
        pool = [z for c, r in C.TILES.items() if r["use"] == "train" and (C.ROOT / f"Sim/osm/g9/{c}.json").exists() for z in known(c)]
    return [z if z is not None else float(g.choice(pool)) for _, z in B]


def raster(B, z, res=2., n=512):
    """Height map of the tile, north up, centre (0, 0)."""
    m = np.zeros((n, n), np.float32)
    ax = (np.arange(n) - n / 2 + .5) * res
    for (p, _), h in zip(B, z):
        x0, y0, x1, y1 = p.bounds
        i0, i1, j0, j1 = (int(np.clip(v / res + n / 2 + s, 0, n)) for v, s in ((x0, -1), (x1, 2), (y0, -1), (y1, 2)))
        if i1 > i0 and j1 > j0:
            X, Y = np.meshgrid(ax[i0:i1], ax[j0:j1], indexing="ij")
            k = shapely.contains_xy(p, X, Y)
            m[i0:i1, j0:j1][k] = np.maximum(m[i0:i1, j0:j1][k], h)
    return m


def visible(m, tx, q, res=2.):
    s = np.zeros(len(q), bool)
    for t in (np.arange(150) + .5) / 150:
        x = tx[:2] + (q - tx[:2]) * t
        i = np.clip(np.floor(x / res + len(m) / 2).astype(int), 0, len(m) - 1)
        s |= m[i[:, 0], i[:, 1]] > HT + (g7.HU - HT) * t
    return ~s


def plan(city):
    g = np.random.default_rng(zlib.crc32(city.encode()))
    B, R, _ = C.load(city)
    z = heights(city, B, g)
    m = raster(B, z)
    tree = shapely.STRtree([p for p, _ in B])
    free = lambda q, d=0.: np.setdiff1d(np.arange(len(q)), tree.query(shapely.points(q), predicate="dwithin", distance=d)[0])  # noqa: E731
    cand = []
    for l, k in R:
        if k in C.MAIN:
            for s in np.arange(10, l.length, 20):
                a, b = (np.array(l.interpolate(v).coords[0]) for v in (s, min(s + 1, l.length)))
                d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
                cand.append(a + np.array([-d[1], d[0]]) * 4 * g.choice([-1, 1]))
    cand = np.array(cand)
    cand = cand[np.linalg.norm(cand, axis=1) < 350]
    cand = cand[free(cand, 1.)]
    out = []
    for tx in cand[g.permutation(len(cand))]:
        if len(out) == 3:
            break
        if any(np.linalg.norm(tx - o["tx"][:2]) < 120 for o in out):
            continue
        q = tx + g.uniform(-RADIUS, RADIUS, (40000, 2))
        q = q[np.linalg.norm(q - tx, axis=1) < RADIUS]
        q = q[free(q, .3)]
        v = visible(m, tx, q)
        if v.sum() < 50:
            continue
        yaw = float(np.arctan2(*(q[v].mean(0) - tx)[::-1]))
        rel = (np.arctan2(*(q - tx).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi
        q, v = q[np.abs(rel) < np.pi / 3], v[np.abs(rel) < np.pi / 3]
        tile = np.unique(np.floor(q / 10).astype(int), axis=0, return_inverse=True)[1].ravel()
        if len(np.unique(tile[v])) < 60:
            continue
        o = np.argsort(tile, kind="stable")
        st = np.flatnonzero(np.r_[True, np.diff(tile[o]) > 0])
        u = o[np.arange(len(o)) - np.repeat(st, np.diff(np.r_[st, len(o)])) < 3]
        out.append(dict(tx=np.r_[tx, HT], yaw=yaw, users=q[u], vis=v[u]))
    return B, z, out


def patch(B, z, tx, yaw):
    r = (np.arange(256) - 127.5) * 2
    ax, ay = np.meshgrid(r, r, indexing="ij")
    q = np.stack([ax.ravel(), ay.ravel()], 1) @ build.rot(yaw).T + tx[:2]
    m = np.zeros(len(q), np.float32)
    for i, (p, _) in enumerate(B):
        x0, y0, x1, y1 = p.bounds
        k = np.flatnonzero((q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1))
        k = k[shapely.contains_xy(p, q[k, 0], q[k, 1])]
        m[k] = np.maximum(m[k], z[i])
    return m.reshape(256, 256)


if __name__ == "__main__":
    c = sys.argv[1]
    if c in GATE:
        assert (H / "FROZEN").exists(), "gate city before the freeze"
    t = time.time()
    B, z, T = plan(c)
    disc = shapely.Point(0, 0).buffer(400)
    cov = shapely.union_all([p for p, _ in B if p.distance(shapely.Point(0, 0)) < 400]).intersection(disc).area / disc.area
    if cov < .15:  # amendment 1
        sys.exit(f"{c}: dropped, only {cov:.0%} of the centre is covered by mapped buildings")
    told = [h if h is not None else 9. for _, h in B]
    print(c, len(B), "buildings,", [f"tower {i}: {len(o['users'])} users, visible {o['vis'].mean():.0%}" for i, o in enumerate(T)], f"{time.time() - t:.0f} s", flush=True)
    if len(sys.argv) > 2:
        sys.exit()
    d = OUT / f"g9_{c}"
    d.mkdir(exist_ok=True)
    for i, o in enumerate(T):
        t = time.time()
        near = [(p, h) for (p, _), h in zip(B, z) if p.distance(shapely.Point(*o["tx"][:2])) < 300]
        sc = g7.scene_of(near, C.ROOT / f"Sim/out/g9/{c}{i}")
        P, S, los = g7.trace(sc, o["tx"], o["users"], o["yaw"], log=False)
        k = P.max(1) > 0
        np.savez(d / f"g1_bs{i}_beams.npz", power=P[k], xy=((o["users"] - o["tx"][:2]) @ build.rot(o["yaw"])).astype(np.float32)[k], los=los[k].astype(int), tx_height=HT)
        np.save(d / f"g4_bs{i}_map.npy", patch(B, told, o["tx"], o["yaw"]))
        print(f"  {c} {i}: {len(k)} users, with path {k.mean():.2f}, line of sight {los.mean():.2f} (planned {o['vis'].mean():.2f}, same {(los == o['vis']).mean():.2f}), {len(near)} buildings, {time.time() - t:.0f} s", flush=True)
