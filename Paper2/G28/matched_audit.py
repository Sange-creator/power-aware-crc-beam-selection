"""Verify matched traces and compare with historical noiseless runs; no model fitting."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np

from matched_rollouts import H, OUT, DEV, inputs, data
from train import CK
import beamcount as bc
import kstop
import sklearn
import torch

ROOT = H.parents[1]


def hash_file(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def trace_hash(trace):
    """Ignore zip metadata and timings. Preserve field names, dtype, shape and order."""
    digest = hashlib.sha256()
    for key in sorted(trace):
        if key.endswith("_seconds"):
            continue
        a = trace[key]
        digest.update(repr((key, a.dtype.str, a.shape)).encode())
        digest.update(a.tobytes())
    return digest.hexdigest()


def historical(city, tower, z):
    """Compare eight noiseless split means to the data on which G28 claims were based."""
    with np.load(H / "res_dev_v1b.npz") as old:
        tower_index = list(old["towers"]).index(f"{city}|{city}|{tower}")
        method_index = list(old["methods"]).index("v1")
        neural = old["A"][tower_index, method_index, :, :2]
    tree = np.load(H / f"res_count_{city}_25_0.0.npy")[tower, :, 2, :]
    output = {}
    for method, beta, ref in [("net", .1, neural), ("count", .05, tree)]:
        pairs = list(zip(z[method+"_ok"], z[method+"_p"], z["full"]))
        outcome = np.array([kstop.cost(ok, p, beta, full) for ok, p, full in pairs])
        delta = np.abs(outcome - ref)
        output[method] = dict(exact_splits=int((delta == 0).all(axis=1).sum()),
                              max_miss_delta=float(delta[:, 0].max()),
                              max_read_delta=float(delta[:, 1].max()))
    return output


def audit(partial=False):
    versions = dict(python=platform.python_version(), platform=platform.platform(),
                    numpy=np.__version__, torch=torch.__version__,
                    sklearn=sklearn.__version__, backend=str(DEV))
    weights = sorted(CK.glob("v1_[0-9].pt"))
    if not weights:
        raise FileNotFoundError("Cannot verify absent G28 v1 weights")
    files = weights + [H / name for name in ("count_dev.pkl", "lib_count.npz", "tuned_count.json")]
    files += [bc.cl.H / name for name in ("prior.npy", "tuned_kernel_25.json")]
    towers = data.towers(data.DEV_CITIES)
    if len(towers) != 15:
        raise RuntimeError("Incomplete development set")
    files += [data.path(city, i, "gps3") for city, i in towers]
    hashes = {str(path.relative_to(ROOT)): hash_file(path) for path in files}
    traces, regress = {}, {}
    for batch, sigma in ((1, .5), (1, 1.), (1, 0.), (4, .5)):
        folder = OUT if batch == 1 else OUT / "batch4"
        for city, i in towers:
            path = folder / f"{city}_{i}_{sigma:.1f}.npz"
            if partial and not path.exists():
                continue
            _, _, _, expected = inputs(city, i, sigma)
            with np.load(path) as z:
                for key, a in expected.items():
                    np.testing.assert_array_equal(z[key], a, err_msg=str(path)+"/"+key)
                shape = (*z["q"].shape, 72 // batch)
                for method in ("net", "count"):
                    ok, p = z[method+"_ok"], z[method+"_p"]
                    if ok.dtype != np.bool_ or ok.shape != shape or p.shape != shape:
                        raise ValueError(f"{path} invalid trajectory dimensions")
                    if not np.isfinite(p).all() or p.min() < 0 or p.max() > 1 + 72e-7:
                        raise ValueError(f"{path} invalid scores")
                traces[str(path.relative_to(OUT))] = trace_hash(z)
                if sigma == 0:
                    regress[path.name] = historical(city, i, z)
    print("Validated", len(traces), "trace files and", len(hashes), "input hashes")
    for method in ("net", "count"):
        same = sum(item[method]["exact_splits"] for item in regress.values())
        print(method, "noiseless historical comparisons exact", same, "/", 8 * len(regress))
    return dict(versions=versions, inputs=hashes, traces=traces, historical=regress)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--partial", action="store_true", help="Check files present during rollouts")
    group.add_argument("--record", action="store_true", help="Record only a complete audit, once")
    args = parser.parse_args()
    audit_path = OUT / "trace_audit.json"
    result = audit(args.partial)
    if args.record:
        with audit_path.open("x") as f:
            json.dump(result, f, sort_keys=True, indent=2)
            f.write("\n")
    elif not args.partial:
        reference = json.loads(audit_path.read_text())
        for field in ("inputs", "traces", "historical"):
            if reference[field] != result[field]:
                raise RuntimeError(f"Mismatch in {field}. Verify software and backend against trace_audit.json")
        print("Input and trace digests reproduced.")
