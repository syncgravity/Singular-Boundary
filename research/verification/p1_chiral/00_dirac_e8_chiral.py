"""P1 script 00 -- chiral Dirac operator on the E8->H4 cut-and-project patch.

QUESTION (user, 2026-12-06): does counter-rotating (anti-self-dual) versus co-rotating
(self-dual) flux in R^4_par open a genuine spectral gap / chiral zero-mode structure for a
complex chiral fermion on the E8 model set, where bosonic SU(2) traces collapsed to real cosines?

OPERATOR (single-particle, graph Dirac):  H_xy = (i/2) gamma.n_xy exp(i A_xy), H_yx = H_xy^dagger,
  n_xy = unit physical (R^4_par) direction of link x->y, gamma_mu 4x4 Euclidean, gamma5 = diag(1,1,-1,-1).
  gamma5 H gamma5 = -H exactly (+-E spectrum).  Links = E8 roots joining model-set points (as in 11/12).
FLUX: constant 2-form F in R^4_par, A_xy = x_mid^T F d  (symmetric gauge; loop phase = F . area).
  SD  : F = B (e12+e34)/sqrt2   (co-rotating)         ASD: F = B (e12-e34)/sqrt2 (counter-rotating)
  ZERO: F = 0                   PURE: A = theta_y-theta_x (removable; must equal ZERO spectrum)
  RAND: F uniform on the sphere of 2-forms with Frobenius norm B (n_rand seeds)  -- equal-norm control
  Z4  : hypercubic patch, nearest-neighbour links, same families -- POSITIVE CONTROL (index theorem:
        SD and ASD must give chirality imbalance of near-zero modes of opposite sign).

OBSERVABLES (interior = |x_par| <= R_in, w_n = interior weight of eigenstate n, Wint = sum w_n):
  F0  = sum_{|E_n|<eps} w_n / Wint,  eps = EPS_FRAC * Emax(ZERO)       (near-zero interior weight)
  CHI = sum_{|E_n|<eps} <psi_n| P_int gamma5 |psi_n> / Wint            (chirality of near-zero modes)
  (the +-E symmetry makes a chirality imbalance meaningful only via the near-zero subspace.)

PRE-REGISTERED RULE (fixed before any run; applies per B in BS and per patch radius):
  GAP-OPENING claim for family f in {SD,ASD}:  F0(f) <= 0.5*F0(ZERO)  AND  z_RAND = (F0(f)-mean F0(RAND))
      / sd F0(RAND) <= -3  (n_rand>=10)  AND  the pure-gauge control reproduces F0(ZERO) within 1e-8 AND
      reproduces at both patch radii.
  CHIRAL-STRUCTURE claim: |CHI(SD)-CHI(ASD)| >= 0.1 AND the Z4 positive control shows opposite-sign CHI
      with |CHI|>=0.1 (otherwise the detector is not validated and no QC claim is made) AND z-score of
      CHI(f) against RAND (using |CHI|) >= 3.
  Any other outcome is recorded as NULL.  Window parameters (EPS_FRAC=0.05, R_in = 0.6 R) fixed here.
  Not tested: continuum limit, interactions, gauge dynamics, spectral action, inflation, phason field.
LIMITATIONS: naive (doubled) lattice fermions; open boundary; constant F is an external background, not
  a derived quasicrystal quantity.  Result concerns a single-particle operator only.
Usage: python3 00_dirac_e8_chiral.py validate | run   (cwd must hold cand.npy mask.npy roots8.npy)
Env: P1_R (patch radius, default 2.3), P1_BS ("0.1,0.2,0.4,0.8"), P1_NRAND (10), P1_OUT.
"""
import numpy as np, sys, os, json, time, itertools
from scipy.linalg import eigh
sig=[-1j*np.array(m) for m in ([[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]])]+[np.eye(2)]
G=[np.block([[np.zeros((2,2)),s],[s.conj().T,np.zeros((2,2))]]) for s in sig]
G5=np.diag([1,1,-1,-1]).astype(complex)
def e2(i,j):
    M=np.zeros((4,4)); M[i,j]=1; M[j,i]=-1; return M
