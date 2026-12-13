#!/usr/bin/env python3
"""E8-X-GRAV-R2 step 1: Paper 4 non-constant Lambda_eff(y_perp) = 3 N_a N^a on the verified-complete patch (R <= 5.09, N = 12001), failure-band chambers, exact D0 moments.
Scope: finite patch; no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered before the run; no gate is relaxed post hoc (amendments, if any, are listed at the bottom of this docstring).
What Paper 4 actually defines (read in the Project copy): Eq. 10  Omega = min_k (a - r_perp cos(theta - k pi/5))/a ;  Eq. 11  N_a N^a(i) = sum_{j~i} W_ij (Omega_j - Omega_i)^2 / sum_j W_ij, the sum over LATTICE (physical-graph) neighbours with hopping W_ij;
 no 1/|Delta y_perp| factor and no Delaunay/Voronoi construction.  The 'degree-normalised conformal distance' (~0.70) is described only qualitatively and is NOT reproducible from the text; it is not implemented.  Here Omega = depth/r_in (E8 window).
Variants (all within site i, over its neighbours j; sites restricted to r_par = |x| <= 4.2, the neighbours may lie out to 5.09):
 P4 : Paper 4 Eq. 11 on the E8 root graph, W_ij = 1.
 P4F: Eq. 11 with Fibonacci class weights W = phi^2 (short root class), 1 (long).
 P1 : directive variant, mean (Delta Omega / |Delta y_perp|)^2 over root-graph neighbours.
 P3 : same quantity over the Delaunay neighbours of the points in y_perp space (4D Qhull, 'QJ' joggle), plain mean.
 Reference: Omega is r_in^-1 times a distance function, so |grad Omega|^2 = 1/r_in^2 wherever differentiable (continuum value).
Profile: six r_perp/R_W bins (R_W = 0.9733) centred 0.11, 0.26, 0.42, 0.58, 0.75, 0.88 (edges at midpoints, 0 and 1).  Gate G1 (shape; Paper 4 sec 9.1): the mean profile has an interior local minimum and both end bins are >= 2x the minimum; CV over sites > 5% (reported only).  Reported per variant.
Failure bands: B_alpha = {y in W : y + alpha_perp not in W}; predicted degree(y) = #{alpha : y + alpha_perp in W}.  Gate G2: predicted = graph degree at every site with |x| <= 3.80 (all one-hop neighbours inside the patch).  Chamber = the set of bands containing y; the number of distinct chambers and the share of N_aN^a variance explained by chamber (eta^2) are reported.
Exact moments of zero-field D0 (H = (i/2) gamma.n on links, unit weights): m2 = (H^2)_xx = degree (exact), m4 = (H^4)_xx; reported ratio q = m4/m2^2 on sites with |x| <= 2.6 (two-hop complete).  Gate G3 (stratified depth test, rule in 14_r2_stats.py: within exact degree strata, n>=30): for each of N_aN^a (P1, P4), q: RESOLVED / BOUNDED / MIXED.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_r2_naa.json.
AMENDMENT 2026-12-12: the first run used a stats helper that counted Omega-constant strata (ptp ~ 1e-16); its stratified results are void and this script was re-run after the fix in 14_r2_stats.py (87 s first run, 34 s re-run, logged). Finding: at r_par <= 3.8 every exact-degree stratum has constant Omega (8 classes), so G3 has no informative exact-degree stratum there; see 18_r2_orbit_collinearity.py."""
import os,sys,json,time,importlib.util,numpy as np,scipy.sparse as sps
from scipy.spatial import Delaunay
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");ST=imp("st","14_r2_stats.py");m02=imp("m02","02_zero_modes_symmetry.py");GAM=m02.L.G
D=GC.load();X,Y,I,J,RC,om,N,R8,rin=D["X"],D["Y"],D["I"],D["J"],D["RC"],D["omega"],D["N"],D["R8"],D["rin"]
phi=(1+5**.5)/2;RW=0.9733;rpar=np.linalg.norm(X,axis=1);rperp=np.linalg.norm(Y,axis=1)
deg=np.bincount(np.r_[I,J],minlength=N);out={"scope":"finite patch; no continuum/OS/mass-gap statement","N":int(N),"r_in":rin,"continuum_gradient_sq":1/rin**2}
# neighbour lists (directed)
A=np.r_[I,J];B=np.r_[J,I];W4=np.r_[np.where(RC==1,phi**2,1.),np.where(RC==1,phi**2,1.)]
dY=np.linalg.norm(Y[B]-Y[A],axis=1);dO=om[B]-om[A]
def site_mean(num,w=None):
    w=np.ones(len(A)) if w is None else w
    return np.bincount(A,weights=w*num,minlength=N)/np.bincount(A,weights=w,minlength=N)
