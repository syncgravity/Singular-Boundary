"""STATUS (2026-12-09): STOPPED AT VALIDATION, no production chain run.  V2a FAILS (T_eps(phi=0)=298.8 vs hard static 141.75, rel dev 1.11) and one force evaluation costs 48-70 s (dim ~3400);
see research/geometry/PF_P5_STAGE2_VALIDATION_STOP_2026_12_09.md.  V1 (force FD) was not completed at this cost.  Gates below are as pre-registered.

P5 script 03 -- STAGE 2: annealed (back-reacting) phason HMC with a smooth-weighted Dirac operator.  Pre-registered 2026-12-09 (user: 'proceed now with Stage 2').

SCOPE BOUNDARY: R=2.0 patch (961 sites in |x_par|<=2, |y|<=1.3; N_act ~ 241-275), TWO gate-grade regimes (kappa,m2)=(0.5,256),(5,256) only.  A NEW MODEL relative to 00-02: smooth-weighted Dirac
 H_ij = sqrt(n_i n_j) (i/2) gamma.nhat_ij exp(iA_ij), A_ij = g y_mid^T Omega (phi_j-phi_i) (same g and Omega as before; y_mid from the lattice y, not y+phi, as in 00-02), on all sites with n_i>EPS=1e-3.
 Back-reaction functional (smooth, site-weighted heat trace; its hard limit n->{0,1} is exactly the Stage 1 T over the active set):  T_eps(phi) = sum_{i: n_i>EPS} n_i tr[exp(-4 H^2)]_ii.
 Truncated at EPS (a site crossing EPS changes T by <= 4e-3: the sampled measure is exactly exp(-S_phi - lam T_eps)).  Exact analytic force through the eigendecomposition (divided-difference formula);
 no stochastic estimators.  No continuum Yang-Mills / mass-gap / OS claim.  A single radius says nothing about scale refinement (M2=M1^2).
COUPLING (stated before running).  lam has no physical scale from Stage 1, so two pre-fixed values per regime: lam_A = 1/sigma_T (sigma_T = std of T_eps in the lam=0 chain of the same script; = Stage 1's c=1, tests
 Stage 1's reweighting prediction against true annealed dynamics) and lam_B = 1 (unit coefficient of the spectral action Tr f(D/Lambda), Lambda=1/2, f(x)=exp(-x^2)).  No other lam is run.
GATES (fixed now):
 V1 force: analytic vs finite-difference relative error <= 1e-5 on random phi (6 components of the TOTAL action, lam=1).
 V2 static limit (kappa=1e3, m2=1e4, lam=1, g=production): (a) at phi=0 |T_eps - T_hard(Stage-1, hard active set, g=0)| / T_hard <= 1e-3; (b) HMC acceptance >= 0.60 and >=99% of samples have the static hard active set (N_act=241).
 V3 sampler: acceptance in [0.60,0.95] for a run to be gate-grade (step size retuned in burn-in as in 01); otherwise report-only.
 CHAINS: per regime, lam=0 chain (baseline, same seeds as Stage 1: 10+i) PROD trajectories, measure every 2; then lam_A and lam_B chains with identical settings/step size.
 OBSERVABLES (same three as Stage 1, never pooled): O1=<N_act> (hard active & |x|<=R), O2=<C(1)/C(0)> (boundary band |d|<0.15, ratio of ensemble means), O3=<A^2> (mean over hard-active links of (g A)^2); also <T_eps>, <T_eps/N_act>.
 Delta_O = <O>_lam - <O>_0; sigma from block bootstrap (blocks of 10 measurements) of both chains, combined in quadrature; z=Delta_O/sigma.
 CLASSIFICATION per gate-grade (regime, lam): DETECTED if any |z|>=3 (report which); COLLECTIVE if O2 >= 1/e AND z(O2)>=3 relative to the lam=0 baseline; else NULL.  A shift is called 'consistent with Stage 1'
 for lam_A when Delta N_act and Delta <A^2> have the Stage 1 c=1 sign and are within a factor 2 of Stage 1's reweighted value (research/evidence/PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json, extensive T).
 Wall-clock stop rule: if the measured seconds per trajectory x PROD exceeds 7200 s per chain, PROD is reduced (recorded in the output) rather than the gates relaxed.
Usage (dir with icosian_basis.npy xi.npy roots8.npy p5_design.npz): python3 03_annealed_smooth_hmc.py check | run [PROD]
"""
import importlib.util,os,sys,json,time,numpy as np
from scipy.sparse.csgraph import shortest_path
from scipy.linalg import eigh
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("p5","%s/00_phason_coupled_pilot.py"%HERE);p5=importlib.util.module_from_spec(sp);sp.loader.exec_module(p5)
Model,R=p5.Model,p5.R;m=p5.m
EPS=1e-3
ev=json.load(open(os.path.join(HERE,"../../evidence/PF_P5_PHASON_ENSEMBLE_PILOT.json")))
z_=np.load("p5_design.npz");C,U,H_=z_["C"],z_["U"],z_["H"]
Om=np.zeros((4,4));Om[0,1]=1;Om[1,0]=-1;Om[2,3]=1;Om[3,2]=-1
class Ann:
    def __init__(s,kap,m2,g,lam):
        s.M=Model(C,U,H_,kap,m2);s.g=g;s.lam=lam;M=s.M;s.I,s.J=M.I,M.J
        d=M.X[s.J]-M.X[s.I];nr=np.linalg.norm(d,axis=1,keepdims=True);dirs=d/np.where(nr>1e-15,nr,1.0)
        s.B=np.einsum("kc,cab->kab",dirs,np.array(m.GAMMA))*0.5j       # (K,4,4)
        s.v=(M.Y[s.I]+M.Y[s.J])/2@Om                                   # v_k = Om^T y_mid  (A = g v.dphi)
        s.dim=0;s.nT=0
    def T_and_grad(s,phi,grad=True):
        M=s.M;n,dn,_=M.nfun(phi);idx=np.where(n>EPS)[0];mm=len(idx);pos=-np.ones(M.N,int);pos[idx]=np.arange(mm);s.dim=4*mm
        ok=(pos[s.I]>=0)&(pos[s.J]>=0);I=s.I[ok];J=s.J[ok];a=pos[I];b=pos[J];sk=np.sqrt(n[I]*n[J]);vk=s.v[ok]
        A=s.g*np.einsum("kc,kc->k",vk,phi[J]-phi[I]);blk=(sk*np.exp(1j*A))[:,None,None]*s.B[ok]
        Hm=np.zeros((mm,4,mm,4),complex);Hm[a,:,b,:]=blk;Hm[b,:,a,:]=blk.conj().transpose(0,2,1);Hm=Hm.reshape(4*mm,4*mm)
        E,V=eigh(Hm);f=np.exp(-4*E**2);w4=np.repeat(n[idx],4);Kd=((np.abs(V)**2)*f).sum(1);T=float((w4*Kd).sum())
        if not grad:return T,None
        Nt=V.conj().T@(w4[:,None]*V);dE=E[:,None]-E[None,:];small=np.abs(dE)<1e-9;F=np.where(small,0.0,(f[:,None]-f[None,:])/np.where(small,1.0,dE));F=np.where(small,(-8*E*f)[:,None]*np.ones((1,len(E))),F)
        G=(V@(Nt*F))@V.conj().T;G4=G.reshape(mm,4,mm,4);Gji=G4[b,:,a,:]                  # (K,4,4): rows in b-block, cols in a-block
        q=np.einsum("kab,kba->k",Gji,blk);dA=-2*q.imag;gr=np.zeros_like(phi)
        np.add.at(gr,J,dA[:,None]*s.g*vk);np.add.at(gr,I,-dA[:,None]*s.g*vk)
        c=np.zeros(M.N);c[idx]=Kd.reshape(mm,4).sum(1);rq=np.zeros(M.N);np.add.at(rq,I,q.real);np.add.at(rq,J,q.real)
        ratio=dn/np.maximum(n,1e-30)[:,None];gr+=c[:,None]*dn   # explicit dT/dn_i * dn_i/dphi_i
        gr+=(rq[:,None])*ratio                                                                    # (sum_k Re q_k / n_i) * dn_i/dphi_i
        return T,gr
    def S_and_grad(s,phi):
        S,g=s.M.S_and_grad(phi)
        if s.lam==0:return S,g
        T,gt=s.T_and_grad(phi);return S+s.lam*T,g+s.lam*gt
    def hmc(s,phi,eps,L,rng):
        p=rng.normal(size=phi.shape);S0,g=s.S_and_grad(phi);H0=S0+0.5*(p**2).sum();q=phi.copy();p=p-0.5*eps*g
        for l in range(L):
            q=q+eps*p;S1,g=s.S_and_grad(q)
            if l<L-1:p=p-eps*g
        p=p-0.5*eps*g;H1=S1+0.5*(p**2).sum()
        if rng.random()<np.exp(min(0,H0-H1)):return q,True
        return phi,False
