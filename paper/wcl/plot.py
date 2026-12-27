import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
D=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
x=pd.read_csv(D/'results.csv.gz')
s=pd.read_csv(D/'sensitivity.csv.gz')
np.testing.assert_allclose(x[x.M==64].query('tol==0 or tol==1').K,s[s['rank']=='votes'].K)
p=x.pivot(index=['site','M','rep'],columns='tol',values='K')
assert np.all(np.diff(p,axis=1)<=0)
g=p[0]-p[1]
u=g.groupby(['site','M']).quantile([.025,.5,.975]).unstack()
u['ties']=(g==0).groupby(['site','M']).mean()
u.to_csv(D/'paired.csv')
fig,axs=plt.subplots(1,2,figsize=(3.46,1.9),sharey=True)
for ax,m in zip(axs,[64,16]):
 for i,color,ls in zip([1,2,3,4,7],['#004488','#bb5222','#008070','#673084','#272727'],['-','--','-.',':','-']):
    v=g.loc[i,m].to_numpy()
    t=np.arange(0,m+1)
    ax.step(t,[(v>k).mean() for k in t],where='post',lw=1,ls=ls,color=color,label=str(i))
 ax.set(xlim=(0,m),ylim=(0,1),xticks=np.linspace(0,m,5),xlabel='Beams saved',title=f'{m} beams')
 ax.grid(axis='y',lw=.3,alpha=.5)
 ax.tick_params(labelsize=7,pad=1)
axs[0].set_ylabel('Fraction saving more')
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=5,frameon=False,columnspacing=.8,handlelength=1.4,fontsize=7)
fig.subplots_adjust(left=.165,right=.967,bottom=.36,top=.88,wspace=.22)
fig.savefig(D/'saving.pdf')
