"""P5 script 00 -- dynamical phason field on the E8->H4 candidate set: DESIGN + VALIDATION ONLY (no ensemble sweep).

MODEL (quenched pilot). Sites i = lattice points with |x_par|<=R, |y|<=YMAX (YMAX=1.3 so that phason excursions can bring sites into W).
Field phi_i in R^4_perp.  Window membership n_i = sigma(d(y_i+phi_i)/eta), d = smooth signed margin to the boundary of W:
 W is represented by a support-function polytope W~={y: u_k.y<=h_k}, h_k=max_{(p,y) in Voronoi cell} u_k.y by LP for K random unit u_k (exact LP, no approximation of the
 cell itself; the polytope is an outer approximation of W whose error is reported), d(y)=softmin_k(h_k-u_k.y) (beta=300; softmin bias <= ln K/beta = 0.024, reported), eta=0.05.  Hard membership = d>0.
Action S=kappa/2 sum_<ij> n_i n_j |phi_i-phi_j|^2 + m2/2 sum |phi_i|^2 (links = E8 root differences among sites).  QUENCHED: no Tr f(D/L) term in the sampling measure; so back-reaction
 of the spectrum on phi is NOT modelled here (planned annealed extension must be a separate pre-registered step).
Dirac coupling (measurement only): hard-active links (both ends d>0) carry H_ij=(i/2)gamma.n_ij exp(iA_ij), A_ij=g_phi (y_mid)^T Omega (phi_j-phi_i), Omega=e12+e34 (invariant under any
 rotation of the two perpendicular planes, hence under C5).  NOTE: the directive's 'omega_perp(r_i,r_j).(phi_j-phi_i)' is not a scalar as written; this is my interpretation (bilinear form of
 y_mid with the phason difference).  A constant phi gives A=0 (rigid shift = pure geometry).
SAMPLER: HMC with analytic gradients (gradient through n_i included).
PRE-REGISTERED GATES (set before any run):
 D1 window proxy: at phi=0 the hard active set of the proxy equals the exact-LP window set for ALL sites (0 disagreements) and the R=2.0 patch has N=241.
 D2 gradients: analytic vs finite-difference relative error <=1e-5 on random configs.
 D3 static limit (kappa=1e3, m2=1e4, g=0): >=99% of samples have exactly the static hard active set (N=241 in |x|<=2.0) and D0 spectra identical to static (k(1),k(4),n0 to 1e-10).
    With g=1e-3 the deviation of k(4) from static must scale linearly in g (report).  Note: kappa->inf alone does not pin phi (uniform mode set by m2), so the stiff limit uses large m2 as well.
 D4 sampler: HMC acceptance in [0.6,0.95] after tuning of step size, and integrated autocorrelation time of the hard active count N_act below 200 trajectories at the two ensemble
    parameter points (kappa,m2)=(0.5,4) and (5,4); otherwise redesign before any ensemble.
ENSEMBLE GATES (not executed here; fixed now): collective flips iff correlation length xi_dW>1 link spacing; claim iff <k(t)> or holonomy differs from a variance-matched Gaussian link-noise
 null (same <A^2> and <N_act>) by >=3 sigma at both stiffness points; else bounded NULL.
Usage (dir with icosian_basis.npy xi.npy roots8.npy): python3 00_phason_coupled_pilot.py design|pilot
"""
import importlib.util,numpy as np,os,sys,json,time,itertools
import scipy.sparse as sp_
from scipy.optimize import linprog
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("m",os.path.join(HERE,"../p1_chiral/01_dirac_e8_counter_rotating.py"));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
from scipy.linalg import eigh
phi_g=(1+5**.5)/2;phis=(1-5**.5)/2
R=2.0;YMAX=1.3;ETA=0.05;BETA=300.0;K=int(os.environ.get("P5_K",1500));rng0=np.random.default_rng(5)
B=np.load("icosian_basis.npy");u_,v_,k_=np.load("xi.npy");xi=(u_+v_*phi_g)/k_;xs=(u_+v_*phis)/k_
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E8m=np.hstack([np.array([emb(r,phi_g) for r in B])*np.sqrt(xi),np.array([emb(r,phis) for r in B])*np.sqrt(xs)])
R8=np.load("roots8.npy");n4=set()
for i in range(len(R8)):
    for j in np.where(np.abs(R8@R8[i])<1e-7)[0]:n4.add(tuple(np.round(R8[i]+R8[j],6)))
