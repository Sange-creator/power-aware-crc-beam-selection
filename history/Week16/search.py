"""SIMULATED search on positive frozen beam powers. No implicit module patches."""
import numpy as np
B=256
def climb(P):
    a=np.pad(P,((0,0),(1,1)),constant_values=-1)
    step=np.stack([P,a[:,:-2],a[:,2:]]).argmax(0)
    nxt=np.arange(B)+np.array([0,-1,1])[step]
    for _ in range(8):
        nxt=np.take_along_axis(nxt,nxt,axis=1)
    return nxt

def order(score):
    grids=(np.arange(0,B,4),np.arange(2,B,4),np.arange(1,B,2))
    return np.column_stack([g[np.argsort(-score[:,g],axis=1,kind='stable')] for g in grids])

def outcomes(P,rank,ends):
    if P.shape!=rank.shape or P.shape[1]!=B or not np.isfinite(P).all() or np.any(P<=0):
        raise ValueError('expected positive 256-beam vectors')
    row=np.arange(len(P))[:,None]
    v=P[row,rank]
    best=rank[row,np.maximum.accumulate(np.where(v==np.maximum.accumulate(v,1),np.arange(B),0),1)]
    final=ends[row,best]
    ok=P[row,final]>=P.max(1)[:,None]*10**(-.1)
    return best,final,ok

def evaluate(P,rank,table,width,n=19):
    best,end,ok=table
    if len(P)<=n or width not in (64,256): raise ValueError('invalid partition or grid')
    # Last failure (one-based) plus one. At width all-failed suffix gives infinity.
    score=np.where(ok[:n,:width],0,np.arange(1,width+1)).max(1)+1
    j=(9*(n+1)+9)//10
    q=int(np.sort(score)[j-1]) if j<=n else width+1
    if q>width:
        return np.inf,np.full(len(P)-n,B),np.zeros(len(P)-n)
    start=best[n:,q-1]; e=end[n:,q-1]
    lo=np.maximum(0,np.minimum(start,e)-1)
    hi=np.minimum(B-1,np.maximum(start,e)+1)
    seen=rank[n:,:q]
    reads=q+hi-lo+1-((seen>=lo[:,None])&(seen<=hi[:,None])).sum(1)
    loss=10*np.log10(P[n:].max(1)/P[np.arange(n,len(P)),e])
    return q,reads,loss

def execute(read, priority, q):
    """Independent sequential implementation. read(index) is called once per beam."""
    if sorted(priority)!=list(range(B)):
        raise ValueError('need complete ordering')
    if not np.isposinf(q) and (not np.isfinite(q) or int(q)!=q or not 1<=q<=B):
        raise ValueError('invalid cutoff')
    cache={}
    def power(i):
        if i not in cache:
            cache[i]=read(i)
        return cache[i]
    best=None
    for i in priority[:B if np.isposinf(q) else int(q)]:
        if best is None or power(i)>=power(best):
            best=i
        power(i)
    while True:
        nxt=max([i for i in (best,best-1,best+1) if 0<=i<B],key=power)
        if nxt==best:
            return best,len(cache)
        best=nxt
