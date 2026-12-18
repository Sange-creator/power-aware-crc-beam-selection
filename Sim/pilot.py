"""SIMULATED DATA, NOT MEASURED.

Pilot: one hypothetical tower on Durbar Marg, Kathmandu. OpenStreetMap buildings
are extruded into a 3D scene, Sionna RT traces paths to positions along the road,
and paths are combined into 64 beam powers (same shape as the DeepSense data).

Run from Sim/: .venv/bin/python pilot.py
OSM data (c) OpenStreetMap contributors, ODbL. Snapshot: osm/kathmandu_durbar_marg.json.
"""
import json
from pathlib import Path

import numpy as np
import shapely.geometry as sg
import trimesh

HERE = Path(__file__).resolve().parent
OSM = HERE / "osm/kathmandu_durbar_marg.json"
OUT = HERE / "out"
SCENE = OUT / "scene"
ROAD = "दरबार मार्ग"  # Durbar Marg

# ---- assumptions, all saved to the metadata file ----
CFG = dict(
    label="SIMULATED, not measured",
    frequency_hz=60e9,
    material="concrete (ITU), buildings and ground",
    default_height_m=9.0,            # 3 floors when OSM has no height or levels
    metres_per_level=3.0,
    tx_height_m=10.0,
    tx_offset_from_road_m=12.0,      # hypothetical tower beside the road
    rx_height_m=1.5,
    n_positions=20,
    route_length_m=160.0,
    n_antennas=16,                   # uniform linear array, half-wavelength spacing
    n_beams=64,
    beam_range_deg=[-60.0, 60.0],    # assumed codebook span
    max_depth=2,                     # line of sight plus up to 2 specular reflections
    noise_floor_rel_db=-25.0,        # added floor, relative to median peak power (assumed)
)


def local_xy(lat, lon, lat0, lon0):
    return np.column_stack([(lon - lon0) * 111320 * np.cos(np.deg2rad(lat0)), (lat - lat0) * 111320])


def build_scene():
    data = json.load(open(OSM))
    nodes = {e["id"]: (e["lat"], e["lon"]) for e in data["elements"] if e["type"] == "node"}
    ways = [e for e in data["elements"] if e["type"] == "way"]
    lat0, lon0 = np.mean([v[0] for v in nodes.values()]), np.mean([v[1] for v in nodes.values()])

    def coords(w):
        ll = np.array([nodes[n] for n in w["nodes"] if n in nodes])
        return local_xy(ll[:, 0], ll[:, 1], lat0, lon0)

    meshes, source = [], {"height": 0, "levels": 0, "default": 0, "skipped": 0}
    for w in ways:
        tags = w.get("tags", {})
        if "building" not in tags:
            continue
        xy = coords(w)
        if len(xy) < 4:
            source["skipped"] += 1
            continue
        poly = sg.Polygon(xy).buffer(0)
        if poly.is_empty or poly.area < 4 or poly.geom_type != "Polygon":
            source["skipped"] += 1
            continue
        height = None
        try:
            height, kind = float(str(tags["height"]).split()[0]), "height"
        except (KeyError, ValueError):
            try:
                height, kind = float(tags["building:levels"]) * CFG["metres_per_level"], "levels"
            except (KeyError, ValueError):
                height, kind = CFG["default_height_m"], "default"
        source[kind] += 1
        meshes.append(trimesh.creation.extrude_polygon(poly, height))

    road = [coords(w) for w in ways if w.get("tags", {}).get("name") == ROAD]
    SCENE.mkdir(parents=True, exist_ok=True)
    trimesh.util.concatenate(meshes).export(SCENE / "buildings.ply")
    span = 2000
    ground = trimesh.Trimesh(vertices=[[-span, -span, 0], [span, -span, 0], [span, span, 0], [-span, span, 0]],
                             faces=[[0, 1, 2], [0, 2, 3]])
    ground.export(SCENE / "ground.ply")
    (SCENE / "scene.xml").write_text(f"""<scene version="2.1.0">
  <bsdf type="itu-radio-material" id="concrete">
    <string name="type" value="concrete"/>
    <float name="thickness" value="0.2"/>
  </bsdf>
  <shape type="ply" id="mesh-buildings">
    <string name="filename" value="buildings.ply"/>
    <boolean name="face_normals" value="true"/>
    <ref id="concrete" name="bsdf"/>
  </shape>
  <shape type="ply" id="mesh-ground">
    <string name="filename" value="ground.ply"/>
    <boolean name="face_normals" value="true"/>
    <ref id="concrete" name="bsdf"/>
  </shape>
</scene>
""")
    return road, source, (lat0, lon0), [sg.Polygon(m.vertices[:, :2]).convex_hull for m in meshes]


def pick_route(road):
    """Longest connected piece of the road, resampled every metre."""
    line = max((sg.LineString(r) for r in road if len(r) > 1), key=lambda l: l.length)
    pts = np.array([line.interpolate(d).coords[0] for d in np.arange(0, line.length, 1.0)])
    return pts


def beam_powers(a, phi, theta, valid, yaw):
    """Coherent sum of paths through each beam of a horizontal ULA facing `yaw`."""
    n = np.arange(CFG["n_antennas"])[:, None]
    beams = np.deg2rad(np.linspace(*CFG["beam_range_deg"], CFG["n_beams"]))
    W = np.exp(-1j * np.pi * n * np.sin(beams)) / np.sqrt(CFG["n_antennas"])
    P = np.zeros((a.shape[0], CFG["n_beams"]))
    for k in range(a.shape[0]):
        g = np.zeros(CFG["n_beams"], complex)
        for p in np.flatnonzero(valid[k]):
            rel = (phi[k, p] - yaw + np.pi) % (2 * np.pi) - np.pi
            if abs(rel) > np.pi / 2:
                continue  # behind the array
            steer = np.exp(-1j * np.pi * n[:, 0] * np.sin(rel) * np.sin(theta[k, p]))
            g += a[k, p] * (W.conj().T @ steer)
        P[k] = np.abs(g) ** 2
    return P