q={"P4":site_mean(dO**2),"P4F":site_mean(dO**2,W4),"P1":site_mean((dO/dY)**2)}
t=time.time();dl=Delaunay(Y,qhull_options="QJ");S=dl.simplices;pr=np.unique(np.sort(np.concatenate([S[:,[a,b]] for a in range(5) for b in range(a+1,5)]),axis=1),axis=0)
A3=np.r_[pr[:,0],pr[:,1]];B3=np.r_[pr[:,1],pr[:,0]];d3=np.linalg.norm(Y[B3]-Y[A3],axis=1);q["P3"]=np.bincount(A3,weights=((om[B3]-om[A3])/d3)**2,minlength=N)/np.bincount(A3,minlength=N)
out["perp_delaunay"]={"simplices":int(len(S)),"edges":int(len(pr)),"seconds":time.time()-t}
masks={"r_par<=4.2 (directive)":rpar<=4.2,"r_par<=3.8 (all neighbours in patch)":rpar<=3.8}
edges=np.array([0,.185,.34,.5,.665,.815,1.0]);cen=[.11,.26,.42,.58,.75,.88]
out["profile"]={}
for mk,m in masks.items():
    out["profile"][mk]={}
    for v,val in q.items():
        pm=[];ps=[];cvb=[];nn=[]
        for a,b in zip(edges[:-1],edges[1:]):
            g=m&(rperp/RW>=a)&(rperp/RW<b)&np.isfinite(val);nn.append(int(g.sum()));pm.append(float(val[g].mean()) if g.sum() else None);cvb.append(float(val[g].std()/val[g].mean()) if g.sum() else None)
        pmv=np.array([x if x is not None else np.nan for x in pm]);imin=int(np.nanargmin(pmv));g1=bool(0<imin<len(pmv)-1 and pmv[0]>=2*pmv[imin] and pmv[-1]>=2*pmv[imin])
        allv=val[m&np.isfinite(val)]
        out["profile"][mk][v]=dict(bin_centres=cen,n=nn,mean=pm,cv_within_bin=cvb,overall_mean=float(allv.mean()),overall_CV=float(allv.std()/allv.mean()),min_bin=imin,G1_shape=g1)
# G2 failure bands
alpha=R8[:,4:];sel=np.where(rpar<=3.8)[0];Ya=Y[sel][:,None,:]+alpha[None,:,:]
omr=D["depth"](Ya.reshape(-1,4)).reshape(len(sel),-1) if False else None
dd=np.empty((len(sel),240))
for k in range(240):dd[:,k]=D["depth"](Y[sel]+alpha[k])
inW=dd>=-1e-9;pdeg=inW.sum(1);out["G2"]={"sites":int(len(sel)),"mismatch":int((pdeg!=deg[sel]).sum()),"pass":bool((pdeg==deg[sel]).all())}
fail_band_share=(~inW).mean(0);out["band_failure_share_per_root"]={"min":float(fail_band_share.min()),"max":float(fail_band_share.max()),"mean":float(fail_band_share.mean())}
bits=np.packbits(inW,axis=1);_,chamber=np.unique(bits,axis=0,return_inverse=True);chamber=chamber.ravel();out["chambers"]={"n_distinct":int(chamber.max()+1),"sites":int(len(sel))}
for v in ("P4","P1"):
    y=q[v][sel];mu=y.mean();tot=((y-mu)**2).sum();wi=sum(((y[chamber==c]-y[chamber==c].mean())**2).sum() for c in np.unique(chamber));out["chambers"][f"eta2_{v}"]=float(1-wi/tot)
