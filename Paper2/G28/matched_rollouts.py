"""Matched neural and antenna-aware SIMULATED development traces, see matched/PROTOCOL.md."""
import argparse
import json
import os
import pickle
from time import perf_counter

os.environ.setdefault("OMP_NUM_THREADS", "3")
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import numpy as np
import torch

import data
import beamcount as bc
import evaluate
import kstop
from data import H
from model import DEV

OUT = H / "matched"
TMAX = 72


def inputs(city, tower, sigma):
    if city not in data.DEV_CITIES or tower not in range(3):
        raise ValueError("Only development towers are allowed")
    t = data.load(city, tower, "gps3")
    pairs = [(c, np.r_[cal, test]) for c, cal, test in data.splits(t, 280, 8, 150)]
    cx, q = [np.stack(x) for x in zip(*pairs)]
    for c, u in pairs:
        if len(np.unique(t["tile"][np.r_[c, u]])) != len(c) + len(u):
            raise ValueError("Overlapping context, calibration or test tile")
    db = t["dB"][q]
    noise = np.stack([
        np.random.default_rng([28042, data.DEV_CITIES.index(city), tower, j]).standard_normal(db[j].shape)
        for j in range(len(pairs))
    ])
    noise = (noise * sigma).astype(np.float32)
    observations = np.maximum(db + t["pk"][q, None] + noise, 0)
    full = np.take_along_axis(db, observations.argmax(-1)[..., None], axis=-1)[..., 0] >= -1
    return t, pairs, observations, dict(cx=cx, q=q, db=db, noise=noise, full=full)


def rollout(city, tower, sigma, net, tree, setting, batch):
    t, pairs, observations, out = inputs(city, tower, sigma)
    start = perf_counter()
    neural = [evaluate.play(net, t, pairs[j:j+4], batch=batch, observations=observations[j:j+4])
              for j in range(0, 8, 4)]
    net_ok, net_p, net_full = [np.concatenate(x) for x in zip(*neural)]
    mid = perf_counter()
    rival = [bc.run(setting, t, c, u, batch=batch, observations=v)
             for (c, u), v in zip(pairs, observations)]
    count_ok, _, feats, count_full = [np.stack(x) for x in zip(*rival)]
    count_p = kstop.chance(tree, feats.reshape(-1, *feats.shape[2:])).reshape(count_ok.shape)
    end = perf_counter()
    np.testing.assert_array_equal(out["full"], net_full)
    np.testing.assert_array_equal(out["full"], count_full)
    for a in (net_ok, count_ok, net_p, count_p):
        if a.shape != (*out["q"].shape, TMAX // batch) or not np.isfinite(a).all():
            raise ValueError("Incomplete or invalid policy trace")
    return dict(**out, net_ok=net_ok, net_p=net_p, count_ok=count_ok, count_p=count_p,
                net_seconds=mid-start, count_seconds=end-mid)


def policies():
    torch.set_num_threads(3)
    net = evaluate.nets("v1")
    tree = pickle.loads((H / "count_dev.pkl").read_bytes())
    setting = json.loads((H / "tuned_count.json").read_text())
    return net, tree, setting


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sigma", nargs="+", type=float, choices=[0., .5, 1.])
    parser.add_argument("--batch", type=int, default=1, choices=[1, 4])
    parser.add_argument("--replay-one", action="store_true", help="Compare first 0.5 dB cache without writing")
    args = parser.parse_args()
    sigmas = args.sigma or ([.5, 1., 0.] if args.batch == 1 else [.5])
    folder = OUT if args.batch == 1 else OUT / f"batch{args.batch}"
    folder.mkdir(exist_ok=True)
    models = policies()
    towers = data.towers(data.DEV_CITIES)
    if len(towers) != 15:
        raise ValueError("Expected all 15 development towers")
    print("Backend", DEV, flush=True)
    with torch.inference_mode():
        if args.replay_one:
            city, i = towers[0]
            replay = rollout(city, i, .5, *models, args.batch)
            with np.load(folder / f"{city}_{i}_0.5.npz") as z:
                for k, v in replay.items():
                    if not k.endswith("_seconds"):
                        np.testing.assert_array_equal(z[k], v, err_msg=k)
            print("All first tower inputs and outputs matched exactly.")
            return
        for sigma in sigmas:
            for city, i in towers:
                target = folder / f"{city}_{i}_{sigma:.1f}.npz"
                if target.exists():
                    continue
                out = rollout(city, i, sigma, *models, args.batch)
                tmp = target.with_suffix(".tmp")
                with tmp.open("wb") as f:
                    np.savez(f, **out)
                tmp.rename(target)
                print(target.name, f"net {out['net_seconds']:.2f}s tree {out['count_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    main()
