#!/usr/bin/env python3
"""E8-X-GRAV steps 1 and 2: exact window depth, Galois-conformal edge metrics, Ollivier-Ricci curvature against depth with degree control.
Scope: finite patches (R <= 5.09, N = 12001, verified complete by E8-X-WINDOW); lattice/graph geometry only.  No continuum Yang-Mills, OS positivity or mass-gap claim; Regge deficit angles are NOT computed (no simplicial 4-complex is built here).
Definitions (fixed before the run):
 Omega(y) = d(y, boundary of W)/r_in from the 720-vertex hull of the exact window (unit facet normals), r_in = distance of the nearest facet from the origin (0.909); Omega-bar of a link = arithmetic mean of the endpoints.
 Link length factors f: V0 = 1 (unweighted), V1 = Omega-bar (g-tilde = Omega-bar^2 |dx|^2, as directed), V2 = Omega-bar^2, V3 = exp(-2(1 - Omega-bar)) (exponential boundary weight, positive at the boundary).  length = f * |dx|.
Gates / reports (no prediction of sign):
 (M1) Omega in [0,1]; number of sites with Omega < 1e-9 (ledger: 2400 on the boundary at |x|^2 = 15.155); Omega is invariant under 2I x 2I: max |Omega(g y) - Omega(y)| over 60 random effective elements (tolerance 1e-9 passes).
 (M2) Per variant: number of zero-length links; triangle inequality over sampled root triangles (30000 links; every common neighbour): fraction of triangles in which some length exceeds the sum of the other two, and the worst ratio.
 (M3) Weighted zero-field Dirac operator H = (i/2) f gamma.n (n unit direction in x): kernel dimension (|E| < 1e-9, sparse shift-invert, k = 60, 'complete' only if the 60th |E| > 1e-6) at R = 2.618 for V0..V3 and at R = 3.236 for V0, V1, V3.  Because Omega is G-invariant the weights are G-equivariant, so the equivariant-index lower bound 4 of E8-X-ZEROMODES applies; the observed value is reported.
 (C1) Ollivier-Ricci kappa (idleness 0.5: m_i = 0.5 delta_i + 0.5 uniform on neighbours; ground distance = shortest path inside the subgraph induced on N[i] u N[j], hop distance for V0 and weighted length otherwise; kappa = 1 - W1/length_ij) on 2400 interior links (both ends |x| <= 3.88 so that all neighbourhoods are inside the patch), stratified into 10 Omega-bar quantile bins (240 each), random seed 20261212.  Exact W1 by HiGHS linear programming.
 (C2) Degree control: OLS of kappa on [1, Omega-bar, d_i + d_j, |d_i - d_j|, short-class indicator, ||x_j|-|x_i||] (standardised), the Omega-bar coefficient, its t statistic and partial R^2; and the Spearman correlation of kappa with Omega-bar inside each tertile of d_i + d_j; the correlation of Omega-bar with degree.  For V1..V3 Omega-bar enters the metric itself, so a dependence is partly mechanical (flagged).
 (C3) The sampling is a random subsample of links, not all links.  The induced-subgraph distance is an approximation to the full-graph distance.
AMENDMENT (before any result was read): the first run stalled for more than 20 minutes in the R = 3.236 shift-invert (no output); the eigensolver now has maxiter = 400 and a failure is recorded as an error entry, not retried or relaxed.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_metric_curvature.json."""
import os,sys,json,time,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.linalg as sla,scipy.sparse.csgraph as cg
from scipy.optimize import linprog
from scipy.stats import spearmanr
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
sp=importlib.util.spec_from_file_location("gc",os.path.join(here,"12_grav_common.py"));GC=importlib.util.module_from_spec(sp);sp.loader.exec_module(GC)
D=GC.load();X,I,J,RC,om,N=D["X"],D["I"],D["J"],D["RC"],D["omega"],D["N"];P=D["P"]
sg=importlib.util.spec_from_file_location("m02",os.path.join(here,"02_zero_modes_symmetry.py"));m02=importlib.util.module_from_spec(sg);sg.loader.exec_module(m02);GAM=m02.L.G
out={"scope":"finite patches; no continuum/OS/mass-gap statement; Regge deficit angles not computed","N":int(N),"links":int(len(I)),"r_in":D["rin"]}
ombar=0.5*(om[I]+om[J]);dx=np.linalg.norm(X[J]-X[I],axis=1)
deg=np.bincount(np.r_[I,J],minlength=N)
FS={"V0":lambda w:np.ones_like(w),"V1":lambda w:w,"V2":lambda w:w**2,"V3":lambda w:np.exp(-2*(1-w))}
# M1
U,Uc,qm=D["U"],D["Uc"],D["qm"];rng=np.random.default_rng(20261212);dev=0.0
for _ in range(60):
    a=int(rng.integers(120));b=int(rng.integers(120));Yn=qm(qm(Uc[a][None],D["Y"]),Uc[b][None]);dev=max(dev,float(np.abs(D["depth"](Yn)/D["rin"]-om).max()))
