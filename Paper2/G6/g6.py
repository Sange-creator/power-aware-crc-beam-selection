"""SIMULATED. PROTOCOL.md. python3 g6.py feats | train <seed> | eval <"" or gps3>   (prep.py first)"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G4"))
if __name__ == "__main__" and sys.argv[1] == "eval":
    os.environ["G4_DAMAGE"] = sys.argv[2]
import s1  # noqa: E402
import feats  # noqa: E402

NEW = "rome_22 cairo_24 instanbul_25 mumbai_28 singapore_30 prague_40 kyoto_41 cape_town_43 new_delhi_49 marrakesh_52 madrid_55 nairobi_89 rangoon_93 jakarta_101".split()
NEW = {c.rsplit("_", 1)[0]: f"city_{c.rsplit('_', 1)[1]}_{c.rsplit('_', 1)[0]}_3p5" for c in NEW}
feats.CITIES.update(NEW)  # also in the worker processes, which import this file again
MIN_USERS, KEEP, MAP_OK = 200, 600, .85


def usable():
    o = []
    for c in NEW:
        for i in range(3):
            f = feats.OUT / NEW[c] / f"g4_bs{i}.npz"
            if f.exists():
                z = np.load(f)
                if len(z["r"]) >= MIN_USERS and ((z["vis"] == 0) == z["los"]).mean() >= MAP_OK:
                    o.append((c, i))
    return o


def thin(t, seed):
    n = len(t["r"])
    q = np.sort(np.random.default_rng(seed).permutation(n)[:KEEP])
    return {k: v[q] if isinstance(v, np.ndarray) and k != "map" and len(v) == n else v for k, v in t.items()}


if __name__ == "__main__":
    if sys.argv[1] == "feats":
        jobs = [(c, i, k) for c in NEW for i in range(3) for k in ("", "gps2", "gps5") if (feats.OUT / NEW[c] / f"g1_bs{i}_beams.npz").exists()]
        with ProcessPoolExecutor(4) as ex:
            for j, s in zip(jobs, ex.map(feats.tower, jobs)):
                if not j[2]:
                    los = np.load(feats.OUT / NEW[j[0]] / f"g4_bs{j[1]}.npz")["los"]
                    print(f"{s}; blocked {1 - los.mean():.2f}", flush=True)
        print(len(usable()), "usable sectors")
        sys.exit()
    import torch
    import models as M
    from r3 import Mean
    if sys.argv[1] == "train":
        seed, t0, D = int(sys.argv[2]), time.time(), []
        for z, k in enumerate(("", "gps2", "gps5")):
            os.environ["G4_DAMAGE"] = k
            D += [M.load(c, i) for c in s1.TRAIN for i in range(3)]
            D += [thin(M.load(c, i), [j, z]) for j, (c, i) in enumerate(usable())]
        print(len(D), "tower inputs", flush=True)
        torch.manual_seed(seed)
        net = M.train(s1.make("Ray2"), D, 2000, seed=seed, T=8, n=32, log=500)
        torch.save(net.cpu().state_dict(), s1.CK / f"g6a_{seed}.pt")
        print("seed", seed, round(time.time() - t0), "s", flush=True)
    else:
        def get(p):
            o = []
            for s in range(3):
                o.append(s1.make("Ray2"))
                o[-1].load_state_dict(torch.load(s1.CK / f"{p}_{s}.pt", weights_only=True))
            return Mean(o).to(M.DEV).eval()
        r, _ = s1.evaluate(s1.DEVC, {"Ray2-gps 11": get("g5"), "Ray2-gps 11+14": get("g6a")}, n=20, cap=43)
        L = s1.show(r, s1.DEVC)
        (H / f"dev_{sys.argv[2] or 'exact'}.txt").write_text("\n".join(L) + "\n")
        print(sys.argv[2] or "exact", *[x for x in L if "Hybrid" in x or "Ray2" in x], sep="\n")
