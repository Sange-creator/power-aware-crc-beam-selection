"""After the fact, scenario 41: best list and fixed search in the windows of G62. python3 fresh.py [turned]. Own process, as roll.py."""
import sys
from pathlib import Path

import numpy as np

P2 = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(P2 / "G22"), str(P2 / "G62")]
import lag as K  # noqa: E402

G, turned = K.G, len(sys.argv) > 1
import importlib.util  # noqa: E402

src = (P2 / "G62/g62.py").read_text()  # load() of the frozen file, without its other imports
src = src.replace("import extra2 as X  # noqa: E402\n", "").replace("import g61 as Q  # noqa: E402\n", "").replace('G, NAME = Q.g44.G, "S41"', "")
ns = {"__name__": "g62_load", "__file__": str(P2 / "G62/g62.py")}
exec(compile(src, "g62_load", "exec"), ns)
data, old = ns["load"](), K.s2.load
K.s2.load = lambda i: data if i == 41 else old(i)
G.SITES["S41"] = (41,)
if turned:
    G.site("S41")["a"] = -G.site("S41")["a"]
K.OF["S41"] = "S41"
dev = K.X.C.dev
K.X.C.dev = lambda g: ("A", "B", "E") if g == "S41" else dev(g)
v = np.array([K.W.job(("S41", s, 0)) for s in range(10)])
for i, n in ((1, "best list"), (2, "fixed search")):
    print(f"{n:13s} misses {100 * v[:, :, i, 0].mean():.1f} readings {v[:, :, i, 1].mean():.2f}", "direction turned" if turned else "")