FSD=(e2(0,1)+e2(2,3))/np.sqrt(2); FASD=(e2(0,1)-e2(2,3))/np.sqrt(2)
def rand_F(rng):
    v=rng.normal(size=6); v/=np.linalg.norm(v); M=np.zeros((4,4))
    for k,(i,j) in enumerate(itertools.combinations(range(4),2)): M+=v[k]*e2(i,j)
    return M*np.sqrt(2)/np.linalg.norm(M)*np.linalg.norm(FSD)   # Frobenius norm equal to FSD
def check_gamma():
    for a in range(4):
        for b in range(4):
            assert np.allclose(G[a]@G[b]+G[b]@G[a],2*(a==b)*np.eye(4))
        assert np.allclose(G5@G[a]+G[a]@G5,0)
check_gamma()

def e8_patch(R):
    cand=np.load("cand.npy"); mask=np.load("mask.npy"); R8=np.load("roots8.npy"); P=cand[mask]
    keyf=lambda x:tuple(np.round(x,5)); idx={keyf(x):i for i,x in enumerate(P)}
    inner=np.where(np.linalg.norm(P[:,:4],axis=1)<=R)[0]; pos={i:n for n,i in enumerate(inner)}
    I=[];J=[]
    for i in inner:
        for r in R8:
            j=idx.get(keyf(P[i]+r))
            if j is not None and j in pos and pos[j]>pos[i]: I.append(pos[i]);J.append(pos[j])
    return P[inner,:4],np.array(I),np.array(J)
def z4_patch(N):
    g=np.array(list(itertools.product(range(-5,6),repeat=4)),float)
    g=g[np.argsort(np.linalg.norm(g,axis=1),kind="stable")[:N]]
    idx={tuple(x):i for i,x in enumerate(g)}; I=[];J=[]
    for i,x in enumerate(g):
        for m in range(4):
            y=x.copy(); y[m]+=1; j=idx.get(tuple(y))
            if j is not None: I.append(i);J.append(j)
    return g,np.array(I),np.array(J)

def build(X,I,J,A):
    N=len(X); H=np.zeros((4*N,4*N),complex)
    d=X[J]-X[I]; n=d/np.linalg.norm(d,axis=1)[:,None]
    for k in range(len(I)):
        blk=0.5j*sum(n[k,m]*G[m] for m in range(4))*np.exp(1j*A[k])
        i,j=I[k],J[k]
        H[4*i:4*i+4,4*j:4*j+4]+=blk; H[4*j:4*j+4,4*i:4*i+4]+=blk.conj().T
    return H
def phase(X,I,J,F): return np.einsum("km,mn,kn->k",(X[I]+X[J])/2,F,X[J]-X[I])
def analyse(X,I,J,A,Rin,epsfrac,Emax0=None):
    H=build(X,I,J,A); E,V=eigh(H); N=len(X)
    inner=np.repeat(np.linalg.norm(X,axis=1)<=Rin,4)
    w=(np.abs(V)**2)[inner].sum(0); g5=np.einsum("in,ij,jn->n",V.conj(),np.diag(np.where(inner,np.tile(np.diag(G5).real,N),0)),V).real
    Emax=np.abs(E).max() if Emax0 is None else Emax0; eps=epsfrac*Emax; sel=np.abs(E)<eps
    return dict(F0=float(w[sel].sum()/w.sum()),CHI=float(g5[sel].sum()/w.sum()),Emax=float(Emax),nsel=int(sel.sum()),E=E),H
def families(X,I,J,B,nrand,rng,epsfrac,Rin):
    z=analyse(X,I,J,np.zeros(len(I)),Rin,epsfrac); Em=z[0]["Emax"]; out={"ZERO":z[0]}
    out["SD"]=analyse(X,I,J,phase(X,I,J,B*FSD),Rin,epsfrac,Em)[0]; out["ASD"]=analyse(X,I,J,phase(X,I,J,B*FASD),Rin,epsfrac,Em)[0]
    th=rng.uniform(0,2*np.pi,len(X)); out["PURE"]=analyse(X,I,J,th[J]-th[I],Rin,epsfrac,Em)[0]
    out["RAND"]=[analyse(X,I,J,phase(X,I,J,B*rand_F(rng)),Rin,epsfrac,Em)[0] for _ in range(nrand)]
    return out
