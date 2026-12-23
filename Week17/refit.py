import sys,time,hashlib
from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'BM/E17'))
from e17 import C,near,ordered,s2,rt,TINY

def run(i):
    if i not in (1,2,3,4,7):raise ValueError('development only')
    xy,p,seq=s2.load(i)
    ids,c=np.unique(seq,return_inverse=True)
    for a in [xy,p,seq]:print(i,hashlib.sha256(a.tobytes()).hexdigest())
    groups=[np.flatnonzero(seq==v) for v in ids]
    y=p.argmax(1);good=p>=p.max(1)[:,None]*10**-.1
    tab=s2.pair_table(lambda j,k:y[j]==y[k],rt.neighbours(xy,seq,.25),seq)[0]
    for rep in range(200):
        rng=np.random.default_rng([17,i,rep])
        perm=rng.permutation(len(ids))
        fit=perm[:len(ids)//2]; rest=perm[len(fit):]
        tr=np.concatenate([groups[j] for j in fit])
        one=np.array([rng.choice(groups[j]) for j in rest])
        test=rest[9:]
        allte=np.concatenate([groups[j] for j in test])
        agree=tab[allte][:,test]
        match=np.isfinite(agree).any(1)
        R=np.nanmean(agree[match],1).mean() if match.any() else np.nan
        ev=np.r_[one,allte[match]]
        for k in ['N-APS','P-named']:
            j,v=near(xy[tr],xy[ev],*C[k])
            scores=np.zeros((len(ev),64))
            np.add.at(scores,(np.repeat(np.arange(len(ev)),j.shape[1]),y[tr][j].ravel()),v.ravel())
            scores+=1e-3*np.einsum('nk,nkb->nb',v,good[tr][j])
            o,z=ordered(scores)
            key=z.cumsum(1)-z
            hit=good[ev] if k=='P-named' else np.arange(64)==y[ev,None]
            if k=='P-named':key[:,0]=-np.inf
            sc=key[np.arange(len(ev)),np.take_along_axis(hit,o,1).argmax(1)]
            q=sc[:9].max()
            size=(key<=q+TINY).sum(1)
            ok=sc<=q+TINY
            t=slice(9,len(one));a=slice(len(one),None)
            ratio=size[a].mean()*R/ok[a].mean()**2 if match.any() and ok[a].any() and R>0 else np.nan
            yield i,rep,k,len(test),q,size[t].mean(),1-ok[t].mean(),match.mean(),R,ratio
if __name__=='__main__':
    start=time.time()
    df=pd.DataFrame([r for i in (1,2,3,4,7) for r in run(i)],columns='site rep rule drives cutoff size miss match agreement ratio'.split())
    df.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('seconds',time.time()-start)
