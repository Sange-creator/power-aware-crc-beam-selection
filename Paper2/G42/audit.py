"""G42 step 1: position-only audit of MEASURED DeepSense scenario 41. No beam index or beam power is read.
Run: python3 -I Paper2/G42/audit.py"""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd

R = Path(__file__).resolve().parents[2]; F = R / "data/deepsense/raw41/scenario41.csv"; RAW = F.parent
USE = ["abs_index", "timestamp", "seq_index", "unit1_pwr1", "unit1_pwr2", "unit1_pwr3", "unit2_gps1", "unit2_gps1_lat",
       "unit2_gps1_lon", "unit2_gps1_hdop", "unit1_loc"]
assert not any(re.search("beam|max|min|sweep", c) for c in USE)
OLD = {"1/2": (33.42034722, -111.92915278), "3/4": (33.41820833, -111.92610278), "7": (33.25874861, -111.85917778), "5": (33.42069, -111.92918),
       "6": (33.42613, -111.92967), "8/9": (33.41932, -111.92902)}
TOWER = (33.427675, -111.930482)  # from the public page; compared with the file below
xy = lambda la, lo: np.c_[(np.asarray(lo) - TOWER[1]) * 111320 * np.cos(np.deg2rad(TOWER[0])), (np.asarray(la) - TOWER[0]) * 111320]
out = []
def say(*a): out.append(" ".join(map(str, a))); print(out[-1])

d = pd.read_csv(F, usecols=USE)
say("G42 audit, MEASURED scenario 41. No beam or power value read.")
say("rows", len(d), "| drives", d.seq_index.nunique(), "| missing cells", d.isna().sum()[lambda s: s > 0].to_dict())
say("time", d.timestamp.iloc[0], "to", d.timestamp.iloc[-1], "| unit1_loc", d.unit1_loc.unique()[:3].tolist())
P = xy(d.unit2_gps1_lat, d.unit2_gps1_lon); d["e"], d["n"] = P.T
say("old towers, m:", {k: round(float(np.hypot(*xy(*v)[0]))) for k, v in OLD.items()})
for c in USE[3:7]:
    say(c, "distinct files", d[c].nunique(), "of", len(d), "| repeated rows", int(d[c].duplicated().sum()), "| example", str(d[c].iloc[0]))
r = np.hypot(d.e, d.n); b = np.degrees(np.arctan2(d.e, d.n))
say("range m min/5/50/95/max", np.percentile(r, [0, 5, 50, 95, 100]).round(1).tolist(), "| hdop 50/95/max", np.percentile(d.unit2_gps1_hdop.dropna(), [50, 95, 100]).tolist())
say("bearing deg from north, histogram by 30 from -180:", np.histogram(b, np.arange(-180, 181, 30))[0].tolist())
say("drive: rows, start (e,n), end (e,n), path m, seconds-equivalent, median step m, distinct places")
for s, g in d.groupby("seq_index"):
    q = g[["e", "n"]].to_numpy(); st = np.hypot(*np.diff(q, axis=0).T)
    say(f"  {s}: {len(g)}, ({q[0,0]:.0f},{q[0,1]:.0f}) -> ({q[-1,0]:.0f},{q[-1,1]:.0f}), {st.sum():.0f} m, {len(g)/10:.0f} s, {np.median(st):.2f}, {len(np.unique(q.round(1), axis=0))}")
k = d.seq_index != d.seq_index.iloc[0]
say("without first drive: rows", int(k.sum()), "drives", d.seq_index[k].nunique(), "distinct 1 m places", len(np.unique(d.loc[k, ["e", "n"]].to_numpy().round(0), axis=0)))
(Path(__file__).parent / "audit.txt").write_text("\n".join(out) + "\n")
