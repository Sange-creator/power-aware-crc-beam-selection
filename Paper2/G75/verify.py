"""Independent prefix calculation on frozen outputs. Reuses task generation and features."""
from run import H,d,S,Ranker,task,inputs
import csv,gzip,json,torch,numpy as np
from collections import defaultdict
spec=json.loads((H/'frozen.json').read_text())
with gzip.open(H/'results.csv.gz','rt') as f:
    rows={(r['tower'],int(r['draw']),int(r['seed']),int(r['K']),r['method']):r for r in csv.DictReader(f)}
assert len(rows)==5400
models={}
for s in S:
    m=Ranker()
    m.load_state_dict(torch.load(H/f'model_{s}.pt',weights_only=True))
    models[s]=m.eval()
bycity=defaultdict(list)
@torch.no_grad()
def verify():
    for j,name in enumerate(spec['dev']):
        raw=d.raw(name)
        for draw in range(12):
            t=task(raw,[7500,j,draw],150)
            for k in [34,64]:
                x,kernel,y,V,dist,parent=inputs(t,k)
                freq=np.bincount(V.argmax(1),minlength=k)
                for s,m in models.items():
                    pr=torch.softmax(m(x).double(),1).numpy()
                    for method,values in [('adaptive',pr),('fixed',pr),('kernel',kernel),('geometry',-dist),('frequency',np.broadcast_to(freq,y.shape))]:
                        row=rows.pop((name,draw,s,k,method))
                        ix=np.argsort(-values,axis=1,kind='stable')
                        v=np.take_along_axis(y,ix,1)
                        ok=y.max(1,keepdims=True)-y<=1.
                        ranks=np.argmax(np.take_along_axis(ok,ix,1)[:19],1)
                        if method=='adaptive':
                            cm=np.cumsum(np.take_along_axis(pr,ix,1),axis=1)
                            cut=sorted(cm[i,r-1] if r else 0. for i,r in enumerate(ranks))[17]
                            lengths=np.array([min(k,int(a.searchsorted(cut,side='right'))+1) for a in cm[19:]])
                        else:lengths=np.repeat(sorted(ranks)[17]+1,len(v)-19)
                        selected=np.where(np.arange(k)<lengths[:,None],v[19:],-np.inf).max(1)
                        loss=y[19:].max(1)-selected
                        observed=[lengths.mean(),(loss>1).mean(),loss.mean(dtype=float),(parent[19:]-selected).mean(dtype=float)]
                        expected=[float(row[q]) for q in ('readings','miss','loss','parent_loss')]
                        assert np.allclose(observed,expected,rtol=0,atol=1e-7),(name,draw,k,method,observed,expected)
                        bycity[k,method,row['city']].append(observed[1])
verify()
assert not rows
print('Matched all 5400 rows for readings, misses and losses.')
for key,v in sorted(bycity.items()):
    if np.mean(v)>.1: print('Above 10%',key,100*np.mean(v))
