#!/usr/bin/env python3
"""E8-X-GRAV step 3: site-resolved heat-kernel diagonal of the zero-field Dirac operator on the verified-complete patch (R <= 5.09, N = 12001), resolved by exact window depth.
Scope: finite patch; stochastic KPM; no continuum Yang-Mills, OS positivity or mass-gap claim.
Definitions (fixed before the run):
 H = (i/2) f gamma.n on the links of 12 (f = 1 for V0; f = Omega-bar for V1).  k(x;t) = sum_n exp(-t E_n^2) |psi_n(x)|^2 (spinor-traced), by Jackson-damped Chebyshev expansion, NM = 250, scale = 1.05 |E|max, t = 4 t~/d-bar, t~ in (0.25, 1, 4), d-bar = 2 |links| / N.  Two independent probe blocks of 32 Rademacher vectors (seeds 1, 2); every reported bin mean is given per block, so the block difference is the noise estimate.
 Interior region = sites with |x| <= 3.0 (more than two hops from the patch boundary |x| = 5.09), so the finite-patch boundary does not enter.
 a1-proxy(x) = -(ln k(x;t~=1) - ln k(x;t~=0.25)) / (t(1) - t(0.25)); spectral-dimension proxy d_s(x) = -2 dln k/dln t between t~ = 0.25 and 1.  Lambda_eff-proxy(y) := a1-proxy / median interior a1-proxy.  This is a bookkeeping proxy for a position-resolved curvature-like coefficient on a graph with no continuum limit; it is NOT a derived cosmological constant and no Seeley-DeWitt coefficient is extracted.
Gates (no sign predicted):
 (K1) Validation: on the sub-patch |x| <= 2.0 (N = 241) KPM vs dense: relative error of the all-site mean of k at each t~ < 1%, and of the three Omega-tercile means < 3%.
 (K2) Report k, a1-proxy, d_s-proxy and Lambda-proxy by Omega tercile and decile inside the interior region, per block, with the interior boundary-layer (lowest decile) and deep (highest decile) contrast; and the OLS coefficient of Omega on k, a1-proxy after controlling the vertex degree (standardised), per block.  A 'depth effect' is called only if both blocks give the same sign and the contrast exceeds twice the block difference; otherwise Indeterminate.  Degree is strongly tied to depth in this model, so a residual after degree is reported next to the raw contrast.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_heat_kernel.json."""
