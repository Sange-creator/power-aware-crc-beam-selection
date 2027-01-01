"""E3 rebuild of the DeepMIMO beam arrays. SIMULATED DATA (DeepMIMO v4, Remcom, 28 GHz). Nothing MEASURED here.

Binding protocol: BM/E3/PROTOCOL.md (commit c53dc3d), section 1, fixes F1-F4 (Paper2/AUDIT/simulation.md SIM-1..4).
This script implements F1 (codebook) and F2 (yaw), and stores what F3/F4 need (clean powers, median clean peak,
the per-tower primary floor offset drawn from U[-6, 0] dB with seed 31). Floors and coverage cuts are applied in e3.py.

  F1: 64 beams of a 16-element half-wavelength ULA, directions uniform in sin(theta) over +-60 deg, gain
      headroom.array_gain(b64 - u, 16); power = SUM over paths of |path gain x array gain|^2 (power sum).
  F2: boresight = the one of 6 candidate bearings (0, 60, ..., 300 deg) maximising the total path power of users
      within +-60 deg of it; users kept within +-60 deg; paths with |rel| > 90 deg zeroed.

Only the 17 train/validation cities already on disk are opened. A guard raises for city_16, city_17, city_19,
boston5g and any other name. No DeepSense data is touched. One tower is processed at a time.

Run:  Sim/.venv/bin/python BM/E3/e3_build.py
Out:  Sim/out/deepmimo/<city>/e3_bs<i>.npz (regenerable), BM/E3/build_towers.csv, BM/E3/build.log
"""
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "Paper2/G0"))
from headroom import array_gain  # noqa: E402

CITIES = ("city_0_newyork_28", "city_1_losangeles_28", "city_2_chicago_28", "city_3_houston_28",
          "city_4_phoenix_28", "city_5_philadelphia_28", "city_6_miami_28", "city_7_sandiego_28",
          "city_8_dallas_28", "city_9_sanfrancisco_28", "city_10_austin_28", "city_11_santaclara_28",
          "city_12_fortworth_28", "city_13_columbus_28", "city_14_charlotte_28", "city_15_indianapolis_28",
          "city_18_denver_28")
FORBIDDEN = ("city_16", "city_17", "city_19", "boston")
N_BEAM, N_ANT, SPAN = 64, 16, (-60.0, 60.0)
YAW_CANDS = np.deg2rad(np.arange(0, 360, 60))
HALF_USER = np.deg2rad(60)
FLOOR_SEED, FLOOR_RANGE = 31, (-6.0, 0.0)
OUT = ROOT / "Sim/out/deepmimo"


def guard_city(city):
    low = str(city).lower()
    if any(f in low for f in FORBIDDEN) or city not in CITIES:
        raise RuntimeError(f"E3 guard: {city} is a locked test city or not one of the 17 train/val cities")
    return city


def primary_floor_offsets():
    """f_t ~ U[-6, 0] dB, one per tower, seed 31, towers in CITIES order x bs 0..2 (fixed per tower)."""
    return np.random.default_rng(FLOOR_SEED).uniform(*FLOOR_RANGE, size=len(CITIES) * 3)


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def tower_arrays(d):
    tx = np.asarray(d["tx_pos"])[0]
    p = np.asarray(d["power"], float)
    has = ~np.isnan(p).all(1)
    rx = np.asarray(d["rx_pos"])
    bearing = np.arctan2(rx[:, 1] - tx[1], rx[:, 0] - tx[0])
    plin = np.where(np.isnan(p), 0.0, 10 ** (np.nan_to_num(p, nan=-300) / 10))  # linear path power
    az = np.deg2rad(np.nan_to_num(np.asarray(d["aod_az"], float)))
    el = np.deg2rad(np.nan_to_num(np.asarray(d["aod_el"], float)))
    return tx, rx, has, bearing, plin, az, el


def choose_yaw(has, bearing, plin):
    """F2: candidate maximising total path power of users within +-60 deg (users with a path)."""
    tot = np.array([plin[has & (np.abs(wrap(bearing - c)) <= HALF_USER)].sum() for c in YAW_CANDS])
    return float(YAW_CANDS[int(np.argmax(tot))]), tot


def behind_stats(keep, plin, az, yaw):
    """Share of the kept users' path power leaving from behind the array (|rel| > 90 deg), and share of kept
    users whose strongest path is behind."""
    pk, rel = plin[keep], np.abs(wrap(az[keep] - yaw))
    behind = rel > np.pi / 2
    pshare = float((pk * behind).sum() / max(pk.sum(), 1e-300))
    strongest = pk.argmax(1)
    ushare = float(behind[np.arange(len(pk)), strongest].mean()) if len(pk) else np.nan
    return pshare, ushare


def beams_16(plin, az, el, yaw):
    """F1: power-sum 64-beam profile from a 16-element ULA; behind-array paths zeroed."""
    rel = wrap(az - yaw)
    w = np.where(np.abs(rel) <= np.pi / 2, plin, 0.0)
    u = np.sin(rel) * np.sin(el)
    b = np.sin(np.deg2rad(np.linspace(*SPAN, N_BEAM)))
    P = np.empty((len(plin), N_BEAM), np.float64)
    for k in range(N_BEAM):
        P[:, k] = (w * np.abs(array_gain(b[k] - u, N_ANT)) ** 2).sum(1)
    return P


