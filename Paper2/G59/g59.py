"""Frozen recorded-order accounting only. No raw recording access."""
import csv
import gzip
from pathlib import Path
import numpy as np

H=Path(__file__).resolve().parent
P=H.parent
G=['A','B','E','F','H','C1','C2']
Z=[np.load(P/s) for s in ('G55/order.npz','G57/ordernet.npz','G57/ordergp.npz')]
labels=['Tree variable','Tree common','Tuned kernel','Network 5+4','GP-EI 8+4']
lines=['MEASURED exploratory. Method | renew | miss % | no S4 % | max site % | max tower % | sites <=10% | readings | rounds | cost Q=1,10,20,50']
rows=[]
means={}
for i,label in enumerate(labels):
    for u in (0,1):
        towers=[]
        for g in G:
            if i<3:
                d=Z[0][g][:,:,u,i].mean(0)
                d=np.c_[d,np.ones(len(d))]
            else:
                d=Z[i-2][g][:,:,:,u].mean((0,1))
            assert d.shape==(dict(zip(G,[37,99,37,4,194,8,6]))[g],3)
            towers.append(d.mean(0))
            rows.extend((label,u,g,j+1,*v) for j,v in enumerate(d))
        sites=np.array(towers[:5]+[np.mean(towers[5:],0)])
        m,r,b=sites.mean(0)
        means[i,u]=r+14*b
        costs=means[i,u]+64*u/np.array([1,10,20,50])
        lines.append(f'{label:15} {u} {100*m:.3f} {100*np.delete(sites,3,0)[:,0].mean():.3f} {100*sites[:,0].max():.2f} {100*np.max(towers,0)[0]:.2f} {(sites[:,0]<=.1).sum()} {r:.3f} {b:.3f} {costs.round(3)}')
        if (i,u)==(3,1):
            assert round(m*100,1)==10.9
        if (i,u)==(4,0):
            assert round(m*100,1)==8.9
lines.append(f'Cost-only crossover Q, renewed network vs unrenewed GP-EI: {64/(means[4,0]-means[3,1]):.3f}')
with gzip.open(H/'results.csv.gz','wt') as f:
    w=csv.writer(f)
    w.writerow(['method','renew','tower','later_drive','miss','readings','rounds'])
    w.writerows(rows)
(H/'summary.txt').write_text('\n'.join(lines)+'\n')
print(*lines,sep='\n')
