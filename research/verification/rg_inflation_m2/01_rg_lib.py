"""rg_inflation_m2 script 01 -- LIBRARY (patch builders, sparse/dense Dirac D0, dense and KPM observables, Z^4 comparators).  Implements the pre-registered plan in 00_rg_inflation_plan.py unchanged.
SCOPE GUARDRAIL: scale-refinement behaviour of zero-field single-particle spectral observables of finite E8->H4 model-set patches; no continuum Yang-Mills, OS positivity or mass-gap claim.
Implementation notes (not plan changes): (i) KPM moments use the exact doubling identity mu_{2j}=2<v_j|v_j>-mu_0, mu_{2j+1}=2<v_{j+1}|v_j>-mu_1 (NM=400 moments from 200 matvecs; the estimator is identical to the plain recursion);
 (ii) the interior trace Tr[P f(D)] uses the 4*N_P unit vectors supported on P as probes (exact trace, Chebyshev truncation error only; no Hutchinson variance), 'probes supported on P' as in the plan; the whole-patch trace uses Rademacher probes;
 (iii) block-sparse (BSR 4x4) storage.  Dense/KPM observables are evaluated at t = 4 t~/dbar, dbar = 2 links/N.
Usage: imported by 02/03/04 (dir with cand.npy mask.npy roots8.npy)."""
import importlib.util,os,json,time,itertools,numpy as np,scipy.sparse as sp_,scipy.sparse.linalg as sla
from scipy.linalg import eigh
HERE=os.path.dirname(os.path.abspath(__file__))
_s=importlib.util.spec_from_file_location("m",os.path.join(HERE,"../p1_chiral/01_dirac_e8_counter_rotating.py"));m=importlib.util.module_from_spec(_s);_s.loader.exec_module(m)
G=np.array(m.GAMMA);PHI=(1+5**.5)/2;TOL=1e-7
RADII={'A':[1.0,PHI,PHI**2,PHI**3],'B':[2/PHI**2,2/PHI,2.0,2*PHI]}   # exact phi-ladder (the plan's decimals are labels)
TT=(0.25,1.0,4.0);keyf=lambda x:tuple(np.round(x,5))
cand=np.load("cand.npy");mask=np.load("mask.npy");R8=np.load("roots8.npy");P8=cand[mask]
def _links(Q,offs):
    idx={keyf(x):i for i,x in enumerate(Q)};I=[];J=[]
    for i,x in enumerate(Q):
        for r in offs:
            j=idx.get(keyf(x+r))
            if j is not None and j>i:I.append(i);J.append(j)
    return np.array(I,int),np.array(J,int)
def e8_patch(R):
    Q=P8[np.linalg.norm(P8[:,:4],axis=1)<=R+TOL];I,J=_links(Q,R8);return dict(X=Q[:,:4],I=I,J=J,R=R,kind="E8")
def z4_offsets(kind):
    rs=[np.array(r,float) for r in itertools.product((-1,0,1),repeat=4) if 1<=sum(c*c for c in r)<=(1 if kind=="C1" else 2)];return np.array(rs)
def z4_count(r2):
    n=int(np.floor(r2**.5))+1;g=np.array(list(itertools.product(range(-n,n+1),repeat=4)));return int((np.sum(g*g,1)<=r2).sum())
def z4_match(N):
    cs={r2:z4_count(r2) for r2 in range(0,60)};r2=min(cs,key=lambda k:abs(cs[k]-N));return r2,cs[r2]
def z4_patch(r2,kind):
    n=int(np.floor(r2**.5))+1;g=np.array(list(itertools.product(range(-n,n+1),repeat=4)),float);Q=g[np.sum(g*g,1)<=r2];I,J=_links(Q,z4_offsets(kind));return dict(X=Q,I=I,J=J,R=r2**.5,kind=kind)