out["M1"]=dict(omega_min=float(om.min()),omega_max=float(om.max()),sites_on_boundary=int((om<1e-9).sum()),boundary_site_x2=sorted({round(float((X[i]**2).sum()),3) for i in np.where(om<1e-9)[0]})[:5],G_invariance_max_dev=dev,
  degree_min_interior=int(deg[np.linalg.norm(X,axis=1)<=3.88].min()),degree_max_interior=int(deg[np.linalg.norm(X,axis=1)<=3.88].max()),omega_quantiles=[float(q) for q in np.quantile(om,[0,.1,.25,.5,.75,.9,1])])
# M2 triangles
nbrs=[[] for _ in range(N)]
for a,b in zip(I,J):nbrs[a].append(b);nbrs[b].append(a)
nbs=[set(n) for n in nbrs];lk={}
for k,(a,b) in enumerate(zip(I,J)):lk[(a,b)]=k;lk[(b,a)]=k
sel=rng.choice(len(I),30000,replace=False);tri=[]
for k in sel:
    a,b=I[k],J[k]
    for c in nbs[a]&nbs[b]:tri.append((lk[(a,b)],lk[(a,c)],lk[(b,c)]))
tri=np.array(tri);out["M2"]={"triangles_sampled":int(len(tri))}
for v,f in FS.items():
    l=f(ombar)*dx;l1,l2,l3=l[tri[:,0]],l[tri[:,1]],l[tri[:,2]]
    r=np.max([l1/(l2+l3+1e-300),l2/(l1+l3+1e-300),l3/(l1+l2+1e-300)],axis=0)
    out["M2"][v]=dict(zero_length_links=int((l<1e-12).sum()),violation_fraction=float((r>1+1e-12).mean()),worst_ratio=float(r.max()))
