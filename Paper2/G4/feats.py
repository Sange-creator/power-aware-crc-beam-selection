"""SIMULATED. Per-user, per-beam-pair physical inputs from the height map. Writes Sim/out/deepmimo/<city>/g4_bs<i>.npz (gitignored).
Run: python3 Paper2/G4/feats.py"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Sim/out/deepmimo"
K, B, RES, N, HU, PER_TILE = 256, 128, 2.0, 256, 1.5, 8
BEAM = np.sin(np.deg2rad(np.linspace(-60, 60, K)))
PAIR = (BEAM[::2] + BEAM[1::2]) / 2
CITY = "newyork_0 losangeles_1 chicago_2 houston_3 phoenix_4 philadelphia_5 miami_6 sandiego_7 dallas_8 sanfrancisco_9 austin_10 santaclara_11 fortworth_12 columbus_13 charlotte_14 indianapolis_15 denver_18".split()
CITIES = {c.split("_")[0]: f"city_{c.split('_')[1]}_{c.split('_')[0]}_28" for c in CITY}


def look(m, x, y):
    i, j = np.floor(x / RES + N / 2).astype(np.int32), np.floor(y / RES + N / 2).astype(np.int32)
    ok = (i >= 0) & (i < N) & (j >= 0) & (j < N)
    return np.where(ok, m[np.clip(i, 0, N - 1), np.clip(j, 0, N - 1)], 0)


def blocked(m, ax, ay, bx, by, za, zb, n):
    """Share of the straight line from a to b that runs inside buildings."""
    f = ((np.arange(n) + .5) / n).astype(np.float32)
    s = np.zeros(np.broadcast(ax, bx).shape, np.float32)
    for t in f:
        s += look(m, ax + (bx - ax) * t, ay + (by - ay) * t) > za + (zb - za) * t
    return s / n


def damage(kind, m, xy, i):
    """Errors in the inputs (PROTOCOL_ATTACK.md)."""
    g = np.random.default_rng([77, i])
    if kind.startswith("gps"):
        xy = (xy + g.normal(0, float(kind[3:]), xy.shape)).astype(np.float32)
    if kind == "flat":
        m = np.where(m > 3, 9, m).astype(m.dtype)
    if kind == "drop":
        from scipy.ndimage import label
        lab, n = label(m > 3)
        m = np.where(np.isin(lab, 1 + np.flatnonzero(g.random(n) < .2)), 0, m).astype(m.dtype)
    return m, xy


def tower(a):
    city, i, kind = (*a, "")[:3]
    d = OUT / CITIES[city]
    z, m = np.load(d / f"g1_bs{i}_beams.npz"), np.load(d / f"g4_bs{i}_map.npy")
    P, xy, h = z["power"].astype(np.float64), z["xy"].astype(np.float32), float(z["tx_height"])
    pk = P.max(1)
    fl = np.median(pk) * 10 ** -2.5
    keep = np.flatnonzero(pk > fl)
    tile = np.unique(np.floor(xy / 10).astype(int), axis=0, return_inverse=True)[1].ravel()
    p = np.random.default_rng(i).permutation(keep)  # at most PER_TILE users per 10 m tile
    p = p[np.argsort(tile[p], kind="stable")]
    st = np.flatnonzero(np.r_[True, np.diff(tile[p]) > 0])
    u = p[np.arange(len(p)) - np.repeat(st, np.diff(np.r_[st, len(p)])) < PER_TILE]
    P, xy, tile, los = (P[u] + fl).astype(np.float32), xy[u], tile[u], z["los"][u] == 1
    if kind:
        m, xy = damage(kind, m, xy, i)
    x, y = xy[:, :1], xy[:, 1:]
    r = np.hypot(x, y)
    ul = y / np.sqrt(r ** 2 + (h - HU) ** 2)
    vis = blocked(m, np.zeros_like(x), np.zeros_like(y), x, y, h, HU, 96)
    # one ray per beam pair: first wall, its height, the mirror direction there
    ang = np.arcsin(PAIR)
    cx, cy = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32)
    R = np.arange(1, 256, 1., dtype=np.float32)
    H = look(m, R[:, None] * cx, R[:, None] * cy)
    wall = H > 3
    hit = wall.any(0)
    d1 = np.where(hit, R[wall.argmax(0)], 256).astype(np.float32)
    hh = np.where(hit, H[wall.argmax(0), np.arange(B)], 0)
    q = np.pad(m > 3, 3).astype(np.float32)
    sm = sum(np.roll(np.roll(q, s, 0), t, 1) for s in range(-2, 3) for t in range(-2, 3))[3:-3, 3:-3]
    gx, gy = np.gradient(sm)
    nx, ny = look(gx, d1 * cx, d1 * cy), look(gy, d1 * cx, d1 * cy)
    nn = np.hypot(nx, ny) + 1e-6
    nx, ny = nx / nn, ny / nn
    dt = cx * nx + cy * ny
    mx, my = cx - 2 * dt * nx, cy - 2 * dt * ny  # mirrored direction
    s1 = np.maximum(d1 - 2, 1)
    px, py = s1 * cx, s1 * cy
    ex, ey = x - px, y - py
    e = np.hypot(ex, ey) + 1e-3
    along = ex * mx + ey * my
    miss = np.abs(ex * my - ey * mx)  # distance of the user from the mirrored ray
    F = [np.repeat(ul, B, 1) - PAIR, np.repeat(d1[None] / 100, len(x), 0), np.repeat(np.minimum(hh, 40)[None] / 40, len(x), 0), e / 100,
         along / e, np.exp(-(miss / 5) ** 2) * (along > 0) * hit, np.exp(-(miss / 20) ** 2) * (along > 0) * hit,
         blocked(m, px[None], py[None], x, y, 4, HU, 24) * np.ones_like(e)]
    # points along the free part of the ray: is the user visible from there, and how near is the first such point?
    vs, near = [], []
    for f in (.15, .3, .45, .6, .75, .9):
        a_, b_ = s1 * f * cx, s1 * f * cy
        w = blocked(m, a_[None], b_[None], x, y, 4, HU, 20)
        vs.append(w == 0)
        near.append(np.where(w == 0, np.hypot(x - a_, y - b_), 300))
    vs, near = np.stack(vs), np.stack(near)
    t = np.clip(x * cx + y * cy, 0, d1)
    F += [vs.mean(0), near.min(0) / 100, np.where(vs.any(0), vs.argmax(0) / 6, 1), np.hypot(x - t * cx, y - t * cy) / 100, (d1 > r).astype(np.float32)]
    np.savez(d / f"g4_bs{i}{kind}.npz", F=np.stack(F, 2).astype(np.float16), P=P, xy=xy, tile=tile, los=los, vis=vis[:, 0], r=r[:, 0], ul=ul[:, 0], map=m)
    return f"{city} {i}: {len(u)} users, {len(np.unique(tile))} tiles; map line of sight right {((vis[:, 0] == 0) == los).mean():.3f}"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for s in ex.map(tower, [(c, i) for c in CITIES for i in range(3)]):
            print(s, flush=True)
