"""Count-independent baseline. Each site declares its own stable sector IDs."""
from math import isfinite, ceil
from collections import Counter
from fractions import Fraction


def order(ids, context):
    ids = tuple(ids)
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Expected distinct sector IDs")
    wins = Counter()
    for row in context:
        if set(row) != set(ids) or not all(map(isfinite, row.values())):
            raise ValueError("Context requires complete valid sweeps")
        wins[max(ids, key=row.__getitem__)] += 1
    if not wins:
        raise ValueError("Empty context")
    # Ties follow the declared codebook order, never angular proximity.
    return tuple(sorted(ids, key=lambda b: -wins[b]))


def calibrate(sequence, rows, *, units, tolerance=1., alpha=.10):
    if not sequence or len(set(sequence)) != len(sequence):
        raise ValueError("Invalid codebook")
    if not 0 < alpha < 1 or not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Invalid risk or tolerance")
    if units not in ('dB','ordinal') or (units != 'dB' and tolerance != 0):
        raise ValueError("Positive tolerance requires calibrated dB")
    ranks = []
    for row in rows:
        if set(row) != set(sequence) or not all(map(isfinite, row.values())):
            ranks.append(len(sequence))
        else:
            floor = max(row.values()) - tolerance
            ranks.append(next(i for i,b in enumerate(sequence,1) if row[b] >= floor))
    rank = ceil((1-Fraction(str(alpha)))*(len(ranks)+1))
    budget = sorted(ranks)[rank-1] if rank <= len(ranks) else len(sequence)
    return sequence[:budget]


def serve(prefix, read):
    """Call only for real probes. An unavailable requested beam invalidates replay."""
    if not prefix or len(set(prefix)) != len(prefix):
        raise ValueError("Invalid prefix")
    values = {}
    for beam in prefix:
        v = read(beam)
        if v is None or not isfinite(v):
            raise ValueError("Unavailable reading")
        values[beam] = v
    return max(prefix, key=values.__getitem__)
