"""SIMULATED. PROTOCOL.md. python3 g9.py feats <train|gate> | train <seed> [nomap] | gate <gps3|""> """
import os
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "G8"), str(H.parent / "G4")]
if __name__ == "__main__" and sys.argv[1] == "gate":
    os.environ["G4_DAMAGE"] = sys.argv[2]
import csv  # noqa: E402

import feats  # noqa: E402
import fixed  # noqa: E402,F401  one-knob calibration for every method
import s1  # noqa: E402

T = {r["city"]: r["use"] for r in csv.DictReader(open(H / "tiles.csv"))}
CT = {f"g9_{c}": f"g9_{c}" for c in T}
feats.CITIES.update(CT)
of = lambda use: [f"g9_{c}" for c, u in T.items() if u == use]  # noqa: E731
MIN = 200


def towers(use, kind=""):
    return [(c, i) for c in of(use) for i in range(3) if (f := feats.OUT / c / f"g4_bs{i}{kind}.npz").exists() and len(np.load(f)["r"]) >= MIN]


if __name__ == "__main__":
    if sys.argv[1] == "feats":
        from concurrent.futures import ProcessPoolExecutor
        use = sys.argv[2]
        jobs = [(c, i, k) for c in of(use) for i in range(3) for k in (("", "gps2", "gps5") if use == "train" else ("", "gps3")) if (feats.OUT / c / f"g1_bs{i}_beams.npz").exists()]
        with ProcessPoolExecutor(4) as ex:
            for j, s in zip(jobs, ex.map(feats.tower, jobs)):
                if not j[2]:
                    print(f"{s}; blocked {1 - np.load(feats.OUT / j[0] / f'g4_bs{j[1]}.npz')['los'].mean():.2f}", flush=True)
        print(len(towers(use)), "usable towers")
        sys.exit()
    import torch
    import models as M
    from r3 import Mean
    if sys.argv[1] == "train":
        assert not (H / "FROZEN").exists()
        seed, nm = int(sys.argv[2]), "Ray2-nomap" if len(sys.argv) > 3 else "Ray2"
        t0, D = time.time(), []
        for k in ("", "gps2", "gps5"):
            os.environ["G4_DAMAGE"] = k
            D += [M.load(c, i) for c, i in towers("train")]
        torch.manual_seed(seed)
        net = M.train(s1.make(nm), D, 2000, seed=seed, T=8, n=32, log=500)
        torch.save(net.cpu().state_dict(), s1.CK / f"g9_{nm}_{seed}.pt")
        print(nm, "seed", seed, len(D), "inputs", round(time.time() - t0), "s", flush=True)
        sys.exit()
    assert (H / "FROZEN").exists()

    def get(nm, pre):
        o = []
        for s in range(3):
            o.append(s1.make(nm))
            o[-1].load_state_dict(torch.load(s1.CK / f"{pre}_{s}.pt", weights_only=True))
        return Mean(o).to(M.DEV).eval()
    C = tuple(of("gate"))
    assert all(sum(x == c for x, _ in towers("gate")) == 3 for c in C), "a gate tower is missing: see protocol"
    r, _ = s1.evaluate(C, {"Ray2": get("Ray2", "g9_Ray2"), "Ray2 no map": get("Ray2-nomap", "g9_Ray2-nomap"), "Ray2 US": get("Ray2", "g8")}, n=100, cap=64, seed=5)
    L, ok = [f"G9 gate, positions {sys.argv[2] or 'exact'}. SIMULATED. {C}"], {}
    rd = lambda m, nc, c, j=1: np.stack([r[(c, i), m, nc][:, j] for i in range(3)])  # noqa: E731
    for nc in s1.CTX:
        n = 0
        for c in C:
            f, x = rd("Free search", -1, c), rd("Ray2", nc, c)
            S = {m: rd(m, nc, c) for m in ("Point", "Lookup", "Hybrid")}
            b = min(S, key=lambda m: S[m].mean())
            ms = rd("Ray2", nc, c, 0)
            lim = .1 + 2 * ms.std() / np.sqrt(ms.size)
            w = x.mean(1) < S[b].mean(1)
            n += w.sum()
            ok[nc, c] = 1 - x.mean() / f.mean(), 1 - x.mean() / S[b].mean(), ms.mean() <= lim
            L.append(f"{nc:2d} sweeps {c}: Free {f.mean():.1f} " + " ".join(f"{m} {a.mean():.1f}" for m, a in S.items()) + f" Ray2 {x.mean():.1f} no map {rd('Ray2 no map', nc, c).mean():.1f} US {rd('Ray2 US', nc, c).mean():.1f} | vs free {ok[nc, c][0]:+.1%}, vs {b} {ok[nc, c][1]:+.1%}, towers {x.mean(1).round(1)} against {S[b].mean(1).round(1)}; miss Ray2 {ms.mean():.3f} (limit {lim:.3f}) {b} {rd(b, nc, c, 0).mean():.3f}")
        ok[nc] = n
    p2 = lambda nc: all(ok[nc, c][1] >= .1 for c in C) and ok[nc] >= 5  # noqa: E731
    L.append(f"P1 {all(ok[25, c][0] >= .3 for c in C)}  P2 {p2(25)} ({ok[25]}/6 towers)  P3 {all(ok[25, c][2] for c in C)}  P4 {p2(6)} ({ok[6]}/6)")
    L += ["  " + x for x in s1.show(r, C)]
    (H / f"gate_{sys.argv[2] or 'exact'}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L[:8]))
