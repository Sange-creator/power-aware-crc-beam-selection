"""Original G28 metric for replay only. Noisy single scans have no bound."""
import numpy as np

K = 256


def stop(ok, s, n=19, a=.1, full=None):
    """Historical single-scan scoring. No noisy guarantee. See safe_stop.py.
    ok, s: user x reads so far (1..T): is the best reading good, and the model's miss chance. Users 0..n-1 calibrate.
    Reads beyond T continue to all 256; full: whether that succeeds (always, without noise). Returns miss, readings of the other users and the threshold."""
    if not 0 < a < 1 or n < 1 or len(s) <= n or ok.shape != s.shape or not np.isfinite(s).all():
        raise ValueError("Invalid rank, sample size or scores")
    T = s.shape[1]
    r = np.minimum.accumulate(s, 1)
    last = np.where(ok, 0, np.arange(1, T + 1)).max(1)  # last failing count, 0 if none
    crit = np.where(last == 0, np.inf, r[np.arange(len(r)), np.maximum(last, 1) - 1])
    crit[last == T] = np.minimum(crit[last == T], r[last == T, -1])
    m = int(np.floor(a * (n + 1))) - 1  # calibration misses allowed
    lam = np.sort(crit[:n])[m] if m >= 0 else -np.inf
    go = r[n:] < lam
    k = np.where(go.any(1), go.argmax(1) + 1, 0)
    hit = ok[n:][np.arange(len(k)), np.maximum(k, 1) - 1]
    end = np.zeros(len(k), bool) if full is None else ~full[n:]
    return np.where(k > 0, ~hit, end), np.where(k > 0, k, K), lam
