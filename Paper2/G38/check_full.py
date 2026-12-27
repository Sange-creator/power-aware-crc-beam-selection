"""The stored full networks go through the scoring code here (64: three runs, 256: three runs), and one split through variants.load()."""
import sys

import numpy as np

import g38
import variants as V

if __name__ == "__main__" and sys.argv[1] == "score":
    O64, O256 = V.OF[64], V.OF[256]
    V.OF[64] = V.OF[256] = ()
    g38.H = V.H / "check"
    g38.H.mkdir(exist_ok=True)
    getattr(g38, sys.argv[2])()
elif __name__ == "__main__":
    sys.path[1:1] = [str(V.P2 / "G36")]
    import g36
    N, pack, M = g36.world(64)
    t = M.task(M.raw(M.names(True)[0]), 5, nt=20)
    for k in range(3):
        a, b = g36.search(N[k], *pack(t), 4, 48, g36.rule(64)), g36.search(V.load(64, "full", k), *pack(t), 4, 48, g36.rule(64))
        print("run", k, "largest difference", max(np.abs(x.astype(float) - y).max() for x, y in zip(a, b)))