inR=lambda M:np.linalg.norm(M.X,axis=1)<=R+1e-9
def obs(a,phi,T):
    M=a.M;d=M.nfun(phi)[2];mk=(d>0)&inR(M);N=int(mk.sum());bd=np.where(mk&(np.abs(d)<0.15))[0];c0=c1=np.nan
    if len(bd)>5:
        Gd=shortest_path(M.Wm,unweighted=True,indices=bd)[:,bd];P=phi[bd];Pp=P@P.T;c0=float(np.diag(Pp).mean());s1=(Gd==1);c1=float(Pp[s1].mean()) if s1.sum() else np.nan
    okl=mk[M.I]&mk[M.J];A=a.g*np.einsum("kc,kc->k",a.v[okl],phi[M.J[okl]]-phi[M.I[okl]])
    return (N,c0,c1,float((A**2).mean()),T,T/max(N,1))
def check():
    out={};rng=np.random.default_rng(1)
    a=Ann(0.5,256.0,ev["k0.5_m256.0"]["g"],1.0);phi=rng.normal(size=(a.M.N,4))*0.15;S,g=a.S_and_grad(phi);err=0
    for _ in range(6):
        i=rng.integers(a.M.N);c=rng.integers(4);e=1e-6;p1=phi.copy();p1[i,c]+=e;p2=phi.copy();p2[i,c]-=e
        fd=(a.S_and_grad(p1)[0]-a.S_and_grad(p2)[0])/(2*e);err=max(err,abs(fd-g[i,c])/max(1e-8,abs(fd)+abs(g[i,c])))
    out["V1_rel_err"]=float(err);out["V1_dim"]=a.dim;print("V1",out,flush=True)
    # V2a
    a=Ann(1e3,1e4,0.0,1.0);phi0=np.zeros((a.M.N,4));T0,_=a.T_and_grad(phi0,False);mk=(a.M.nfun(phi0)[2]>0)&inR(a.M);idx=np.where(mk)[0];pos={i:n for n,i in enumerate(idx)}
    aa=[];bb=[]
    for i,j in zip(a.M.I,a.M.J):
        if mk[i] and mk[j]:aa.append(pos[i]);bb.append(pos[j])
    E=eigh(m.build_dirac(a.M.X[idx],np.array(aa),np.array(bb),np.zeros(len(aa))),eigvals_only=True);Th=float(np.exp(-4*E**2).sum())
    out["V2a"]=dict(T_eps=T0,T_hard=Th,rel=abs(T0-Th)/Th,N_hard=int(mk.sum()),dim=a.dim);print("V2a",out["V2a"],flush=True)
    # timing + V2b
    a=Ann(1e3,1e4,ev["k0.5_m256.0"]["g"],1.0);rng=np.random.default_rng(2);phi=np.zeros((a.M.N,4));eps=0.15/np.sqrt(a.M.m2+a.M.kappa*2*np.asarray(a.M.Wm.sum(1)).max());acc=0;same=0;ns=0;T=40;t0=time.time()
    base=((a.M.nfun(np.zeros((a.M.N,4)))[2]>0)&inR(a.M))
    for t in range(T):
        phi,ac=a.hmc(phi,eps,10,rng);acc+=ac
        if t>=10:mk=(a.M.nfun(phi)[2]>0)&inR(a.M);ns+=1;same+=int((mk==base).all())
    out["V2b"]=dict(acc=acc/T,frac_static=same/ns,sec_per_traj=(time.time()-t0)/T);print("V2b",out["V2b"],flush=True)
    json.dump(out,open("p5_stage2_check.json","w"),indent=1)
if __name__=="__main__":
    if sys.argv[1]=="check":check()
