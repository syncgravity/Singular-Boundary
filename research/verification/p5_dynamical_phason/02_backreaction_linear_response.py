"""P5 script 02 -- STAGE 1: annealed back-reaction screening by reweighting + linear response on the QUENCHED phason ensemble (pre-registered 2026-12-08 03:06 MT).

SCOPE BOUNDARY: quenched phason sampler at R=2.0 (N_act ~ 241-275); reweighting only re-scores configurations already visited, so it cannot find new metastable phason phases, and a single
radius says nothing about scale refinement (M2=M1^2).  No continuum Yang-Mills, mass-gap or OS claim.  The model is that of 00/01 (hard-active Dirac, A_ij=g y_mid^T Omega (phi_j-phi_i)).
DESIGN. Same sampler, same regimes (kappa,m2) = (0.5,256),(5,256),(0.5,64), same production g and step size eps as the recorded ensemble (read from
 research/evidence/PF_P5_PHASON_ENSEMBLE_PILOT.json), same seeds (10+i), 150 burn-in, PROD=1000 trajectories, a measurement every SKIP=2 (500 configs per regime).  phi configurations are SAVED
 (npz in the working directory, not committed).  Back-reaction functional T(phi)=Tr exp(-4 D^2[phi]) = sum_n exp(-4 E_n^2) on the hard active set with the real A (production g).
 Annealed measure ~ exp(-S_phi - lam*T).  For c in {0.1,0.3,1.0}: lam=c/sigma_T (sigma_T = quenched std of T, per regime).  Weights w=exp(-lam (T-Tbar)).
OBSERVABLES (three, reported separately, never pooled): O1=<N_act>; O2=<C(1)/C(0)> (boundary-band |d|<0.15 phi correlation at graph distance 1 over distance 0; ratio of weighted ensemble means);
 O3=<A^2> (mean over active links of (g*A)^2).  Report: ESS fraction=(sum w)^2/(n sum w^2); reweighted shift dO=<O>_w-<O>_0; linear response dO_LR=-lam*cov_0(O,T); agreement of dO and dO_LR;
 sigma of dO from a block bootstrap (blocks of 10 consecutive measurements, 400 resamples; blocks span the autocorrelation time).  z = dO/sigma.
PRE-REGISTERED CLASSIFICATION (per regime that passes the sampler gate acceptance in [0.60,0.95], i.e. (0.5,256) and (5,256); (0.5,64) acc 0.45 is REPORT-ONLY, not gate-grade):
 NEGLIGIBLE: at c=1.0 with ESS>=30%, |z|<1 for ALL three observables  => close p5 as bounded NULL for back-reaction at R=2.0, leaving multi-radius inflation/RG (M2=M1^2) as the single open frontier (separate campaign).
 TRIGGERED:  some observable has |z|>=3 at the largest c with ESS>=30%  => proceed to Stage 2 (smooth-weighted annealed HMC, with D3-style static-limit validation first).
 INCONCLUSIVE: ESS<30% at c=1.0 and no |z|>=3 at any c with ESS>=30%.
 MARGINAL (ADDED here because the three outcomes above are not exhaustive; stated before the run): ESS>=30% at c=1.0, all |z|<3 but at least one |z|>=1 at c=1.0 => no Stage 2; report per-observable which moved; counts as bounded.
 Per-observable table is the result; a verdict is the worst case across the two gate-grade regimes (TRIGGERED > MARGINAL > INCONCLUSIVE > NEGLIGIBLE), but the observable-level pattern (e.g. A^2 moves, N_act and C(1)/C(0) flat)
 is reported alongside it, never flattened.  Linear response is first order about lam=0; disagreement between dO and dO_LR at c=1 flags curvature/heavy tails and is reported.
AMENDMENT (written before the full run, after a 30-configuration smoke run showed N_act strongly anti-correlated with T): T=Tr exp(-4D^2)=sum_n exp(-4E_n^2) is EXTENSIVE (~ 4 N_act k(4)), so
 its covariance with O1=N_act is partly volume bookkeeping, not dynamics.  The pre-registered primary functional above is kept and classified exactly as written.  A companion INTENSIVE functional
 T/N_act (= 4 k(4)) is added, classified by the same rules ('verdict_intensive').  Stage 2 is warranted only if the TRIGGERED outcome survives with the intensive functional or is carried by O2/O3; a
 TRIGGERED primary carried ONLY by O1 and absent for T/N_act is reported as 'volume-only' and does not by itself justify Stage 2 (the user decides).
Usage (dir with icosian_basis.npy xi.npy roots8.npy p5_design.npz): python3 02_backreaction_linear_response.py [PROD] [SKIP]
"""
import importlib.util,os,sys,json,time,numpy as np
from scipy.sparse.csgraph import shortest_path
from scipy.linalg import eigh
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("p5","%s/00_phason_coupled_pilot.py"%HERE);p5=importlib.util.module_from_spec(sp);sp.loader.exec_module(p5)
Model,R=p5.Model,p5.R
PROD=int(sys.argv[1]) if len(sys.argv)>1 else 1000;SKIP=int(sys.argv[2]) if len(sys.argv)>2 else 2
ev=json.load(open(os.path.join(HERE,"../../evidence/PF_P5_PHASON_ENSEMBLE_PILOT.json")))
z=np.load("p5_design.npz");C,U,H=z["C"],z["U"],z["H"]
inR=lambda M:np.linalg.norm(M.X,axis=1)<=R+1e-9
Om=np.zeros((4,4));Om[0,1]=1;Om[1,0]=-1;Om[2,3]=1;Om[3,2]=-1
def Tfun(M,phi,mask,g):
    idx=np.where(mask)[0];pos=-np.ones(M.N,int);pos[idx]=np.arange(len(idx));ok=mask[M.I]&mask[M.J];gi=M.I[ok];gj=M.J[ok]
    A=g*np.einsum("km,mn,kn->k",(M.Y[gi]+M.Y[gj])/2,Om,phi[gj]-phi[gi])
    E=eigh(p5.m.build_dirac(M.X[idx],pos[gi],pos[gj],A),eigvals_only=True);return float(np.exp(-4*E**2).sum()),float((A**2).mean())
