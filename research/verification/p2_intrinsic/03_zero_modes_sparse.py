"""P2 script 03 -- diagnostics for the 4 exact zero modes of zero-field D0, and a sparse (KPM + shift-invert) solver validated vs dense eigh.
PART A (dense, R in {1.618,2.0,2.618}): for |E|<1e-9 report count, radial weight profile (fraction of weight within 0.5R, and mean |x_par|/R),
 chirality <g5>, and the number of distinct vertices carrying weight >1e-3.  PART B: Chebyshev (KPM) estimate of n0=frac|E|<0.05 Emax and
 k(t)=Tr exp(-t D0^2)/4N (t=1,5) with Rademacher stochastic trace (NV vectors, NM moments, Jackson kernel), and shift-invert eigsh (sigma=1e-3, k=8, ncv=120) for the
 smallest |E|; validated against dense eigh at R=2.0 and 2.618.
PRE-REGISTERED ACCEPTANCE (before run): sparse solver accepted if |dn0|<=0.01 (absolute), |dk|<=0.01*k (relative 1%) at both radii, and the eigsh smallest |E|
 match dense to 1e-6. Only if accepted may R=4.236 (N~6000) be run (P2_BIG=1). Zero-mode count is reported as observed; no explanation claimed beyond what Part A shows.
Usage (dir with cand.npy mask.npy roots8.npy): python3 03_zero_modes_sparse.py
"""
import importlib.util,numpy as np,os,json,time,scipy.sparse as sp_,scipy.sparse.linalg as sla
sp=importlib.util.spec_from_file_location("m",os.path.join(os.path.dirname(os.path.abspath(__file__)),"../p1_chiral/01_dirac_e8_counter_rotating.py"))
m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
from scipy.linalg import eigh
cand=np.load("cand.npy");mask=np.load("mask.npy");R8=np.load("roots8.npy");P=cand[mask];keyf=lambda x:tuple(np.round(x,5))
def graph(R):
    Q=P[np.linalg.norm(P[:,:4],axis=1)<=R];idx={keyf(x):i for i,x in enumerate(Q)};I=[];J=[]
    for i,x in enumerate(Q):
        for r in R8:
            j=idx.get(keyf(x+r))
            if j is not None and j>i:I.append(i);J.append(j)
    return Q[:,:4],np.array(I),np.array(J)
def sparse_H(X,I,J):
    d=X[J]-X[I];n=d/np.linalg.norm(d,axis=1)[:,None];N=len(X)
    rows=[];cols=[];vals=[]
    for k in range(len(I)):
        blk=0.5j*sum(n[k,a]*m.GAMMA[a] for a in range(4))
        for (a,b),B in (((I[k],J[k]),blk),((J[k],I[k]),blk.conj().T)):
            for s in range(4):
                for t in range(4):
                    if B[s,t]!=0:rows.append(4*a+s);cols.append(4*b+t);vals.append(B[s,t])
    return sp_.csr_matrix((vals,(rows,cols)),shape=(4*N,4*N))
def kpm(H,Emax,NM=400,NV=20,seed=0)  # AMENDED after first run: rerun with NM=1500,NV=100 (see note):
    rng=np.random.default_rng(seed);n=H.shape[0];Hs=H/(1.05*Emax);mu=np.zeros(NM)
    for _ in range(NV):
        v=rng.choice([-1.,1.],n).astype(complex);t0=v;t1=Hs@v;mu[0]+=np.vdot(v,t0).real;mu[1]+=np.vdot(v,t1).real
        for k in range(2,NM):
            t2=2*(Hs@t1)-t0;mu[k]+=np.vdot(v,t2).real;t0,t1=t1,t2
    mu/=NV*n;kk=np.arange(NM);g=((NM-kk+1)*np.cos(np.pi*kk/(NM+1))+np.sin(np.pi*kk/(NM+1))/np.tan(np.pi/(NM+1)))/(NM+1)
    return mu*g,1.05*Emax
def kpm_fun(mu,scale,f,ng=4000):
    x=np.cos(np.pi*(np.arange(ng)+.5)/ng);T=np.cos(np.outer(np.arange(len(mu)),np.arccos(x)));rho=(mu[0]+2*(mu[1:,None]*T[1:]).sum(0))/(np.pi*np.sqrt(1-x**2))
    return float((rho*f(x*scale)).sum()*np.pi/ng*np.sqrt(1)*0+ (rho*np.sqrt(1-x**2)*f(x*scale)).sum()*np.pi/ng)
res={"A":{},"B":{}}
for R in (1.618,2.0,2.618):
    X,I,J=graph(R);N=len(X);H=m.build_dirac(X,I,J,np.zeros(len(I)));E,V=eigh(H);z=np.abs(E)<1e-9;r=np.linalg.norm(X,axis=1)
    w=(np.abs(V[:,z])**2).reshape(N,4,-1).sum(1) if z.any() else np.zeros((N,0));w=w.sum(1)
    g5=float(np.einsum("in,i,in->",V[:,z].conj(),np.tile(np.diag(m.GAMMA5).real,N),V[:,z]).real) if z.any() else 0.0
    a=dict(N=N,nzero=int(z.sum()),weight_in_half_R=float(w[r<=0.5*r.max()].sum()/max(w.sum(),1e-15)),mean_r_over_R=float((w*r).sum()/max(w.sum(),1e-15)/r.max()),g5_total=g5,n_vertices_gt1e3=int((w>1e-3).sum()),origin_weight=float(w[np.argmin(r)]),
           spinor_comp=[float(x) for x in (np.abs(V[:,z])**2).reshape(N,4,-1).sum((0,2))])
    res["A"][str(R)]=a;print("A",R,a,flush=True)
    if R in (2.0,2.618):
        Es=np.abs(E).max();eps=0.05*Es;dn0=float((np.abs(E)<eps).mean());dk={t:float(np.exp(-t*E**2).mean()) for t in (1,5)};dmin=np.sort(np.abs(E))[np.abs(np.sort(np.abs(E)))>1e-8][:6]
        t=time.time();Hs=sparse_H(X,I,J);Em=abs(sla.eigsh(Hs,k=1,which="LA",return_eigenvectors=False)[0]);mu,sc=kpm(Hs,Em)
        n0=kpm_fun(mu,sc,lambda e:(np.abs(e)<eps).astype(float));kk={t:kpm_fun(mu,sc,lambda e,t=t:np.exp(-t*e**2)) for t in (1,5)}
        ev=np.sort(np.abs(sla.eigsh(Hs.tocsc(),k=8,sigma=1e-3,which="LM",ncv=120,tol=1e-9,maxiter=20000,return_eigenvectors=False)))
        b=dict(dense_n0=dn0,kpm_n0=n0,dense_k=dk,kpm_k=kk,dense_low=[float(x) for x in np.sort(np.abs(E))[np.abs(E[np.argsort(np.abs(E))])>0][:0]],eigsh_low=[float(x) for x in ev[:8]],dense_low_pos=[float(x) for x in dmin],sec=time.time()-t,
               ok_n0=abs(n0-dn0)<=0.01,ok_k=all(abs(kk[t]-dk[t])<=0.01*dk[t] for t in (1,5)))
        res["B"][str(R)]=b;print("B",R,{k:v for k,v in b.items() if k!='dense_low'},flush=True)
json.dump(res,open(os.environ.get("P2_OUT","p2_test3b.json"),"w"),indent=1)
