"""Shared loader for E8-X-GRAV (scripts 12 and 13): the verified-complete patch R <= 5.09 (N = 12001), exact window depth and links.
Run from the directory with the e8_inputs arrays and e8x_window_exact.json (as for 07).  Scope: finite patches; no continuum/OS/mass-gap statement."""
import os,json,time,numpy as np
from scipy.spatial import cKDTree
here=os.path.dirname(os.path.abspath(__file__))
def load():
    src=open(os.path.join(here,"07_z5_slice_exact.py")).read().split('out["S3"]=')[0]
    g={"__file__":os.path.join(here,"07_z5_slice_exact.py"),"__name__":"s07"};exec(compile(src,"07_head","exec"),g)
    R8,E,eq,Vy,U,Uc,qm=[g[k] for k in ("R8","E","eq","Vy","U","Uc","qm")]
    cand=np.load("cand.npy");mask=np.load("mask.npy");P=cand[mask];P=P[np.linalg.norm(P[:,:4],axis=1)<=5.09+1e-7]
    n=eq[:,:4];b=eq[:,4];rin=float((-b).min())                      # unit normals; inside: n.y + b <= 0
    def depth(Y):return np.min(-(Y@n.T+b[None,:]),axis=1)
    d=depth(P[:,4:]);N=len(P)
    key=lambda x:tuple(np.round(x,4))
    tree=cKDTree(P);I=[];J=[];RC=[]
    xl=np.round((R8[:,:4]**2).sum(1),4);short=xl.min()
    for ri,r in enumerate(R8):
        idx=tree.query(P+r,distance_upper_bound=1e-4)[1];ok=idx<N;ii=np.where(ok)[0];jj=idx[ok];m=jj>ii
        I.append(ii[m]);J.append(jj[m]);RC.append(np.full(m.sum(),int(np.isclose(xl[ri],short))))
    I=np.concatenate(I);J=np.concatenate(J);RC=np.concatenate(RC)   # RC = 1 for the short root class (|x|^2 = 1 - sqrt5/5), 0 for long
    # each undirected link appears once per root pair (r and -r): keep unique
    pr=np.unique(np.stack([I,J,RC],1),axis=0);I,J,RC=pr[:,0],pr[:,1],pr[:,2]
    return dict(P=P,X=P[:,:4],Y=P[:,4:],N=N,I=I,J=J,RC=RC,omega_raw=d,rin=rin,omega=np.clip(d/rin,0,None),depth=depth,R8=R8,U=U,Uc=Uc,qm=qm,eq=eq)
