"""EXPLORATORY diagnostics after Gate 0 failed (written after seeing the result).

Separates three causes of disagreement:
  1. per-site yaw/mirror fit (compare with an oracle yaw fitted on all samples),
  2. reflections (line-of-sight-only tracing vs up to 3 reflections),
  3. geometry/GPS (pure line-of-sight direction model).
Run from the project root: Sim/.venv/bin/python Sim/gate0/diagnose.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate0 as g  # noqa: E402


def trace_depth(scene_xml, rx, h, depth):
    import sionna.rt as rt
    scene = rt.load_scene(str(scene_xml))
    scene.frequency = 60e9
    scene.tx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.rx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    scene.add(rt.Transmitter("tx", position=[0.0, 0.0, h]))
    for i, (x, y) in enumerate(rx):
        scene.add(rt.Receiver(f"rx{i}", position=[float(x), float(y), g.RX_H]))
    p = rt.PathSolver()(scene, max_depth=depth, los=True, specular_reflection=depth > 0,
                        diffuse_reflection=False, refraction=False)
    re, im = p.a
    a = (np.array(re) + 1j * np.array(im))[:, 0, 0, 0, :]
    v = np.array(p.valid)[:, 0, :].astype(bool)
    return dict(a=np.where(v, a, 0), phi=np.array(p.phi_t)[:, 0, :], theta=np.array(p.theta_t)[:, 0, :], valid=v)


def main():
    H, S = 2.0, 50.0
    rows = []
    for name, scen in g.SITES.items():
        rx, idx, origin = [], {}, None
        dat = {}
        for i in scen:
            power, seq, pos, bs = g.load(i)
            origin = bs if origin is None else origin
            take = np.unique(np.linspace(0, len(power) - 1, min(g.MAX_RX, len(power))).astype(int))
            seqs = np.unique(seq)
            cal = np.isin(seq[take], seqs[: int(np.ceil(g.CAL_FRAC * len(seqs)))])
            xy = g.enu(pos[take], origin)
            dat[i] = dict(meas=power[take].argmax(1), cal=cal, xy=xy, power=power[take])
            idx[i] = slice(len(rx), len(rx) + len(take))
            rx.append(xy)
        rx = np.concatenate(rx)
        scene_xml = g.OUT / name / "scene.xml"
        for depth in (0, 3):
            p = trace_depth(scene_xml, rx, H, depth)
            for i, sl in idx.items():
                d = dat[i]
                q = {k: v[sl] for k, v in p.items()}
                has = q["valid"].any(1)
                t = ~d["cal"]
                n_paths = q["valid"].sum(1)
                # LoS vs reflection share of power
                for fit in ("cal", "oracle"):
                    m = d["cal"] if fit == "cal" else np.ones(len(t), bool)
                    qm = {k: v[m] for k, v in q.items()}
                    _, yaw, mir = g.fit_yaw(lambda y: g.best_of(g.beams(qm, y, S), has[m]), d["meas"][m])
                    ok, _ = g.within2(g.best_of(g.beams(q, yaw, S), has), d["meas"], mir)
                    _, gy, gm = g.fit_yaw(lambda y: g.geom_best(d["xy"][m], 8.0, y, 45.0), d["meas"][m])
                    gok, _ = g.within2(g.geom_best(d["xy"], 8.0, gy, 45.0), d["meas"], gm)
                    rows.append(dict(scenario=i, depth=depth, yaw_fit=fit, within2_test=ok[t].mean(),
                                     yaw=np.rad2deg(yaw), mirror=mir, geom_within2_test=gok[t].mean(),
                                     geom_yaw=np.rad2deg(gy), median_paths=float(np.median(n_paths))))
            print(name, "depth", depth, "done", flush=True)
    df = pd.DataFrame(rows)
    # how often the measured best beam moves along the route vs the cal/test split coverage
    text = ("EXPLORATORY (written after Gate 0 failed). h=2 m, S=±50° for ray tracing; geometry h=8 m, S=±45°.\n"
            + df.round(3).to_string(index=False) + "\n")
    (g.HERE / "diagnose.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
