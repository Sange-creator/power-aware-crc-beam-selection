"""Reference decision rule for METHOD_STRATEGY.md. No training or site data.

Each row represents one possible complete received profile, in recorded dB.
Use predicted profiles only. No current user's true power is available to rank().
"""
import numpy as np


def rank(profiles, weights, loss_weight, penalty):
    profiles = np.asarray(profiles, float)
    weights = np.asarray(weights, float)
    if (profiles.ndim != 2 or not all(profiles.shape)
            or weights.shape != (len(profiles),) or not np.isfinite(profiles).all()
            or not np.isfinite(weights).all() or weights.min() < 0 or weights.sum() <= 0
            or not np.isfinite([loss_weight, penalty]).all() or min(loss_weight, penalty) < 0):
        raise ValueError("Invalid profiles, probabilities or penalties")
    weights = weights / weights.sum()
    loss = np.minimum(10., profiles.max(1, keepdims=True) - profiles)
    risk = (loss > 1.).astype(float) + loss_weight * loss
    best = np.full(len(profiles), 1. + 10. * loss_weight)
    missed = np.ones(len(profiles), bool)
    K = profiles.shape[1]
    order, scores = [], []
    for k in range(1, K + 1):
        gain = weights @ np.maximum(best[:, None] - risk, 0.)
        gain[order] = -np.inf
        beam = int(gain.argmax())
        order.append(beam)
        best = np.minimum(best, risk[:, beam])
        missed &= loss[:, beam] > 1.
        scores.append(1. - weights @ missed + penalty * k / K)
    return np.array(order), np.maximum.accumulate(scores)


def calibrate(examples):
    """19 triples of (precomputed order, scores, full calibration sweep in dB)."""
    values = []
    for order, scores, sweep in examples:
        sweep = np.asarray(sweep, float)
        first_hit = np.flatnonzero(sweep.max() - sweep[order] <= 1.)[0]
        values.append(scores[first_hit])
    if len(values) != 19:
        raise ValueError("Expected one example from each of 19 calibration drives")
    return np.sort(values)[-2]


def choose(order, scores, threshold):
    """Only selected beam indices are sent to the receiver."""
    return order[:max(1, np.searchsorted(scores, threshold, side="right"))]


def guard(credit, audit_miss):
    """Tenths of a miss. Call once per drive after the audit. No future labels."""
    available = min(10, credit + 1)
    if available < 10 and audit_miss:
        raise ValueError("A full recorded-scale scan cannot miss under the stated assumptions")
    return available - 10 * int(audit_miss)


if __name__ == '__main__':
    # Synthetic functional tests only, no physical or statistical performance claim.
    rng = np.random.default_rng(59)
    for c in (0., .2):
        samples = []
        for _ in range(20):
            order, scores = rank(rng.normal(size=(25, 64)), rng.random(25), .1, c)
            assert len(set(order)) == 64 and np.all(np.diff(scores) >= 0)
            samples.append((order, scores, rng.normal(size=64)))
        errors = []
        for i, (order, scores, truth) in enumerate(samples):
            threshold = calibrate(samples[:i]+samples[i+1:])
            picked = choose(order, scores, threshold)
            errors.append(truth.max() - truth[picked].max() > 1.)
        assert sum(errors) <= 2
    assert len(choose(np.arange(4), np.array([0.,1.,1.,2.]), 1.)) == 3
    credit, errors = 10, []
    for i in range(300):
        use_prefix = min(10,credit+1) == 10
        e = use_prefix and rng.random() < .4
        credit = guard(credit, e)
        errors.append(e)
        assert all(10*sum(errors[-n:]) <= 10+n for n in range(1,len(errors)+1))
    print("Passed permutation, nesting, ties, rank and guard checks. No performance evaluation.")