print("M1,M2 done",round(time.time()-T0),"s",flush=True)
# M3 kernels
def Hmat(Xs,I_,J_,w):
    d=Xs[J_]-Xs[I_];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4);Ns=len(Xs)
    rows=np.concatenate([(4*I_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J_[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
    cols=np.concatenate([(4*J_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I_[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*Ns,4*Ns))
def kernel(H):
    try:ev=np.sort(np.abs(sla.eigsh(H.tocsc(),k=60,sigma=1e-6,which="LM",return_eigenvectors=False,maxiter=400)))
    except Exception as e:return dict(error=type(e).__name__)
    return dict(dim_ker=int((ev<1e-9).sum()),largest_of_k=float(ev[-1]),complete=bool(ev[-1]>1e-6),smallest_nonzero=float(ev[ev>=1e-9][0]) if (ev>=1e-9).any() else None)
xr=np.linalg.norm(X,axis=1);out["M3"]={}
for R,vs in ((2.618,("V0","V1","V2","V3")),(3.236,("V0","V1","V3"))):
    keep=np.where(xr<=R+1e-7)[0];pos=-np.ones(N,int);pos[keep]=np.arange(len(keep));m=(pos[I]>=0)&(pos[J]>=0);I_,J_=pos[I[m]],pos[J[m]]
    for v in vs:
        w=FS[v](ombar[m]);ok=w>1e-12
        out["M3"][f"R{R}_{v}"]=dict(N=int(len(keep)),links_used=int(ok.sum()),**kernel(Hmat(X[keep],I_[ok],J_[ok],w[ok])))
        print("M3",R,v,out["M3"][f"R{R}_{v}"].get("dim_ker",out["M3"][f"R{R}_{v}"]),round(time.time()-T0),"s",flush=True)
json.dump(out,open(os.path.join(here,"e8x_grav_metric_curvature.json"),"w"),indent=1)
# C1 Ollivier-Ricci
Rint=3.88;inter=np.where((xr[I]<=Rint)&(xr[J]<=Rint))[0];qs=np.quantile(ombar[inter],np.linspace(0,1,11));cho=[]
for q in range(10):
    c=inter[(ombar[inter]>=qs[q])&(ombar[inter]<=qs[q+1])];cho.append(rng.choice(c,240,replace=False))
cho=np.concatenate(cho);out["C1_sample"]=dict(interior_links=int(len(inter)),sampled=int(len(cho)),omegabar_bin_edges=[float(q) for q in qs])
def W1(a,b,Dm):
    m,n=len(a),len(b);A=sps.vstack([sps.hstack([sps.kron(sps.eye(m),np.ones((1,n))) ]),sps.hstack([sps.kron(np.ones((1,m)),sps.eye(n))])]).tocsr()
    r=linprog(Dm.ravel(),A_eq=A,b_eq=np.r_[a,b],bounds=(0,None),method="highs");return r.fun
def ricci(k,v):
    a,b=I[k],J[k];S=sorted({a,b}|nbs[a]|nbs[b]);loc={s:i for i,s in enumerate(S)};n=len(S)
    rows=[];cols=[];vals=[]
    for s in S:
        for t in nbs[s]:
            if t in loc and s<t:
                l=1.0 if v=="V0" else FS[v](0.5*(om[s]+om[t]))*np.linalg.norm(X[s]-X[t]);rows+=[loc[s],loc[t]];cols+=[loc[t],loc[s]];vals+=[l,l]
    Dm=cg.shortest_path(sps.csr_matrix((vals,(rows,cols)),shape=(n,n)),directed=False)
    def meas(s):
        ns=sorted(nbs[s]);idx=[loc[t] for t in ns];ms=np.zeros(n);ms[loc[s]]+=0.5;ms[idx]+=0.5/len(ns);return ms
    ma,mb=meas(a),meas(b);sa=np.where(ma>0)[0];sb=np.where(mb>0)[0];w=W1(ma[sa],mb[sb],Dm[np.ix_(sa,sb)])
    lij=1.0 if v=="V0" else FS[v](0.5*(om[a]+om[b]))*np.linalg.norm(X[a]-X[b]);return 1-w/lij
out["C1"]={}
cols=dict(omb=ombar[cho],dsum=(deg[I[cho]]+deg[J[cho]]).astype(float),ddif=np.abs(deg[I[cho]]-deg[J[cho]]).astype(float),short=RC[cho].astype(float),shell=np.abs(xr[J[cho]]-xr[I[cho]]))
out["C2_confounds"]=dict(spearman_omegabar_vs_degree_sum=float(spearmanr(cols["omb"],cols["dsum"])[0]),short_fraction=float(cols["short"].mean()),degree_sum_range=[float(cols["dsum"].min()),float(cols["dsum"].max())])
Z=np.column_stack([np.ones(len(cho))]+[(c-c.mean())/(c.std()+1e-12) for c in cols.values()])
for v in ("V0","V1","V2","V3"):
    t1=time.time();kap=np.array([ricci(k,v) for k in cho]);beta,res,rk,_=np.linalg.lstsq(Z,kap,rcond=None);r=kap-Z@beta;s2=(r@r)/(len(kap)-Z.shape[1]);cov=s2*np.linalg.inv(Z.T@Z);tstat=beta/np.sqrt(np.diag(cov))
    Zr=np.delete(Z,1,axis=1);br=np.linalg.lstsq(Zr,kap,rcond=None)[0];rr=kap-Zr@br;pr2=float(1-(r@r)/(rr@rr))
    tert=np.quantile(cols["dsum"],[1/3,2/3]);sp_=[]
    for lo,hi in ((-1,tert[0]),(tert[0],tert[1]),(tert[1],1e9)):
        mm=(cols["dsum"]>lo)&(cols["dsum"]<=hi);sp_.append(dict(n=int(mm.sum()),spearman_kappa_omegabar=float(spearmanr(cols["omb"][mm],kap[mm])[0])))
    out["C1"][v]=dict(kappa_mean=float(kap.mean()),kappa_sd=float(kap.std()),kappa_min=float(kap.min()),kappa_max=float(kap.max()),kappa_by_omega_decile=[float(kap[i*240:(i+1)*240].mean()) for i in range(10)],
      spearman_kappa_omegabar_raw=float(spearmanr(cols["omb"],kap)[0]),ols_names=["1","omegabar","deg_sum","deg_diff","short","shell"],ols_beta=[float(b) for b in beta],ols_t=[float(t) for t in tstat],partial_R2_omegabar=pr2,degree_tertile_strata=sp_,seconds=round(time.time()-t1,1))
    print("C1",v,out["C1"][v]["kappa_mean"],out["C1"][v]["ols_t"][1],round(time.time()-T0),"s",flush=True)
    json.dump(out,open(os.path.join(here,"e8x_grav_metric_curvature.json"),"w"),indent=1)
out["seconds"]=round(time.time()-T0,1);json.dump(out,open(os.path.join(here,"e8x_grav_metric_curvature.json"),"w"),indent=1);print("done",out["seconds"])
