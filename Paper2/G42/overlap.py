"""G42: does scenario 41 (MEASURED) cover the same street as towers already used? Positions only, no beam value.
Added after audit.py showed the cars 700 to 1,000 m from the tower position on the public page.
Run: python3 -I Paper2/G42/overlap.py"""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent
d = pd.read_csv(H.parents[1] / "data/deepsense/raw41/scenario41.csv", usecols=["seq_index", "unit2_gps1_lat", "unit2_gps1_lon", "unit1_pwr1"])
OLD = {"1/2": (33.42034722, -111.92915278), "5": (33.42069, -111.92918), "8/9": (33.41932, -111.92902), "3/4": (33.41820833, -111.92610278),
       "6": (33.42613, -111.92967), "page position of 41": (33.427675, -111.930482)}
la, lo = d.unit2_gps1_lat.to_numpy(), d.unit2_gps1_lon.to_numpy()
out = [f"car latitude 5/50/95% {np.percentile(la, [5, 50, 95]).round(5).tolist()}, longitude {np.percentile(lo, [5, 50, 95]).round(5).tolist()}"]
for k, (a, b) in OLD.items():
    r = np.hypot((la - a) * 111320, (lo - b) * 111320 * np.cos(np.deg2rad(a)))
    out.append(f"tower {k}: closest car {r.min():.0f} m, median {np.median(r):.0f} m, share of rows within 100 m {np.mean(r < 100):.2f}")
for s, g in d.groupby("seq_index"):  # passes: travel in one north or south direction for at least 60 m before turning back
    y = (g.unit2_gps1_lat.to_numpy() - 33.42) * 111320; hi = lo_ = y[0]; dr = 0; turns = 0
    for v in y:
        hi, lo_ = max(hi, v), min(lo_, v)
        if dr != 1 and v - lo_ >= 60: turns += dr != 0; dr = 1; hi = v
        elif dr != -1 and hi - v >= 60: turns += dr != 0; dr = -1; lo_ = v
    out.append(f"drive {s}: {turns + 1} north or south passes, distinct power files {g.unit1_pwr1.nunique()}")
print("\n".join(out)); (H / "overlap.txt").write_text("\n".join(out) + "\n")