out["chambers"]["eta2_degree"]=float(1-sum(((deg[sel][chamber==c]-deg[sel][chamber==c].mean())**2).sum() for c in np.unique(chamber))/((deg[sel]-deg[sel].mean())**2).sum())
# exact moments
sub=np.where(rpar<=2.6)[0];pos=-np.ones(N,int);pos[sub]=np.arange(len(sub))
# full H on the whole patch (spinor), rows of H^2 for sub sites
d=X[J]-X[I];nh=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*np.einsum("kc,cab->kab",nh,GAM);ar=np.arange(4)
rows=np.concatenate([(4*I[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
cols=np.concatenate([(4*J[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
H=sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*N,4*N))
m2=np.zeros(len(sub));m4=np.zeros(len(sub));rs=(4*sub[:,None]+ar[None,:]).ravel()
for c0 in range(0,len(rs),400):
    r=rs[c0:c0+400];H2r=H[r]@H;nr=np.asarray(abs(H2r).power(2).sum(1)).ravel();dg=np.asarray((H2r[np.arange(len(r)),r]).real).ravel()
    for s,(a,b) in enumerate(zip(nr,dg)):
        site=(c0+s)//4;m4[site]+=a;m2[site]+=b
out["moments"]={"sites":int(len(sub)),"m2_equals_degree_max_abs_err":float(np.abs(m2-deg[sub]).max()/1.0)}
qq=m4/m2**2;out["moments"]["q_mean"]=float(qq.mean());out["moments"]["q_std"]=float(qq.std())
# G3 stratified tests
def strat(val,m,label):
    idx=np.where(m&np.isfinite(val))[0];res={}
    st=deg[idx];res["exact_degree"]=ST.strat_test(val[idx],om[idx],st,rpar[idx])
    dq=np.quantile(deg[idx],np.linspace(0,1,11));dec=np.clip(np.searchsorted(dq,deg[idx],side="right")-1,0,9);res["degree_deciles"]=ST.strat_test(val[idx],om[idx],dec,rpar[idx])
    return res
G3={}
for v in ("P4","P1","P4F","P3"):
    G3[v]={mk:strat(q[v],m,v) for mk,m in masks.items()}
qfull=np.full(N,np.nan);qfull[sub]=qq;G3["q_m4_over_m2sq"]={"r_par<=2.6":strat(qfull,rpar<=2.6,"q")}
dfull=np.full(N,np.nan);dfull[sub]=m4;G3["m4"]={"r_par<=2.6":strat(dfull,rpar<=2.6,"m4")}
out["G3"]=G3;out["seconds"]=time.time()-T0
json.dump(out,open("e8x_grav_r2_naa.json","w"),indent=1,default=float)
for mk in out["profile"]:
    for v in q:p=out["profile"][mk][v];print(mk,v,"mean",np.round(p["mean"],4).tolist(),"CV",round(p["overall_CV"],3),"G1",p["G1_shape"])
print("G2",out["G2"],"chambers",out["chambers"]);print("moments",out["moments"])
for v in G3:
    for mk in G3[v]:
        for k,r in G3[v][mk].items():print("G3",v,mk,k,r.get("status"),{x:(round(r[x],4) if isinstance(r[x],float) else r[x]) for x in ("rho_weighted","perm_p","n_strata","sign_consistency","half_rho") if x in r})
print("seconds",round(out["seconds"]))
