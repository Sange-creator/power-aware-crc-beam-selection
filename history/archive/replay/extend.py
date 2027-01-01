s=open('test.py').read().split('   rows.append')[0].replace('1600,1800','1800,2000')
exec(s+"""
   X=np.column_stack([np.ones(len(x)),x]); A=X[:n]
   W=np.linalg.pinv(A); b=W@e
   err=e-A@b
   cvlinear=risk(L,z+e-err/(1-np.diag(A@W)),8)
   linear=risk(P[25:],c[25:]+X[25:]@b,8)
   for method,action in [('frozen',0),('always_linear',2),('cap_only',2 if cap>1 else 0),('screen',2 if cap>1 and cvlinear<=1 else 0),('choose',int(np.argmin([cap,loo,cvlinear])) if cap>1 else 0),('simple',2 if cap>1 and np.std(err)<1.5 else 0)]:
    rows.append([seed,site,n,method,action,[base,updated,linear][action]])
""")
df=pd.DataFrame(rows,columns='seed site n method action loss'.split())
df['success']=df.loss<=1;df['update']=df.action>0
df.to_csv('extended.csv',index=False)
print(df.groupby(['n','method']).agg({'loss':'mean','success':'sum','update':'sum'}))
print(df[df.n==25].pivot_table(index='site',columns='method',values='loss').round(3).to_string())
