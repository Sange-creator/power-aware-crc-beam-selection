"""SIMULATED. The locked Pokhara test (PROTOCOL.md). Refuses to touch Pokhara without APPROVED.
Sim/.venv/bin/python g10.py fetch | build            python3 g10.py test <gps3|exact> [low]
Checks on Biratnagar, already used up:  Sim/.venv/bin/python g10.py smoke   python3 g10.py repeat"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "G9"), str(H.parent / "G8"), str(H.parent / "G4")]
MODE = sys.argv[1] if len(sys.argv) > 1 else ""
if __name__ == "__main__" and MODE in ("test", "repeat"):
    os.environ["G4_DAMAGE"] = "" if "exact" in sys.argv else "gps3"
GRID = [(la, lo) for la in (28.2017, 28.2150, 28.2283) for lo in (83.9567, 83.9700, 83.9833)]
ORDER = np.random.default_rng(10).permutation(9)
BOX = (28.195, 83.95, 28.235, 83.99)
NAMES = [f"pokhara_{i}" for i in ORDER]
MIN = 200


def approved():
    f = H / "APPROVED"
    assert f.exists(), "Pokhara is locked: no APPROVED file"
    assert hashlib.sha256((H / "PROTOCOL.md").read_bytes()).hexdigest() in f.read_text(), "protocol changed after the approval"


def setup():
    """Tiles of this test for the G9 scene code."""
    import city as C
    for i, (la, lo) in enumerate(GRID):
        C.TILES[f"pokhara_{i}"] = dict(city=f"pokhara_{i}", lat=la, lon=lo, use="test")
    C.TILES["smoke"] = dict(city="smoke", lat=26.4600, lon=87.2790, use="smoke")
    return C


def link(C, name, src):
    f = C.ROOT / f"Sim/osm/g9/{name}.json"
    if not f.exists():
        f.symlink_to(src)


def fetch():
    import urllib.parse
    import urllib.request
    approved()
    out = H.parents[1] / "Sim/osm/g9/pokhara.json"
    assert not out.exists(), "already downloaded"
    b = str(BOX)
    q = f"[out:json][timeout:120];(way[building]{b};relation[building]{b};way[highway]{b};);out body;>;out skel qt;"
    for k in range(6):
        try:
            x = urllib.request.urlopen(urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "osm-buildings-script/1.0"}), timeout=180).read()
            j = json.loads(x)
            assert "remark" not in j and j["elements"], j.get("remark", "empty")
            out.write_bytes(x)
            return print("pokhara", len(x), "bytes", j["osm3s"]["timestamp_osm_base"], hashlib.sha256(x).hexdigest())
        except Exception as e:
            print("  retry", repr(e)[:90], flush=True)
            time.sleep(15 * (k + 1))


def save(C, b, name, towers=3):
    """Traces one area twice: G9 heights, then unknown heights at 6-15 m (suffix _low). Returns False if the area does not qualify."""
    import build
    import g7
    import shapely
    B, z, T = b.plan(name)
    disc = shapely.Point(0, 0).buffer(400)
    cov = shapely.union_all([p for p, _ in B if p.distance(shapely.Point(0, 0)) < 400]).intersection(disc).area / disc.area
    print(name, f"covered {cov:.0%},", len(T), "towers", [len(o["users"]) for o in T], flush=True)
    if cov < .15 or len(T) < 3:
        return False
    g = np.random.default_rng([10, len(B)])
    low = [h if h is not None else float(g.uniform(6, 15)) for _, h in B]
    told = [h if h is not None else 9. for _, h in B]
    for suf, zz in (("", z), ("_low", low)):
        d = b.OUT / f"g10_{name}{suf}"
        d.mkdir(exist_ok=True)
        for i, o in enumerate(T[:towers]):
            t = time.time()
            near = [(p, h) for (p, _), h in zip(B, zz) if p.distance(shapely.Point(*o["tx"][:2])) < 300]
            P, _, los = g7.trace(g7.scene_of(near, C.ROOT / f"Sim/out/g9/{name}{i}{suf}"), o["tx"], o["users"], o["yaw"], log=False)
            pk = P.max(1)
            k = pk > 0
            n = int((pk > np.median(pk[k]) * 10 ** -2.5).sum())
            np.savez(d / f"g1_bs{i}_beams.npz", power=P[k], xy=((o["users"] - o["tx"][:2]) @ build.rot(o["yaw"])).astype(np.float32)[k], los=los[k].astype(int), tx_height=b.HT)
            np.save(d / f"g4_bs{i}_map.npy", b.patch(B, told, o["tx"], o["yaw"]))
            print(f"  {name}{suf} {i}: {len(k)} users, reachable {n}, line of sight {los.mean():.2f}, {time.time() - t:.0f} s", flush=True)
            if not suf and n < MIN:
                return False
    return True


def areas():
    return (H / "areas.txt").read_text().split()


import feats  # noqa: E402

feats.CITIES.update({f"g10_{n}{s}": f"g10_{n}{s}" for n in NAMES for s in ("", "_low")} | {"g9_biratnagar": "g9_biratnagar"})


def test(C, seed, title, out=None):
    import fixed  # noqa: F401  one-knob calibration
    import s1
    import torch
    import models as M
    from r3 import Mean

    def get(nm, pre):
        o = []
        for s in range(3):
            o.append(s1.make(nm))
            o[-1].load_state_dict(torch.load(s1.CK / f"{pre}_{s}.pt", weights_only=True))
        return Mean(o).to(M.DEV).eval()
    r, _ = s1.evaluate(C, {"Ray2": get("Ray2", "g9_Ray2"), "Ray2 no map": get("Ray2-nomap", "g9_Ray2-nomap"), "Ray2 US": get("Ray2", "g8")}, n=100, cap=64, seed=seed)
    T = [(c, i) for c in C for i in range(3)]
    rd = lambda m, nc, j=1: np.stack([r[t, m, nc][:, j] for t in T])  # noqa: E731
    L, n = [f"{title}. SIMULATED. {len(T)} towers"], len(T)
    f = rd("Free search", -1)
    for nc in s1.CTX:
        S = {m: rd(m, nc) for m in ("Point", "Lookup", "Hybrid")}
        b = min(S, key=lambda m: S[m].mean())
        x, ms = rd("Ray2", nc), rd("Ray2", nc, 0)
        X, Y = x.mean(1), S[b].mean(1)
        i = np.random.default_rng(0).integers(0, n, (10000, n))
        lo, hi = np.percentile(1 - X[i].mean(1) / Y[i].mean(1), [2.5, 97.5])
        lim = .1 + 2 * ms.std() / np.sqrt(ms.size)
        g1, g2, w, ok = 1 - X.mean() / f.mean(), 1 - X.mean() / Y.mean(), int((X < Y).sum()), (ms.mean(1) <= .13).mean()
        L.append(f"{nc:2d} sweeps: Free {f.mean():.1f} " + " ".join(f"{m} {a.mean():.1f}" for m, a in S.items()) + f" Ray2 {X.mean():.1f} no map {rd('Ray2 no map', nc).mean():.1f} US {rd('Ray2 US', nc).mean():.1f}")
        L.append(f"   mark 1 {g1 >= .3}: {g1:+.1%} vs free | mark 2 {g2 >= .1 and w >= np.ceil(.75 * n) and lo > 0}: {g2:+.1%} vs {b} [{lo:+.1%}, {hi:+.1%}], fewer at {w}/{n} | mark 3 {ms.mean() <= lim and ok >= .85}: miss {ms.mean():.3f} (limit {lim:.3f}), towers at most 13%: {ok:.0%}; {b} misses {rd(b, nc, 0).mean():.3f}")
        if nc and X.mean() < f.mean():
            L.append(f"   {nc} sweeps are paid back after {nc * 256 / (f.mean() - X.mean()):.0f} requests")
        L.append("   Ray2 " + " ".join(f"{v:.1f}" for v in X) + f" | {b} " + " ".join(f"{v:.1f}" for v in Y))
    print("\n".join(L))
    if out:
        (H / out).write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    if MODE == "fetch":
        fetch()
    if MODE in ("build", "smoke"):
        C = setup()
        import build9 as b
        if MODE == "smoke":
            link(C, "smoke", "biratnagar.json")
            sys.exit(print("qualifies:", save(C, b, "smoke", 1)))
        approved()
        got = []
        for nm in NAMES:
            if len(got) == 4:
                break
            link(C, nm, "pokhara.json")
            got += [nm] * save(C, b, nm)
        (H / "areas.txt").write_text("\n".join(got) + "\n")
        print("areas:", got, "" if len(got) >= 3 else "INCONCLUSIVE")
    if MODE == "test":
        approved()
        from concurrent.futures import ProcessPoolExecutor
        assert len(areas()) >= 3, "inconclusive"
        s = "_low" if "low" in sys.argv else ""
        C = tuple(f"g10_{a}{s}" for a in areas())
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(feats.tower, [(c, i, os.environ["G4_DAMAGE"]) for c in C for i in range(3)]))
        test(C, 10, f"Pokhara, positions {sys.argv[2]}{', unknown heights 6-15 m' * bool(s)}", f"result_{sys.argv[2]}{s}.txt")
    if MODE == "repeat":
        test(("g9_biratnagar",), 5, "Repeat of G9, Biratnagar")
