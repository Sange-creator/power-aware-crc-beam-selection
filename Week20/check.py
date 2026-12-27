"""Read-only audit of the replay pack. Requires numpy and pandas, no GPU."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from replay import G,H,digest,replay,summary,CITIES

def check(batch):
    out = H if batch == 1 else H/'batch4'
    src = G/'matched' if batch==1 else G/'matched/batch4'
    sigmas = [0.,.5,1.] if batch==1 else [.5]
    file_hashes=pd.read_csv(out/'cache_hashes.csv')
    assert len(file_hashes)==len(sigmas)*15
    for path,sha in file_hashes.values:
        assert digest(G/path)==sha, path
    df,_,hashes=replay(src,sigmas,batch)
    pd.testing.assert_frame_equal(hashes,file_hashes)
    saved=pd.read_csv(out/'results.csv.gz')
    pd.testing.assert_frame_equal(df,saved,check_dtype=False,rtol=1e-12,atol=1e-12)
    text,tables=summary(df)
    assert text==(out/'summary.txt').read_text()
    for name,table in tables.items():
        pd.testing.assert_frame_equal(table.reset_index(),pd.read_csv(out/f'{name}.csv'),
                                      check_dtype=False,rtol=1e-12,atol=1e-12)
    # Independent calculation of the matched primary endpoint, using no
    # conformal library or safe_stop function for rank, crossing or terminal.
    checks=0
    for file in file_hashes.file:
        with np.load(G/file) as raw:
            d=dict(raw)
        city,tower,sd=Path(file).stem.rsplit('_',2)
        tower,sd=int(tower),float(sd)
        m={0.:0,.5:7,1.:26}[sd]
        reference=G/'matched'/f'{city}_{tower}_0.5.npz'
        with np.load(reference) as z:
            for key in ('cx','db','q')+ (('noise','full') if sd==.5 else ()):
                np.testing.assert_array_equal(d[key],z[key])
        sub=saved[(saved.sigma==sd)&(saved.city==city)&(saved.tower==tower)&(saved.policy=='safe')]
        for j in range(8):
            truth=d['db'][j,19:].astype(float)
            if m:
                eps=np.random.default_rng([20261226,CITIES.index(city),tower,j]).standard_normal(truth.shape)
                pick=(truth+sd*eps/np.sqrt(m)).argmax(1)
                bad=truth[np.arange(len(truth)),pick] < -1.
            else:
                bad=np.zeros(len(truth),bool)
            for name,beta in [('net',.1),('count',.05)]:
                group=sub[(sub.method==name)&(sub.split==j)]
                h=d[name+'_ok'][j]
                p=np.clip(d[name+'_p'][j],1.e-6,1.-1.e-6)
                cost=np.log(p/(1-p))-beta*np.arange(batch,73,batch)
                crit=sorted(min(row[~hit],default=np.inf) for row,hit in zip(cost[:19],h[:19]))
                cut=crit[0 if m else 1]
                np.testing.assert_allclose(group.threshold,cut,rtol=1.e-12,atol=1.e-12)
                expected=[]
                for ix,row in enumerate(cost[19:]):
                    for step,v in enumerate(row):
                        if v<cut:
                            expected.append(((step+1)*batch,step+1,0,int(not h[19+ix,step])))
                            break
                    else:
                        expected.append((72+256*m if m else 256,72//batch+1,1,int(bad[ix])))
                np.testing.assert_array_equal(group[['reads','rounds','fallback','miss']],expected)
                checks+=len(expected)
    print(f'Batch {batch}: {len(df)} replay rows verified, {checks} decisions checked independently.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Do not use -O')
    check(1)
    if '--sequential' not in sys.argv:
        check(4)
        from mixture import calc,tables
        df=pd.concat([calc(1,.5),calc(1,1.),calc(4,.5)],ignore_index=True)
        city,overall=tables(df)
        for name,table in [('branches',df),('cities',city.reset_index()),('overall',overall.reset_index())]:
            pd.testing.assert_frame_equal(table,pd.read_csv(H/f'coin_{name}.csv'),check_dtype=False,rtol=1e-12,atol=1e-12)
        print(f'{len(df)} randomized branch summaries replayed.')
