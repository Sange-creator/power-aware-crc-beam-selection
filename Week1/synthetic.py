import numpy as np
import pandas as pd
B=np.arange(64)
def center(x): return 31.5+17*x+2*np.sin(3*x)
def steer(x):
    d=x[:,None]-B
    return np.sinc(d)/np.sinc(d/64)*np.exp(1j*np.pi*63*d/64)
def scores(x,e,q,P):
    b=np.polyfit(x,e,1)
    m=e.mean()
    for _ in range(10):
        l,r=e[e<=m],e[e>m]
        if not len(l)*len(r): break
        m=(l.mean()+r.mean())/2
    a,h=(l.mean(),r.mean()) if len(l)*len(r) else (m,m)
    d=B-center(q)[:,None]
    def loss(v):
        return np.take_along_axis(P,np.argsort(v,axis=1)[:,:8],axis=1).min(1).mean()
    return np.array([loss(abs(d-np.polyval(b,q)[:,None])),loss(np.minimum(abs(d-a),abs(d-h)))])
rows=[]
for seed in range(2500,2600):
 rng=np.random.default_rng(seed)
 t=rng.uniform(-1,1,600)
 j=rng.normal(0,.025,625);phase=rng.uniform(0,2*np.pi,625)
 sign=rng.choice([-1,1],625)
 random=rng.uniform(-1,1,25)
 gap=[random[0]]
 for _ in range(24):
    grid=np.linspace(-1,1,501)
    gap.append(grid[np.min(abs(grid[:,None]-gap),1).argmax()])
 for n in [10,25]:
  for policy,pilots in [('cluster',random[:n]*.15-.8),('random',random[:n]),('uniform',np.linspace(-1,1,n)),('gap',gap[:n])]:
   x=np.r_[pilots,t];u=x+np.r_[j[:n],j[25:]]
   covered=len(np.unique(np.minimum(4,((x[:n]+1)*2.5).astype(int))))==5
   for case,d in [('curve',8*np.sin(4*u)),('block',np.where(abs(u-.2)<.15,9,0)),('mixed',6*u+5*np.r_[sign[:n],sign[25:]])]:
    power=abs(steer(center(u)+d)+.55*np.exp(1j*np.r_[phase[:n],phase[25:]])[:,None]*steer(37-13*u))**2+1e-5
    P=(10*np.log10(power.max(1)[:,None]/power)).clip(0,20)
    e=P[:n].argmin(1)-center(x[:n])
    cv=[]
    for i in range(n):
     keep=np.arange(n)!=i
     cv.append(scores(x[:n][keep],e[keep],x[i:i+1],P[i:i+1]))
    a=np.mean(cv,0)
    chosen=scores(x[:n],e,t,P[n:])[a.argmin()]
    order=np.argsort(pilots)
    def risk(delta):
     ids=np.argsort(abs(B-(center(t)+delta)[:,None]),axis=1)[:,:8]
     return np.take_along_axis(P[n:],ids,1).min(1).mean()
    near=risk(e[abs(t[:,None]-pilots).argmin(1)])
    interp=risk(np.interp(t,np.array(pilots)[order],e[order]))
    rows.append([seed,n,case,policy,covered,a.min()<=1 and chosen>1,chosen,near,interp])
df=pd.DataFrame(rows,columns='seed n case policy covered falsepass chosen near interp'.split())
df.to_csv('synthetic.csv',index=False)
print(df.groupby(['case','n','policy'])[['covered','falsepass','chosen','near','interp']].mean().round(3))
