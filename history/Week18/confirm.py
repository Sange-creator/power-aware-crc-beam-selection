"""For approved prebuilt G9-format feature arrays only. City registry lock applies."""
import hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent
root=D.parent
def verify():
    h=hashlib.sha256((D/'FROZEN').read_bytes()).hexdigest()
    if not (D/'APPROVED').exists() or (D/'APPROVED').read_text().strip()!=h:
        raise SystemExit('LOCKED: project approval required')
    for line in (D/'FROZEN').read_text().splitlines():
        k,f=line.split('  ',1)
        if hashlib.sha256((root/f).read_bytes()).hexdigest()!=k:raise SystemExit('Digest mismatch '+f)
if __name__=='__main__':
    verify()
    import numpy as np,pandas as pd
    sys.path[:0]=[str(root/'Week16'),str(root/'Paper2/G4')]
    from search import order,outcomes,climb,evaluate
    from s1 import simple,splits
    files={(c,i):root/f'Sim/out/deepmimo/g18_{c}/g4_bs{i}gps2.npz' for c in ('bharatpur','butwal') for i in range(3)}
    with (D/'INPUTS').open('x') as log:
        for k,f in files.items():print(k,hashlib.sha256(f.read_bytes()).hexdigest(),file=log)
    rows=[]
    for (city,i),f in files.items():
        with np.load(f) as z:t={k:z[k] for k in ('P','xy','vis','tile','ul')}
        if len(t['P'])<200 or len(np.unique(t['tile']))<144:raise SystemExit('incomplete')
        for j,(c,a,b) in enumerate(splits(t,18,100)):
            q=np.r_[a,b[:100]]
            P=t['P'][q].astype(float)
            o=order(simple(t,c,q)['Hybrid'])
            table=outcomes(P,o,climb(P))
            for w in (64,256):
                k,r,l=evaluate(P,o,table,w)
                rows.append([city,i,j,w,k,r.mean(),(l>1).mean(),np.isinf(k)])
    df=pd.DataFrame(rows,columns='city tower split width q reads miss fallback'.split())
    df.to_csv(D/'results.csv.gz',index=False,mode='x')
    print(df.groupby(['city','tower','width'])[['reads','miss','fallback']].mean())
    for city,d in df.groupby('city'):
        g=d.groupby('width')[['reads','miss']].mean()
        saving=1-g.reads[256]/g.reads[64]
        print(city,saving,g.miss[256],saving>=.10 and g.miss[256]<=.10)
