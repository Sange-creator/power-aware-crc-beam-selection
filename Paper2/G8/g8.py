"""SIMULATED. PROTOCOL.md. Sim/.venv/bin/python g8.py prep | python3 g8.py feats | train <seed> | eval <"" or gps3>"""
import os
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
OUT = ROOT / "Sim/out/deepmimo"
NY = {"S": "g8_newyork_S", "D": "g8_newyork_D", "DO": "g8_newyork_DO"}


def prep():
    import shapely
    sys.path[:0] = [str(H.parent / "G7"), str(H.parent / "G1")]
    import build
    import osm
    B = osm.buildings()
    r = (np.arange(256) - 127.5) * 2
    ax, ay = np.meshgrid(r, r, indexing="ij")
    for i in range(3):
        z = np.load(ROOT / f"Sim/out/g7/B{i}.npz")
        w, x, tx = z["world"], z["xy"], z["tx"]
        # facing direction from world and array coordinates of the same users
        c = (x * (w - tx[:2])).sum(), (x[:, 0] * (w - tx[:2])[:, 1] - x[:, 1] * (w - tx[:2])[:, 0]).sum()
        yaw = np.arctan2(c[1], c[0])
        assert np.allclose((w - tx[:2]) @ build.rot(yaw), x, atol=1e-3)
        q = np.stack([ax.ravel(), ay.ravel()], 1) @ build.rot(yaw).T + tx[:2]
        m = np.zeros(len(q), np.float32)
        for g, h in B:
            k = shapely.contains_xy(g, q[:, 0], q[:, 1])
            m[k] = np.maximum(m[k], h)
        m = m.reshape(256, 256)
        old = np.load(OUT / f"city_0_newyork_28/g4_bs{i}_map.npy")
        print(i, "map cells equal (building or not):", ((m > 3) == (old > 3)).mean().round(3), "built", (m > 3).mean().round(3), (old > 3).mean().round(3))
        for v, d in NY.items():
            (OUT / d).mkdir(exist_ok=True)
            P = z["P"] if v == "S" else z["D"]
            k = P.max(1) > 0
            np.savez(OUT / d / f"g1_bs{i}_beams.npz", power=P[k].astype(np.float32), xy=x[k].astype(np.float32), los=(z["los"] if v == "S" else z["dlos"])[k].astype(int), tx_height=float(tx[2]))
            np.save(OUT / d / f"g4_bs{i}_map.npy", old if v == "D" else m)


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        prep()
        sys.exit()
    if sys.argv[1] == "eval":
        os.environ["G4_DAMAGE"] = sys.argv[2]
sys.path.insert(0, str(H.parent / "G4"))
import s1  # noqa: E402
import feats  # noqa: E402

TRAIN = tuple(c for c in feats.CITIES if c != "newyork")
feats.CITIES.update(NY)

if __name__ == "__main__":
    if sys.argv[1] == "feats":
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex:
            for s in ex.map(feats.tower, [(c, i, k) for c in NY for i in range(3) for k in ("", "gps3")] ):
                print(s)
            n = list(ex.map(feats.tower, [(c, i, k) for c in TRAIN for i in range(3) for k in ("gps2", "gps5") if not (feats.OUT / feats.CITIES[c] / f"g4_bs{i}{k}.npz").exists()]))
            print(len(n), "more training inputs")
        sys.exit()
    import torch
    import models as M
    from r3 import Mean
    if sys.argv[1] == "train":
        seed, t0, D = int(sys.argv[2]), time.time(), []
        for k in ("", "gps2", "gps5"):
            os.environ["G4_DAMAGE"] = k
            D += [M.load(c, i) for c in TRAIN for i in range(3)]
        assert not any("york" in t["name"][0] for t in D)
        torch.manual_seed(seed)
        net = M.train(s1.make("Ray2"), D, 2000, seed=seed, T=8, n=32, log=500)
        torch.save(net.cpu().state_dict(), s1.CK / f"g8_{seed}.pt")
        print("seed", seed, len(D), "inputs", round(time.time() - t0), "s", flush=True)
    else:
        o = []
        for s in range(3):
            o.append(s1.make("Ray2"))
            o[-1].load_state_dict(torch.load(s1.CK / f"g8_{s}.pt", weights_only=True))
        r, _ = s1.evaluate(tuple(NY), {"Ray2": Mean(o).to(M.DEV).eval()}, n=100, cap=43, seed=3)
        tag, L = sys.argv[2] or "exact", []
        for v in NY:
            rd = lambda m, j=1: np.stack([np.mean([r[(v, i), m, c][:, j] for c in ((6, 25) if m != "Free search" else (-1,))], 0) for i in range(3)])  # noqa: E731
            f, x = rd("Free search"), rd("Ray2")
            S = {m: rd(m) for m in ("Point", "Lookup", "Hybrid")}
            b = min(S, key=lambda m: S[m].mean())
            L.append(f"{v:2s} {tag}: " + "  ".join(f"{m} {a.mean():.1f} {a.mean(1).round(1)}" for m, a in [("Free", f), *S.items(), ("Ray2", x)]))
            L.append(f"   Hybrid vs free {1 - S['Hybrid'].mean() / f.mean():+.1%}; Ray2 vs {b} {1 - x.mean() / S[b].mean():+.1%}, fewer at {(x.mean(1) < S[b].mean(1)).sum()}/3; miss " + " ".join(f"{m} {rd(m, 0).mean():.3f} (limit {.1 + 2 * rd(m, 0).std() / np.sqrt(rd(m, 0).size):.3f})" for m in ("Hybrid", "Ray2")))
        L += [f"  {x}" for x in s1.show(r, tuple(NY))]
        (H / f"{tag}.txt").write_text("\n".join(L) + "\n")
        print("\n".join(L))
