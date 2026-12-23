"""Post-hoc physical checks on simulated inputs only. No gate or parameter changes."""
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
for c in ('bharatpur','butwal'):
    for i in range(3):
        with np.load(D.parent/f'Sim/out/deepmimo/g18_{c}/g1_bs{i}_beams.npz') as z:
            x,y=z['xy'].astype(float).T
            line=z['los'].astype(bool)
            angle=np.rad2deg(np.arcsin(y/np.sqrt(x*x+y*y+(z['tx_height']-2)**2)))
            peak=np.linspace(-60,60,256)[z['power'].argmax(1)]
            print(c,i,'fraction in sector',np.mean(abs(np.degrees(np.arctan2(y,x)))<=60.0001),'LOS absolute angle errors, median and p90 degrees',np.percentile(abs(peak-angle)[line],[50,90]))
