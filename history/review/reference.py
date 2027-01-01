"""Candidate safety correction only. Never imported by frozen experiments."""
import numpy as np

def act(P, ok, readings, q, ncal=19):
    """Apply a suffix-score cutoff to test rows, charging unique readings."""
    if not 0 < ncal < len(P) or ok.shape != readings.shape or len(ok)!=len(P):
        raise ValueError("Invalid split or table")
    if np.isposinf(q):
        # Read every beam once in total, reusing any earlier measurements.
        return np.zeros(len(P)-ncal, bool), np.full(len(P)-ncal,P.shape[1],int), True
    if not np.isfinite(q) or not 1<=q<=ok.shape[1] or int(q)!=q:
        raise ValueError("Invalid cutoff")
    j=int(q)-1
    return ~ok[ncal:,j], readings[ncal:,j], False

def knob(P,pred,ends):
    """Same signature as fixed.knob. Integrate only in a new experiment."""
    import s1
    ok,rd=s1.table(P,pred,ends)
    q=s1.hr.quantile(s1.hr.kstar(ok)[:19],s1.A)
    return act(P,ok,rd,q)
