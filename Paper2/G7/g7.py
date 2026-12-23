"""SIMULATED. Sionna against DeepMIMO, New York 28 GHz (PROTOCOL.md).
Sim/.venv/bin/python Paper2/G7/g7.py trace <A|B> <tower 0-2> [users]   writes Sim/out/g7/<part><tower>.npz"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import shapely
import trimesh

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Paper2/G1"))
import build  # noqa: E402

OUT = ROOT / "Sim/out/g7"
BEAM = np.sin(np.deg2rad(np.linspace(*build.SPAN, build.K)))
HU = 2.0


def users(d, seed):
    """DeepMIMO users in the sector, at most 8 per 10 m tile, reachable or not."""
    tx, rx = np.asarray(d["tx_pos"]).reshape(-1, 3)[0], np.asarray(d["rx_pos"])
    has = ~np.isnan(np.asarray(d["power"], float)).all(1)
    yaw = float(np.arctan2(*(rx[has, :2].mean(0) - tx[:2])[::-1]))
    rel = (np.arctan2(*(rx[:, :2] - tx[:2]).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi
    p = np.random.default_rng(seed).permutation(np.flatnonzero(np.abs(rel) <= np.pi / 3))
    tile = np.unique(np.floor(rx[:, :2] / 10).astype(int), axis=0, return_inverse=True)[1].ravel()
    p = p[np.argsort(tile[p], kind="stable")]
    st = np.flatnonzero(np.r_[True, np.diff(tile[p]) > 0])
    return tx, rx, yaw, p[np.arange(len(p)) - np.repeat(st, np.diff(np.r_[st, len(p)])) < 8]


def beams(amp, az, el, yaw):
    """Powers of 256 beams from complex path amplitudes (users x paths), angles in radians, el from the zenith."""
    a = (az - yaw + np.pi) % (2 * np.pi) - np.pi
    amp = np.where(np.abs(a) <= np.pi / 2, amp, 0)
    u = np.sin(a) * np.sin(el)
    return np.stack([np.abs((amp * build.array_gain(b - u, build.N_ANT)).sum(1)) ** 2 for b in BEAM], 1)


def outlines(d):
    """DeepMIMO's own buildings: convex outline and height, each once."""
    o = {}
    for b in d.scene.objects:
        if b.label == "buildings":
            v = np.asarray(b.vertices)
            h, z = shapely.convex_hull(shapely.multipoints(v[:, :2])), float(np.ptp(v[:, 2]))
            z = max(z, float(v[:, 2].max()))  # the flat slabs have no walls in the file, but lie 0.3 m high
            if h.area > 1:
                o[round(h.area, 1), round(h.centroid.x, 1), round(h.centroid.y, 1), round(z, 1)] = (h, z)
    low = shapely.union_all([h for h, z in o.values() if z <= .5])  # roads and pavements: one slab, or tops would overlap
    return [(h, z) for h, z in o.values() if z > .5] + [(h, .3) for h in shapely.get_parts(low)]


def scene_of(blds, d):
    import sionna.rt as rt
    d.mkdir(parents=True, exist_ok=True)
    trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, z) for p, z in blds]).export(d / "buildings.ply")
    s = 3000
    trimesh.Trimesh([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], [[0, 1, 2], [0, 2, 3]]).export(d / "ground.ply")
    shape = lambda n: f'<shape type="ply" id="mesh-{n}"><string name="filename" value="{n}.ply"/><boolean name="face_normals" value="true"/><ref id="c-{n}" name="bsdf"/></shape>'  # noqa: E731
    bsdf = lambda n: f'<bsdf type="itu-radio-material" id="c-{n}"><string name="type" value="concrete"/><float name="thickness" value="0.3"/></bsdf>'  # noqa: E731
    (d / "scene.xml").write_text('<scene version="2.1.0">' + "".join(bsdf(n) + shape(n) for n in ("buildings", "ground")) + "</scene>")
    sc = rt.load_scene(str(d / "scene.xml"))
    sc.frequency = 28e9
    sc.add(rt.RadioMaterial("wall", thickness=.3, relative_permittivity=5.31, conductivity=.08987, scattering_coefficient=.2, xpd_coefficient=.4, scattering_pattern="directive", alpha_r=4))
    sc.add(rt.RadioMaterial("terrain", thickness=.3, relative_permittivity=5.31, conductivity=.08987))
    sc.get("buildings").radio_material, sc.get("ground").radio_material = "wall", "terrain"
    sc.tx_array = sc.rx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    return sc


