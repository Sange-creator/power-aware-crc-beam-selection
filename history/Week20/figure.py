"""Illustrate matched performance in the primary simulated 0.5 dB comparison."""
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

here = Path(__file__).resolve().parent
source = pd.read_csv(here/'city.csv')
main = source.query("sigma==0.5 and policy=='safe'")
colors = ['#0A6683','#B54826']
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
fig, axes = plt.subplots(1,2,figsize=(10,4.6))
fig.subplots_adjust(left=.15,top=.74,bottom=.2,right=.97,wspace=.18)
fig.text(.024,.92,'Noisy beam selection across five development cities',size=16,weight='bold')
fig.text(.024,.85,'SIMULATED    /    0.5 dB noise    /    256 beams    /    19 calibration users    /    one probe per round',color='#374957')
cities=['g9_nairobi','g9_prague','g9_dhaka','sanfrancisco','columbus']
for ax,metric,title,limit in zip(axes,['reads','fallback'],['Readings per request','Requests needing fallback'],[369,19]):
    for m,(name,label) in enumerate(zip(['net','count'],['Neural v1','BeamCount'])):
        y=np.arange(5)+(m-.5)*.32
        a=main[main.method==name].set_index('city').loc[cities,metric].values
        if metric=='fallback': a=a*100
        ax.barh(y,a,.28,label=label,color=colors[m])
        for x,iy in zip(a,y):
            ax.text(x+.016*limit,iy,f'{x:.1f}'+('%' if metric=='fallback' else ''),ha='left',va='center',size=9)
    ax.set_yticks(np.arange(5),['Nairobi','Prague','Dhaka','San Francisco','Columbus'] if metric=='reads' else ['']*5)
    ax.set_title(title,loc='left',size=11,weight='bold')
    ax.invert_yaxis()
    ax.set_xlim(0,limit)
    ax.set_xticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='y',length=0,pad=8)
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower left',bbox_to_anchor=(.015,.085),ncol=2,frameon=False)
fig.text(.024,.045,'Each fallback costs 72 initial probes plus 7 fresh sweeps of 256 beams. Means weight all three towers per city equally.',size=9,color='#374957')
fig.savefig(here/'primary.pdf')
fig.savefig(here/'primary.png',dpi=160)
