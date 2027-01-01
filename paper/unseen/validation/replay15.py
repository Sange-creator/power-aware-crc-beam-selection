"""Plain-loop check of G65 on mixed drives. Needs the local recordings.
From Paper2: python3 ../paper/unseen/validation/replay15.py F C2"""
import sys,time; sys.path.insert(0,"G65")
import numpy as np, torch
import experiment as X
from experiment import g36, tasks, G, H, M
nets,pack,_=g36.world(64); rule=g36.rule(64); lim=np.load(H/"net4_sim_dev.npy")
def mine(d,p,w,cut,lims):
    """plain user-by-user loops; d = served loss (<=0), p = P(ok)"""
    T=d.shape[1]; out=[]
    p=np.clip(p.astype(float),1e-6,1-1e-6); s=np.log(p/(1-p))
    for i in range(s.shape[0]):
        for k in range(T): s[i,k]-=cut*4*(k+1)
    for ti,tol in enumerate((1.,.5)):
        c=[]
        for u in range(19):
            v=[s[u,k] for k in range(T) if d[u,k]<-tol]; c.append(min(v) if v else np.inf)
        row=[]
        for th in [sorted(c)[1],*lims[ti]]:
            m=r=0
            for a,u in zip(w,range(19,len(d))):
                for k in range(T):
                    if s[u,k]<th: n=4*(k+1); bad=-d[u,k]>tol; break
                else: n=64; bad=False
                m+=a*bad; r+=a*n
            row.append((m,r))
        out.append(row)
    return np.array(out)
@torch.no_grad()
def net(m,t):
    x,d,v=pack(t); read=torch.zeros_like(d,dtype=torch.bool); L=[];P=[]
    for i in range(13):
        z,s,y=m(dict(x,obs=read.float(),val=v*read))
        if i: L.append(d.gather(2,y.argmax(-1,keepdim=True))[...,0]);P.append(torch.sigmoid(s))
        if i<12: read=g36.choose(torch.softmax(torch.where(read,-1e9,z),-1),read,4,rule)
    return torch.stack(L,-1)[0].cpu().numpy(),torch.stack(P,-1)[0].cpu().numpy()
J=10
for g in sys.argv[1:]:
    st=time.time(); ref=np.load(H/f"net4_mixed_{g}.npy"); A=[]
    for j,(t,w) in enumerate(tasks(g,"mixed")[:J]):
        A.append(np.mean([mine(*net(m,t),w,.05,lim[r]) for r,m in enumerate(nets)],0))
    A=np.array(A); B=ref[:J][:,:,[0,2,3,4,5]]
    B=np.stack([np.stack([B[:,0,:,0],B[:,1,:,0]],1),B[...,1]],-1)
    print(g,"net max diff miss/readings",np.abs(A-B).max((0,1,2)),"mean 0.5dB local",A[:,1,0].mean(0),time.time()-st,flush=True)
    import baselines65 as Bx
    lim2=np.load(H/"ei4_sim_dev.npy"); ref=np.load(H/f"ei4_mixed_{g}.npy"); D=0
    for j,(t,w) in enumerate(tasks(g,"mixed")[:3]):
        d,p=Bx.ei(t,4); a=mine(d,p,w,Bx.Q.CUT["gp"],np.squeeze(lim2)); b=ref[j][:,[0,2,3,4,5]]
        D=max(D,np.abs(a-b[...,:2]).max())
    print(g,"GP-EI max diff",D,time.time()-st,flush=True)
    # list with climb, own version: read in rank order, then climb to neighbouring peak
    t=G.site(g); h=Bx.rest.Q.C.SET[g if g in Bx.M.M.DEV else "final 6"]["kernel"]; ref=np.load(H/f"list_mixed_{g}.npy"); D=[]
    for j in range(J):
        c,a,e,w=Bx.M.M.split6(g,1301,j); q=np.r_[a,e]
        rk=G.ranking(G.kernel(h,Bx.rest.Q.C.dev(g),t,c,q),h["stride"]); P=t["P"][q]; row=[]
        def walk(u,n):
            seen=set(rk[u,:n].tolist()); b=max(seen,key=lambda k:P[u,k])
            while True:
                seen|={k for k in(b-1,b+1) if 0<=k<64}; nb=max(seen,key=lambda k:P[u,k])
                if nb==b: break
                b=nb
            return 10*np.log10(P[u].max()/P[u,b]),len(seen)
        for tol in(1.,.5):
            need=[]
            for u in range(19):
                n=64
                while n>1 and walk(u,n-1)[0]<=tol: n-=1
                need.append(n)
            n=sorted(need)[17]; o=[walk(u,n) for u in range(19,len(q))]
            row.append((sum(x*(l>tol) for x,(l,_) in zip(w,o)),sum(x*r for x,(_,r) in zip(w,o))))
        D.append(row)
    D=np.array(D); print(g,"list max diff",np.abs(D-ref[:J,:,0,:2]).max((0,1)),"mean 0.5",D[:,1].mean(0),time.time()-st,flush=True)
