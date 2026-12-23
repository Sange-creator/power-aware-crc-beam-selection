"""Traces every training city once its map is there. Cities with fewer than 30 known heights wait until all maps are in (they use the pool)."""
import subprocess
import sys
import time
from pathlib import Path

import build9 as b
import city as C

todo = [c for c, r in C.TILES.items() if r["use"] == "train" and not (b.OUT / f"g9_{c}/g1_bs2_beams.npz").exists()]
have = lambda c: (C.ROOT / f"Sim/osm/g9/{c}.json").exists()  # noqa: E731
end = time.time() + 3 * 3600
while todo and time.time() < end:
    alldone = all(have(c) for c, r in C.TILES.items() if r["use"] == "train")
    c = next((c for c in todo if have(c) and (alldone or len(b.known(c)) >= 30)), None)
    if c is None:
        time.sleep(20)
        continue
    todo.remove(c)
    p = subprocess.run([sys.executable, str(b.H / "build9.py"), c], capture_output=True, text=True)
    print("\n".join(l for l in (p.stdout + (p.stderr[-600:] if p.returncode else "")).splitlines() if "%|" not in l and "Loading" not in l), flush=True)
print("not traced:", todo)