def self_check():
    for c in FORBIDDEN + ("city_16_x_28", "boston5g", "city_17_seattle_28", "city_19_oklahoma_28", "foo"):
        try:
            guard_city(c)
        except RuntimeError:
            continue
        raise RuntimeError("guard failed")
    for c in CITIES:
        guard_city(c)
    # single path on a beam direction peaks at that beam, gain N
    b = np.sin(np.deg2rad(np.linspace(*SPAN, N_BEAM)))
    for k in (0, 17, 40, 63):
        el = np.full((1, 1), np.pi / 2)
        az = np.full((1, 1), np.arcsin(b[k]))
        P = beams_16(np.ones((1, 1)), az, el, 0.0)
        assert P.argmax() == k and abs(P.max() - N_ANT) < 1e-9, (k, P.max())
    # behind path zeroed; power sum of two paths = sum of single-path profiles
    P = beams_16(np.ones((1, 1)), np.full((1, 1), np.pi), np.full((1, 1), np.pi / 2), 0.0)
    assert P.max() == 0
    az2 = np.array([[0.1, -0.4]])
    el2 = np.full((1, 2), 1.2)
    P2 = beams_16(np.array([[1.0, 0.5]]), az2, el2, 0.0)
    Pa = beams_16(np.array([[1.0]]), az2[:, :1], el2[:, :1], 0.0) + beams_16(np.array([[0.5]]), az2[:, 1:],
                                                                              el2[:, 1:], 0.0)
    assert np.allclose(P2, Pa)
    # yaw: all power to the east-north-east -> 60 deg candidate
    bearing = np.deg2rad(np.array([55.0, 65.0, 200.0]))
    plin = np.array([[1.0], [1.0], [0.1]])
    assert abs(choose_yaw(np.ones(3, bool), bearing, plin)[0] - np.deg2rad(60)) < 1e-12
    f = primary_floor_offsets()
    assert len(f) == 51 and f.min() >= -6 and f.max() <= 0


def main():
    t0 = time.time()
    self_check()
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    import pandas as pd
    fo = primary_floor_offsets()
    rows, lines = [], []

    def log(s):
        line = f"[{time.time() - t0:6.0f} s] {s}"
        print(line, flush=True)
        lines.append(line)

    log("self-checks passed (guard raises for 16/17/19/boston/other; single-path peak = N at its beam; behind "
        "path zeroed; power sum additive; yaw rule; 51 floor offsets in [-6, 0])")
    for ci, city in enumerate(CITIES):
        macro = dm.load(guard_city(city))
        for i, d in enumerate(macro):
            ti = ci * 3 + i
            tx, rx, has, bearing, plin, az, el = tower_arrays(d)
            # before: G1/G0 rule (centroid of users with a path)
            yaw_old = float(np.arctan2(*(rx[has, :2].mean(0) - tx[:2])[::-1]))
            keep_old = has & (np.abs(wrap(bearing - yaw_old)) <= HALF_USER)
            ps_old, us_old = behind_stats(keep_old, plin, az, yaw_old)
            # after: F2
            yaw, tot = choose_yaw(has, bearing, plin)
            keep = has & (np.abs(wrap(bearing - yaw)) <= HALF_USER)
            ps_new, us_new = behind_stats(keep, plin, az, yaw)
            P = beams_16(plin[keep], az[keep], el[keep], yaw)
            peak = P.max(1)
            med_peak = float(np.median(peak))
            c, s = np.cos(yaw), np.sin(yaw)
            xy = (rx[keep, :2] - tx[:2]) @ np.array([[c, -s], [s, c]])  # world offset -> array frame
            los = np.asarray(d["los"])[keep]
            np.savez_compressed(OUT / city / f"e3_bs{i}.npz", power=P.astype(np.float32), xy=xy.astype(np.float32),
                                los=los, med_peak=med_peak, f_primary=float(fo[ti]), yaw=yaw, yaw_old=yaw_old,
                                label="SIMULATED E3 F1+F2 clean powers")
            fl = med_peak * 10 ** (fo[ti] / 10)
            rows.append(dict(city=city, bs=i, tower=ti, users_file=len(rx), users_path=int(has.sum()),
                             kept=int(keep.sum()), kept_old=int(keep_old.sum()),
                             yaw_deg=round(np.rad2deg(yaw), 1), yaw_old_deg=round(np.rad2deg(yaw_old), 1),
                             behind_pow_old=ps_old, behind_pow_new=ps_new, behind_user_old=us_old,
                             behind_user_new=us_new, zero_front=int((peak == 0).sum()), med_peak=med_peak,
                             f_primary=float(fo[ti]), below_floor_primary=float((peak < fl).mean()),
                             los_share=float((los == 1).mean())))
            r = rows[-1]
            log(f"{city} bs{i}: kept {r['kept']} (old {r['kept_old']}), yaw {r['yaw_deg']} (old {r['yaw_old_deg']}),"
                f" behind power share {ps_old:.3f} -> {ps_new:.3f}, behind strongest {us_old:.3f} -> {us_new:.3f}, "
                f"f {fo[ti]:.2f} dB, below primary floor {r['below_floor_primary']:.3f}")
            del P, plin, az, el, d
        del macro
    pd.DataFrame(rows).to_csv(HERE / "build_towers.csv", index=False)
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    log(f"done: {len(rows)} towers; runtime {time.time() - t0:.0f} s; peak RSS {peak_rss:.2f} GB")
    (HERE / "build.log").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
