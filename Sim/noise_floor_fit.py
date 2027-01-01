"""Fit the simulated noise floor to measured DeepSense beam-power statistics.

Measured side: development scenarios 1, 2, 3, 4, 7 only (5, 6, 8, 9 locked).
Simulated side: DeepMIMO beam powers written by deepmimo_check.py (noise-free
copies are rebuilt here by subtracting the floor stored in each npz).

Users: only those whose strongest beam is within KEEP_DB of the site's strong
coverage level (DeepSense routes are near the tower and mostly line of sight;
the DeepMIMO grid also covers deep shadow, 71 dB spread).
Floor model: a constant added to every beam power, set relative to the median
of the per-user strongest beam over the site (one number per site).
We pick the relative floor whose median peak-to-median ratio matches the
measured median, then report the other statistics as an independent check.

Run from the project root:
  Sim/.venv/bin/python Sim/noise_floor_fit.py city_0_newyork_28
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DS = ROOT / "history/Week1/data/Gathered_data_DEV"
DEV = (1, 2, 3, 4, 7)
LOCKED = (5, 6, 8, 9)
KEEP_DB = 10.0  # user selection; without it a single floor cannot match (see docs/LOG.md 2026-12-18)


def stats(P):
    """Per-sample statistics of beam powers P (samples x 64, linear)."""
    P = np.maximum(P, 1e-30)
    peak_med = 10 * np.log10(P.max(1) / np.median(P, 1))
    peak_min = 10 * np.log10(P.max(1) / P.min(1))
    within1 = (P >= P.max(1, keepdims=True) * 10 ** -0.1).sum(1)  # beams within 1 dB of best
    c = np.corrcoef(P.T)
    adj = float(np.nanmean([c[j, j + 1] for j in range(P.shape[1] - 1)]))
    return dict(peak_median_db=float(np.median(peak_med)), peak_min_db=float(np.median(peak_min)),
                beams_within_1db=float(np.median(within1)), adjacent_corr=adj)


def measured():
    out = {}
    for i in DEV:
        assert i not in LOCKED
        P = np.load(next(DS.glob(f"scenario{i}_unit1_pwr_60ghz_1-*.npy"))).astype(float)
        out[i] = stats(P)
    return out


def simulated(name, rel_db):
    rows = []
    for f in sorted((ROOT / "Sim/out/deepmimo" / name).glob("bs*_beams.npz")):
        z = np.load(f)
        clean = z["clean"].astype(float)
        mx = clean.max(1)
        # keep users with coverage like a drive route: strongest beam within KEEP_DB of the site's 95th percentile
        clean = clean[mx >= np.percentile(mx, 95) * 10 ** (-KEEP_DB / 10)]
        floor = np.median(clean.max(1)) * 10 ** (rel_db / 10)
        rows.append(stats(clean + floor))
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}


def main(name):
    meas = measured()
    print("MEASURED (DeepSense dev sites, 60 GHz)")
    for i, s in meas.items():
        print(f"  scenario {i}: peak/median {s['peak_median_db']:.1f} dB, peak/min {s['peak_min_db']:.1f} dB, "
              f"beams within 1 dB {s['beams_within_1db']:.0f}, adjacent corr {s['adjacent_corr']:.2f}")
    target = float(np.median([s["peak_median_db"] for s in meas.values()]))
    lo, hi = min(s["peak_median_db"] for s in meas.values()), max(s["peak_median_db"] for s in meas.values())
    grid = np.arange(-40.0, 0.01, 0.5)
    curve = [(r, simulated(name, r)["peak_median_db"]) for r in grid]
    best = min(curve, key=lambda t: abs(t[1] - target))[0]
    span = [r for r, v in curve if lo <= v <= hi]
    sim = simulated(name, best)
    print(f"\nSIMULATED {name}: fitted floor {best:+.1f} dB relative to median strongest beam "
          f"(range matching measured sites: {min(span):+.1f} to {max(span):+.1f} dB)")
    print(f"  peak/median {sim['peak_median_db']:.1f} dB (target {target:.1f}), peak/min {sim['peak_min_db']:.1f} dB, "
          f"beams within 1 dB {sim['beams_within_1db']:.0f}, adjacent corr {sim['adjacent_corr']:.2f}")
    res = dict(label="SIMULATED floor fit", scenario=name, keep_within_db=KEEP_DB, measured=meas, target_peak_median_db=target,
               fitted_rel_floor_db=float(best), rel_floor_range_db=[float(min(span)), float(max(span))],
               simulated_at_fit=sim, curve=[[float(r), float(v)] for r, v in curve])
    (ROOT / "Sim/out/deepmimo" / name / "noise_floor_fit.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "city_0_newyork_28")
