"""L3 metadata audit of MEASURED College Ave (DeepSense 32, 33, 34). Blinded: no beam index, beam power or mmWave value is read.
Reads only: index, seq_index, time_stamp, unit1_loc / unit2_loc (GPS txt files), and unit2 GPS-quality columns.
Run: python3 -I Paper2/G2/l3_audit.py   (expects data/deepsense/extract/<scen>/ from the L3 unzip step)
"""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EX = ROOT / "data/deepsense/extract"
CSV = {32: EX / "32/scenario32_dev.csv", 33: EX / "33/scenario33_dev.csv", 34: EX / "34/scenario34/scenario34.csv"}
ALLOWED = ["index", "unit1_loc", "unit2_loc", "time_stamp", "seq_index", "unit2_spd_over_grnd_kmph", "unit2_num_sats",
           "unit2_mode_fix_type", "unit2_hdop", "unit2_interpolated_position"]
FORBIDDEN = re.compile(r"pwr|power|beam|mmwave|rgb|lidar|radar", re.I)
assert not any(FORBIDDEN.search(c) for c in ALLOWED)
# Dev towers from Week1 npy (1,2,3,4,7); locked 5,6,8,9 from the recorded Week8/audit.txt (not reopened).
OLD = {"1/2": (33.42034722, -111.92915278), "3/4": (33.41820833, -111.92610278), "7": (33.25874861, -111.85917778),
       "5 (locked)": (33.42069, -111.92918), "6 (locked)": (33.42613, -111.92967), "8/9 (locked)": (33.41932, -111.92902)}


def xy_m(p, ref):
    p = np.atleast_2d(p); return np.c_[(p[:, 1] - ref[1]) * 111320 * np.cos(np.deg2rad(ref[0])), (p[:, 0] - ref[0]) * 111320]


def dist(a, b): return float(np.linalg.norm(xy_m(np.array(a), b)))


def latlon(path):
    v = [float(x) for x in re.split(r"[\s,]+", path.read_text().strip()) if x]
    return v[0], v[1]


def tsec(s):
    h, m, rest = s.split(":"); sec, us = rest.split("-"); return int(h) * 3600 + int(m) * 60 + int(sec) + int(us) / 1e6


out = ["L3 audit, MEASURED College Ave (DeepSense 32/33/34). No beam/power/mmWave values read.", ""]
D, towers = {}, {}
for s, f in CSV.items():
    cols = pd.read_csv(f, nrows=0).columns.tolist()
    d = pd.read_csv(f, usecols=ALLOWED)
    base = f.parent
    tw = sorted(set(d.unit1_loc)); assert len(tw) == 1, tw
    towers[s] = np.array(latlon(base / tw[0].lstrip("./")))
    P = np.array([latlon(base / v.lstrip("./")) for v in d.unit2_loc])
    d["lat"], d["lon"] = P[:, 0], P[:, 1]
    d["t"] = d.time_stamp.map(tsec)
    D[s] = d
    seqlen = d.groupby("seq_index").size()
    idx = d["index"].to_numpy()
    out.append(f"scenario {s}: {len(d)} rows; columns ({len(cols)}): {cols}")
    out.append(f"  index {idx.min()}..{idx.max()}, strictly increasing {bool(np.all(np.diff(idx) > 0))}, gaps (missing index values) {idx.max() - idx.min() + 1 - len(idx)}")
    out.append(f"  sequences {d.seq_index.nunique()} (ids {d.seq_index.min()}..{d.seq_index.max()}), seq_index non-decreasing {bool(np.all(np.diff(d.seq_index) >= 0))}")
    out.append(f"  length per sequence: min {seqlen.min()}, median {seqlen.median():.0f}, mean {seqlen.mean():.1f}, max {seqlen.max()}; lengths {seqlen.tolist()}")
    out.append(f"  time_stamp range {d.time_stamp.iloc[0]} .. {d.time_stamp.iloc[-1]} (hours UTC-like: {d.t.min()/3600:.2f}..{d.t.max()/3600:.2f})")
    out.append(f"  tower (unit1 gps_location.txt) {towers[s].round(7).tolist()}; unit2 rows with NaN position {int(np.isnan(P).any(1).sum())}")
