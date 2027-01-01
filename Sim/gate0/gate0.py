"""Gate 0: Sionna twins of DeepSense development sites vs measured beams.

SIMULATED side compared with MEASURED side. Rules in PROTOCOL.md (written before results).
Run from the project root: Sim/.venv/bin/python Sim/gate0/gate0.py
OSM data (c) OpenStreetMap contributors, ODbL. Snapshots in Sim/osm/.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import shapely.geometry as sg
import trimesh

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DS = ROOT / "history/Week1/data/Gathered_data_DEV"
OUT = ROOT / "Sim/out/gate0"
LOCKED = (5, 6, 8, 9)
SITES = {"tempe_bs12": (1, 2), "tempe_bs34": (3, 4), "chandler_bs7": (7,)}
FIT_SCENARIO, TEST_SCENARIOS = 1, (2, 3, 4, 7)
HEIGHTS = (2.0, 4.0, 6.0, 8.0)
SPANS = (40.0, 45.0, 50.0, 55.0, 60.0)
N_ANT, N_BEAMS, RX_H, MAX_RX, CAL_FRAC = 16, 64, 1.5, 400, 0.3
FLOORS_DB = (0.0, -1.0, -6.0)  # range from Sim/noise_floor_fit.py
LEVEL_M, DEFAULT_H = 3.0, 9.0


def load(i):
    assert i not in LOCKED, "locked test scenario"
    get = lambda k: np.load(next(DS.glob(f"scenario{i}_{k}_1-*.npy")))  # noqa: E731
    pos = get("unit2_loc_cal" if i in (3, 4) else "unit2_loc")[:, :2]
    return get("unit1_pwr_60ghz").astype(float), get("seq_index").ravel(), pos, get("unit1_loc")[0][:2]


def enu(latlon, origin):
    lat0, lon0 = origin
    return np.column_stack([(latlon[:, 1] - lon0) * 111320 * np.cos(np.deg2rad(lat0)), (latlon[:, 0] - lat0) * 111320])


def build_scene(name, origin, rx_xy):
    data = json.load(open(ROOT / f"Sim/osm/{name}.json"))
    nodes = {e["id"]: (e["lat"], e["lon"]) for e in data["elements"] if e["type"] == "node"}
    meshes, info = [], {"height": 0, "levels": 0, "default": 0, "skipped": 0, "contains_tower": 0}
    rx_inside = np.zeros(len(rx_xy), bool)
    for w in (e for e in data["elements"] if e["type"] == "way" and "building" in e.get("tags", {})):
        ll = np.array([nodes[n] for n in w["nodes"] if n in nodes])
        if len(ll) < 4:
            info["skipped"] += 1
            continue
        poly = sg.Polygon(enu(ll, origin)).buffer(0)
        if poly.is_empty or poly.area < 4 or poly.geom_type != "Polygon":
            info["skipped"] += 1
            continue
        if poly.contains(sg.Point(0, 0)):
            info["contains_tower"] += 1
            continue
        tags = w["tags"]
        try:
            h, kind = float(str(tags["height"]).split()[0]), "height"
        except (KeyError, ValueError):
            try:
                h, kind = float(tags["building:levels"]) * LEVEL_M, "levels"
            except (KeyError, ValueError):
                h, kind = DEFAULT_H, "default"
        info[kind] += 1
        rx_inside |= np.array([poly.contains(sg.Point(p)) for p in rx_xy])
        meshes.append(trimesh.creation.extrude_polygon(poly, h))
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    trimesh.util.concatenate(meshes).export(d / "buildings.ply")
    s = 1000
    trimesh.Trimesh(vertices=[[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], faces=[[0, 1, 2], [0, 2, 3]]).export(d / "ground.ply")
    shapes = "".join(f"""
  <shape type="ply" id="mesh-{m}"><string name="filename" value="{m}.ply"/>
    <boolean name="face_normals" value="true"/><ref id="concrete" name="bsdf"/></shape>""" for m in ("buildings", "ground"))
    (d / "scene.xml").write_text(f"""<scene version="2.1.0">
  <bsdf type="itu-radio-material" id="concrete"><string name="type" value="concrete"/>
    <float name="thickness" value="0.2"/></bsdf>{shapes}
