from pathlib import Path
import pandas as pd
df=pd.read_csv(Path(__file__).with_name('results.csv.gz'))
assert len(df)==2880 and not df.duplicated(['city','tower','split','rule','width']).any()
print(df.groupby(['rule','width'])[['reads','miss','fallback']].mean().round(5))
x=df[df.width==256]
m=x.groupby(['city','rule']).reads.mean().unstack()
print(m.round(2))
print('Leave-one-city-out nested savings vs Hybrid')
print((1-m.apply(lambda r:(m.Cost.sum()-r.Cost)/(m.Hybrid.sum()-r.Hybrid),axis=1)).round(4))
for h in (10,100,1000):
 print('setup plus requests',h,{k:round((19+(0 if k in ('Free','Point') else 25))*256+h*v) for k,v in m.mean().items()})
g=df[df.rule=='Hybrid']
p=g.pivot(index=['city','tower','split'],columns='width',values='reads')
print('Hybrid read costs by original fallback status')
print(p.groupby(g[g.width==64].set_index(['city','tower','split']).fallback).agg(['count','mean']))
print(p.groupby('city').mean())
