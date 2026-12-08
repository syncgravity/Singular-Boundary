"""P5 script 01 -- QUENCHED dynamical phason-window pilot ensemble (pre-registered 2026-12-07 22:48 MT; regimes and notes approved by the user).

SCOPE BOUNDARY (recorded before running): a quenched phason-window pilot at R=2.0.  No back-reaction of the Dirac spectrum on phi.  No continuum Yang-Mills,
mass-gap, or OS-positivity claim.  Model, coupling A_ij=g y_mid^T Omega (phi_j-phi_i), Omega=e12+e34 (C5-invariant, vanishes for uniform phi) from 00_phason_coupled_pilot.py.
REGIMES: (kappa,m2) = (0.5,256), (5.0,256), (0.5,64) [step size retuned during burn-in to hit acceptance in [0.60,0.95]].
PROTOCOL (fixed before running):
 1. g-linearity sanity check (closes D3 note): on one configuration of regime 1, log k(4)-k(4)_static at g in {1e-3,1e-2}; ratio of deviations ~100 => quadratic, ~10 => linear.
 2. Production g per regime: g = 0.10 / rms(A at g=1) measured on the first 10 post-burn-in configurations, then fixed (target sqrt<A^2> in 0.05-0.15 rad).
 3. Burn-in 150 trajectories with step-size adaptation (acc<0.6: eps*=0.8; acc>0.95: eps*=1.15, every 20), then eps fixed.  Production T=PROD trajectories, measure every SKIP.
 4. Measurements per configuration (active set = hard active & |x|<=R): N_act, Dirac k(1),k(4),n0 with real A ("real"), with A=0 on the same set ("noA"), and with the ACTIVE-COUNT-MATCHED
    variance-matched Gaussian link-noise null ("null": same sampled mask, A_ij iid N(0, <A^2>_pooled)); also boundary phi correlation C(r)/C(0), r=1..3 graph distance, among boundary-band
    sites (|d|<0.15), giving xi_dW (xi>1 link iff C(1)/C(0)>1/e).
 5. Gates (fixed): sampler OK iff acceptance in [0.60,0.95]; collective flips iff xi_dW>1 link; claim iff |<k4>_real-<k4>_null| >= 3 sigma (sigma from the paired per-configuration difference, tau_int-corrected)
    at BOTH stiffness points (kappa=0.5 and 5.0 at m2=256), same for n0 or k1 reported but k4 is the primary observable (pre-fixed); else bounded NULL.
Usage (dir with icosian_basis.npy xi.npy roots8.npy p5_design.npz): python3 01_phason_ensemble.py [PROD] [SKIP]
"""
import importlib.util,os,sys,json,time,numpy as np
from scipy.sparse.csgraph import shortest_path
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("p5",os.path.join(HERE,"00_phason_coupled_pilot.py"));p5=importlib.util.module_from_spec(sp);sp.loader.exec_module(p5)
Model,d0stats,tau_int,R=p5.Model,p5.d0stats,p5.tau_int,p5.R
PROD=int(sys.argv[1]) if len(sys.argv)>1 else 600;SKIP=int(sys.argv[2]) if len(sys.argv)>2 else 5
z=np.load("p5_design.npz");C,U,H=z["C"],z["U"],z["H"]
def inR(M):return np.linalg.norm(M.X,axis=1)<=R+1e-9
def Arms1(M,phi,mask):
    idx=np.where(mask)[0];pos=-np.ones(M.N,int);pos[idx]=np.arange(len(idx));ok=mask[M.I]&mask[M.J];gi=M.I[ok];gj=M.J[ok]
    Om=np.zeros((4,4));Om[0,1]=1;Om[1,0]=-1;Om[2,3]=1;Om[3,2]=-1
    A=np.einsum("km,mn,kn->k",(M.Y[gi]+M.Y[gj])/2,Om,phi[gj]-phi[gi]);return A
def d0_noise(M,mask,sig,rng):
    # same as d0stats but A iid Gaussian(0,sig^2) per active link
    idx=np.where(mask)[0];pos={i:n for n,i in enumerate(idx)};a=[];b=[]
    for i,j in zip(M.I,M.J):
        if mask[i] and mask[j]:a.append(pos[i]);b.append(pos[j])
    a=np.array(a);b=np.array(b);A=rng.normal(size=len(a))*sig
    from scipy.linalg import eigh
    E=eigh(p5.m.build_dirac(M.X[idx],a,b,A),eigvals_only=True);Em=np.abs(E).max()
    return dict(k1=float(np.exp(-E**2).mean()),k4=float(np.exp(-4*E**2).mean()),n0=float((np.abs(E)<0.05*Em).mean()))
