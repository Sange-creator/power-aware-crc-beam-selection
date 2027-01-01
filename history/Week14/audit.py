"""SIMULATED. G9 infinite-cutoff sensitivity, no checkpoint needed."""
from pathlib import Path
import sys,hashlib
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
root=D.parent
sys.path[:0]=[str(root/'Paper2'/d) for d in ('G9','G8','G4')]
import fixed
s=fixed.s1
rows=[]
for i in range(3):
    f=root/f'Sim/out/deepmimo/g9_biratnagar/g4_bs{i}gps3.npz'
    print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
    with np.load(f) as data:
        P=data['P'].astype(float)
        splits=s.splits({'tile':data['tile']},5,100)
    for j,(ctx,ca,te) in enumerate(splits):
        assert len(te)>0 and len(ca)==19
        p=P[np.r_[ca,te]]
        coarse=p[:,::4]
        ties=((coarse==coarse.max(1,keepdims=True)).sum(1)>1)
        ends=s.climb_ends(p)
        ix=ends[np.arange(len(p)),4*coarse.argmax(1)]
        fail=p[np.arange(len(p)),ix]<p.max(1)*10**-.1
        bad=fail[:19].sum()>=2
        extra=drop=0.
        if bad or j==0:
            m,r,b=fixed.knob(p,np.tile(fixed.SPREAD,(len(p),1)),ends)
            assert b==bad
            if bad:
                assert np.array_equal(m,fail[19:])
                extra=256-r.mean()
                drop=m.mean()
        rows.append([i,j,len(te),ties.sum(),bad,extra,drop])
df=pd.DataFrame(rows,columns='tower split test_count ties infinite extra miss_drop'.split())
print(df.groupby('tower').mean())
assert not df.ties.sum()
df.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
a=df.extra.mean()
print('infinite',df.infinite.sum(),'extra',a,'miss drop',df.miss_drop.mean())
for name,v in [('Hybrid',36.6),('Free',53.4)]:
    print(name,'Ray2 and rival',31.8+a,v+a,'saving range',*[1-(31.8+a+d)/(v+a-d) for d in (.05,-.05)])