import os,sys,json,time,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.linalg as sla
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");m02=imp("m02","02_zero_modes_symmetry.py");L=m02.Q.lib();GAM=m02.L.G
D=GC.load();X,I,J,om,N=D["X"],D["I"],D["J"],D["omega"],D["N"]
def Hmat(Xs,I_,J_,w):
    d=Xs[J_]-Xs[I_];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4);Ns=len(Xs)
    rows=np.concatenate([(4*I_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
    cols=np.concatenate([(4*J_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*Ns,4*Ns))
NM=250;TT=(0.25,1.0,4.0)
def kpm(H,ts,seed,nb=32,Ns=None):
    n=H.shape[0];Ns=n//4;Em=abs(sla.eigsh(H,k=1,which="LA",return_eigenvectors=False,tol=1e-6)[0]);scale=1.05*Em;Hs=(H/scale).tocsr()
    kk=np.arange(NM);g=((NM-kk+1)*np.cos(np.pi*kk/(NM+1))+np.sin(np.pi*kk/(NM+1))/np.tan(np.pi/(NM+1)))/(NM+1)
    C={}
    for tt,t in ts.items():
        a=L._cheb_a(lambda e,t=t:np.exp(-t*e**2),scale,NM);c=a*g;c[0]*=0.5;C[tt]=c
    rng=np.random.default_rng(seed);V=rng.choice([-1.,1.],(n,nb)).astype(complex);v0=V;v1=Hs@v0;acc={tt:C[tt][0]*v0+C[tt][1]*v1 for tt in C};va,vb=v0,v1
    for k in range(2,NM):
        vn=2*(Hs@vb)-va;va,vb=vb,vn
        for tt in C:acc[tt]+=C[tt][k]*vn
    return {tt:(V.conj()*acc[tt]).real.reshape(Ns,4,nb).sum(1).mean(1) for tt in C},scale
def analyse(kb,omega,deg,mask):
    res={}
    for blk,k in kb.items():
        kk={tt:k[tt][mask] for tt in TT};t1,t2=4*0.25/dbar,4*1.0/dbar
        a1=-(np.log(kk[1.0])-np.log(kk[0.25]))/(t2-t1);ds=-2*(np.log(kk[1.0])-np.log(kk[0.25]))/np.log(t2/t1)
        o=omega[mask];dg=deg[mask].astype(float);ter=np.quantile(o,[1/3,2/3]);dec=np.quantile(o,np.linspace(0,1,11))
        def groups(edges):
            return [(o>=edges[i])&(o<=edges[i+1]) for i in range(len(edges)-1)]
        gt=groups(np.r_[o.min(),ter,o.max()]);gd=groups(dec);med=np.median(a1)
        r={"n_interior":int(mask.sum())}
        for nm,gr in (("tercile",gt),("decile",gd)):
            r[nm]={"omega_mean":[float(o[g].mean()) for g in gr],"degree_mean":[float(dg[g].mean()) for g in gr],"n":[int(g.sum()) for g in gr],
              **{f"k_t{tt}":[float(kk[tt][g].mean()) for g in gr] for tt in TT},"a1_proxy":[float(a1[g].mean()) for g in gr],"ds_proxy":[float(ds[g].mean()) for g in gr],"lambda_proxy":[float(a1[g].mean()/med) for g in gr]}
        Z=np.column_stack([np.ones(len(o)),(o-o.mean())/o.std(),(dg-dg.mean())/(dg.std()+1e-12)])
        for nm,y in (("k_t0.25",kk[0.25]),("k_t1.0",kk[1.0]),("k_t4.0",kk[4.0]),("a1_proxy",a1),("ds_proxy",ds)):
            be=np.linalg.lstsq(Z,y,rcond=None)[0];rs=y-Z@be;cov=(rs@rs)/(len(y)-3)*np.linalg.inv(Z.T@Z);r.setdefault("ols_omega_degree",{})[nm]=dict(beta_omega=float(be[1]),t_omega=float(be[1]/np.sqrt(cov[1,1])),beta_degree=float(be[2]),t_degree=float(be[2]/np.sqrt(cov[2,2])))
            b1=np.linalg.lstsq(Z[:,:2],y,rcond=None)[0];rs1=y-Z[:,:2]@b1;cov1=(rs1@rs1)/(len(y)-2)*np.linalg.inv(Z[:,:2].T@Z[:,:2]);r.setdefault("ols_omega_only",{})[nm]=dict(beta_omega=float(b1[1]),t_omega=float(b1[1]/np.sqrt(cov1[1,1])))
        res[blk]=r
    return res
out={"scope":"finite patch; stochastic KPM; no continuum/OS/mass-gap statement; Lambda_eff here is a proxy, not a derived cosmological constant","N":int(N),"NM":NM}
deg=np.bincount(np.r_[I,J],minlength=N);xr=np.linalg.norm(X,axis=1);dbar=2*len(I)/N;ts={tt:4*tt/dbar for tt in TT};out["dbar"]=dbar;out["t"]=ts
# K1
sub=np.where(xr<=2.0+1e-7)[0];pos=-np.ones(N,int);pos[sub]=np.arange(len(sub));m=(pos[I]>=0)&(pos[J]>=0);Hs_=Hmat(X[sub],pos[I[m]],pos[J[m]],np.ones(m.sum()))
from scipy.linalg import eigh
E_,V_=eigh(Hs_.toarray());W2=(np.abs(V_)**2).reshape(len(sub),4,-1).sum(1);dense={tt:W2@np.exp(-t*E_**2) for tt,t in ts.items()}
kp,_=kpm(Hs_.tocsr(),ts,1,nb=64);o_=om[sub];ter=np.quantile(o_,[1/3,2/3]);gs=[o_<=ter[0],(o_>ter[0])&(o_<=ter[1]),o_>ter[1]]
out["K1"]={"N_sub":int(len(sub)),**{f"t{tt}":dict(mean_rel_err=float(abs(kp[tt].mean()/dense[tt].mean()-1)),tercile_rel_err=[float(abs(kp[tt][g].mean()/dense[tt][g].mean()-1)) for g in gs]) for tt in TT}}
out["K1"]["met"]=bool(all(out["K1"][f"t{tt}"]["mean_rel_err"]<0.01 and max(out["K1"][f"t{tt}"]["tercile_rel_err"])<0.03 for tt in TT));print("K1",out["K1"],round(time.time()-T0),"s",flush=True)
# K2
mask=xr<=3.0+1e-7;out["K2"]={}
for var in ("V0","V1"):
    f=np.ones(len(I)) if var=="V0" else 0.5*(om[I]+om[J]);ok=f>1e-12;H=Hmat(X,I[ok],J[ok],f[ok]);kb={}
    for blk,seed in (("A",1),("B",2)):
        kb[blk],sc=kpm(H,ts,seed);print(var,blk,round(time.time()-T0),"s",flush=True)
    out["K2"][var]=dict(scale=float(sc),**analyse(kb,om,deg,mask))
    json.dump(out,open(os.path.join(here,"e8x_grav_heat_kernel.json"),"w"),indent=1)
out["seconds"]=round(time.time()-T0,1);json.dump(out,open(os.path.join(here,"e8x_grav_heat_kernel.json"),"w"),indent=1);print("done",out["seconds"])