def run(kap,m2,rng_seed,do_lin=False):
    M=Model(C,U,H,kap,m2);rng=np.random.default_rng(rng_seed);phi=rng.normal(size=(M.N,4))/np.sqrt(m2)
    eps=0.15/np.sqrt(m2+kap*2*np.asarray(M.Wm.sum(1)).max());L=10;res=dict(kappa=kap,m2=m2,eps0=eps);t0=time.time()
    a=0;n=0
    for t in range(int(os.environ.get("P5_BURN",150))):
        phi,ac=M.hmc(phi,eps,L,rng);a+=ac;n+=1
        if n==20:
            r=a/n;eps*=0.8 if r<0.6 else (1.15 if r>0.95 else 1.0);a=0;n=0
    res["eps"]=eps;res["burn_sec"]=time.time()-t0;print(kap,m2,"burn done eps",eps,"%.0fs"%res["burn_sec"],flush=True)
    st=d0stats(M,np.zeros((M.N,4)),0.0,(M.nfun(np.zeros((M.N,4)))[2]>0)&inR(M));res["static"]=st
    # g calibration
    ar=[]
    for t in range(10):
        phi,_=M.hmc(phi,eps,L,rng);mk=(M.nfun(phi)[2]>0)&inR(M);ar.append(np.mean(Arms1(M,phi,mk)**2))
    g=0.10/np.sqrt(np.mean(ar));res["g"]=float(g);print("g",g,flush=True)
    if do_lin:
        mk=(M.nfun(phi)[2]>0)&inR(M);b=d0stats(M,phi,0.0,mk)["k4"];dv={gg:d0stats(M,phi,gg,mk)["k4"]-b for gg in (1e-3,1e-2)}
        res["g_linearity"]=dict(dk4=dv,ratio=float(dv[1e-2]/dv[1e-3]) if dv[1e-3]!=0 else None,note="ratio~100 quadratic, ~10 linear");print("lin",res["g_linearity"],flush=True)
    acc=0;rows=[];Nact=[];Cr=[[],[],[],[]];Aall=[]
    for t in range(PROD):
        phi,ac=M.hmc(phi,eps,L,rng);acc+=ac
        mk=(M.nfun(phi)[2]>0)&inR(M);Nact.append(int(mk.sum()))
        if t%SKIP==0:
            real=d0stats(M,phi,g,mk);noA=d0stats(M,phi,0.0,mk);Asq=float(np.mean((g*Arms1(M,phi,mk))**2))
            Aall.append(Asq);rows.append(dict(N=real["N"],real=real,noA=noA,Asq=Asq,mask=mk))
            # boundary correlation
            d=M.nfun(phi)[2];bd=np.where(mk&(np.abs(d)<0.15))[0]
            if len(bd)>5:
                Gr=shortest_path(M.Wm,unweighted=True,indices=bd);Gd=Gr[:,bd];P=phi[bd];Pp=P@P.T
                for r in range(4):
                    sel=(Gd==r)
                    if r==0:sel=np.eye(len(bd),dtype=bool)
                    if sel.sum()>0:Cr[r].append(float(Pp[sel].mean()))
        if t%100==0:print(kap,m2,"t",t,"acc %.2f"%(acc/(t+1)),"%.0fs"%(time.time()-t0),flush=True)
    sigp=float(np.sqrt(np.mean(Aall)))
    rn=np.random.default_rng(rng_seed+99)
    for r in rows:r["null"]=d0_noise(M,r.pop("mask"),sigp,rn)
    res["acc"]=acc/PROD;res["Nact_mean"]=float(np.mean(Nact));res["Nact_sd"]=float(np.std(Nact));res["tau_int_Nact"]=tau_int(Nact);res["rms_A"]=sigp
    res["xi"]=dict(C=[float(np.mean(c)) if c else None for c in Cr],C1_over_C0=(float(np.mean(Cr[1])/np.mean(Cr[0])) if Cr[1] and Cr[0] else None))
    out={}
    for obs in ("k1","k4","n0"):
        re=np.array([r["real"][obs] for r in rows]);nu=np.array([r["null"][obs] for r in rows]);na=np.array([r["noA"][obs] for r in rows])
        df=re-nu;tau=tau_int(df) if len(df)>10 else 1.0;se=float(df.std(ddof=1)*np.sqrt(tau/len(df)))
        dn=re-na;sn=float(dn.std(ddof=1)*np.sqrt(max(1.0,tau_int(dn))/len(dn)))
        out[obs]=dict(real=float(re.mean()),null=float(nu.mean()),noA=float(na.mean()),real_minus_null=float(df.mean()),se=se,sigma=float(df.mean()/se) if se>0 else None,
                      real_minus_noA=float(dn.mean()),se_noA=sn,sigma_noA=float(dn.mean()/sn) if sn>0 else None,tau_pairs=tau)
    res["obs"]=out;res["n_meas"]=len(rows);res["sec"]=time.time()-t0;return res
if __name__=="__main__":
    out={}
    for i,(kap,m2) in enumerate(((0.5,256.0),(5.0,256.0),(0.5,64.0))[:int(os.environ.get("P5_NREG",3))]):
        out[f"k{kap}_m{m2}"]=run(kap,m2,10+i,do_lin=(i==0))
        json.dump(out,open("p5_ensemble.json","w"),indent=1);print("DONE",kap,m2,out[f"k{kap}_m{m2}"]["obs"]["k4"],flush=True)
