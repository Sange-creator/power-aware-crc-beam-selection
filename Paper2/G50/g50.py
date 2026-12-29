"""Frozen-order control on development sites only."""
import csv
import gzip
import sys
import time
from pathlib import Path
import numpy as np
import torch

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / s) for s in ('G36','G37')]
import g37
import g36

@torch.no_grad()
def frozen(model, task, rule):
    x, d, v = task
    read = torch.zeros_like(d, dtype=torch.bool)
    ok, score, hit = [], [], []
    for i in range(13):
        z, s, y = model(dict(x, obs=read.float(), val=v*read))
        if i == 0:
            initial = z
        else:
            ok.append(d.gather(2,y.argmax(-1,keepdim=True))[0,:,0]>=-1)
            score.append(torch.sigmoid(s)[0])
        if i < 12:
            p = torch.softmax(torch.where(read,-1e9,initial),-1)
            read = g36.choose(p,read,4,rule)
            hit.append(((d>=-1)&read).any(-1)[0])
    for i in range(4):
        read = g36.choose(torch.softmax(torch.where(read,-1e9,initial),-1),read,4,rule)
        hit.append(((d>=-1)&read).any(-1)[0])
    assert read.all()
    return [torch.stack(a,-1).cpu().numpy() for a in (ok,score,hit)]

def main():
    t0=time.time()
    nets,pack,D = g36.world(64)
    rule=g36.rule(64)
    rows=[]
    summary=['MEASURED exploratory. Columns: readings, miss %.']
    for g in 'ABE':
        old=np.load(H.parent/f'G37/trace_net4_{g}.npz')
        results=[]
        for j in range(20):
            t,w=D.measured(g,g37.src(g),j)
            task=pack(t)
            for r,model in enumerate(nets):
                ok,p,hit=frozen(model,task,rule)
                o,q=old[f'ok{j}'][r],old[f'p{j}'][r]
                assert np.array_equal(o[:,0],ok[:,0]),(g,j,r)
                assert np.allclose(q[:,0],p[:,0],atol=1e-4)
                need=hit.argmax(1)+1
                k=np.sort(need[:19])[-2]
                arms=[D.stop(o,q,.05,4),D.stop(ok,p,.05,4),(need[19:]>k,np.full(len(w),4*k))]
                results.append([[w@n,100*(w@m)] for m,n,*_ in arms])
                for label,(m,n,*_) in zip(('adaptive','frozen','one'),arms):
                    for i in range(len(w)):
                        rows.append((g,j,r,label,i,w[i],int(m[i]),n[i]))
            print(g,j,round(time.time()-t0,2),flush=True)
        for label,a in zip(('adaptive','frozen','one'),np.mean(results,axis=0)):
            summary.append(f'{g} {label} {a[0]:.4f} {a[1]:.4f}')
    with gzip.open(H/'results.csv.gz','wt',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['site','split','seed','order','test_position','weight','miss','readings'])
        writer.writerows(rows)
    (H/'summary.txt').write_text('\n'.join(summary)+'\n')
    print(*summary,sep='\n')
if __name__=='__main__':
    main()