def sample(kap,m2,seed):
    key="k%s_m%s"%(kap,m2);g=ev[key]["g"];eps=ev[key]["eps"];M=Model(C,U,H,kap,m2);rng=np.random.default_rng(seed);phi=rng.normal(size=(M.N,4))/np.sqrt(m2);L=10
    for t in range(int(os.environ.get("P5_BURN",150))):phi,_=M.hmc(phi,eps,L,rng)
    acc=0;rec=[];t0=time.time();PH=[]
    for t in range(PROD):
        phi,a=M.hmc(phi,eps,L,rng);acc+=a
        if t%SKIP==0:
            mk=(M.nfun(phi)[2]>0)&inR(M);T,A2=Tfun(M,phi,mk,g);d=M.nfun(phi)[2];bd=np.where(mk&(np.abs(d)<0.15))[0];c0=c1=np.nan
            if len(bd)>5:
                Gd=shortest_path(M.Wm,unweighted=True,indices=bd)[:,bd];P=phi[bd];Pp=P@P.T;c0=float(np.diag(Pp).mean());s1=(Gd==1);c1=float(Pp[s1].mean()) if s1.sum() else np.nan
            rec.append((int(mk.sum()),c0,c1,A2,T));PH.append(phi.copy())
        if t%250==0:print(key,t,"acc %.2f"%(acc/(t+1)),"%.0fs"%(time.time()-t0),flush=True)
    np.savez_compressed("p5_stage1_phi_%s.npz"%key,phi=np.array(PH));return np.array(rec),acc/PROD,g,eps
