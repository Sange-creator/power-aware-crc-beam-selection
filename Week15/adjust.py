from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
D=Path(__file__).resolve().parent
root=D.parent
sys.path[:0]=[str(root/'Paper2'/d) for d in ('G8','G4')]
import fixed
s=fixed.s1
def rows():
 for area in (D/'original/areas.txt').read_text().split():
  for i in range(3):
    f=root/f'Sim/out/deepmimo/g10_{area}/g4_bs{i}gps3.npz'
    print(area,f.name,hashlib.sha256(f.read_bytes()).hexdigest())
    with np.load(f) as data:
        P=data['P'].astype(float)
        splits=s.splits({'tile':data['tile']},10,100)
    for j,(ctx,ca,te) in enumerate(splits):
        p=P[np.r_[ca,te]]
        coarse=p[:,::4]
        if len(ca)!=19 or len(te)==0 or np.any((coarse==coarse.max(1,keepdims=True)).sum(1)>1):
            raise ValueError("Cannot use common adjustment")
        ends=s.climb_ends(p)
        ix=ends[np.arange(len(p)),4*coarse.argmax(1)]
        fail=p[np.arange(len(p)),ix]<p.max(1)*10**-.1
        bad=fail[:19].sum()>=2
        extra=drop=0.
        if bad or j==0:
            m,r,b=fixed.knob(p,np.tile(fixed.SPREAD,(len(p),1)),ends)
            if b!=bad: raise ValueError('flag mismatch')
            if bad:
                np.testing.assert_array_equal(m,fail[19:])
                extra=256-r.mean()
                drop=m.mean()
        yield area,i,j,len(te),int(bad),extra,drop
if __name__=='__main__':
 df=pd.DataFrame(rows(),columns='area tower split count infinite extra drop'.split())
 df.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
