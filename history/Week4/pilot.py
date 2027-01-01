"""Development only. One uniformly sampled location per sequence."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Week3'))
from calibrate import load, unit

def run(site):
    x,p,s=load(site)
    groups=[np.flatnonzero(s==v) for v in np.unique(s)]
    for seed in range(200):
        rng=np.random.default_rng(seed)
        a=rng.permutation([rng.choice(g) for g in groups])
        fit,q=a[:3],a[3:]
        d=np.linalg.norm(x[q,None]-x[fit],axis=2)
        ranking=np.argsort(-((1/(1+d*d))@unit(p[fit])),axis=1)
        db=10*np.log10(p[q].max(1)[:,None]/np.take_along_axis(p[q],ranking,axis=1))
        scores=[(db<=threshold).argmax(1)+1 for threshold in [0,1]]
        for n in (3,9,19):
            # ceil(.9*(n+1)), with sentinel for insufficient calibration.
            j=(9*(n+1)+9)//10
            for name,score in zip(['exact','power','fixed8'],[scores[0],scores[1],scores[1]]):
                k=8 if name=='fixed8' else (64 if j>n else np.sort(score[:n])[j-1])
                assert 1<=k<=64
                yield site,seed,n,name,k,(scores[1][19:]>k).mean(),scores[1][19:]
if __name__=='__main__':
    df=pd.DataFrame([row for site in (3,7) for row in run(site)],columns='site seed n rule beams failure ranks'.split())
    other={(r.site,r.seed):r.beams for r in df.itertuples() if r.n==19 and r.rule=='power'}
    for site in (3,7):
        g=df[(df.site==site)&(df.n==19)&(df.rule=='power')]
        print('Target',site,'other-site cutoff failure',np.mean([(r.ranks>other[10-site,r.seed]).mean() for r in g.itertuples()]))
    df=df.drop(columns='ranks')
    df.to_csv('pilot.csv',index=False)
    print(df.groupby(['site','n','rule'])[['beams','failure']].mean().round(4))