def wmean(x,w):return float((w*x).sum()/w.sum())
def stats(rec,c,rng,intensive=False):
    N,c0,c1,A2,T=rec.T
    if intensive:T=T/N
    sT=T.std(ddof=1);lam=c/sT;w=np.exp(-lam*(T-T.mean()));n=len(T);ess=float(w.sum()**2/(w**2).sum()/n)
    def obs(idx,w_):
        return np.array([wmean(N[idx],w_),wmean(c1[idx],w_)/wmean(c0[idx],w_),wmean(A2[idx],w_)])
    ok=~(np.isnan(c0)|np.isnan(c1));idx=np.arange(n)
    base=np.array([N.mean(),np.nanmean(c1)/np.nanmean(c0),A2.mean()]);rw=np.array([wmean(N,w),wmean(np.where(ok,c1,0),w*ok)/wmean(np.where(ok,c0,0),w*ok),wmean(A2,w)])
    lr=np.array([-lam*np.cov(N,T)[0,1],np.nan,-lam*np.cov(A2,T)[0,1]])
    # LR for ratio via delta method on weighted means
    lr[1]=(-lam*np.cov(np.where(ok,c1,np.nanmean(c1)),T)[0,1])/np.nanmean(c0)-np.nanmean(c1)/np.nanmean(c0)**2*(-lam*np.cov(np.where(ok,c0,np.nanmean(c0)),T)[0,1])
    B=10;nb=n//B;bs=[]
    for _ in range(400):
        ii=np.concatenate([np.arange(b*B,(b+1)*B) for b in rng.integers(0,nb,nb)]);Ni,c0i,c1i,A2i,Ti=N[ii],c0[ii],c1[ii],A2[ii],T[ii];wi=np.exp(-lam*(Ti-Ti.mean()));oki=~(np.isnan(c0i)|np.isnan(c1i))
        bs.append([wmean(Ni,wi)-Ni.mean(),wmean(np.where(oki,c1i,0),wi*oki)/wmean(np.where(oki,c0i,0),wi*oki)-np.nanmean(c1i)/np.nanmean(c0i),wmean(A2i,wi)-A2i.mean()])
    se=np.std(bs,axis=0,ddof=1);d=rw-base
    return dict(c=c,lam=float(lam),ESS=ess,quenched=base.tolist(),dO=d.tolist(),dO_LR=lr.tolist(),se=se.tolist(),z=(d/se).tolist())
if __name__=="__main__":
    out={};rng=np.random.default_rng(0)
    for i,(kap,m2) in enumerate(((0.5,256.0),(5.0,256.0),(0.5,64.0))[:int(os.environ.get("P5_NREG",3))]):
        rec,acc,g,eps=sample(kap,m2,10+i);key="k%s_m%s"%(kap,m2);Tm,Ts=rec[:,4].mean(),rec[:,4].std(ddof=1)
        out[key]=dict(acc=acc,g=g,eps=eps,n=len(rec),T_mean=float(Tm),T_sd=float(Ts),gate_grade=bool(0.60<=acc<=0.95),obs_names=["N_act","C1/C0","A2"],
                      stats=[stats(rec,c,rng) for c in (0.1,0.3,1.0)],stats_int=[stats(rec,c,rng,True) for c in (0.1,0.3,1.0)])
        np.save("p5_stage1_rec_%s.npy"%key,rec)
        for s in out[key]["stats"]:print(key,"c",s["c"],"ESS %.2f"%s["ESS"],"dO",np.round(s["dO"],5),"LR",np.round(s["dO_LR"],5),"z",np.round(s["z"],2),flush=True)
        json.dump(out,open("p5_stage1.json","w"),indent=1)
    # classification (primary: extensive T; companion: intensive T/N_act)
    def classify(v,k):
        s1=v[k][2];okc=[s for s in v[k] if s["ESS"]>=0.30];big=any(abs(zz)>=3 for s in okc for zz in s["z"])
        if big:return "TRIGGERED"
        if s1["ESS"]<0.30:return "INCONCLUSIVE"
        return "NEGLIGIBLE" if all(abs(zz)<1 for zz in s1["z"]) else "MARGINAL"
    order=["TRIGGERED","MARGINAL","INCONCLUSIVE","NEGLIGIBLE"]
    for k,name in (("stats","verdict"),("stats_int","verdict_intensive")):
        cls=[]
        for key,v in out.items():
            if key.startswith("verdict") or not v["gate_grade"]:continue
            v["class_"+k]=classify(v,k);cls.append(v["class_"+k]);print("CLASS",k,key,v["class_"+k],flush=True)
        out[name]=min(cls,key=order.index) if cls else None
    json.dump(out,open("p5_stage1.json","w"),indent=1);print("VERDICT",out["verdict"],"INTENSIVE",out["verdict_intensive"])
