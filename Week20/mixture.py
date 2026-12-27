"""Post-hoc stochastic calibration. Integrate both branches exactly over the independent coin."""
from replay import G,H,CITIES,N
from safe_stop import mixture
import numpy as np
import pandas as pd


def calc(batch, sigma):
    out=[]
    folder=G/'matched'
    if batch==4:
        folder=folder/'batch4'
    for i,c in enumerate(CITIES):
        for tower in range(3):
            with np.load(folder/f'{c}_{tower}_{sigma:.1f}.npz') as z:
                d=dict(z)
            for split in range(8):
                seed=[20261226,i,tower,split]
                for name,beta in [('net',.10),('count',.05)]:
                    ok=d[name+'_ok'][split]
                    p=np.clip(d[name+'_p'][split],1e-6,1-1e-6)
                    score=np.log(p/(1-p))-beta*np.arange(batch,73,batch)
                    branches=mixture(ok,score,d['db'][split],sigma,seed,batch)
                    assert abs(sum(w*r.bound for w,r in branches)-.10)<1.e-12
                    assert np.all(branches[0][1].trigger>=branches[1][1].trigger)
                    for rank,(weight,r) in enumerate(branches,1):
                        out.append(dict(batch=batch,sigma=sigma,city=c,tower=tower,
                            split=split,method=name,rank=rank,weight=weight,bound=r.bound,
                            readings=r.reads.mean(),rounds=r.rounds.mean(),
                            miss=r.miss.mean(),fallback=r.fallback.mean(),
                            terminal_miss=(r.fallback&r.miss).mean(),repeats=r.repeats,
                            users=len(r.miss),threshold=r.threshold))
    return pd.DataFrame(out)


def tables(df):
    keys=['batch','sigma','method','city','tower','split']
    vals=['readings','rounds','miss','fallback','terminal_miss','bound']
    mix=df[vals].mul(df.weight,axis=0).groupby([df[k] for k in keys]).sum()
    city=mix.groupby(keys[:4]).mean()
    overall=city.groupby(keys[:3]).mean()
    return city,overall


if __name__=='__main__':
    df=pd.concat([calc(1,.5),calc(1,1.),calc(4,.5)],ignore_index=True)
    city,overall=tables(df)
    df.to_csv(H/'coin_branches.csv',index=False)
    city.to_csv(H/'coin_cities.csv')
    overall.to_csv(H/'coin_overall.csv')
    print('SIMULATED exploratory rank mixture. Integrated over coin, not terminal errors.')
    print(overall.to_string())
