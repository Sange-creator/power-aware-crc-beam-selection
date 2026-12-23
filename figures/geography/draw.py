from pathlib import Path
import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection,LineCollection
from matplotlib.patches import Rectangle,Wedge
D=Path(__file__).resolve().parent
data=json.loads((D/'scene.json').read_text())
ink='#102b39'; teal='#007667';blue='#265ab5';sub='#455e69';orange='#ffad39'
fig=plt.figure(figsize=(16,11),facecolor='#f9f9f5')
def t(x,y,s,size=13,col=ink,b=False,align='left'):
    fig.text(x/1600,1-y/1100,s,fontsize=size,color=col,va='center',ha=align,weight='bold' if b else 'normal')
def box(x,y,w,h,col):
    fig.add_artist(Rectangle((x/1600,1-(y+h)/1100),w/1600,h/1100,transform=fig.transFigure,color=col,lw=0,zorder=-1))
t(53,41,'WIRELESS RESEARCH     /     NEPAL                                      RAY2    +    CONFORMAL BEAM SEARCH',11,teal,True)
t(1547,41,'SIMULATED RADIO NETWORK',11,sub,True,'right')
t(50,100,'How a beam predictor moves from Kathmandu to Pokhara',29,ink,True)
t(53,151,'The model learns from 12 cities. At a new tower, local sweeps guide the search while the neural network weights stay fixed.',14,sub)
for j,(scene,title,desc,col) in enumerate(zip(data,['Kathmandu','Pokhara'],['01   /   TRAINING EXAMPLE','02   /   NEW CITY TEST'],[teal,blue])):
    x=52+j*760
    t(x,209,title,22,ink,True)
    t(x+734,210,desc,11,col,True,'right')
    ax=fig.add_axes([x/1600,1-767/1100,734/1600,520/1100])
    cx,cy=scene['center'];w=530;h=520*w/734
    ax.set(xlim=(cx-w/2,cx+w/2),ylim=(cy-h/2,cy+h/2));ax.axis('off')
    ax.add_patch(Rectangle((cx-w/2,cy-h/2),w,h,fc='#e7e9e4'))
    for color,delta in [('#c4cec9',1.7),('#ffffff',0)]:
        for road,k in scene['roads']:
            lw=5 if k in ['primary','secondary','trunk'] else 3 if k in ['tertiary','residential'] else 1
            ax.add_collection(LineCollection([road],colors=color,lw=lw+delta,zorder=2))
    ax.add_collection(PolyCollection(scene['buildings'],facecolors='#bdc8c8',edgecolors='#94a7ab',linewidths=.35,zorder=3))
    tx=np.array(scene['tx']);a=np.degrees(scene['angle'])
    ax.add_patch(Wedge(tx,200,a-60,a+60,facecolor=col,alpha=.10,zorder=4))
    ax.add_patch(Wedge(tx,200,a-60,a+60,fill=False,ec=col,ls=(0,(4,4)),lw=1.2,zorder=5))
    u=np.array(scene['users']);ax.scatter(*u.T,s=3.8,c=col,alpha=.73,lw=0,zorder=6)
    ax.scatter(*tx,s=245,c=ink,ec='white',lw=2,zorder=7);ax.scatter(*tx,s=64,c=orange,lw=0,zorder=8)
    ax.text(.951,.93,'↑\nN',transform=ax.transAxes,color=ink,weight='bold',ha='center',va='center',bbox=dict(fc='white',ec='none',pad=5),zorder=9)
    ax.add_patch(Rectangle((.02,.023),.21,.066,fc='white',transform=ax.transAxes,zorder=9))
    ax.plot([.037,.037+50/w],[.055,.055],color=ink,lw=2,transform=ax.transAxes,zorder=10)
    ax.text(.144,.055,'50 m',fontsize=10,transform=ax.transAxes,va='center',zorder=10,color=ink)
    la,lo=scene['geo']
    t(x,792,f'Tower 01    {la:.5f}° N   {lo:.5f}° E',11,sub)
    t(x+734,792,f"{len(u):,} receiver positions",11,col,True,'right')
t(53,835,'◉   Simulated tower',12,ink,True)
t(300,835,'●   Simulated receivers',12,teal,True)
t(596,835,'Dashed outline   120° sector, 200 m radius',12,sub)
t(1547,835,'Gray buildings   /   White roads',12,sub,False,'right')
box(0,866,1600,178,ink)
for i,(head,body) in enumerate([
('01    Simulate','Trace 256 beam powers at each\nposition using building geometry.'),
('02    Train Ray2','Learn to rank beams from maps,\nlocation and nearby sweeps.'),
('03    Adapt locally','Use 25 sweeps as context and\n19 separate sweeps to calibrate.'),
('04    Evaluate','Count readings and how often\npower loss exceeds 1 dB.')]):
    x=52+i*383
    t(x,914,head,15,'#80e1ce' if i<2 else '#a7caff',True)
    t(x,981,body,12,'white')
t(52,1071,'Map data © OpenStreetMap contributors (ODbL)   •   One simulated tower per scene. Positions are planned samples, not field measurements.',10.5,sub)
for fmt in ['png','pdf']:fig.savefig(D/('Nepal-beam-search.'+fmt),dpi=170)
fig.savefig(D/'preview.png',dpi=55)