def paths(sc, tx, rx, **kw):
    import sionna.rt as rt
    for k in list(sc.transmitters) + list(sc.receivers):
        sc.remove(k)
    sc.add(rt.Transmitter("tx", position=[float(v) for v in tx]))
    for i, r in enumerate(rx):
        sc.add(rt.Receiver(f"r{i}", position=[float(r[0]), float(r[1]), HU]))
    p = rt.PathSolver()(sc, **({"refraction": False, "seed": 1} | kw))
    re, im = p.a
    v = np.array(p.valid).reshape(len(rx), -1).astype(bool)
    a = np.where(v, (np.array(re) + 1j * np.array(im)).reshape(len(rx), -1), 0)
    if not v.shape[1]:  # no receiver in this group has a path
        return a, a.real, a.real, v
    inter = np.array(p.interactions).reshape(-1, len(rx), v.shape[1])
    return a, np.array(p.phi_t).reshape(len(rx), -1), np.array(p.theta_t).reshape(len(rx), -1), v & (inter == 0).all(0)


def trace(sc, tx, rx, yaw, rays=100_000, step=20, log=True):
    P, S, los = np.empty((len(rx), build.K), np.float32), np.empty((len(rx), build.K), np.float32), np.zeros(len(rx), bool)
    t = time.time()
    for i in range(0, len(rx), step):
        q = slice(i, i + step)
        a, az, el, l = paths(sc, tx, rx[q], max_depth=3, los=True, specular_reflection=True, diffuse_reflection=False, diffraction=True, samples_per_src=1_000_000)
        S[q], los[q] = beams(a, az, el, yaw), l.any(1)
        b, bz, bl, _ = paths(sc, tx, rx[q], max_depth=3, los=False, specular_reflection=False, diffuse_reflection=True, samples_per_src=rays, max_num_paths_per_src=4_000_000)
        k = min(200, b.shape[1])  # strongest scattered paths per user
        j = np.argpartition(-np.abs(b), k - 1, 1)[:, :k] if k else np.zeros((len(b), 0), int)
        g = lambda x: np.take_along_axis(x, j, 1)  # noqa: E731
        P[q] = beams(np.hstack([a, g(b)]), np.hstack([az, g(bz)]), np.hstack([el, g(bl)]), yaw)
        if log and i in (0, step * 5):
            print(f"{i}: paths {a.shape[1]} + {b.shape[1]}, {time.time() - t:.1f} s", flush=True)
    return P, S, los


if __name__ == "__main__":
    part, i, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else None
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    d = dm.load("city_0_newyork_28")[i]
    tx, rx, yaw, u = users(d, i)
    if n:
        u = np.random.default_rng(0).permutation(u)[:n]
    get = lambda k: np.asarray(d[k], float)[u]  # noqa: E731
    p, ph, az, el = get("power"), *(np.deg2rad(np.nan_to_num(get(k))) for k in ("phase", "aod_az", "aod_el"))
    D = beams(np.where(np.isnan(p), 0, np.sqrt(10 ** (np.nan_to_num(p, nan=-300) / 10))) * np.exp(1j * ph), az, el, yaw)
    if part == "A":
        B = outlines(d)
    else:
        import osm
        B = osm.buildings()
        if part == "C":  # B2 in the protocol
            B += [(h, z) for h, z in outlines(d) if z <= .5]
    print(len(B), "buildings,", len(u), "users", flush=True)
    sc = scene_of(B, OUT / f"scene_{part}{i}")
    t = time.time()
    P, S, los = trace(sc, tx, rx[u], yaw)
    np.savez(OUT / f"{part}{i}{'_test' if n else ''}.npz", D=D, P=P, S=S, los=los, dlos=np.asarray(d["los"])[u] == 1, xy=(rx[u, :2] - tx[:2]) @ build.rot(yaw), world=rx[u, :2], tx=tx,
             inside=np.any([shapely.contains_xy(h, rx[u, 0], rx[u, 1]) for h, z in B if z > 3], 0))
    print("done", round(time.time() - t), "s", flush=True)
