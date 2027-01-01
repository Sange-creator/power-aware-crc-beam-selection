import torch as t,numpy as np,pandas as pd,copy
t.set_num_threads(1)
B=np.arange(64)
rows=[]
def fit(net,x,y,steps,lr):
 o=t.optim.Adam(net.parameters(),lr=lr)
 X=t.Tensor(x[:,None]); Y=t.Tensor(y[:,None])
 for _ in range(steps):
  o.zero_grad(); loss=((net(X)-Y)**2).mean(); loss.backward();o.step()
 return net
def pred(net,x):return net(t.Tensor(x[:,None])).detach().numpy().ravel()*16+32
def center(x):return 31.5+17*x+2*np.sin(3*x)
def risk(P,c,k):
 rank=np.argsort(abs(B-c[:,None]),axis=1)[:,:k]
 return np.take_along_axis(P,rank,1).min(1).mean()
def steering(u):
 d=u[:,None]-B
 return np.sinc(d)/np.sinc(d/64)*np.exp(1j*np.pi*63*d/64)
def greedy(cost,k):
 cur=np.full(len(cost),20.);ids=[]
 for _ in range(k):
  v=np.minimum(cur[:,None],cost).mean(0);v[ids]=np.inf
  j=v.argmin();ids.append(j);cur=np.minimum(cur,cost[:,j])
 return ids
# Freeze bandwidth and smoothness before testing. No target tuning.
def smooth(x,e):
 K=np.exp(-.5*((x[:,None]-x[:25])/.28)**2)
 return K[25:]@np.linalg.solve(K[:25]+.08*np.eye(25),e)
# Two matched-magnitude shifts and controls. Estimate whether updating the output bias helps.
for seed in range(1600,1800):
 r=np.random.default_rng(seed)
 x=r.uniform(-1,1,625);u=x+r.normal(0,.025,len(x))
 c=center(x);a=r.uniform(0,2*np.pi,len(x)); sign=r.choice([-1,1],len(x))
 for site,d in [('stable',0),('bias',5*sign[0]),('switch',5*sign),('slope',7*u),('mixed',np.where(r.random(len(x))<.8,5,-5)),('small',2)]:
  h=steering(center(u)+d)+steering(37-13*u)*(.55*np.exp(1j*a))[:,None]
  power=abs(h)**2+1e-5
  P=(10*np.log10(power.max(1)[:,None]/power)).clip(0,20)
  for n in [10,25]:
   z=c[:n]; L=P[:n]; e=L.argmin(1)-z
   cap=risk(L,z,8)
   loo=risk(L,z+(e.sum()-e)/(n-1),8)
   base=risk(P[25:],c[25:],8); updated=risk(P[25:],c[25:]+e.mean(),8)
   rows.append([seed,site,n,cap,loo,base,updated,cap>1,cap>1 and loo<=1,cap>1 and abs(e.mean())>3])
df=pd.DataFrame(rows,columns='seed site n cap loo base updated residual cv offset'.split())
df.to_csv('runs.csv',index=False)
for n,g in df.groupby('n'):
 print(n,g.groupby('site').mean().round(3))
 for key in ['residual','cv','offset']:
  v=np.where(g[key],g.updated,g.base)
  print(key,g[key].sum(),(v<=1).sum(),v.mean(),sum(g[key]&(g.updated>1)),sum((~g[key])&(g.updated<=1)&(g.base>1)))
