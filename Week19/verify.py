"""Replay all out-of-city neural forecasts and check paired cost and cutoff accounting."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd,torch
from train import D,network
def predict(frame,f):
    spec=json.loads((D/f'fold{f}.json').read_text())
    if set(spec['test'])!=set(frame.city) or set(spec['train'])&set(frame.city):raise ValueError('city leakage')
    x=(frame[spec['features']].values-spec['mean'])/spec['scale']
    preds=[]
    for seed in range(3):
        model=network()
        model.load_state_dict(torch.load(D/f'fold{f}_seed{seed}.pt',map_location='cpu',weights_only=True))
        with torch.no_grad():preds.append(model.eval()(torch.tensor(x,dtype=torch.float32)).sigmoid().flatten().numpy())
    return np.mean(preds,axis=0)
if __name__=='__main__':
    for filename in ['FROZEN','DESIGN']:
        for line in (D/filename).read_text().splitlines():
            key,p=line.split('  ',1)
            if hashlib.sha256(((D.parent if filename=='FROZEN' else D)/p).read_bytes()).hexdigest()!=key:raise ValueError(p)
    x=pd.read_csv(D/'episodes.csv.gz')
    idx=np.load(D/'indices.npy')
    d=pd.read_csv(D/'results.csv.gz')
    assert idx.shape==(3600,138) and len(x)==3600 and len(d)==50400
    assert not d.duplicated(['policy','threshold','city','tower','split']).any()
    assert (x.loc[x.fallback==1,'r64']==256).all() and (x.loc[x.fallback==1,'m64']==0).all()
    for (policy,threshold),z in d.groupby(['policy','threshold']):
        assert (z.nested==(z.probability>=threshold)).all()
        for k in ['city','tower','split']:np.testing.assert_array_equal(z[k],x[k])
        np.testing.assert_allclose(z.cost,np.where(z.nested,x.r256,x.r64))
        np.testing.assert_allclose(z.miss,np.where(z.nested,x.m256,x.m64))
    p=d[(d.policy=='MLP')&(d.threshold==.0035)].probability.to_numpy()
    for f,g in x.groupby('fold'):
        np.testing.assert_allclose(p[g.index],predict(g,f),rtol=1e-5,atol=1e-7)
    print('PASS: protocol and code hashes, 9 checkpoints, 3600 out-of-city forecasts, 50400 policy rows')