rel=np.vstack([R8,np.array(sorted(n4))]);half=(rel**2).sum(1)/2;keyf=lambda x:tuple(np.round(x,5))
inwin=lambda y:linprog(np.zeros(4),A_ub=rel[:,:4],b_ub=half-rel[:,4:]@y,bounds=[(None,None)]*4,method="highs").status==0
def sites():
    S={keyf(np.zeros(8))};c=[np.zeros(8)];fr=[np.zeros(8)]
    while fr:
        nf=[]
        for x in fr:
            for r in R8:
                z=x+r;k=keyf(z)
                if k in S:continue
                if np.linalg.norm(z[4:])<=YMAX and np.linalg.norm(z[:4])<=R+1e-6:S.add(k);nf.append(z);c.append(z)
        fr=nf
    return np.array(c)
def support(Kd):
    U=rng0.normal(size=(Kd,4));U/=np.linalg.norm(U,axis=1)[:,None];H=np.zeros(Kd)
    for k in range(Kd):
        r=linprog(np.r_[np.zeros(4),-U[k]],A_ub=rel,b_ub=half,bounds=[(None,None)]*8,method="highs");H[k]=-r.fun
    return U,H
class Model:
    def __init__(s,C,U,H,kappa,m2):
        s.C=C;s.X=C[:,:4];s.Y=C[:,4:];s.N=len(C);s.U=U;s.H=H;s.kappa=kappa;s.m2=m2;s.rin=H.min()
        ix={keyf(x):i for i,x in enumerate(C)};I=[];J=[]
        for i,x in enumerate(C):
            for r in R8:
                j=ix.get(keyf(x+r))
                if j is not None and j>i:I.append(i);J.append(j)
        s.I=np.array(I);s.J=np.array(J);s.Wm=sp_.coo_matrix((np.ones(len(I)),(s.I,s.J)),shape=(s.N,s.N)).tocsr();s.Wm=s.Wm+s.Wm.T
    def margin(s,Z):
        v=s.H[None,:]-Z@s.U.T;mn=v.min(1);w=np.exp(-BETA*(v-mn[:,None]));Zs=w.sum(1);d=mn-np.log(Zs)/BETA;g=-(w/Zs[:,None])@s.U;return d,g
    def nfun(s,phi):
        Z=s.Y+phi;d=np.empty(s.N);g=np.zeros((s.N,4));near=np.linalg.norm(Z,axis=1)>s.rin*0.999
        d[~near]=BETA*0+1.0;d[near],g[near]=s.margin(Z[near]);sg=1/(1+np.exp(-np.clip(d/ETA,-60,60)));dn=sg*(1-sg)/ETA
        return sg,dn[:,None]*g,d
    def S_and_grad(s,phi):
        n,dn,_=s.nfun(phi);w=n[s.I]*n[s.J];dphi=phi[s.I]-phi[s.J];q=(dphi**2).sum(1)
        S=0.5*s.kappa*(w*q).sum()+0.5*s.m2*(phi**2).sum()
        gphi=np.zeros_like(phi);f=s.kappa*(w[:,None]*dphi);np.add.at(gphi,s.I,f);np.add.at(gphi,s.J,-f);gphi+=s.m2*phi
        dSdn=np.zeros(s.N);t=0.5*s.kappa*q;np.add.at(dSdn,s.I,t*n[s.J]);np.add.at(dSdn,s.J,t*n[s.I]);gphi+=dSdn[:,None]*dn
        return S,gphi
    def hmc(s,phi,eps,L,rng):
        p=rng.normal(size=phi.shape);S0,g=s.S_and_grad(phi);H0=S0+0.5*(p**2).sum();q=phi.copy();p=p-0.5*eps*g
        for l in range(L):
            q=q+eps*p;S1,g=s.S_and_grad(q)
            if l<L-1:p=p-eps*g
        p=p-0.5*eps*g;H1=S1+0.5*(p**2).sum()
        if rng.random()<np.exp(min(0,H0-H1)):return q,True
        return phi,False
    def hard_active(s,phi,full=False):
        d=s.nfun(phi)[2];return d>0
def design():
    t=time.time();C=sites();print("sites",len(C),"%.0fs"%(time.time()-t),flush=True)
    U,H=support(K);print("support LPs done K=%d min h %.3f max h %.3f %.0fs"%(K,H.min(),H.max(),time.time()-t),flush=True)
    M=Model(C,U,H,1.0,4.0);ex=np.array([inwin(y) for y in M.Y]);hard=M.nfun(np.zeros((M.N,4)))[2]>0
    inR=np.linalg.norm(M.X,axis=1)<=R+1e-9
    D1=dict(disagree=int((ex!=hard).sum()),N_patch_exact=int((ex&inR).sum()),N_patch_proxy=int((hard&inR).sum()),min_abs_margin_nearest=float(np.sort(np.abs(M.nfun(np.zeros((M.N,4)))[2]))[:5].min()))
    print("D1",D1,flush=True)
    rng=np.random.default_rng(1);phi=rng.normal(size=(M.N,4))*0.3;S0,g=M.S_and_grad(phi);err=0
    for _ in range(6):
        i=rng.integers(M.N);a=rng.integers(4);e=1e-6;p1=phi.copy();p1[i,a]+=e;p2=phi.copy();p2[i,a]-=e
        fd=(M.S_and_grad(p1)[0]-M.S_and_grad(p2)[0])/(2*e);err=max(err,abs(fd-g[i,a])/max(1e-8,abs(fd)+abs(g[i,a])))
    D2=dict(rel_err=float(err));print("D2",D2,flush=True)
    np.savez("p5_design.npz",C=C,U=U,H=H);json.dump(dict(D1=D1,D2=D2,nsites=len(C),K=K),open("p5_design.json","w"),indent=1)
