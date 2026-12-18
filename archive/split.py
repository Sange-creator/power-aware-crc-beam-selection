# Reuse the reviewed Discovery05 channel, with fresh seeds.
from pathlib import Path
src=Path("Discovery05/test.py").read_text().split("   rows.append")[0]
exec(src.replace("1600,1800","2200,2400")+"""
   # Compare a single block against two centers, learned from pilot errors.
   m=e.mean()
   for _ in range(10):
    left=e[e<=m]; right=e[e>m]
    if not len(left)*len(right): break
    m=(left.mean()+right.mean())/2
   groups=[left.mean(),right.mean()] if len(left)*len(right) else [m,m]
   delta=B[None,:]-c[25:,None]
   # Equal distance to nearest mode. Exactly eight distinct beams.
   ids=np.argsort(np.minimum(abs(delta-groups[0]),abs(delta-groups[1])),axis=1)[:,:8]
   split=np.take_along_axis(P[25:],ids,1).min(1).mean()
   b=np.linalg.lstsq(np.column_stack([np.ones(n),x[:n]]),e,rcond=None)[0]
   linear=risk(P[25:],c[25:]+b[0]+b[1]*x[25:],8)
   rows.append([seed,site,n,base,linear,split])
""")
df=pd.DataFrame(rows,columns='seed site n frozen linear split'.split())
df.to_csv('split.csv',index=False)
print(df.groupby(['n','site'])[['frozen','linear','split']].mean().round(3))
print((df[['linear','split']]<=1).groupby([df.n,df.site]).sum())
