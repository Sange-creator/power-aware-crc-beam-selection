"""EXPLORATORY (written after Gate 0b failed): do reflections pull the simulated best beam away?
Fixed h=8 m, S=45 deg (the leave-one-tower-out choice for 2 of 3 towers). Compares, per scenario on
Gate 0b eligible test samples: all paths vs line-of-sight path only vs geometry. Not a gate.
Run: Sim/.venv/bin/python Sim/gate0b/diagnose.py
"""
import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("gate0b", ROOT / "Sim/gate0b/gate0b.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
g = b.g
H, S = 8.0, 45.0
rows = []
for name, scen in g.SITES.items():
    rx, idx, origin, D = [], {}, None, {}
    for i in scen:
        power, seq, pos, bs = g.load(i)
        origin = bs if origin is None else origin
        take = np.unique(np.linspace(0, len(power) - 1, min(g.MAX_RX, len(power))).astype(int))
        seqs = np.unique(seq); cal_seqs = seqs[: int(np.ceil(g.CAL_FRAC * len(seqs)))]
        xy_all = g.enu(pos, origin); pool = np.isin(seq, cal_seqs); xy = xy_all[take]
        cal = np.isin(seq[take], cal_seqs)
        dist = np.array([np.linalg.norm(xy_all[pool] - xy[k], axis=1).min() if not cal[k] else np.inf for k in range(len(take))])
        D[i] = dict(cal=cal, xy=xy, meas=power[take].argmax(1), elig=(~cal) & (dist <= 1.0))
        idx[i] = slice(len(rx), len(rx) + len(take)); rx.append(xy)
    rx = np.concatenate(rx)
    scene_xml, _ = g.build_scene(name, origin, rx)
    p = g.trace(scene_xml, rx, H)
    # LoS path = valid path whose azimuth is closest to the straight-line azimuth
    az = np.arctan2(rx[:, 1], rx[:, 0])
    dphi = np.abs((p["phi"] - az[:, None] + np.pi) % (2 * np.pi) - np.pi)
    dphi = np.where(p["valid"], dphi, np.inf)
    los_idx = dphi.argmin(1)
    keep = np.zeros_like(p["valid"]); keep[np.arange(len(rx)), los_idx] = True
    p_los = dict(p, a=np.where(keep, p["a"], 0))
    pw = np.abs(p["a"]) ** 2
    los_share = pw[np.arange(len(rx)), los_idx] / pw.sum(1)
    for i, sl in idx.items():
        d = D[i]; c, e = d["cal"], d["elig"]
        out = dict(scenario=i, n_eligible=int(e.sum()), median_paths=float(np.median(p["valid"][sl].sum(1))),
                   median_los_power_share=float(np.median(los_share[sl])))
        for lab, pp in (("all_paths", p), ("los_only", p_los)):
            q = {k: v[sl] for k, v in pp.items()}; has = q["valid"].any(1)
            qc = {k: v[c] for k, v in q.items()}
            _, yaw, mir = g.fit_yaw(lambda y: g.best_of(g.beams(qc, y, S), has[c]), d["meas"][c])
            sim = b.mapped(g.best_of(g.beams(q, yaw, S), has), mir)
            out[f"A_{lab}"] = float((np.abs(sim - d["meas"]) <= 2)[e].mean())
        _, gy, gm = g.fit_yaw(lambda y: g.geom_best(d["xy"][c], H, y, S), d["meas"][c])
        out["A_geometry"] = float((np.abs(b.mapped(g.geom_best(d["xy"], H, gy, S), gm) - d["meas"]) <= 2)[e].mean())
        rows.append(out); print(out, flush=True)
txt = "EXPLORATORY (after Gate 0b FAIL). h=8 m, S=±45°, eligible test samples.\n" + pd.DataFrame(rows).round(3).to_string(index=False) + "\n"
(Path(__file__).parent / "diagnose.txt").write_text(txt); print(txt)