def interior_mask(pt,Rin):return np.linalg.norm(pt["X"],axis=1)<=Rin+TOL
def sparse_H(pt):
    X,I,J=pt["X"],pt["I"],pt["J"];N=len(X);d=X[J]-X[I];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*np.einsum("kc,cab->kab",n,G);K=len(I);ar=np.arange(4)
    rows=np.concatenate([(4*I[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
    cols=np.concatenate([(4*J[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    vals=np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]);return sp_.csr_matrix((vals,(rows,cols)),shape=(4*N,4*N))
def dbar(pt):return 2*len(pt["I"])/len(pt["X"])
def tlist(pt):return {tt:4*tt/dbar(pt) for tt in TT} if len(pt["I"]) else {}
def dense_obs(pt,Pmask):
    N=len(pt["X"]);H=sparse_H(pt).toarray();E,V=eigh(H);NP=int(Pmask.sum());W2=(np.abs(V)**2).reshape(N,4,-1);wP=W2[Pmask].sum((0,1));wO=W2[np.linalg.norm(pt['X'],axis=1)<1e-9].sum((0,1));out={}
    for tt,t in tlist(pt).items():
        f=np.exp(-t*E**2);kt=float(f.mean());kP=float((f*wP).sum()/(4*NP)) if NP else None;ks=float((f*(1-wP)).sum()/(4*(N-NP))) if N>NP else None;out[str(tt)]=dict(t=t,k_tot=kt,k_P=kP,k_shell=ks,k_O=float((f*wO).sum()/4))
    pos=np.sort(np.abs(E)[np.abs(E)>1e-8]);lv=np.unique(np.round(pos,8));sp=np.diff(lv);r=None
    if len(sp)>20:
        lo,hi=int(.25*len(sp)),int(.75*len(sp));s=sp[lo:hi];r=float(np.mean(np.minimum(s[:-1],s[1:])/np.maximum(s[:-1],s[1:])))
    return dict(N=N,NP=NP,links=len(pt["I"]),dbar=dbar(pt),obs=out,nzero=int((np.abs(E)<1e-9).sum()),Emax=float(np.abs(E).max()),lowest_pos=float(pos[0]) if len(pos) else None,atas_r=r)
def _cheb_a(f,scale,NM,Ng=4000):
    th=np.pi*(np.arange(Ng)+.5)/Ng;a=(2/Ng)*(np.cos(np.outer(np.arange(NM),th))@f(scale*np.cos(th)));return a
def kpm_moments(Hb,scale,probes,ntr,NM=400,bs=64,deadline=None):
    mu=np.zeros(NM);Hs=Hb/scale;done=0
    for b0 in range(0,probes.shape[1],bs):
        V=probes[:,b0:b0+bs] if not callable(probes) else None
        v0=V;v1=Hs@v0;m0=np.vdot(v0,v0).real;m1=np.vdot(v0,v1).real;mu[0]+=m0;mu[1]+=m1;va=v0;vb=v1
        for j in range(1,NM//2):
            mu[2*j]+=2*np.vdot(vb,vb).real-m0;vn=2*(Hs@vb)-va;mu[2*j+1]+=2*np.vdot(vn,vb).real-m1;va,vb=vb,vn
            if deadline and j%25==0 and time.time()>deadline:raise TimeoutError
        done+=V.shape[1]
    kk=np.arange(NM);g=((NM-kk+1)*np.cos(np.pi*kk/(NM+1))+np.sin(np.pi*kk/(NM+1))/np.tan(np.pi/(NM+1)))/(NM+1);return mu/ntr*g
def kpm_obs(pt,Pmask,NV,NM=400,seed=0,wall=7200.0):
    t0=time.time();dl=t0+wall;Hb=sparse_H(pt).tobsr(blocksize=(4,4));N=len(pt["X"]);NP=int(Pmask.sum());n=4*N
    Em=abs(sla.eigsh(sp_.csr_matrix(Hb),k=1,which="LA",return_eigenvectors=False,tol=1e-6)[0]);scale=1.05*Em;rng=np.random.default_rng(seed);out={}
    Vt=rng.choice([-1.,1.],(n,NV)).astype(complex);mu_t=kpm_moments(Hb,scale,Vt,NV*n,NM,deadline=dl);del Vt;t1=time.time()-t0
    rows=np.where(np.repeat(Pmask,4))[0];Vp=np.zeros((n,len(rows)),complex);Vp[rows,np.arange(len(rows))]=1.0;mu_p=kpm_moments(Hb,scale,Vp,len(rows),NM,deadline=dl);del Vp
    oi=int(np.argmin(np.linalg.norm(pt['X'],axis=1)));Vo=np.zeros((n,4),complex);Vo[4*oi+np.arange(4),np.arange(4)]=1.0;mu_o=kpm_moments(Hb,scale,Vo,4,NM,deadline=dl)
    for tt,t in tlist(pt).items():
        f=lambda e,t=t:np.exp(-t*e**2);a=_cheb_a(f,scale,NM);kt=float(a[0]/2*mu_t[0]+(a[1:]*mu_t[1:]).sum());kP=float(a[0]/2*mu_p[0]+(a[1:]*mu_p[1:]).sum()) if NP else None
        ks=float((n*kt-4*NP*kP)/(n-4*NP)) if NP and N>NP else None;out[str(tt)]=dict(t=t,k_tot=kt,k_P=kP,k_shell=ks,k_O=float(a[0]/2*mu_o[0]+(a[1:]*mu_o[1:]).sum()))
    return dict(N=N,NP=NP,links=len(pt["I"]),dbar=dbar(pt),obs=out,NV=NV,NM=NM,Emax=float(Em),sec_total=time.time()-t0,sec_rademacher=t1)