</scene>
""")
    info["rx_inside_building"] = int(rx_inside.sum())
    info["osm_snapshot"] = data["osm3s"]["timestamp_osm_base"]
    return d / "scene.xml", info


def trace(scene_xml, rx_xy, h):
    import sionna.rt as rt
    scene = rt.load_scene(str(scene_xml))
    scene.frequency = 60e9
    scene.tx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.rx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.add(rt.Transmitter("tx", position=[0.0, 0.0, h]))
    for i, (x, y) in enumerate(rx_xy):
        scene.add(rt.Receiver(f"rx{i}", position=[float(x), float(y), RX_H]))
    paths = rt.PathSolver()(scene, max_depth=3, los=True, specular_reflection=True,
                            diffuse_reflection=False, refraction=False)
    re, im = paths.a
    a = (np.array(re) + 1j * np.array(im))[:, 0, 0, 0, :]
    valid = np.array(paths.valid)[:, 0, :].astype(bool)
    return dict(a=np.where(valid, a, 0), phi=np.array(paths.phi_t)[:, 0, :], theta=np.array(paths.theta_t)[:, 0, :],
                valid=valid)


def beams(p, yaw, span):
    """Beam powers (samples x 64) for array facing yaw (rad) with beams over +-span deg."""
    rel = (p["phi"] - yaw + np.pi) % (2 * np.pi) - np.pi
    amp = np.where(np.abs(rel) <= np.pi / 2, p["a"], 0)
    u = np.sin(rel) * np.sin(p["theta"])
    sb = np.sin(np.deg2rad(np.linspace(-span, span, N_BEAMS)))
    n = np.arange(N_ANT)
    # array factor for each (sample, path, beam)
    af = np.exp(1j * np.pi * n[None, None, None, :] * (sb[None, None, :, None] - u[..., None, None])).sum(-1) / np.sqrt(N_ANT)
    return np.abs((amp[..., None] * af).sum(1)) ** 2


def geom_best(rx_xy, h, yaw, span):
    rel = (np.arctan2(rx_xy[:, 1], rx_xy[:, 0]) - yaw + np.pi) % (2 * np.pi) - np.pi
    theta = np.arctan2(np.linalg.norm(rx_xy, axis=1), h - RX_H) if h != RX_H else np.full(len(rx_xy), np.pi / 2)
    u = np.sin(rel) * np.sin(theta)
    sb = np.sin(np.deg2rad(np.linspace(-span, span, N_BEAMS)))
    best = np.abs(sb[None] - u[:, None]).argmin(1)
    return np.where(np.abs(rel) <= np.pi / 2, best, -100)


def best_of(P, has_path):
    return np.where(has_path & (P.max(1) > 0), P.argmax(1), -100)


def within2(sim, meas, mirror):
    s = np.where(sim < 0, -100, (N_BEAMS - 1 - sim) if mirror else sim)
    return np.abs(s - meas) <= 2, s


def fit_yaw(best_fn, meas, coarse=5, fine=1):
    """best_fn(yaw) -> simulated best beam; returns (score, yaw, mirror) maximising agreement."""
    def score(y):
        b = best_fn(y)
        return max((within2(b, meas, m)[0].mean(), m) for m in (False, True))
    grid = [(score(np.deg2rad(d)), d) for d in range(0, 360, coarse)]
    (_, _), d0 = max(grid, key=lambda t: t[0][0])
    fine_grid = [(score(np.deg2rad(d)), d) for d in np.arange(d0 - coarse, d0 + coarse + fine, fine)]
    (sc, mir), d = max(fine_grid, key=lambda t: t[0][0])
    return sc, np.deg2rad(d), mir


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    data, traced, info = {}, {}, {}
    for name, scen in SITES.items():
        rx, idx = [], {}
        origin = None
        for i in scen:
            power, seq, pos, bs = load(i)
            origin = bs if origin is None else origin
            take = np.unique(np.linspace(0, len(power) - 1, min(MAX_RX, len(power))).astype(int))
            seqs = np.unique(seq)
            cal_seqs = seqs[: int(np.ceil(CAL_FRAC * len(seqs)))]
            xy = enu(pos[take], origin)
            data[i] = dict(power=power[take], cal=np.isin(seq[take], cal_seqs), xy=xy,
                           meas=power[take].argmax(1), site=name)
            idx[i] = slice(len(rx), len(rx) + len(take))
            rx.append(xy)
        rx = np.concatenate(rx)
        scene_xml, info[name] = build_scene(name, origin, rx)
        for h in HEIGHTS:
            ts = time.time()
            p = trace(scene_xml, rx, h)
            for i, sl in idx.items():
                traced[i, h] = {k: v[sl] for k, v in p.items()}
            print(f"{name} h={h} traced {len(rx)} rx in {time.time() - ts:.0f} s; "
                  f"no path {(p['valid'].sum(1) == 0).sum()}", flush=True)
        print(name, info[name], flush=True)

    # ---- shared fit on scenario 1 calibration sequences only
    d1 = data[FIT_SCENARIO]
    fits = []
    for h in HEIGHTS:
        p = {k: v[d1["cal"]] for k, v in traced[1, h].items()}
        has = p["valid"].any(1)
        for S in SPANS:
            sc, yaw, mir = fit_yaw(lambda y: best_of(beams(p, y, S), has), d1["meas"][d1["cal"]])
            gsc, gyaw, gmir = fit_yaw(lambda y: geom_best(d1["xy"][d1["cal"]], h, y, S), d1["meas"][d1["cal"]])
            fits.append(dict(h=h, S=S, rt_cal=sc, geom_cal=gsc))
            print(f"fit h={h} S={S}: ray-traced {sc:.3f}, geometry {gsc:.3f}", flush=True)
    fits = pd.DataFrame(fits)
    h_rt, S_rt = fits.loc[fits.rt_cal.idxmax(), ["h", "S"]]
    h_g, S_g = fits.loc[fits.geom_cal.idxmax(), ["h", "S"]]

    # ---- per scenario: yaw and mirror on calibration sequences, evaluate on test
    rows = []
    for i, d in data.items():
        p_all = traced[i, h_rt]
        has = p_all["valid"].any(1)
        c, t = d["cal"], ~d["cal"]
        pc = {k: v[c] for k, v in p_all.items()}
        _, yaw, mir = fit_yaw(lambda y: best_of(beams(pc, y, S_rt), has[c]), d["meas"][c])
        P = beams(p_all, yaw, S_rt)
        ok, sim = within2(best_of(P, has), d["meas"], mir)
        _, gyaw, gmir = fit_yaw(lambda y: geom_best(d["xy"][c], h_g, y, S_g), d["meas"][c])
        gok, gsim = within2(geom_best(d["xy"], h_g, gyaw, S_g), d["meas"], gmir)
        Pm = P[:, ::-1] if mir else P
        meas_db = 10 * np.log10(d["power"])
        row = dict(scenario=i, site=d["site"], role="fit" if i == FIT_SCENARIO else "test", n_test=int(t.sum()),
                   h=h_rt, S=S_rt, yaw_deg=float(np.rad2deg(yaw)), mirror=bool(mir),
                   within2=float(ok[t].mean()), exact=float((sim[t] == d["meas"][t]).mean()),
                   median_abs_err=float(np.median(np.abs(sim[t] - d["meas"][t]))),
                   no_path=float((~has[t]).mean()),
                   sim_best_in_measured_1db=float(np.mean([d["power"][k, sim[k]] >= d["power"][k].max() * 10 ** -0.1
                                                           if sim[k] >= 0 else False for k in np.flatnonzero(t)])),
                   geom_within2=float(gok[t].mean()), geom_yaw_deg=float(np.rad2deg(gyaw)))
        for f in FLOORS_DB:
            q = Pm + np.median(Pm.max(1)[Pm.max(1) > 0]) * 10 ** (f / 10)
            sdb = 10 * np.log10(q)
            r = [np.corrcoef(sdb[k], meas_db[k])[0, 1] for k in np.flatnonzero(t)]
            row[f"profile_corr_floor{f:+.0f}"] = float(np.nanmedian(r))
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "results.csv.gz", index=False)
    fits.to_csv(HERE / "shared_fit.csv", index=False)

    test = df[df.scenario.isin(TEST_SCENARIOS)]
    n_pass = int((test.within2 >= 0.60).sum())
    lines = [f"Shared fit on scenario 1 (calibration sequences): ray-traced h={h_rt} m, S=±{S_rt}°; "
             f"geometry h={h_g} m, S=±{S_g}°",
             f"Scene info: {json.dumps(info)}", "",
             df.round(3).to_string(index=False), "",
             f"Gate 0 (within ±2 beams >= 0.60 on >= 3 of scenarios 2, 3, 4, 7): {n_pass}/4 -> "
             f"{'PASS' if n_pass >= 3 else 'FAIL'}",
             f"Ray tracing vs geometry (test, within ±2): {test.within2.mean():.3f} vs {test.geom_within2.mean():.3f}",
             f"Runtime {time.time() - t0:.0f} s"]
    text = "\n".join(lines) + "\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
