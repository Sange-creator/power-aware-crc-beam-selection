"""Paired batch-one request replay. Keep RF and feedback outside measured time."""
import os
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import csv
import gzip
import time
import json
import sys
from pathlib import Path
import numpy as np
import torch
torch.backends.mps.is_available=lambda:False
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
H=Path(__file__).resolve().parent
P=H.parent
sys.path[:0]=[str(P/x) for x in ('G51','G36')]
from g51 import G,g37,length,order
import g36
clock=time.perf_counter_ns

@torch.inference_mode()
def run(output=H,cache=None):
    start=time.time()
    nets,pack,D=g36.world(64)
    net=nets[0]
    assert not net.training and next(net.parameters()).device.type=='cpu'
    rule=g36.rule(64)
    picks=json.loads((P/'G51/picks.json').read_text())
    rows=[]
    print(torch.__version__,np.__version__,os.getloadavg(),flush=True)
    for g in 'ABE':
        t=G.site(g)
        src=g37.src(g)
        h=picks[g]['kernel']
        original=P/f'G37/trace_net4_{g}.npz'
        traces=np.load(original if original.exists() else H/f'cal_{g}.npz')
        plays=np.load(P/f'G48/play_net4_{g}.npz')
        for j in range(10):
            c,ca,te,_=g37.M.split6(g,1301,j)
            k=length(t,h,src,c,ca)
            ref=order(t,h,src,c,te)[:,:k]
            o,q=traces[f'ok{j}'][0,:19],traces[f'p{j}'][0,:19]
            threshold=np.sort(np.where(o,np.inf,g37.logodds(q)-.2*np.arange(1,13)).min(1))[1]
            data=D.measured(g,src,j)[0]
            b,_,V=pack(data)
            saved=plays[str(j)][0]
            cc=np.arange(25)
            predict=cache(t,c,h,src) if cache else None
            for i,pos in enumerate(te[:10]):
                if predict:
                    assert np.array_equal(predict(t["r"][pos],t["a"][pos])[:k],ref[i])
                a=19+i
                x={key:(v[:,a:a+1] if key in ('r','ang') else v) for key,v in b.items()}
                obs=V[:,a:a+1]
                powers=t['P'][pos]
                # Only context data and query geometry enter the ranking function.
                tiny={key:t[key][c] for key in ('dB','y')}
                tiny.update({key:t[key][np.r_[c,pos]] for key in ('a','r')})
                def static():
                    begin=clock()
                    rank=predict(t["r"][pos],t["a"][pos])[:k] if predict else order(tiny,h,src,cc,np.array([25]))[0,:k]
                    mid=clock()
                    beam=int(rank[powers[rank].argmax()])
                    return (clock()-begin,mid-begin,beam,k,1)
                def neural():
                    begin=clock()
                    read=torch.zeros_like(obs,dtype=torch.bool)
                    z=net(dict(x,obs=read.float(),val=obs*read))[0]
                    for r in range(1,13):
                        read=g36.choose(torch.softmax(torch.where(read,-1e9,z),-1),read,4,rule)
                        if r==1:
                            mid=clock()
                        z,s,y=net(dict(x,obs=read.float(),val=obs*read))
                        p=min(max(float(torch.sigmoid(s)),1e-6),1-1e-6)
                        if np.log(p/(1-p))-.2*r<threshold:
                            beam=int(y.argmax())
                            return (clock()-begin,mid-begin,beam,4*r,r)
                    beam=int(powers.argmax())
                    return (clock()-begin,mid-begin,beam,64,16)
                if i==0:
                    static()
                    neural()
                if i%2:
                    funcs=[static,neural]
                else:
                    funcs=[neural,static]
                for repeat in range(3):
                    for f in funcs:
                        total,first,beam,n,r=f()
                        d=-t['dB'][pos,beam]
                        if f==static:
                            assert np.isclose(d,-t['dB'][pos,ref[i]].max())
                        rows.append((g,j,i,repeat,f.__name__,total/1e6,(total-first)/1e6,n,r,d,int(f==neural and (saved[1,i]!=n or abs(saved[0,i]-d)>1e-4))))
        print(g,round(time.time()-start,2),flush=True)
    with gzip.open(output/'results.csv.gz','wt') as f:
        w=csv.writer(f)
        w.writerow(['site','split','position','rep','method','total_ms','after_first_choice_ms','readings','rounds','loss','diff'])
        w.writerows(rows)
    lines=['300 paired requests, medians across three repeats. Milliseconds.']
    for label in ('neural','static'):
        a=np.array([v[5:] for v in rows if v[4]==label]).reshape(-1,3,6)
        assert np.all(a[:,:,2:]==a[:,:1,2:])
        total,after,n,r,d,diff=np.median(a,1).T
        lines.append(f'{label} readings {n.mean():.4f} rounds {r.mean():.4f} mismatches {diff.sum()}')
        for name,v in [('total',total),('after',after)]:
            lines.append(f'{name} mean {v.mean():.6f} median {np.median(v):.6f} p95 {np.percentile(v,95):.6f} incl 0,14 '+str([round(float(np.mean(v+(n+rho*r)/112)),6) for rho in (0,14)]))
    (output/'summary.txt').write_text('\n'.join(lines)+'\n')
    print(*lines,sep='\n')
    print('seconds',time.time()-start)
if __name__=='__main__':
    run()
