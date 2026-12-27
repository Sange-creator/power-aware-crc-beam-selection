"""G28 simulated single-beam stopping with accountable fallback. See SAFE_STOP.md.

Use raw dB (before any floor clipping) for fresh terminal measurements. Search
scores may be arbitrary finite numbers. A smaller score favors stopping.
Calibration labels must give the actual within-1-dB status of each selection.
"""
from dataclasses import dataclass
import math
from statistics import NormalDist

import numpy as np


@dataclass(frozen=True)
class Result:
    miss: np.ndarray
    reads: np.ndarray
    fallback: np.ndarray
    rounds: np.ndarray
    trigger: np.ndarray
    threshold: float
    repeats: int
    bound: float


def _rank(sigma, n):
    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("sigma must be finite and nonnegative")
    if not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("n must be a positive integer")
    return (n + 1) // (20 if sigma else 10)


def _terminal_bound(m, sigma, k):
    if sigma == 0:
        return 0.0
    return (k - 1) * 0.5 * math.erfc(math.sqrt(m) / (2 * sigma))


def repeats_for(sigma, k=256):
    """Fresh sweeps after a noisy path. Zero means complete the original sweep."""
    _rank(sigma, 19)
    if not isinstance(k, (int, np.integer)) or k < 2:
        raise ValueError("expected at least two beams")
    if sigma == 0:
        return 0
    q = NormalDist().inv_cdf(.05 / (k - 1))
    m = max(1, math.ceil(2 * sigma**2 * q**2))
    while _terminal_bound(m, sigma, k) > .05:
        m += 1
    while m > 1 and _terminal_bound(m - 1, sigma, k) <= .05:
        m -= 1
    return m


def early_stop(ok, scores, sigma, n=19):
    """Return one-based search steps used, fallback indicator and threshold.

    Users [0,n) calibrate. The decision never uses test labels, including
    whether any test prefix would have selected a better beam.
    """
    rank = _rank(sigma, n)
    return _crossings(ok, scores, n, rank)


def _crossings(ok, scores, n, rank):
    if not 0 <= rank <= n:
        raise ValueError("rank out of range")
    ok, scores = np.asarray(ok), np.asarray(scores, dtype=float)
    if (scores.ndim != 2 or scores.shape != ok.shape or len(ok) <= n or
            scores.shape[1] < 1 or not np.isfinite(scores).all()):
        raise ValueError("need matching users x steps arrays and finite scores")
    if ok.dtype != np.bool_:
        raise ValueError("ok must contain Boolean hits")
    # Failure of a strict crossing implies a failed step below the threshold.
    # Minimum over all failed steps is safe even if later selections regress.
    critical = np.where(ok[:n], np.inf, scores[:n]).min(axis=1)
    threshold = float(np.sort(critical)[rank - 1]) if rank else -np.inf
    cross = scores[n:] < threshold
    fallback = ~cross.any(axis=1)
    trigger = np.where(fallback, scores.shape[1], cross.argmax(axis=1) + 1)
    return trigger, fallback, threshold


def safe_stop(ok, scores, truth_db, sigma, seed, n=19, batch=1):
    """SIMULATED replay on matched users. Use the same fresh seed for all arms.

    truth_db contains one row per user and one column per true beam power in dB.
    Search reads distinct beams in full batches. The terminal step is open-loop,
    charged as one extra feedback round plus the actual number of readings.
    """
    trigger, fallback, threshold = early_stop(ok, scores, sigma, n)
    k = np.shape(truth_db)
    if len(k) != 2:
        raise ValueError("need a user by beam matrix")
    m = repeats_for(sigma, k[1])
    bound = _rank(sigma, n) / (n + 1) + _terminal_bound(m, sigma, k[1])
    return _serve(ok, scores, truth_db, sigma, seed, n, batch,
                  trigger, fallback, threshold, m, bound)


def _serve(ok, scores, truth_db, sigma, seed, n, batch,
           trigger, fallback, threshold, m, bound):
    truth_db = np.asarray(truth_db, dtype=float)
    if (truth_db.ndim != 2 or len(truth_db) != len(ok)
            or not np.isfinite(truth_db).all()):
        raise ValueError("need finite users x beams truth")
    k = truth_db.shape[1]
    if (not isinstance(batch, (int, np.integer)) or batch < 1 or
            batch * np.shape(scores)[1] > k):
        raise ValueError("search must use distinct beams in full batches")
    miss = ~np.asarray(ok)[n:][np.arange(len(trigger)), trigger - 1]
    reads = batch * trigger
    rounds = trigger + (fallback & ((reads < k) | (m > 0)))
    if m:
        reads[fallback] += k * m
        if fallback.any():
            true = truth_db[n:]
            # Draw every user's potential terminal mean so matching survives
            # different fallback subsets. This is exactly the law of m averages.
            means = true + np.random.default_rng(seed).normal(0, sigma / math.sqrt(m), true.shape)
            chosen = means.argmax(axis=1)
            bad = true.max(axis=1) - true[np.arange(len(true)), chosen] > 1.0
            miss[fallback] = bad[fallback]
    else:
        reads[fallback] = k
        miss[fallback] = False
    return Result(miss, reads, fallback, rounds, trigger, threshold, m, bound)

def mixture(ok, scores, truth_db, sigma, seed, batch=1):
    """Two potential outcomes for the exploratory independent rank coin.

    Returns ((probability, Result), ...) with branch-specific bounds.
    Only the weighted policy gets the 10% bound. Always uses 19 labels.
    """
    if sigma <= 0 or np.ndim(truth_db) != 2:
        raise ValueError("positive noise and a user by beam matrix required")
    k = np.shape(truth_db)[1]
    m = 2 * repeats_for(sigma, k)
    delta = _terminal_bound(m, sigma, k)
    p = delta / .05
    if not 0 <= p <= 1:
        raise ValueError("invalid risk allocation")
    return tuple((weight, _serve(ok, scores, truth_db, sigma, seed, 19, batch,
                                  *_crossings(ok, scores, 19, rank), m, rank/20+delta))
                 for rank,weight in ((1,p), (2,1-p)))
