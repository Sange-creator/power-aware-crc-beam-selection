"""Exploratory consecutive-drive checks on frozen measured summaries."""
import csv
import gzip
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
towers = ['A','B','E','F','H','C1','C2']
lines = ['MEASURED, exploratory. Percent misses. Start is indexed from 1 among later drives.']
rows = []
table = (H.parents[1]/'paper/unseen/tab_order.tex').read_text().splitlines()
for name, file, arm in [('Network','net',0),('Network','net',2),('GP-EI','gp',0),('GP-EI','gp',2),('Fixed search','fixed',0)]:
    z = np.load(H.parent/('G22/results.npz' if file=='fixed' else f'G44/{file}.npz'))
    renewal = 'yes' if arm else 'no'
    means = []
    for g in towers:
        v = z['roll0_'+g][:,:,2,0].mean(0) if file=='fixed' else z[g][:,:,:,arm,0].mean((0,1))
        assert v.ndim==1 and np.all((v>=0)&(v<=1))
        means.append(v.mean())
        w = np.array([v[i:i+10].mean() for i in range(len(v)-9)])
        for i, m in enumerate(v):
            rows.append((name,renewal,g,i+1,m,w[i] if i<len(w) else ''))
        stats = 'ineligible'
        if len(w):
            assert np.allclose(w,np.convolve(v,np.ones(10)/10,'valid'))
            stats = f'max {100*w.max():.1f} start {1+w.argmax()} above 12% {sum(w>0.12+1e-12)}/{len(w)}'
        lines.append(f'{name} renewal {renewal} {g} n={len(v)} mean {100*v.mean():.1f} {stats}')
    row = next(x for x in table if x.startswith(f'{name} & {renewal} &'))
    assert [f'{100*x:.1f}' for x in means[:5]+[np.mean(means[5:])]] == row.split(' & ')[2:8]
with gzip.open(H/'results.csv.gz','wt',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['method','renewal','tower','later_drive','miss_fraction','ten_drive_fraction_starting_here'])
    writer.writerows(rows)
(H/'summary.txt').write_text('\n'.join(lines)+'\n')
print(*lines,sep='\n')

# Post hoc reviewer check. Match draw counts only, without assuming identical draws.
with np.load(H.parent/'G22/results.npz') as z:
    sensitivity=['Post hoc fixed search, first 10 draws (4 at H), no renewal.']
    for g in towers:
        v=z['roll0_'+g][:(4 if g=='H' else 10),:,2,0].mean(0)
        if len(v)>=10:
            w=np.convolve(v,np.ones(10)/10,'valid')
            sensitivity.append(f'{g} max {100*w.max():.3f}% above 12% {sum(w>.12+1e-12)}/{len(w)}')
(H/'sensitivity.txt').write_text('\n'.join(sensitivity)+'\n')
