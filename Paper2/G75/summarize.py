from pathlib import Path
import csv,gzip,json
import numpy as np
h=Path(__file__).resolve().parent
spec=json.loads((h/'frozen.json').read_text())
with gzip.open(h/'results.csv.gz','rt') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==5400
methods=['adaptive','fixed','kernel','geometry','frequency']
metrics='readings loss miss parent_loss coverage_loss'.split()
cities=sorted(set(n[:-2] for n in spec['dev']))
assert all(sum(n[:-2]==c for n in spec['dev'])==3 for c in cities)
v=np.full((2,5,5,3,12,3,5),np.nan)
users={}
for r in rows:
    k=int(r['K'])
    i=(34,64).index(k); j=methods.index(r['method'])
    t=int(r['tower'][-1]);c=cities.index(r['city']); d=int(r['draw']); s=int(r['seed'])-7501
    assert r['tower']==r['city']+'_'+str(t)
    assert np.isnan(v[i,j,c,t,d,s]).all()
    assert 1<=int(r['min_reads'])<=float(r['readings'])<=int(r['max_reads'])<=k and int(r['rounds'])==1
    assert users.setdefault((c,t,d),int(r['users']))==int(r['users'])
    v[i,j,c,t,d,s]=[float(r[m]) for m in metrics]
assert np.isfinite(v).all()
np.testing.assert_allclose(v[...,3],v[...,1]+v[...,4],atol=2e-6)
assert (v[1,...,4]==0).all()
assert np.all(v[:,2:]==v[:,2:,:,:,:,:1,:])
city=v.mean((3,4,5))
mean=city.mean(2)
print('SIMULATED G75 | one round | paired test requests per size and seed',sum(users.values()))
print('K method readings loss_dB miss_pct worst_city_pct parent_loss_dB coverage_loss_dB')
for i,k in enumerate([34,64]):
    for j,name in enumerate(methods):
        b,l,m,p,g=mean[i,j]
        print(k,name,f'{b:.3f} {l:.4f} {100*m:.3f} {100*city[i,j,:,2].max():.3f} {p:.4f} {g:.4f}')
    print('city | readings / miss % in order',*methods)
    for j,c in enumerate(cities):
        print(c,*[f'{x[0]:.2f}/{100*x[2]:.2f}' for x in city[i,:,j]])
    for j,seed in enumerate((7501,7502,7503)):
        x=v[i,0,:,:,:,j].mean((0,1,2))
        print('adaptive seed',seed,'readings %.3f miss %.3f%%'%(x[0],100*x[2]))
    print('adaptive savings % vs fixed and best non-neural',*[round(100*(1-mean[i,0,0]/a),2) for a in (mean[i,1,0],mean[i,2:,0].min())])
print('joint performance gate',bool(np.all(mean[:,0,2]<=.10) and np.all(mean[:,0,0]<mean[:,2:,0].min(1))))
