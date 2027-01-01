import sys,time,hashlib,json,csv,gzip,platform
from pathlib import Path
import numpy as np
import torch
from model import Ranker,features,budgets,before_mass
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'G33'))
import data64 as d
sys.path.insert(0,str(H.parent/'G74'))
import beam_list
torch.set_num_threads(2)
torch.use_deterministic_algorithms(True)
S=(7501,7502,7503)
K=(34,64)
angles=np.linspace(-45,45,64)

def task(t,seed,nt):
    g=np.random.default_rng(seed)
    t,s=d.view(t,g),d.signal(g)
    R,r,a=d.record(t,s,g)
    c,ca,te=d.pick(t,g,nt=nt)
    q=np.r_[ca,te]
    assert len(c)==25 and len(ca)==19 and len(te)>0
    assert len(set(t['tile'][np.r_[c,q]]))==len(c)+len(q)
    return R[c],r[c],a[c],R[q],r[q],a[q]

def inputs(t,k):
    C,cr,ca,Y,r,a=t
    ids=np.rint(np.linspace(0,63,k)).astype(int)
    assert len(set(ids))==k
    C=C[:,ids]
    V=C-C.min()
    x,kernel=features(angles[ids],r,a,cr,ca,V)
    return x,kernel,Y[:,ids],V,abs(angles[ids]-a[:,None]),Y.max(1)

def train(seed,raw):
    torch.manual_seed(seed)
    g=np.random.default_rng(seed)
    m=Ranker()
    opt=torch.optim.AdamW(m.parameters(),lr=.003)
    losses=[]
    for step in range(600):
        xs=[];ys=[]
        for _ in range(4):
            t=task(raw[g.integers(len(raw))],int(g.integers(2**32)),32)
            x,_,y,*_=inputs(t,K[step%2])
            ii=g.choice(len(y),32,replace=len(y)<32)
            xs.append(x[ii]);ys.extend(y[ii].argmax(1))
        opt.zero_grad()
        loss=torch.nn.functional.cross_entropy(m(torch.cat(xs)),torch.tensor(ys))
        assert torch.isfinite(loss)
        loss.backward()
        opt.step()
        losses.append(loss.item())
        if step%150==149: print(seed,step+1,np.mean(losses[-150:]),flush=True)
    path=H/f'model_{seed}.pt'
    torch.save(m.state_dict(),path)
    return hashlib.sha256(path.read_bytes()).hexdigest()

def test(m,t,k):
    x,_,y,*_=inputs(t,k)
    altered=(*t[:3],t[3][::-1],*t[4:])
    assert torch.equal(x,inputs(altered,k)[0])
    p=torch.randperm(k,generator=torch.Generator().manual_seed(75))
    torch.testing.assert_close(m(x)[:,p],m(x[:,p]),rtol=1e-5,atol=2e-5)
    b=before_mass(np.array([[.25,.25,.5]]))
    assert budgets(b,np.array([.25]*19))[0]==2
    assert budgets(b,np.array([1.]*19))[0]==3

def score(y,parent,order,p=None):
    assert np.all(np.sort(order,axis=1)==np.arange(y.shape[1]))
    sorted_y=np.take_along_axis(y,order,1)
    peak=y.max(1)
    first=(sorted_y[:19]>=peak[:19,None]-1).argmax(1)
    if p is None:
        b=np.full(len(y)-19,np.sort(first)[17]+1)
    else:
        before=before_mass(np.take_along_axis(p,order,1))
        b=budgets(before[19:],before[np.arange(19),first])
    assert b.min()>=1 and b.max()<=y.shape[1]
    best=np.maximum.accumulate(sorted_y[19:],1)[np.arange(len(b)),b-1]
    gap=peak[19:]-best
    return [len(b),b.mean(),1,gap.mean(dtype=float),(gap>1).mean(),(parent[19:]-best).mean(dtype=float),
            (parent[19:]-peak[19:]).mean(dtype=float),b.min(),b.max()]

def evaluate(dev,hashes):
    models=[]
    for seed in S:
        path=H/f'model_{seed}.pt'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[str(seed)]
        m=Ranker()
        m.load_state_dict(torch.load(path,weights_only=True))
        models.append(m.eval())
    with gzip.open(H/'results.csv.gz','xt') as f,torch.no_grad():
        w=csv.writer(f)
        w.writerow('city tower draw seed K method users readings rounds loss miss parent_loss coverage_loss min_reads max_reads'.split())
        for j,name in enumerate(dev):
            raw=d.raw(name)
            for draw in range(12):
                t=task(raw,[7500,j,draw],150)
                for k in K:
                    x,kernel,y,V,dist,parent=inputs(t,k)
                    ids=range(k)
                    freq=beam_list.order(ids,[dict(enumerate(row)) for row in V])
                    base={key:score(y,parent,o) for key,o in [('geometry',dist.argsort(1,kind='stable')),
                          ('kernel',(-kernel).argsort(1,kind='stable')),('frequency',np.broadcast_to(freq,y.shape))]}
                    for seed,m in zip(S,models):
                        if j==draw==0:test(m,t,k)
                        p=torch.softmax(m(x).double(),1).numpy()
                        assert np.isfinite(p).all() and np.allclose(p.sum(1),1)
                        order=(-p).argsort(1,kind='stable')
                        for label,row in dict(base,adaptive=score(y,parent,order,p),fixed=score(y,parent,order)).items():
                            w.writerow([name[:-2],name,draw,seed,k,label,*row])

if __name__=='__main__':
    start=time.monotonic()
    tr=d.names(False);dev=d.names(True)
    assert len(dev)==15 and {n[:-2] for n in dev}==set(d.DEVC)
    assert not {n[:-2] for n in tr}&set(d.DEVC)
    manifest=H/'frozen.json'
    if sys.argv[1]=='train':
        assert not manifest.exists() and not list(H.glob('model_*.pt'))
        raw=[d.raw(n) for n in tr]
        excluded=[t['name'] for t in raw if len(set(t['tile']))<45]
        raw=[t for t in raw if t['name'] not in excluded]
        print(len(raw),excluded,flush=True)
        hashes={s:train(s,raw) for s in S}
        manifest.write_text(json.dumps(dict(train=tr,excluded=excluded,dev=dev,hashes=hashes,
          torch=torch.__version__,numpy=np.__version__,python=platform.python_version()),indent=2))
    elif sys.argv[1]=='evaluate':
        spec=json.loads(manifest.read_text());assert spec['dev']==dev
        evaluate(dev,spec['hashes'])
    else: raise ValueError('train or evaluate')
    print('seconds',time.monotonic()-start)
