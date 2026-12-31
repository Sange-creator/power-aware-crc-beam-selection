"""Recount all G69 results by walking rounds, without the selection code."""
import csv
import gzip
import json
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
rules = json.loads((H.parent/'G68/frozen.json').read_text())
cities = ['columbus','g9_dhaka','g9_nairobi','g9_prague','sanfrancisco']
with gzip.open(H/'results.csv.gz','rt') as f:
    rows = list(csv.DictReader(f))
assert len(rows)==2160
lookup = {(r['rule'],r['city'],int(r['tower']),int(r['draw']),int(r['run'])):
          [float(r[k]) for k in ('miss','readings','fallback')] for r in rows}
with np.load(H/'traces.npz') as z:
    for i in range(180):
        ok,s = z[f'ok{i}'],z[f'score{i}']
        for name,rule in rules.items():
            limits = np.array(rule['thresholds'])
            cost = np.full(s.shape[:2],64)
            missed = np.zeros_like(cost,dtype=bool)
            for j in range(12):
                stop = (cost==64) & (s[:,:,j] < limits[:,j,None])
                cost[stop] = 4*(j+1)
                missed[stop] = ~ok[:,:,j][stop]
            for k in range(3):
                ref = lookup[name,cities[i//36],i//12%3,i%12,k]
                np.testing.assert_allclose(ref,[missed[k].mean(),cost[k].mean(),(cost[k]==64).mean()])
for name in rules:
    a = np.array([v for k,v in lookup.items() if k[0]==name]).reshape(5,36,3,3)
    print(name,'max single',a[:,:,:,0].max(),'worst draw',a[:,:,:,0].mean(2).max())
print('Verified all 2160 paired rows')