def main():
    import sionna.rt as rt

    road, source, origin, footprints = build_scene()
    route = pick_route(road)
    # Tower: beside the middle of the route, facing the road broadside (as in the DeepSense setups),
    # so passing vehicles sweep across the beam range.
    mid = len(route) // 2
    direction = route[min(len(route) - 1, mid + 10)] - route[max(0, mid - 10)]
    direction /= np.linalg.norm(direction)
    normal = np.array([-direction[1], direction[0]])
    tx_xy = route[mid] + CFG["tx_offset_from_road_m"] * normal
    if any(f.contains(sg.Point(tx_xy)) for f in footprints):
        tx_xy = route[mid] - CFG["tx_offset_from_road_m"] * normal
    yaw = float(np.arctan2(*(route[mid] - tx_xy)[::-1]))
    half = min(CFG["route_length_m"] / 2, mid, len(route) - 1 - mid)
    stops = np.linspace(mid - half, mid + half, CFG["n_positions"]).astype(int)
    rx_xy = route[stops]

    scene = rt.load_scene(str(SCENE / "scene.xml"))
    scene.frequency = CFG["frequency_hz"]
    scene.tx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.rx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.add(rt.Transmitter("tx", position=[*map(float, tx_xy), CFG["tx_height_m"]]))
    for i, (x, y) in enumerate(rx_xy):
        scene.add(rt.Receiver(f"rx{i}", position=[float(x), float(y), CFG["rx_height_m"]]))
    paths = rt.PathSolver()(scene, max_depth=CFG["max_depth"], los=True, specular_reflection=True,
                            diffuse_reflection=False, refraction=False)

    re, im = paths.a
    a = (np.array(re) + 1j * np.array(im))[:, 0, 0, 0, :]
    phi = np.array(paths.phi_t)[:, 0, :]
    theta = np.array(paths.theta_t)[:, 0, :]
    valid = np.array(paths.valid)[:, 0, :].astype(bool)
    inter = np.array(paths.interactions)[:, :, 0, :]  # depth, rx, path
    los = np.array([np.any(valid[k] & np.all(inter[:, k, :] == 0, axis=0)) for k in range(len(rx_xy))])

    P = beam_powers(a, phi, theta, valid, yaw)
    floor = np.median(P.max(1)[P.max(1) > 0]) * 10 ** (CFG["noise_floor_rel_db"] / 10)
    Pn = P + floor  # measured powers always contain a noise floor

    beam_deg = np.linspace(*CFG["beam_range_deg"], CFG["n_beams"])
    geom = np.rad2deg((np.arctan2(*(rx_xy - tx_xy).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi)
    best = beam_deg[P.argmax(1)]

    OUT.mkdir(exist_ok=True)
    header = ["x_m", "y_m", "los", "n_paths", "geom_angle_deg"] + [f"beam{b + 1}" for b in range(CFG["n_beams"])]
    table = np.column_stack([rx_xy, los, valid.sum(1), geom, Pn])
    np.savetxt(OUT / "kathmandu_pilot_SIMULATED.csv", table, delimiter=",", header=",".join(header), comments="")
    meta = dict(CFG, origin_lat_lon=origin, tower_xy_m=tx_xy.tolist(), yaw_deg=float(np.rad2deg(yaw)),
                building_height_source=source, osm_snapshot=json.load(open(OSM))["osm3s"]["timestamp_osm_base"],
                osm_attribution="(c) OpenStreetMap contributors, ODbL")
    (OUT / "kathmandu_pilot_SIMULATED_meta.json").write_text(json.dumps(meta, indent=2))

    # ---- realism checks ----
    adj = np.corrcoef(Pn.T)
    print(f"buildings: {sum(v for k, v in source.items() if k != 'skipped')}, height source {source}")
    print(f"tower at {tx_xy.round(1)} m, facing {np.rad2deg(yaw):.0f} deg; route {len(route)} m long")
    print(f"positions with no path: {(valid.sum(1) == 0).sum()} of {len(rx_xy)}; line of sight: {los.sum()}")
    print("LOS: best beam angle vs geometric angle (deg):")
    for k in np.flatnonzero(los):
        print(f"  pos {k:2d}  geom {geom[k]:6.1f}  best {best[k]:6.1f}")
    print(f"adjacent-beam correlation {np.nanmean([adj[j, j + 1] for j in range(63)]):.2f} (DeepSense 0.92-0.94)")
    ratio = 10 * np.log10(Pn.max(1) / np.median(Pn, 1))
    print(f"median peak/median {np.median(ratio):.1f} dB (DeepSense 2.1-8.3 dB)")
    for rel in (-10, -15, -20, -25, -30):
        f = np.median(P.max(1)) * 10 ** (rel / 10)
        q = P + f
        c = np.corrcoef(q.T)
        print(f"  if floor were {rel} dB: peak/median {np.median(10*np.log10(q.max(1)/np.median(q,1))):.1f} dB, "
              f"adjacent corr {np.nanmean([c[j, j + 1] for j in range(63)]):.2f}")
    print(f"best-beam changes along route: {(np.diff(P.argmax(1)) != 0).sum()} of {len(rx_xy) - 1}")


if __name__ == "__main__":
    main()