def d0stats(M,phi,g_phi,mask):
    idx=np.where(mask)[0];pos={i:n for n,i in enumerate(idx)};a=[];b=[]
    for i,j in zip(M.I,M.J):
        if mask[i] and mask[j]:a.append(pos[i]);b.append(pos[j])
    a=np.array(a);b=np.array(b);gi=idx[a];gj=idx[b]
    Om=np.zeros((4,4));Om[0,1]=1;Om[1,0]=-1;Om[2,3]=1;Om[3,2]=-1
    A=g_phi*np.einsum("km,mn,kn->k",(M.Y[gi]+M.Y[gj])/2,Om,phi[gj]-phi[gi])
    E=eigh(m.build_dirac(M.X[idx],a,b,A),eigvals_only=True);Em=np.abs(E).max()
    return dict(N=len(idx),k1=float(np.exp(-E**2).mean()),k4=float(np.exp(-4*E**2).mean()),n0=float((np.abs(E)<0.05*Em).mean()),nzero=int((np.abs(E)<1e-9).sum()),Aabs=float(np.abs(A).mean()) if len(A) else 0.0)
def tau_int(x):
    x=np.asarray(x,float)-np.mean(x);n=len(x);f=np.fft.rfft(x,2*n);ac=np.fft.irfft(f*np.conj(f))[:n];ac/=ac[0];t=1.0
    for k in range(1,n):
        t+=2*ac[k]
        if k>=5*t:break
    return float(t)
def pilot():
    z=np.load("p5_design.npz");C,U,H=z["C"],z["U"],z["H"];out={}
    inR=lambda M:np.linalg.norm(M.X,axis=1)<=R+1e-9
    # D3 static limit
    M=Model(C,U,H,1e3,1e4);rng=np.random.default_rng(2);phi=np.zeros((M.N,4));st=d0stats(M,np.zeros((M.N,4)),0.0,(M.nfun(np.zeros((M.N,4)))[2]>0)&inR(M));print("static",st,flush=True)
    eps=0.15/np.sqrt(M.m2+M.kappa*2*np.asarray(M.Wm.sum(1)).max());acc=0;same=0;ks=[];ns=0;T=60
    for t in range(T):
        phi,a=M.hmc(phi,eps,10,rng);acc+=a
        if t>=10:
            mk=(M.nfun(phi)[2]>0)&inR(M);ns+=1;same+=int(mk.sum()==st["N"] and (mk==((M.nfun(np.zeros((M.N,4)))[2]>0)&inR(M))).all())
            if ns<=5:ks.append((d0stats(M,phi,0.0,mk)["k4"]-st["k4"],d0stats(M,phi,1e-3,mk)["k4"]-st["k4"]))
    out["D3"]=dict(acc=acc/T,frac_static_set=same/ns,dk4_g0_vs_g1e3=ks);print("D3",out["D3"],flush=True)
    for kap,m2 in ((0.5,4.0),(5.0,4.0)):
        M=Model(C,U,H,kap,m2);rng=np.random.default_rng(3);phi=rng.normal(size=(M.N,4))/np.sqrt(m2);eps=float(os.environ.get("P5_EPS",0.15/np.sqrt(m2+kap*2*np.asarray(M.Wm.sum(1)).max())));L=10;acc=0;Nact=[];T=int(os.environ.get("P5_T",400))
        t0=time.time()
        for t in range(T):
            phi,a=M.hmc(phi,eps,L,rng);acc+=a
            if t>=50:Nact.append(int(((M.nfun(phi)[2]>0)&inR(M)).sum()))
        out[f"k{kap}_m{m2}"]=dict(eps=eps,acc=acc/T,Nact_mean=float(np.mean(Nact)),Nact_sd=float(np.std(Nact)),tau_int=tau_int(Nact),T=T,sec=time.time()-t0);print(kap,m2,out[f"k{kap}_m{m2}"],flush=True)
    json.dump(out,open("p5_pilot.json","w"),indent=1)
if __name__=="__main__":{"design":design,"pilot":pilot}[sys.argv[1]]()