def summarise(o):
    rF=np.array([r["F0"] for r in o["RAND"]]); rC=np.abs([r["CHI"] for r in o["RAND"]])
    zF=lambda f:(o[f]["F0"]-rF.mean())/max(rF.std(ddof=1),1e-12); zC=lambda f:(abs(o[f]["CHI"])-rC.mean())/max(rC.std(ddof=1),1e-12)
    return dict(F0={k:o[k]["F0"] for k in("ZERO","SD","ASD","PURE")},F0_rand_mean=float(rF.mean()),F0_rand_sd=float(rF.std(ddof=1)),
        CHI={k:o[k]["CHI"] for k in("ZERO","SD","ASD","PURE")},CHI_rand_absmean=float(rC.mean()),
        zF={"SD":float(zF("SD")),"ASD":float(zF("ASD"))},zCHI={"SD":float(zC("SD")),"ASD":float(zC("ASD"))},
        pure_vs_zero=float(abs(o["PURE"]["F0"]-o["ZERO"]["F0"])),Emax=o["ZERO"]["Emax"],nsel=o["SD"]["nsel"])

def validate():
    rng=np.random.default_rng(0); X,I,J=e8_patch(1.6); print("validate patch N=",len(X),"links=",len(I))
    A=rng.uniform(0,6,len(I)); H=build(X,I,J,A); print("Hermitian err",np.abs(H-H.conj().T).max())
    g5=np.kron(np.eye(len(X)),G5); print("chiral err |g5 H g5 + H|",np.abs(g5@H@g5+H).max())
    E0=eigh(build(X,I,J,np.zeros(len(I))),eigvals_only=True); th=rng.uniform(0,6,len(X))
    Ep=eigh(build(X,I,J,th[J]-th[I]),eigvals_only=True); print("pure-gauge spectral diff",np.abs(E0-Ep).max())
    # flux check: triangle loop phase = F.area for the symmetric gauge
    x0,x1,x2=rng.normal(size=(3,4)); F=rand_F(rng)
    ph=lambda a,b:(a+b)/2@F@(b-a); loop=ph(x0,x1)+ph(x1,x2)+ph(x2,x0); area=0.5*(x1-x0)@F@(x2-x0)*2
    print("loop phase",loop,"vs F.area",area)
    assert abs(abs(loop)-abs(area))<1e-9
    print("Emax zero",abs(E0).max(),"; spectrum symmetric:",np.abs(np.sort(E0)+np.sort(E0)[::-1]).max())
def run():
    R=float(os.environ.get("P1_R",2.3)); BS=[float(b) for b in os.environ.get("P1_BS","0.1,0.2,0.4,0.8").split(",")]
    nr=int(os.environ.get("P1_NRAND",10)); eps=0.05; res={"R":R,"BS":BS,"epsfrac":eps,"nrand":nr}; rng=np.random.default_rng(1)
    X,I,J=e8_patch(R); Rin=0.6*R; res["E8"]={"N":len(X),"links":len(I)}; print("E8 patch N",len(X),"links",len(I),flush=True)
    Z,ZI,ZJ=z4_patch(len(X)); Rz=0.6*np.linalg.norm(Z,axis=1).max(); res["Z4"]={"N":len(Z),"links":len(ZI)}
    for name,(P,II,JJ,ri) in {"E8":(X,I,J,Rin),"Z4":(Z,ZI,ZJ,Rz)}.items():
        res[name]["by_B"]={}
        for B in BS:
            t=time.time(); res[name]["by_B"][str(B)]=summarise(families(P,II,JJ,B,nr,rng,eps,ri))
            s=res[name]["by_B"][str(B)]; print(name,"B",B,"F0",{k:round(v,4) for k,v in s["F0"].items()},"rand",round(s["F0_rand_mean"],4),"+-",round(s["F0_rand_sd"],4),"CHI",{k:round(v,3) for k,v in s["CHI"].items()},"zF",s["zF"],"zCHI",s["zCHI"],f"{time.time()-t:.0f}s",flush=True)
    out=os.environ.get("P1_OUT","p1_dirac_result.json"); json.dump(res,open(out,"w"),indent=1); print("wrote",out)
if __name__=="__main__": {"validate":validate,"run":run}[sys.argv[1]]()