out.append("")
out.append("Tower distances (same site if < 100 m, Week 8 rule):")
for a, b in ((32, 33), (32, 34), (33, 34)):
    out.append(f"  {a}-{b}: {dist(towers[a], towers[b]):.1f} m")
for s in CSV:
    near = min((dist(towers[s], t), k) for k, t in OLD.items())
    out.append(f"  {s} nearest old tower: {near[1]} at {near[0]:.0f} m; all: " + ", ".join(f"{k} {dist(towers[s], t):.0f} m" for k, t in OLD.items()))
out.append("")
ref = towers[32]
out.append("Vehicle tracks (metres east/north of tower 32) and range/bearing from own tower:")
for s, d in D.items():
    xy = xy_m(d[["lat", "lon"]].to_numpy(), ref)
    rel = xy_m(d[["lat", "lon"]].to_numpy(), towers[s]); r = np.hypot(*rel.T); brg = np.degrees(np.arctan2(rel[:, 0], rel[:, 1]))
    out.append(f"  {s}: east {xy[:,0].min():.0f}..{xy[:,0].max():.0f}, north {xy[:,1].min():.0f}..{xy[:,1].max():.0f}; "
               f"range to own tower min/med/max {r.min():.0f}/{np.median(r):.0f}/{r.max():.0f} m; bearing (deg from north) 5/50/95% "
               f"{np.percentile(brg,5):.0f}/{np.percentile(brg,50):.0f}/{np.percentile(brg,95):.0f}")
out.append("")
out.append("GPS sampling and quality:")
for s, d in D.items():
    dts, steps, lagres = [], [], {}
    for _, g in d.groupby("seq_index"):
        if len(g) < 2: continue
        dts.append(np.diff(g.t.to_numpy()))
        steps.append(np.linalg.norm(np.diff(xy_m(g[["lat", "lon"]].to_numpy(), ref), axis=0), axis=1))
    dt, st = np.concatenate(dts), np.concatenate(steps)
    interp = d.unit2_interpolated_position.astype(float)
    out.append(f"  {s}: frame dt median {np.median(dt)*1000:.1f} ms (5/95% {np.percentile(dt,5)*1000:.0f}/{np.percentile(dt,95)*1000:.0f} ms, "
               f"negative {int((dt<0).sum())}, >1 s {int((dt>1).sum())}); interpolated-position rows {interp.mean():.3f}; "
               f"step median {np.median(st):.2f} m (zero steps {np.mean(st==0):.3f}); speed col median {d.unit2_spd_over_grnd_kmph.median():.1f} km/h; "
               f"hdop median {d.unit2_hdop.median():.2f}; fix type values {sorted(d.unit2_mode_fix_type.dropna().unique().tolist())}; sats median {d.unit2_num_sats.median():.0f}")
    # GPS-internal lag: position-derived speed vs reported speed-over-ground, shift L in samples within sequences.
    for L in range(-10, 11):
        a, b = [], []
        for _, g in d.groupby("seq_index"):
            if len(g) < 3 + abs(L): continue
            xy = xy_m(g[["lat", "lon"]].to_numpy(), ref); t = g.t.to_numpy()
            v = np.linalg.norm(np.diff(xy, axis=0), axis=1) / np.maximum(np.diff(t), 1e-3) * 3.6
            sp = g.unit2_spd_over_grnd_kmph.to_numpy()[1:]
            n = len(v); j = np.arange(max(0, -L), min(n, n - L))
            a.append(v[j]); b.append(sp[j + L])
        a, b = np.concatenate(a), np.concatenate(b); ok = np.isfinite(a) & np.isfinite(b) & (a < 150)
        lagres[L] = pd.Series(a[ok]).corr(pd.Series(b[ok]), method="spearman")
    Lb = max(lagres, key=lagres.get)
    out.append(f"     speed-consistency lag (pos-derived speed vs reported speed): best L {Lb:+d} samples, rho {lagres[Lb]:.3f} vs L=0 {lagres[0]:.3f}")
txt = "\n".join(out) + "\n"
(Path(__file__).resolve().parent / "l3_audit.txt").write_text(txt); print(txt)
