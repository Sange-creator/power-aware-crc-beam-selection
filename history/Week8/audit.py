"""Week 8 step 0: eligibility audit of locked scenarios. Reads ONLY sequence indices and tower
coordinates (no beam powers, no car positions). Approved under PROTOCOL.md (decision D16).
Run: python3 audit.py
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DS = HERE.parent / "Week1/data/Gathered_data_DEV"
DEV = (1, 2, 3, 4, 7)
LOCKED = (5, 6, 8, 9)
GROUPS = {"5": (5,), "6": (6,), "8/9": (8, 9)}


def meta(i):
    get = lambda k: np.load(next(DS.glob(f"scenario{i}_{k}_1-*.npy")))  # noqa: E731
    return np.unique(get("seq_index").ravel()), get("unit1_loc")[0][:2].astype(float)


def metres(a, b):
    return float(np.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * np.cos(np.deg2rad(a[0]))))


def main():
    dev_bs = {i: meta(i)[1] for i in DEV}
    lines = ["Eligibility audit (metadata only). Primary needs >= 20 sequences, secondary >= 30."]
    for name, scen in GROUPS.items():
        for i in scen:
            seqs, bs = meta(i)
            near = min((metres(bs, b), j) for j, b in dev_bs.items())
            lines.append(f"scenario {i} (group {name}): {len(seqs)} sequences; primary {'ELIGIBLE' if len(seqs) >= 20 else 'NOT eligible'}, "
                         f"secondary {'ELIGIBLE' if len(seqs) >= 30 else 'NOT eligible'}; tower {bs.round(5).tolist()}; "
                         f"nearest development tower: scenario {near[1]} at {near[0]:.0f} m -> "
                         f"{'NOT independent' if near[0] < 100 else 'independent'}")
    text = "\n".join(lines) + "\n"
    (HERE / "audit.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
