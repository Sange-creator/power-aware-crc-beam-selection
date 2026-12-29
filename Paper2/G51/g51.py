"""Tune a kernel specifically for one round, leaving the evaluated site out."""
from pathlib import Path
import csv
import gzip
import json
import sys
import time
import numpy as np
H=Path(__file__).resolve().parent
P=H.parent
sys.path.insert(0,str(P/'G37'))
import g37
G=g37.M.G
DEV='ABE'

def order(t,h,src,c,q):
    return G.ranking(G.kernel(h,src,t,c,q),h['stride'])

def length(t,h,src,c,ca):
    hits=np.take_along_axis(t['dB'][ca],order(t,h,src,c,ca),1)>=-1
    assert hits.any(1).all()
    return int(np.sort(hits.argmax(1)+1)[-2])

def tune():
    rng=np.random.default_rng(13)
    hs=[dict(G.draw(rng),up=False) for _ in range(300)]
    picks={}
    for g in DEV:
        scores=[]
        for v in g37.src(g):
            src=tuple(x for x in DEV if x not in (g,v))
            t=G.site(v)
            for j in range(20):
                c,ca,_,_=g37.M.split6(v,1300,j)
                scores.append([length(t,h,src,c,ca) for h in hs])
        means=np.mean(scores,0)
        i=int(means.argmin())
        picks[g]=dict(kernel=hs[i],index=i,source_length=means[i])
        print(g,picks[g],flush=True)
    (H/'picks.json').write_text(json.dumps(picks,indent=2))

def evaluate():
    picks=json.loads((H/'picks.json').read_text())
    lines=['MEASURED exploratory. Method, readings, rounds, misses %, loss dB, costs 0/14/28.']
    rho=np.array([0,14,28])
    values=[]
    for g in DEV:
        h=picks[g]['kernel']
        t=G.site(g)
        src=g37.src(g)
        plays={k:np.load(P/f'G48/play_{k}_{g}.npz') for k in ('net4','oneround')}
        stats={k:[] for k in (*plays,'tuned')}
        for j in range(100):
            c,ca,te,w=g37.M.split6(g,1301,j)
            k=length(t,h,src,c,ca)
            rank=order(t,h,src,c,te)
            loss=-np.take_along_axis(t['dB'][te],rank[:,:k],1).max(1)
            bad,n=G.safe(t['P'][np.r_[ca,te]],t['E'][np.r_[ca,te]],order(t,h,src,c,np.r_[ca,te]),False)
            assert (n==k).all() and np.array_equal(bad,loss>1)
            arms={name:z[str(j)].astype(float) for name,z in plays.items()}
            arms['tuned']=np.array([[loss,n,np.ones_like(n)]])
            for name,a in arms.items():
                for seed,(d,r,b) in enumerate(a):
                    cost=r+rho[:,None]*b
                    rates=np.array([np.maximum(1-x*cost/64,0)@(w*np.log2(1+snr*10**(-m*d/10))) for x in (.05,.2,.5) for snr in (1,100) for m in (1,2)])
                    stats[name].append(np.r_[r@w,b@w,100*((d>1)@w),d@w,cost@w,rates.ravel()])
                    if name=='tuned':
                        drives=t['d'][te]
                        for drive in np.unique(drives):
                            mask=drives==drive
                            values.append((g,j,drive,k,d[mask].mean(),(d[mask]>1).mean()))
        means={k:np.mean(v,0) for k,v in stats.items()}
        for name,v in means.items():
            lines.append(f'{g} {name} '+ ' '.join(f'{x:.4f}' for x in v[:7]))
        lines.append(f"{g} crossover {(means['tuned'][0]-means['net4'][0])/(means['net4'][1]-1):.3f}")
        np.savez(H/f'{g}.npz',**{k:np.array(v) for k,v in stats.items()})
    m={k:np.mean([np.load(H/f'{g}.npz')[k].mean(0) for g in DEV],0) for k in stats}
    for k,v in m.items():
        lines.append(f'mean {k} '+' '.join(f'{x:.4f}' for x in v[:7]))
    diff=100*(m['net4'][7:]/m['tuned'][7:]-1).reshape(12,3)
    lines.append(f"mean crossover {(m['tuned'][0]-m['net4'][0])/(m['net4'][1]-1):.3f}")
    for i,r in enumerate(rho):
        lines.append(f'network rate change vs tuned (%) at {r}: {diff[:,i].round(3)}')
    with gzip.open(H/'results.csv.gz','wt') as f:
        out=csv.writer(f)
        out.writerow(['site','split','drive','length','mean_loss','miss_fraction'])
        out.writerows(values)
    (H/'summary.txt').write_text('\n'.join(lines)+'\n')
    print(*lines,sep='\n')
if __name__=='__main__':
    t0=time.time()
    tune()
    evaluate()
    print(time.time()-t0,'seconds')
