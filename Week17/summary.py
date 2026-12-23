from pathlib import Path
import pandas as pd
d=pd.read_csv(Path(__file__).with_name('results.csv.gz'))
assert len(d)==2000 and not d.duplicated(['site','rep','rule']).any()
print(d.groupby(['site','rule'])[['size','miss','match']].mean().round(4))
print('Paired N minus P size, distribution over refits')
p=d.pivot(index=['site','rep'],columns='rule',values='size')
print((p['N-APS']-p['P-named']).groupby('site').quantile([.025,.5,.975]).unstack().round(3))
print('P-named ratio, test matches only')
r=d[d.rule=='P-named'].groupby('site').ratio
print(r.quantile([.025,.5,.975]).unstack().assign(defined=r.count()).round(3))
