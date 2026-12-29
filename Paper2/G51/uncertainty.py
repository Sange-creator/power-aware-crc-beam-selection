"""Post hoc paired split bootstrap, conditional on the recorded data and fitted methods."""
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
arms=[]
for g in 'ABE':
    z=np.load(H/f'{g}.npz')
    arms.append(np.stack([z[k].reshape(100,-1,43).mean(1) for k in ('net4','tuned')]))
a=np.array(arms)
delta=a[:,0,:,5]-a[:,1,:,5]
print('per site cost gaps and MC SEs',delta.mean(1),delta.std(1,ddof=1)/10)
m=a.mean(0)
rng=np.random.default_rng(51)
weights=rng.multinomial(100,np.ones(100)/100,size=20000)/100
print('mean cost gap, percentile interval',delta.mean(),np.percentile(weights@delta.mean(0),[2.5,97.5]))
v=a[:,:,:,8::3].mean(2)
dif=100*(v[:,0]/v[:,1]-1)
print('site by case extremes at 14',dif.min(),dif.max())
b=weights@m[:,:,8::3]
ci=np.percentile(100*(b[0]/b[1]-1),[2.5,97.5],axis=0)
print('rate intervals at 14, 12 cases',ci)
