"""SIMULATED. PROTOCOL_ATTACK.md. python3 attack.py build; G4_DAMAGE=<kind> python3 attack.py run"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import feats
import s1

KINDS = ("gps3", "gps10", "drop", "flat")
if __name__ == "__main__":
    if sys.argv[1] == "build":
        with ProcessPoolExecutor(3) as ex:
            for s in ex.map(feats.tower, [(c, i, k) for c in s1.VAL for i in range(3) for k in KINDS]):
                print(s)
    else:
        import s2
        r, _ = s1.evaluate(s1.VAL, {"Ray2 average": s2.group("Ray2", 15)}, n=40, cap=s2.CAP, seed=2)
        L = [x for x in s1.show(r, s1.VAL) if any(k in x for k in ("Hybrid", "Lookup", "Ray2"))]
        k = os.environ.get("G4_DAMAGE", "") or "clean"
        (s1.H / f"attack_{k}.txt").write_text("\n".join(L) + "\n")
        print(k, *L, sep="\n")
