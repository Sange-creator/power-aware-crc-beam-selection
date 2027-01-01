"""Variable codebook ranker. No query measurements or calibration labels in features."""
import numpy as np
import torch
from torch import nn

class Ranker(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.Sequential(nn.Linear(14,32),nn.SiLU())
        self.head=nn.Sequential(nn.Linear(96,32),nn.SiLU(),nn.Linear(32,1))

    def forward(self,x):
        h=self.embed(x)
        return self.head(torch.cat([h,h.mean(1,keepdim=True).expand_as(h),
                                     h.amax(1,keepdim=True).expand_as(h)],-1)).squeeze(-1)

def features(angles,r,a,cr,ca,context):
    # Each row represents one candidate in the actual codebook.
    da=a[:,None]-ca
    dr=r[:,None]-cr
    u=(dr/14.6)**2+(np.deg2rad(da)*r[:,None]/.46)**2
    w=1/np.sqrt(1+u)
    w/=w.sum(1,keepdims=True)
    rel=context-context.max(1,keepdims=True)
    power=10**(rel/5)
    kernel=w@power
    delta=(angles[None,:]-a[:,None])/10
    near=np.argmin(u,1)
    local=np.exp(-.5*np.minimum(u,100)/10)
    local/=local.sum(1,keepdims=True)
    good=(rel>=-1).astype(float)
    feats=[delta,abs(delta),np.exp(-delta**2),np.exp(-10*delta**2),
           angles[None,:]/45,np.log1p(r[:,None])/5,np.log1p(u.min(1,keepdims=True))/10,
           kernel, w@good, local@power, power[near], power.mean(0,keepdims=True),
           (w@rel)/10, (w@context)/20]
    return torch.from_numpy(np.stack(np.broadcast_arrays(*feats),-1).astype('float32')),kernel

def budgets(before,cal):
    threshold=np.sort(cal)[17]
    return np.maximum(1,(before<=threshold).sum(1))

def before_mass(prob):
    return np.c_[np.zeros(len(prob)),np.cumsum(prob[:,:-1],axis=1,dtype=np.float64)]
