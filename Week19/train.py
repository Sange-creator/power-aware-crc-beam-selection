"""Out-of-city cross-fitting. No model or normalization fitted on prediction cities."""
from pathlib import Path
import json,time
import numpy as np,pandas as pd, torch
from torch import nn
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score,roc_auc_score,brier_score_loss
D=Path(__file__).resolve().parent
torch.set_num_threads(1)
def network():
    return nn.Sequential(nn.Linear(27,32),nn.SiLU(),nn.Dropout(.2),nn.Linear(32,16),nn.SiLU(),nn.Dropout(.2),nn.Linear(16,1))
def neural(f,seed,X,y,Q,losses):
    torch.manual_seed(seed)
    model=network()
    opt=torch.optim.AdamW(model.parameters(),lr=.003)
    x,z=torch.tensor(X,dtype=torch.float32),torch.tensor(y,dtype=torch.float32)
    for epoch in range(40):
        total=0.
        for b in torch.randperm(len(x)).split(128):
            loss=nn.functional.binary_cross_entropy_with_logits(model(x[b]).flatten(),z[b])
            opt.zero_grad();loss.backward();opt.step()
            total+=loss.item()*len(b)
        losses.append([f,seed,epoch,total/len(x)])
    torch.save(model.state_dict(),D/f'fold{f}_seed{seed}.pt')
    with torch.no_grad():return model.eval()(torch.tensor(Q,dtype=torch.float32)).flatten().sigmoid().numpy()

def fit(df):
    cols=[c for c in df if c.startswith('x_')]
    assert len(cols)==27 and np.isfinite(df[cols]).all().all()
    y=df.fallback.to_numpy()
    pred=pd.DataFrame(index=df.index)
    losses=[]
    for f in range(3):
        te=(df.fold==f).to_numpy();tr=~te
        assert set(df.city[te]).isdisjoint(set(df.city[tr]))
        scaler=StandardScaler().fit(df.loc[tr,cols])
        X=scaler.transform(df.loc[tr,cols]);Q=scaler.transform(df.loc[te,cols])
        (D/f'fold{f}.json').write_text(json.dumps(dict(features=cols,mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),train=sorted(set(df.city[tr])),test=sorted(set(df.city[te]))),indent=2))
        pred.loc[te,'prevalence']=y[tr].mean()
        p=df.loc[te,'x_fail'].to_numpy()
        pred.loc[te,'binomial']=np.clip(1-(1-p)**19-19*p*(1-p)**18,0,1)
        for name,clf in [('logistic',LogisticRegression(C=1,max_iter=2000)),('forest',RandomForestClassifier(n_estimators=200,min_samples_leaf=40,random_state=19,n_jobs=1))]:
            pred.loc[te,name]=clf.fit(X,y[tr]).predict_proba(Q)[:,1]
        pred.loc[te,'MLP']=np.mean([neural(f,seed,X,y[tr],Q,losses) for seed in range(3)],0)
    pd.DataFrame(losses,columns=['fold','seed','epoch','BCE']).to_csv(D/'training.csv',index=False)
    assert pred.notna().all().all()
    return pred

def assess(df,pred):
    y=df.fallback.to_numpy().astype(bool)
    rows=[];scores=[]
    for rule in pred:
        p=pred[rule].to_numpy()
        flag=p>=.0035
        scores.append([rule,roc_auc_score(y,p),average_precision_score(y,p),brier_score_loss(y,p),flag[y].mean(),flag[~y].mean(),p.mean()])
    for rule,p in dict(coarse=np.zeros(len(df)),nested=np.ones(len(df)),**{k:pred[k].to_numpy() for k in pred}).items():
        for cutoff in [.0035,.05]:
            flag=p>=cutoff
            r=df[['fold','city','tower','split','fallback']].copy()
            r['policy']=rule;r['threshold']=cutoff;r['probability']=p;r['nested']=flag
            r['cost']=np.where(flag,df.r256,df.r64)
            r['miss']=np.where(flag,df.m256,df.m64)
            r['q']=np.where(flag,df.q256,df.q64)
            rows.append(r)
    d=pd.concat(rows,ignore_index=True)
    d.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    m=pd.DataFrame(scores,columns='rule AUC AP Brier sensitivity FPR forecast'.split())
    m.to_csv(D/'prediction.csv',index=False)
    print('fallback',y.sum(),len(y),y.mean())
    print(m.round(5).to_string(index=False))
    print(d.groupby(['threshold','policy'])[['nested','cost','miss']].mean().round(6))
    a=d[d.threshold==.0035]
    mean=a.groupby('policy').cost.mean()
    rival=mean.drop('MLP').idxmin()
    city=a.groupby(['city','policy']).cost.mean().unstack()
    miss=a.groupby(['city','policy']).miss.mean().unstack()
    city.to_csv(D/'city_cost.csv');miss.to_csv(D/'city_miss.csv')
    print('city costs',city.round(3).to_string())
    print('MLP city misses',miss.MLP.round(4).to_dict())
    print('best control',rival,'saving',1-mean.MLP/mean[rival])
    print('vs coarse',1-mean.MLP/mean.coarse,'vs nested',1-mean.MLP/mean.nested)
    print('setup + 1000 requests', (44*256+1000*mean).round(1).to_dict())
    idx=np.random.default_rng(19).integers(0,len(city),(10000,len(city)))
    for name in sorted({rival,'coarse','nested'}):
        z=1-city.MLP.to_numpy()[idx].sum(1)/city[name].to_numpy()[idx].sum(1)
        loo=1-(city.MLP.sum()-city.MLP)/(city[name].sum()-city[name])
        print(name,'city bootstrap',np.percentile(z,[2.5,97.5]),'LOO',loo.min(),loo.max())
if __name__=='__main__':
    t=time.time()
    df=pd.read_csv(D/'episodes.csv.gz')
    assess(df,fit(df))
    print('seconds',time.time()-t)
