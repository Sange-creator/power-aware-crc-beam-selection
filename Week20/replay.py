"""Matched G28 cost audit. Only accepts simulated development caches."""
from pathlib import Path
import sys
import time
import hashlib
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
G = H.parent / 'Paper2/G28'
sys.path.insert(0, str(G))
import historical_score
from safe_stop import safe_stop

CITIES = ('g9_nairobi','g9_prague','g9_dhaka','sanfrancisco','columbus')

N = 19

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def trial(d, city, tower, j, sigma, batch=1):
    i = CITIES.index(city)
    seed = [20261226, i, tower, j]
    db, noise, q, full = (d[k][j] for k in ('db','noise','q','full'))
    rng = np.random.default_rng([28042,i,tower,j])
    np.testing.assert_array_equal((rng.standard_normal(db.shape)*sigma).astype('f'),noise)
    assert db.shape == (len(q),256) and len(q) > N
    assert len(np.unique(np.r_[q,d['cx'][j]])) == len(q)+25
    assert np.allclose(db.max(1),0)
    for method,beta in [('net',.10),('count',.05)]:
        ok = d[method+'_ok'][j]
        p = np.clip(d[method+'_p'][j],1e-6,1-1e-6)
        steps = np.arange(batch,73,batch)
        s = np.log(p/(1-p)) - steps*beta
        for policy in (['safe','fixed','legacy'] if batch==1 else ['safe','fixed']):
            if policy == 'legacy':
                # Historical rule, with the terminal outcome actually scored.
                miss, reads, threshold = historical_score.stop(ok,s,full=full)
                fallback = reads==256
                rounds = np.where(fallback,73,reads)
                bound,rep = np.nan,0
            else:
                score = s if policy=='safe' else np.broadcast_to(-steps,ok.shape)
                out = safe_stop(ok,score,db,sigma,seed,batch=batch)
                miss,reads,fallback,rounds = out.miss,out.reads,out.fallback,out.rounds
                threshold,bound,rep = out.threshold,out.bound,out.repeats
                assert bound<=.1 and np.all(reads[fallback]==(72+256*rep if rep else 256))
                assert np.all(reads[~fallback]==batch*rounds[~fallback])
                checks = (score[N:] < threshold)
                np.testing.assert_array_equal(~checks.any(1),fallback)
                assert np.all(out.trigger[~fallback] == checks.argmax(1)[~fallback]+1)
                assert np.all(miss[~fallback] == ~ok[N:][~fallback,out.trigger[~fallback]-1])
            yield pd.DataFrame(dict(batch=batch,city=city,tower=tower,split=j,sigma=sigma,method=method,
                policy=policy,user=q[N:],reads=reads,rounds=rounds,miss=miss.astype(int),
                fallback=fallback.astype(int),terminal_miss=(fallback&miss).astype(int),
                threshold=threshold,repeats=rep,bound=bound))

def replay(folder,sigmas,batch=1):
    df,timing,hashes = [],[],[]
    for sigma in sigmas:
        for city in CITIES:
            for tower in range(3):
                f=folder/f'{city}_{tower}_{sigma:.1f}.npz'
                with np.load(f) as raw:
                    d=dict(raw)
                assert len(d['q']) == 8 and d['cx'].shape == (8,25)
                timing.append((sigma,city,tower,float(d['net_seconds']),float(d['count_seconds'])))
                hashes.append((str(f.relative_to(G)),digest(f)))
                for j in range(8):
                    df.extend(trial(d,city,tower,j,sigma,batch))
    return (pd.concat(df,ignore_index=True),
            pd.DataFrame(timing,columns=['sigma','city','tower','net_seconds','count_seconds']),
            pd.DataFrame(hashes,columns=['file','sha256']))

def summary(df):
    keys=['sigma','policy','method','city','tower','split']
    assert not df.duplicated(keys+['user']).any()
    by=df.groupby(keys,sort=True)
    split=by[['reads','rounds','miss','fallback','terminal_miss']].mean()
    split['p95']=by.reads.quantile(.95,interpolation='higher')
    split['early_miss']=split.miss-split.terminal_miss
    for c in [0,1,3,10]:
        split[f'cost_{c}']=split.reads+c*split.rounds+44*256/1000
    tower=split.groupby(keys[:-1]).mean()
    city=tower.groupby(keys[:-2]).mean()
    grand=city.groupby(keys[:3]).mean()
    grand['towers_over_10pct']=(tower.miss>.1+1e-12).groupby(keys[:3]).sum()
    lines=['SIMULATED development only. Equal-weight split, tower, city means.']
    for sig in sorted(df.sigma.unique()):
        lines.append(f'\nNoise SD {sig:.1f} dB')
        for pol in ('safe','fixed','legacy'):
            if pol not in df.policy.unique(): continue
            net,count=(grand.loc[sig,pol,m] for m in ('net','count'))
            per=city.loc[sig,pol].reads.unstack('method')
            sv=1-net.reads/count.reads
            loo=1-(per.net.sum()-per.net)/(per['count'].sum()-per['count'])
            wins=(per.net<per['count']).sum()
            for name,row in (('v1',net),('BeamCount',count)):
                lines.append(f'{pol} {name} {row.reads:.3f} readings, {row.rounds:.3f} rounds, {row.miss:.3%} miss, {row.fallback:.3%} terminal, {row.terminal_miss:.3%} terminal miss per request, {row.towers_over_10pct:.0f}/15 above 10%')
            lines.append(f'Saving {sv:.2%}, {wins}/5 cities, omit-one-city range [{loo.min():.2%}, {loo.max():.2%}]')
            if sig==.5 and pol=='safe' and df.batch.iloc[0]==1:
                passed=net.miss<=.1 and sv>=.1 and wins>=3
                lines.append('Primary development screen '+('PASS' if passed else 'FAIL'))
    return '\n'.join(lines)+'\n',dict(split=split,tower=tower,city=city,overall=grand)

def export(batch):
    folder = G/'matched'
    dest = H if batch==1 else H/'batch4'
    dest.mkdir(exist_ok=True)
    df,timing,hashes=replay(folder if batch==1 else folder/'batch4',
                            [0.,.5,1.] if batch==1 else [.5],batch)
    text,tables=summary(df)
    for name,table in tables.items():
        table.to_csv(dest/f'{name}.csv')
    timing.to_csv(dest/'timings.csv',index=False)
    hashes.to_csv(dest/'cache_hashes.csv',index=False)
    df.to_csv(dest/'results.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    (dest/'summary.txt').write_text(text)
    print('Batch', batch, len(df),'user/arm rows')
    print(text)
    return df

def main():
    if not __debug__: raise RuntimeError('Assertions required')
    start=time.monotonic()
    sequential = export(1)
    if '--sequential' not in sys.argv:
        batch = export(4)
        keys=['city','tower','split','user','method','policy']
        primary=sequential.loc[(sequential.sigma==.5)&(sequential.policy!='legacy')]
        assert primary[keys].reset_index(drop=True).equals(batch[keys].reset_index(drop=True))
    print('Replay seconds',round(time.monotonic()-start,2))

if __name__=='__main__': main()
