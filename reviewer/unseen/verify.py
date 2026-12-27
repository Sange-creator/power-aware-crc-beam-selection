"""Can the main simulated result (Paper2/G31) be trusted and rerun? python3 reviewer/unseen/verify.py  (about 2 minutes)
1. hashes of all frozen files; 2. plays the frozen networks and the rival again on two test towers and compares with the stored searches;
3. scores the main setting with the separately written Paper2/G31/recheck.py."""
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
G = ROOT / "Paper2/G31"
sys.path.insert(1, str(G))


def main():
    t0, bad = time.time(), []
    import hashlib
    for x in (G / "FROZEN").read_text().splitlines():
        h, f = x.split()
        p = ROOT / f
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            bad.append(f)
    print("1. frozen files that are missing or differ:", bad or "none")
    if bad:
        sys.exit("Unzip the artefacts over the clone first (reviewer/unseen/README.md).")
    import test as g31  # Paper2/G31/test.py
    worst = 1.
    for j in (0, 12):
        x = g31.inputs(j, 1.)
        x = (x[0], *[v[:2] for v in x[1:]])  # two of the eight splits
        for m in (*g31.NET, "rival"):
            a = g31.play_net(g31.run.nets([m]), *x, 1., 4, 25) if m != "rival" else g31.play_count(m, g31.policy(m), *x, 1., 4, 25)
            z = np.load(G / f"trace_{m}_{j}_1.0_4_25.npz")
            same = (a[0] == z["ok"][:2]).mean()
            worst = min(worst, same)
            print(f"2. tower {j:2d} {m:6s} same outcome in {same:.4%} of steps, largest change of the miss chance {np.abs(a[1] - z['p'][:2]).max():.1e}")
    print("3. separate scoring; expected about 81, 111, 96 against 149 readings", flush=True)
    keep = (G / "recheck.txt").read_text()
    try:
        subprocess.run([sys.executable, str(G / "recheck.py")], check=True)
    finally:
        (G / "recheck.txt").write_text(keep)
    print("PASS" if worst > .99 else "CHECK: replay differs in more than 1% of steps", f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
