"""Week 9 step 0: metadata audit of new DeepSense scenarios 31-35 (unseen).

Reads ONLY: sequence index, base-station (unit 1) GPS, and the extent of the vehicle (unit 2) GPS track.
Never opens a beam-power file or a beam-index label. Run before any protocol is written:
    python3 Week9/audit.py
Expects data/deepsense_new/scenario{31..35}/ with scenario{N}.csv (as unzipped from deepsense6g.net).
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "data/deepsense_new"
OLD = ROOT / "Week1/data/Gathered_data_DEV"
SCEN = (31, 32, 33, 34, 35)
FORBIDDEN = re.compile(r"pwr|power|beam", re.I)
INDEPENDENT_M = 100  # same rule as Week 8


def metres(a, b):
    return float(np.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * np.cos(np.deg2rad(a[0]))))


def old_towers():
    out = {}
    for i in range(1, 10):
        f = next(OLD.glob(f"scenario{i}_unit1_loc_1-*.npy"), None)
        if f is not None:
            out[i] = np.load(f)[0][:2].astype(float)
    return out


def find_dir(n):
    hits = [p for p in NEW.rglob(f"scenario{n}.csv")] + [p for p in NEW.rglob(f"scenario {n}.csv")]
    return hits[0] if hits else None


def read_latlon(path):
    """A DeepSense location txt holds lat and lon (one per line or space-separated)."""
    vals = [float(v) for v in re.split(r"[\s,]+", path.read_text().strip()) if v]
    return vals[0], vals[1]


def meta(csv):
    cols = [c for c in pd.read_csv(csv, nrows=0).columns if not FORBIDDEN.search(c)]
    df = pd.read_csv(csv, usecols=cols)
    seq_col = next(c for c in cols if "seq" in c.lower())
    u1 = next(c for c in cols if c.lower().startswith("unit1_loc") or c.lower().startswith("unit1_gps"))
    u2 = next(c for c in cols if c.lower().startswith("unit2_loc") or c.lower().startswith("unit2_gps"))
    base = csv.parent

    def pos(v):
        v = str(v)
        p = base / v.lstrip("./")
        return read_latlon(p) if p.exists() else tuple(float(x) for x in re.split(r"[\s,]+", v.strip("[]() "))[:2])

    bs = np.median(np.array([pos(v) for v in df[u1].dropna().iloc[:: max(1, len(df) // 50)]]), axis=0)
    car = np.array([pos(v) for v in df[u2].dropna().iloc[:: max(1, len(df) // 300)]])
    rng = [metres(bs, c) for c in car]
    return dict(samples=len(df), sequences=df[seq_col].nunique(), tower=bs,
                range_m=(float(np.min(rng)), float(np.median(rng)), float(np.max(rng))), cols=cols)


def main():
    if not NEW.exists():
        sys.exit(f"{NEW} not found: download scenarios first.")
    olds = old_towers()
    lines = ["Week 9 metadata audit (no beam powers or beam labels read).",
             f"Independent = tower >= {INDEPENDENT_M} m from every tower of scenarios 1-9.", ""]
    found = {}
    for n in SCEN:
        csv = find_dir(n)
        if csv is None:
            lines.append(f"scenario {n}: not downloaded")
            continue
        m = meta(csv)
        found[n] = m
        near_m, near_i = min((metres(m["tower"], t), i) for i, t in olds.items())
        lines.append(f"scenario {n}: {m['samples']} samples, {m['sequences']} sequences; tower {m['tower'].round(6).tolist()}; "
                     f"car range min/median/max {m['range_m'][0]:.0f}/{m['range_m'][1]:.0f}/{m['range_m'][2]:.0f} m; "
                     f"nearest old tower: scenario {near_i} at {near_m:.0f} m -> "
                     f"{'independent' if near_m >= INDEPENDENT_M else 'NOT independent'}")
        lines.append(f"    columns read: {m['cols']}")
    if len(found) > 1:
        lines += ["", "Tower distances between new scenarios (same site if < 100 m):"]
        ks = sorted(found)
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                lines.append(f"  {ks[a]}-{ks[b]}: {metres(found[ks[a]]['tower'], found[ks[b]]['tower']):.0f} m")
    text = "\n".join(lines) + "\n"
    (Path(__file__).resolve().parent / "audit.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
