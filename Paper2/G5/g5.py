"""SIMULATED. PROTOCOL.md. python3 g5.py build | train <seed> | eval <"" or gps3 or gps10>"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G4"))
if __name__ == "__main__" and sys.argv[1] == "eval":
    os.environ["G4_DAMAGE"] = sys.argv[2]
import s1  # noqa: E402
from feats import tower  # noqa: E402

if __name__ == "__main__":
    if sys.argv[1] == "build":
        jobs = [(c, i, k) for c in s1.TRAIN for i in range(3) for k in ("gps2", "gps5")] + [(c, i, k) for c in s1.DEVC for i in range(3) for k in ("gps3", "gps10")]
        with ProcessPoolExecutor(4) as ex:
            print(len(list(ex.map(tower, jobs))), "files")
        sys.exit()
    import torch
    import models as M
    from r3 import Mean
    if sys.argv[1] == "train":
        seed, t0, D = int(sys.argv[2]), time.time(), []
        for k in ("", "gps2", "gps5"):
            os.environ["G4_DAMAGE"] = k
            D += [M.load(c, i) for c in s1.TRAIN for i in range(3)]
        torch.manual_seed(seed)
        net = M.train(s1.make("Ray2"), D, 2000, seed=seed, T=8, n=32, log=500)
        torch.save(net.cpu().state_dict(), s1.CK / f"g5_{seed}.pt")
        print("seed", seed, round(time.time() - t0), "s", flush=True)
    else:
        def get(fs):
            o = []
            for f in fs:
                o.append(s1.make("Ray2"))
                o[-1].load_state_dict(torch.load(s1.CK / f, weights_only=True))
            return Mean(o).to(M.DEV).eval()
        nets = {"Ray2 (G4)": get(["s1_Ray2.pt", "s1_Ray2@1.pt", "s1_Ray2@2.pt"]), "Ray2-gps": get([f"g5_{s}.pt" for s in range(3)])}
        r, _ = s1.evaluate(s1.DEVC, nets, n=20, cap=43)
        L = s1.show(r, s1.DEVC)
        (H / f"dev_{sys.argv[2] or 'exact'}.txt").write_text("\n".join(L) + "\n")
        print(sys.argv[2] or "exact", *[x for x in L if "Hybrid" in x or "Ray2" in x], sep="\n")
