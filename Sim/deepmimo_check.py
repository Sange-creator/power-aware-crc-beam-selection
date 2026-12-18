"""SIMULATED DATA. Check one DeepMIMO scenario for our needs.

Loads a DeepMIMO v4 scenario, rasterises its buildings into a top-view map,
combines each user's paths into 64 beam powers (same codebook as pilot.py),
and prints realism statistics next to the DeepSense reference values.

Run from the project root:
  Sim/.venv/bin/python Sim/deepmimo_check.py city_0_newyork_28
Scenarios are read from data/deepmimo/deepmimo_scenarios/ (not in git).
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT / "data/deepmimo")  # DeepMIMO looks for ./deepmimo_scenarios
import deepmimo as dm  # noqa: E402
import shapely.geometry as sg  # noqa: E402

N_ANT, N_BEAMS, SPAN = 16, 64, (-60.0, 60.0)
MAP_RES = 1.0  # metres per map pixel
NOISE_REL_DB = float(os.environ.get("NOISE_REL_DB", -25.0))  # dB below median strongest beam; fit with noise_floor_fit.py


def building_map(scene, xy_min, xy_max):
    """Top-view raster: building height in metres per pixel, 0 for open ground."""
    w, h = ((xy_max - xy_min) / MAP_RES).astype(int) + 1
    grid = np.zeros((h, w), np.float32)
    xs = xy_min[0] + (np.arange(w) + 0.5) * MAP_RES
    ys = xy_min[1] + (np.arange(h) + 0.5) * MAP_RES
    gx, gy = np.meshgrid(xs, ys)
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    n = 0
    for obj in scene.objects:
        if obj.label != "buildings":
            continue
        v = np.asarray(obj.vertices)
        foot = sg.MultiPoint(v[:, :2]).convex_hull  # footprint approximated by convex hull
        if foot.area < 1:
            continue
        lo, hi = np.array(foot.bounds[:2]), np.array(foot.bounds[2:])
        box = np.all((pts >= lo) & (pts <= hi), axis=1)
        inside = np.zeros(len(pts), bool)
        inside[box] = [foot.contains(sg.Point(p)) for p in pts[box]]
        grid.ravel()[inside] = np.maximum(grid.ravel()[inside], float(v[:, 2].max()))
        n += 1
    return grid, n


def beams(d, yaw):
    """64 beam powers per user from DeepMIMO paths (power dBW, phase deg, AoD deg)."""
    p, ph = d["power"], d["phase"]
    az, el = np.deg2rad(d["aod_az"]), np.deg2rad(d["aod_el"])  # el is zenith angle
    valid = ~np.isnan(p)
    amp = np.where(valid, np.sqrt(10 ** (np.nan_to_num(p, nan=-300) / 10)), 0) * np.exp(1j * np.deg2rad(np.nan_to_num(ph)))
    rel = (np.nan_to_num(az) - yaw + np.pi) % (2 * np.pi) - np.pi
    amp = np.where(np.abs(rel) <= np.pi / 2, amp, 0)  # behind the array
    u = np.sin(rel) * np.sin(np.nan_to_num(el))       # users x paths
    n = np.arange(N_ANT)
    b = np.deg2rad(np.linspace(*SPAN, N_BEAMS))
    # gain of beam k for path with direction u: sum_n exp(j*pi*n*(sin b_k - u)) / sqrt(N)
    G = np.zeros((p.shape[0], N_BEAMS), complex)
    for k in range(N_BEAMS):
        arr = np.exp(1j * np.pi * n[None, None, :] * (np.sin(b[k]) - u[:, :, None])).sum(-1) / np.sqrt(N_ANT)
        G[:, k] = (amp * arr).sum(1)
    return np.abs(G) ** 2, valid.any(1)


def main(name):
    macro = dm.load(name)
    out = ROOT / "Sim/out/deepmimo" / name
    out.mkdir(parents=True, exist_ok=True)
    first = macro[0]
    rx = np.asarray(first["rx_pos"])
    xy_min, xy_max = rx[:, :2].min(0), rx[:, :2].max(0)
    grid, n_build = building_map(first.scene, xy_min, xy_max)
    np.save(out / "building_height_map.npy", grid)
    print(f"{name}: frequency {first['rt_params']['frequency'] / 1e9:.0f} GHz, "
          f"{len(macro)} base stations, {len(rx)} user points, {n_build} buildings, "
          f"map {grid.shape[1]}x{grid.shape[0]} px at {MAP_RES} m, {(grid > 0).mean():.0%} built up")

    stats = []
    for i, d in enumerate(macro):
        tx = np.asarray(d["tx_pos"])[0]
        active = ~np.isnan(d["power"]).all(1)
        centre = np.asarray(d["rx_pos"])[active, :2].mean(0)
        yaw = float(np.arctan2(*(centre - tx[:2])[::-1]))  # face the centre of served users
        P, has = beams(d, yaw)
        P = P[has]
        los = np.asarray(d["los"])[has]
        rel = np.rad2deg((np.arctan2(*(np.asarray(d["rx_pos"])[has, :2] - tx[:2]).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi)
        inside = np.abs(rel) <= 60
        floor = np.median(P.max(1)) * 10 ** (NOISE_REL_DB / 10)
        Pn = P[inside] + floor
        c = np.corrcoef(Pn.T)
        row = dict(bs=i, tx_height_m=float(tx[2]), users_with_paths=int(has.sum()),
                   inside_codebook=float(inside.mean()), los_share=float((los[inside] == 1).mean()),
                   adjacent_corr=float(np.nanmean([c[j, j + 1] for j in range(N_BEAMS - 1)])),
                   peak_over_median_db=float(np.median(10 * np.log10(Pn.max(1) / np.median(Pn, 1)))))
        stats.append(row)
        print("  BS{bs}: tx height {tx_height_m:.1f} m, users with paths {users_with_paths}, inside ±60° {inside_codebook:.0%}, "
              "LoS {los_share:.0%}, adjacent-beam corr {adjacent_corr:.2f}, peak/median {peak_over_median_db:.1f} dB".format(**row))
        np.savez_compressed(out / f"bs{i}_beams.npz", power=Pn.astype(np.float32),
                            clean=P[inside].astype(np.float32), floor=np.float32(floor),
                            rx_pos=np.asarray(d["rx_pos"])[has][inside], los=los[inside], yaw=yaw, tx=tx)
    meta = dict(label="SIMULATED, not measured", source="DeepMIMO v4", scenario=name,
                frequency_hz=float(first["rt_params"]["frequency"]), raytracer="Remcom Wireless InSite 3.3",
                codebook=f"{N_ANT}-element ULA, {N_BEAMS} beams over {SPAN} deg", noise_floor_rel_db=NOISE_REL_DB,
                map_resolution_m=MAP_RES, footprint="convex hull of building vertices", stats=stats)
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print("reference DeepSense: adjacent-beam corr 0.92-0.94, peak/median 2-8 dB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "city_0_newyork_28")
