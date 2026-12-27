"""SIMULATED development check: noise on every reading, and the family between per-user stopping and one length. python3 noise.py <models> [noise list]
Both the network and the tree rival get the noisy readings; the kernel's fixed search is shown noise-free elsewhere, which favours it."""
import pickle
import sys
import numpy as np
import data, kstop
import evaluate as ev

B = (0, .02, .05, .1, .2, .4, 100)
if __name__ == "__main__":
    for sigma in (sys.argv[2] if len(sys.argv) > 2 else "0,1").split(","):
        data.require_noiseless(float(sigma))
    N = {m: ev.nets(m) for m in sys.argv[1].split(",")}
    tree = pickle.load(open(data.H / "kstop_dev.pkl", "rb"))
    for z in [float(v) for v in (sys.argv[2] if len(sys.argv) > 2 else "0,1").split(",")]:
        R = {}
        for c, i in data.towers(data.DEV_CITIES):
            t = data.load(c, i, "gps3")
            SP = [(a, np.r_[b, d]) for a, b, d in data.splits(t, 281, 6, 100)]
            for m, n in N.items():
                for ok, s, fu in zip(*ev.play(n, t, SP, z)):
                    R.setdefault(m, {}).setdefault(c, []).append([kstop.cost(ok, s, b, fu) for b in B])
            for a, q in SP:
                ok, F = kstop.run(t, a, q, noise=z)
                R.setdefault("kernel+trees", {}).setdefault(c, []).append([kstop.cost(ok, kstop.chance(tree, F), b, kstop.full_scan(t, q, z, 0)) for b in B])
        for m, v in R.items():
            x = np.mean([np.mean(u, 0) for u in v.values()], 0)
            print(f"noise {z} dB {m:14s}", " ".join(f"b{b}: {y[1]:.1f}/{y[0]:.3f}" for b, y in zip(B, x)), flush=True)
