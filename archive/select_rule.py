import pandas as pd, numpy as np
# Diagnostic only. Rebuild pilot data and join to the fresh test losses.
src=open('Discovery05/test.py').read().split('   cap=risk')[0]
exec(src.replace('1600,1800','2200,2400')+"""
   def loss(i):
    keep=np.arange(n)!=i
    a=x[:n][keep]; y=e[keep]
    b=np.polyfit(a,y,1)
    m=y.mean()
    for _ in range(10):
     l=y[y<=m]; rgt=y[y>m]
     if not len(l)*len(rgt): break
     m=(l.mean()+rgt.mean())/2
    g=[l.mean(),rgt.mean()] if len(l)*len(rgt) else [m,m]
    d=B-z[i]
    return [L[i,np.argsort(dist)[:8]].min() for dist in (abs(d-np.polyval(b,x[i])),np.minimum(abs(d-g[0]),abs(d-g[1])))]
   scores=np.mean([loss(i) for i in range(n)],axis=0)
   rows.append([seed,site,n,*scores])
""")
df=pd.DataFrame(rows,columns='seed site n cv_linear cv_split'.split()).merge(pd.read_csv('split.csv'),validate='1:1')
df['selected']=np.where(df.cv_split<df.cv_linear,df.split,df.linear)
df['success']=df.selected<=1
df.to_csv('selection.csv',index=False)
print(df.groupby(['n','site']).agg({'selected':'mean','success':'sum'}))
