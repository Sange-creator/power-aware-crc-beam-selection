"""Gate 0b: Sionna twins vs measured DeepSense beams, scored against the measured ceiling.

SIMULATED side compared with MEASURED side. Rules in PROTOCOL.md (approved and committed before this code).
Reuses scene, trace, beam and yaw-fit code from Sim/gate0/gate0.py unchanged; changes only the
fitting scheme (leave-one-tower-out height/span) and the measures (ceiling-relative).
Run from the project root: Sim/.venv/bin/python Sim/gate0b/gate0b.py
OSM data (c) OpenStreetMap contributors, ODbL.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import trimesh

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gate0", ROOT / "Sim/gate0/gate0.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
g.OUT = ROOT / "Sim/out/gate0b"

SITES = g.SITES
TOWER_OF = {i: t for t, sc in SITES.items() for i in sc}
NN_MAX_M, MIN_ELIGIBLE, N_BOOT = 1.0, 50, 1000
ONE_DB = 10 ** -0.1


def mapped(sim, mirror):
    return np.where(sim < 0, -100, (g.N_BEAMS - 1 - sim) if mirror else sim)


def in_1db(power, beam):
    ok = beam >= 0
    out = np.zeros(len(beam), bool)
    out[ok] = power[np.flatnonzero(ok), beam[ok]] >= power[ok].max(1) * ONE_DB
    return out


def los_blocked(scene_dir, rx_xy, h):
    mesh = trimesh.load(scene_dir / "buildings.ply", force="mesh")
    o = np.column_stack([np.zeros(len(rx_xy)), np.zeros(len(rx_xy)), np.full(len(rx_xy), h)])
    tgt = np.column_stack([rx_xy, np.full(len(rx_xy), g.RX_H)])
    v = tgt - o  # segment tower -> receiver; blocked if any triangle hit at 0 < t < 1 (Moller-Trumbore)
    tri = mesh.triangles
    a, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    blocked = np.zeros(len(rx_xy), bool)
    for r in range(len(rx_xy)):
        pv = np.cross(v[r], e2)
        det = (e1 * pv).sum(1)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o[r] - a
        u = (tv * pv).sum(1) * inv
        qv = np.cross(tv, e1)
        w = (qv * v[r]).sum(1) * inv
        t = (qv * e2).sum(1) * inv
        blocked[r] = np.any(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-6) & (t < 1 - 1e-3))
    return blocked


def main():
    t0 = time.time()
    g.OUT.mkdir(parents=True, exist_ok=True)
    data, traced, info, scene_dirs = {}, {}, {}, {}

    # ---- data, ceiling, scenes, ray tracing (same sampling as Gate 0)
    for name, scen in SITES.items():
        rx, idx, origin = [], {}, None
        for i in scen:
            power, seq, pos, bs = g.load(i)
            origin = bs if origin is None else origin
            take = np.unique(np.linspace(0, len(power) - 1, min(g.MAX_RX, len(power))).astype(int))
            seqs = np.unique(seq)
            cal_seqs = seqs[: int(np.ceil(g.CAL_FRAC * len(seqs)))]
            xy_all = g.enu(pos, origin)
            pool = np.isin(seq, cal_seqs)  # full-data calibration pool for the ceiling
            xy = xy_all[take]
            cal = np.isin(seq[take], cal_seqs)
            meas = power[take].argmax(1)
            # measured nearest-neighbour ceiling for test samples
            pxy, pbest = xy_all[pool], power[pool].argmax(1)
            dist = np.full(len(take), np.inf)
            nn_best = np.full(len(take), -100)
            for k in np.flatnonzero(~cal):
                dd = np.linalg.norm(pxy - xy[k], axis=1)
                j = dd.argmin()
                dist[k], nn_best[k] = dd[j], pbest[j]
            data[i] = dict(power=power[take], seq=seq[take], cal=cal, xy=xy, meas=meas, site=name,
                           eligible=(~cal) & (dist <= NN_MAX_M), nn_best=nn_best, nn_dist=dist)
            idx[i] = slice(len(rx), len(rx) + len(take))
            rx.append(xy)
        rx = np.concatenate(rx)
        scene_xml, info[name] = g.build_scene(name, origin, rx)
        scene_dirs[name] = scene_xml.parent
        for h in g.HEIGHTS:
            ts = time.time()
            p = g.trace(scene_xml, rx, h)
            blocked = los_blocked(scene_dirs[name], rx, h)
            for i, sl in idx.items():
                traced[i, h] = {k: v[sl] for k, v in p.items()}
                traced[i, h]["los_blocked"] = blocked[sl]
            print(f"{name} h={h} traced {len(rx)} rx in {time.time() - ts:.0f} s; "
                  f"no path {(p['valid'].sum(1) == 0).sum()}, LoS blocked {blocked.sum()}", flush=True)
        print(name, info[name], flush=True)

    # ---- every (scenario, method, h, S): fit yaw/mirror on calibration; keep cal score and all predictions
    fits = {}
    for i, d in data.items():
        c = d["cal"]
        for h in g.HEIGHTS:
            p_all = traced[i, h]
            has = p_all["valid"].any(1)
            pc = {k: v[c] for k, v in p_all.items()}
            for S in g.SPANS:
                sc, yaw, mir = g.fit_yaw(lambda y: g.best_of(g.beams(pc, y, S), has[c]), d["meas"][c])
                sim = mapped(g.best_of(g.beams(p_all, yaw, S), has), mir)
                fits[i, "rt", h, S] = dict(cal_score=sc, yaw=yaw, mirror=mir, pred=sim)
                gsc, gyaw, gmir = g.fit_yaw(lambda y: g.geom_best(d["xy"][c], h, y, S), d["meas"][c])
                gsim = mapped(g.geom_best(d["xy"], h, gyaw, S), gmir)
                fits[i, "geo", h, S] = dict(cal_score=gsc, yaw=gyaw, mirror=gmir, pred=gsim)
        print(f"fitted scenario {i} ({time.time() - t0:.0f} s)", flush=True)

    # ---- leave-one-tower-out choice of (h, S), per method
    choice, grid_rows = {}, []
    for tower in SITES:
        others = [i for i in data if TOWER_OF[i] != tower]
        for m in ("rt", "geo"):
            cands = []
            for h in g.HEIGHTS:
                for S in g.SPANS:
                    score = np.mean([fits[i, m, h, S]["cal_score"] for i in others])
                    err = np.concatenate([np.abs(fits[i, m, h, S]["pred"][data[i]["cal"]] - data[i]["meas"][data[i]["cal"]])
                                          for i in others])
                    med = float(np.median(err))
                    cands.append((round(score, 3), -med, h, -S))
                    grid_rows.append(dict(held_out=tower, method=m, h=h, S=S, cal_score=score, cal_median_err=med))
            best = max(cands)
            choice[tower, m] = (best[2], -best[3])
    pd.DataFrame(grid_rows).to_csv(HERE / "loto_grid.csv", index=False)

    # ---- evaluate on eligible test samples
    rows, per_sample = [], []
    for i, d in data.items():
        tower = TOWER_OF[i]
        e = d["eligible"]
        ceil2 = np.abs(d["nn_best"] - d["meas"]) <= 2
        ceil1 = in_1db(d["power"], d["nn_best"])
        row = dict(scenario=i, tower=tower, n_test=int((~d["cal"]).sum()), n_eligible=int(e.sum()),
                   A_ceil=float(ceil2[e].mean()) if e.any() else np.nan,
                   P_ceil=float(ceil1[e].mean()) if e.any() else np.nan)
        for m in ("rt", "geo"):
            h, S = choice[tower, m]
            f = fits[i, m, h, S]
            ok2 = np.abs(f["pred"] - d["meas"]) <= 2
            ok1 = in_1db(d["power"], f["pred"])
            row.update({f"{m}_h": h, f"{m}_S": S, f"{m}_yaw_deg": float(np.rad2deg(f["yaw"])), f"{m}_mirror": bool(f["mirror"]),
                        f"A_{m}": float(ok2[e].mean()) if e.any() else np.nan,
                        f"P_{m}": float(ok1[e].mean()) if e.any() else np.nan,
                        f"exact_{m}": float((f["pred"] == d["meas"])[e].mean()) if e.any() else np.nan,
                        f"median_err_{m}": float(np.median(np.abs(f["pred"] - d["meas"])[e])) if e.any() else np.nan})
            d[f"ok2_{m}"], d[f"ok1_{m}"] = ok2, ok1
        hb = choice[tower, "rt"][0]
        blk = traced[i, hb]["los_blocked"]
        row["no_los_frac_test"] = float(blk[~d["cal"]].mean())
        nb = e & blk
        row["n_no_los_eligible"] = int(nb.sum())
        row["A_rt_no_los"] = float(d["ok2_rt"][nb].mean()) if nb.sum() >= 30 else np.nan
        d["ceil2"], d["ceil1"] = ceil2, ceil1
        rows.append(row)
        for k in np.flatnonzero(e):
            per_sample.append(dict(scenario=i, tower=tower, seq=int(d["seq"][k]), ceil2=ceil2[k], ceil1=ceil1[k],
                                   rt2=d["ok2_rt"][k], geo2=d["ok2_geo"][k], rt1=d["ok1_rt"][k], geo1=d["ok1_geo"][k]))
    df = pd.DataFrame(rows)
    ps = pd.DataFrame(per_sample)

    # ---- tower-level pooled ratios, counting only scenarios with >= MIN_ELIGIBLE eligible samples
    counted = set(df.scenario[df.n_eligible >= MIN_ELIGIBLE])
    ps = ps[ps.scenario.isin(counted)]
    rng = np.random.default_rng(0)
    trows = []
    for tower, q in ps.groupby("tower"):
        units = q.groupby(["scenario", "seq"]).indices
        keys = list(units)
        tr = dict(tower=tower, n=len(q), n_seq=len(keys), scenarios=",".join(map(str, sorted(q.scenario.unique()))))
        for name, num, den in [("R", "rt2", "ceil2"), ("R_geo", "geo2", "ceil2"), ("R_power", "rt1", "ceil1"),
                               ("R_power_geo", "geo1", "ceil1")]:
            tr[name] = q[num].mean() / q[den].mean()
            boots = []
            for _ in range(N_BOOT):
                pick = np.concatenate([units[keys[j]] for j in rng.integers(0, len(keys), len(keys))])
                b = q.iloc[pick]
                boots.append(b[num].mean() / max(b[den].mean(), 1e-9))
            tr[f"{name}_lo"], tr[f"{name}_hi"] = np.percentile(boots, [2.5, 97.5])
        tr["A_rt"], tr["A_geo"], tr["A_ceil"] = q.rt2.mean(), q.geo2.mean(), q.ceil2.mean()
        trows.append(tr)
    tw = pd.DataFrame(trows)

    def gate(r):
        return (len(r) == 3) and ((r >= 0.90).sum() >= 2) and ((r >= 0.80).all())

    passed, geo_passed = gate(tw.R.values), gate(tw.R_geo.values)
    df.to_csv(HERE / "results.csv.gz", index=False)
    tw.to_csv(HERE / "towers.csv", index=False)
    lines = ["Gate 0b (SIMULATED vs MEASURED, development scenarios 1, 2, 3, 4, 7). Rules: PROTOCOL.md.",
             "Leave-one-tower-out (h, S): " + json.dumps({f"{t}/{m}": v for (t, m), v in choice.items()}),
             f"Scene info: {json.dumps(info)}", "",
             "Per scenario (eligible test samples = nearest calibration sample within 1 m):",
             df.round(3).to_string(index=False), "",
             f"Per tower (pooled; scenarios counted: {sorted(counted)}), 95% bootstrap over sequences:",
             tw.round(3).to_string(index=False), "",
             f"Gate 0b (R >= 0.90 at >= 2 of 3 towers and R >= 0.80 at all 3): {'PASS' if passed else 'FAIL'}",
             f"Geometry only under the same rule: {'PASS' if geo_passed else 'FAIL'}",
             f"Runtime {time.time() - t0:.0f} s"]
    text = "\n".join(lines) + "\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
