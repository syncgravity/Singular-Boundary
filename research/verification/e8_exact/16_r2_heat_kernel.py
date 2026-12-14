#!/usr/bin/env python3
"""E8-X-GRAV-R2 step 3: degree-stratified local heat kernel and small-t (Seeley-DeWitt-type) slope on the verified-complete patch (R <= 5.09, N = 12001), zero-field D0, unit weights.
Scope: finite patch; stochastic KPM; no continuum Yang-Mills, OS positivity or mass-gap statement; no Seeley-DeWitt coefficient is claimed (the graph has no continuum limit), only the small-t slope is compared.
Pre-registered before the run:
 t = 4 t~/d-bar with t~ in {0.05, 0.1, 0.25, 1.0}; KPM NM = 250, two independent blocks (seeds 1, 2) of 32 Rademacher probes, per-site k(x;t) = spinor-traced diagonal.  Interior region |x| <= 3.0.
 Slope s(x) = -(ln k(x;t~=0.1) - ln k(x;t~=0.05)) / (t(0.1) - t(0.05)).  At exactly small t, s(x) = (H^2)_xx = deg(x) + O(t); the Omega dependence at fixed degree therefore enters only through m4 (exact, computed in 14_r2_conformal_Naa.py), and this script checks that the stochastic heat kernel agrees.
 (K1') Validation on |x| <= 2.0 (N = 241) against dense diagonalisation: mean relative error of k < 1% at each t~, and Pearson correlation of the KPM slope s(x) with the dense slope > 0.9.
 (K2') Stratified tests (rule in 14_r2_stats.py) within EXACT DEGREE strata (n >= 30), no linear regression: Spearman(Omega, Q) for Q = s(x) [PRIMARY], k at each t~; per block and for the block mean.  The block result must be RESOLVED in both blocks for a RESOLVED call on this observable; if the blocks disagree the observable is MIXED.  Also reported: the small-t slope DIFFERENCE between the top and bottom Omega terciles inside each degree stratum (n-weighted mean, with the block difference as the noise scale), and the same quantity from the exact dense computation on the sub-patch.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_r2_heat.json.
AMENDMENT 2026-12-12: first run killed after a fix to the sub-patch degree used for the dense strata; the final run uses the amended stats helper (ptp(Omega) > 1e-9).  Result: NO_STRATA for every observable (Omega is constant within each exact-degree class for |x| <= 3.0).  The tercile-slope-difference numbers are therefore sorted noise and carry no evidence."""
import os,sys,json,time,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.linalg as sla
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");ST=imp("st","14_r2_stats.py");m02=imp("m02","02_zero_modes_symmetry.py");L=m02.Q.lib();GAM=m02.L.G
D=GC.load();X,I,J,om,N=D["X"],D["I"],D["J"],D["omega"],D["N"]
def Hmat(Xs,I_,J_,w):
    d=Xs[J_]-Xs[I_];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4);Ns=len(Xs)
    rows=np.concatenate([(4*I_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
    cols=np.concatenate([(4*J_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*Ns,4*Ns))
NM=250;TT=(0.05,0.1,0.25,1.0)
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

out={"scope":"finite patch; stochastic KPM; no continuum/OS/mass-gap statement","N":int(N),"NM":NM}
deg=np.bincount(np.r_[I,J],minlength=N);xr=np.linalg.norm(X,axis=1);dbar=2*len(I)/N;ts={tt:4*tt/dbar for tt in TT};out["dbar"]=dbar;out["t"]=ts
sl=lambda k:-(np.log(k[0.1])-np.log(k[0.05]))/(ts[0.1]-ts[0.05])
sub=np.where(xr<=2.0+1e-7)[0];pos=-np.ones(N,int);pos[sub]=np.arange(len(sub));m=(pos[I]>=0)&(pos[J]>=0);Hs_=Hmat(X[sub],pos[I[m]],pos[J[m]],np.ones(m.sum()))
from scipy.linalg import eigh
E_,V_=eigh(Hs_.toarray());W2=(np.abs(V_)**2).reshape(len(sub),4,-1).sum(1);dense={tt:W2@np.exp(-t*E_**2) for tt,t in ts.items()}
kp,_=kpm(Hs_.tocsr(),ts,1,nb=64);sd=sl(dense);skp=sl(kp)
out["K1"]={"N_sub":int(len(sub)),"mean_rel_err":{str(tt):float(abs(kp[tt].mean()/dense[tt].mean()-1)) for tt in TT},"corr_slope":float(np.corrcoef(sd,skp)[0,1]),"note_full_patch_degree_not_used_for_subpatch":True}
out["K1"]["met"]=bool(max(out["K1"]["mean_rel_err"].values())<0.01 and out["K1"]["corr_slope"]>0.9);print("K1",out["K1"],round(time.time()-T0),"s",flush=True)
# exact dense sub-patch stratified (noise-free)
degsub=np.bincount(np.r_[pos[I[m]],pos[J[m]]],minlength=len(sub));out["K1"]["slope_dense_vs_subpatch_degree_corr"]=float(np.corrcoef(sd,degsub)[0,1]);os_=om[sub];res_d=ST.strat_test(sd,os_,degsub,xr[sub]);out["dense_subpatch_slope_stratified"]=res_d
H=Hmat(X,I,J,np.ones(len(I)));kb={}
for blk,seed in (("A",1),("B",2)):
    kb[blk],sc=kpm(H,ts,seed);print(blk,round(time.time()-T0),"s",flush=True)
mask=xr<=3.0+1e-7;idx=np.where(mask)[0];out["n_interior"]=int(len(idx));K2={}
kb["mean"]={tt:(kb["A"][tt]+kb["B"][tt])/2 for tt in TT}
for blk in ("A","B","mean"):
    k=kb[blk];Q={"slope_s":sl(k),**{f"k_t{tt}":k[tt] for tt in TT}};r={}
    for nm,q in Q.items():r[nm]=ST.strat_test(q[idx],om[idx],deg[idx],xr[idx])
    s=sl(k);diffs=[]
    for d in np.unique(deg[idx]):
        g=idx[deg[idx]==d]
        if len(g)>=30:
            lo,hi=np.quantile(om[g],[1/3,2/3]);diffs.append((len(g),float(s[g][om[g]>=hi].mean()-s[g][om[g]<=lo].mean())))
    r["tercile_slope_diff_weighted"]=float(sum(n*x for n,x in diffs)/sum(n for n,x in diffs)) if diffs else None;r["slope_mean_interior"]=float(s[idx].mean());r["slope_vs_degree_corr"]=float(np.corrcoef(s[idx],deg[idx])[0,1]);K2[blk]=r
out["K2"]=K2;out["seconds"]=round(time.time()-T0,1)
json.dump(out,open("e8x_grav_r2_heat.json","w"),indent=1,default=float)
print("K1",out["K1"]);print("dense sub-patch",res_d.get("status"),res_d.get("rho_weighted"),res_d.get("n_strata"))
for blk in K2:
    for nm in K2[blk]:
        r=K2[blk][nm]
        if isinstance(r,dict):print(blk,nm,r.get("status"),{x:(round(r[x],4) if isinstance(r[x],float) else r[x]) for x in ("rho_weighted","perm_p","n_strata","sign_consistency","half_rho") if x in r})
    print(blk,"tercile_slope_diff",K2[blk]["tercile_slope_diff_weighted"],"slope~deg corr",K2[blk]["slope_vs_degree_corr"])
print("seconds",out["seconds"])
