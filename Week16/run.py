import sys,hashlib,time
from pathlib import Path
import numpy as np,pandas as pd,torch
from torch import nn
from search import climb,order,outcomes,evaluate
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'Paper2/G4'))
from s1 import splits,simple
torch.set_num_threads(1)
train='kathmandu lalitpur bhaktapur dhaka shimla paris rome prague'.split()
test='singapore tokyo nairobi tempe'.split()
free=-np.array([int(f'{i:08b}'[::-1],2) for i in range(256)],float)

def load(city,i):
    if city not in train+test: raise ValueError(city)
    f=D.parent/f'Sim/out/deepmimo/g9_{city}/g4_bs{i}gps2.npz'
    print(f.name,city,hashlib.sha256(f.read_bytes()).hexdigest())
    with np.load(f) as z:
        return {k:z[k] for k in ['xy','P','vis','ul','tile']}

def features(t,c,q):
    base=simple(t,c,q)
    L=base['Lookup']
    A=base['Point']
    X=np.stack([A,np.exp(25*A),np.log(np.maximum(L/L.max(1,keepdims=True),1e-6))/5,
                np.broadcast_to((t['vis'][q]==0)[:,None],A.shape)],2)
    base['Free']=np.broadcast_to(free,A.shape)
    return base,torch.tensor(X,dtype=torch.float32)

def fit(pool,kind,seed):
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    model=nn.Sequential(nn.Linear(4,24),nn.SiLU(),nn.Linear(24,1))
    opt=torch.optim.AdamW(model.parameters(),lr=.015)
    for step in range(200):
        t=pool[rng.integers(len(pool))]
        c,_,q=splits(t,seed+100*step,1)[0]
        q=q[:64]
        if not len(q):raise ValueError('empty train')
        _,x=features(t,c,q)
        P=t['P'][q].astype(float)
        z=model(x[:,::4]).squeeze(-1)
        if kind=='Cost':
            good=np.take_along_axis(P,climb(P)[:,::4],1)>=P.max(1)[:,None]*10**-.1
            valid=good.any(1)
            if not valid.any():continue
            mass=(z.softmax(1)*torch.tensor(good)).sum(1)[valid]
            loss=(1/mass.clamp_min(.001)).mean()
        else:
            y=P[:,::4]**2
            loss=-(torch.tensor(y/y.sum(1,keepdims=True))*z.log_softmax(1)).sum(1).mean()
        opt.zero_grad();loss.backward();opt.step()
        if step%50==0 or step==199: print(kind,seed,step,loss.item())
    torch.save(model.state_dict(),D/f'{kind}{seed}.pt')
    return model.eval()

def run():
    pool=[load(c,i) for c in train for i in range(3)]
    nets={k:[fit(pool,k,s) for s in range(3)] for k in ['Cost','CE']}
    for city in test:
        for i in range(3):
            t=load(city,i)
            for j,(c,ca,te) in enumerate(splits(t,16,20)):
                q=np.r_[ca,te[:100]]
                assert len(c)==25 and len(ca)==19 and len(te)>0
                base,x=features(t,c,q)
                P=t['P'][q].astype(float); ends=climb(P)
                with torch.no_grad():
                    for k,mods in nets.items():
                        base[k]=torch.stack([m(x) for m in mods]).mean(0).squeeze(-1).numpy()
                for k,v in base.items():
                    rank=order(v); table=outcomes(P,rank,ends)
                    for w in [64,256]:
                        cutoff,r,l=evaluate(P,rank,table,w)
                        yield city,i,j,k,w,cutoff,len(r),r.mean(),(l>1).mean(),l.mean(),np.isinf(cutoff)
if __name__=='__main__':
    start=time.time()
    df=pd.DataFrame(run(),columns='city tower split rule width cutoff count reads miss loss fallback'.split())
    df.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print('seconds',time.time()-start)
