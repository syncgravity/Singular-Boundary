#!/usr/bin/env python3
"""E8-X-GRAV-R2 step 2: physical 4D Delaunay complex, conformal Regge curvature, Ollivier-Ricci on the Delaunay 1-skeleton, exact Voronoi volumes, stratified depth tests.
Scope: finite patch R <= 5.09 (N = 12001); no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered here; amendments are listed at the bottom.
Construction: Delaunay triangulation (Qhull, defaults) of the 4D physical points X of the complete patch.  Conformal edge lengths l_ij(alpha)^2 = exp(2 alpha Omega_ij) |x_i - x_j|^2, Omega_ij = (Omega_i + Omega_j)/2, alpha in {0, 0.25, 0.5}.
 Regge: dihedral angle of a 4-simplex at a triangle hinge from the Gram matrix of the edge lengths (orthogonal complement of the hinge plane); deficit delta_h = 2 pi - sum of dihedral angles over the simplices around h, evaluated only for CLOSED hinges (the link is a single closed circle; hull hinges are excluded).  A_h = Heron area.  Vertex scalar curvature R_i = 2 sum_{h in i} (delta_h A_h / 3) / V_i with V_i = sum over simplices at i of Vol/5 (barycentric star volume).  Vertex i is valid if all hinges containing i are closed.  Analysis sample = valid vertices with r_par = |x| <= 4.2.
 Voronoi volume: EXACT, as the volume of the half-space intersection of the bisectors with the root-graph and Delaunay neighbours (true Voronoi cell of the unperturbed point set; the star volume above is a different quantity and both are reported).
 Ollivier-Ricci: idleness 0.5 lazy walk on the Delaunay 1-skeleton, ground distance = shortest path with conformal lengths inside the subgraph on N[i] U N[j], kappa = 1 - W1/l_ij, exact W1 by HiGHS; 2400 edges (both ends valid, r_par <= 3.0), stratified into 10 equal-count Omega_ij bins, seed 20261212.
Degeneracy finding made BEFORE any Regge run (Delaunay statistics only): Qhull on the exact point set gives 16-18% of simplices with zero Euclidean volume (cospherical/co-hyperplanar degeneracy of the model set; ~10% inside r_par <= 4.2), so an unperturbed Delaunay complex is NOT a simplicial 4-manifold.  Design response (fixed before running): generic tie-breaking by a Gaussian coordinate perturbation of size 1e-4 (seed 1; seed 2 as a replicate), Regge/OR evaluated on the perturbed points.  Gate G4: every simplex has min-eig/max-eig of its 4x4 Gram > 1e-12 at all three alpha, INCLUDING every simplex that contains one of the 2400 boundary sites (|x|^2 = 15.155).  Reported: fraction of exactly-flat simplices before perturbation.  Gate G5 (ambiguity): Spearman between R_i of seed 1 and seed 2 over common valid vertices; a rho < 0.9 means the Regge curvature is dominated by the tie-breaking and is reported as such.
Stratified test (rule in 14_r2_stats.py): PRIMARY strata = (exact Delaunay degree) x (exact-Voronoi-volume tercile within that degree), strata with n >= 30; if fewer than 3 such strata then exact Delaunay degree only.  Also reported: degree only, Voronoi-volume deciles only, star-volume deciles only.  Observables: R_Regge(alpha=0) [PRIMARY], kappa_OR(alpha=0) [PRIMARY]; secondary alpha=0.25/0.5, and Spearman against the perpendicular gradient N_aN^a (P1, root graph) within the same strata.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_r2_regge.json.
AMENDMENT 2026-12-12 (after the run): G4 FAILED (min Gram eig ratio 5e-17 at alpha=0; negative at alpha=0.25, 0.5: 13.5% / 17.4% of simplices not Euclidean) and G5 FAILED (Spearman 0.007 between seeds).  R_Regge(alpha=0) is identically 0 up to rounding (flat Euclidean embedding): a design oversight of this pre-registration, so its Omega test is uninformative.  The G6 stratified tests from this run used the buggy stats helper and are VOID; the script was not re-run (directive: no further Delaunay/Regge runs).  Simplex statistics are unaffected."""
import os,sys,json,time,itertools,importlib.util,numpy as np
from scipy.spatial import Delaunay,HalfspaceIntersection,ConvexHull,cKDTree
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.stats import spearmanr
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");ST=imp("st","14_r2_stats.py")
D=GC.load();X0,I,J,om,N=D["X"],D["I"],D["J"],D["omega"],D["N"];rpar=np.linalg.norm(X0,axis=1)
bdry=np.where(np.abs((X0**2).sum(1)-15.155)<2e-3)[0]
ALPH=(0.0,0.25,0.5);EPS=1e-4;TRI=[(c,tuple(x for x in range(5) if x not in c)) for c in itertools.combinations(range(5),3)]
out={"scope":"finite patch; no continuum/OS/mass-gap statement","N":int(N),"boundary_sites":int(len(bdry)),"eps":EPS}
def tri_complex(seed):
    rng=np.random.default_rng(seed);Xp=X0+EPS*rng.standard_normal(X0.shape);dl=Delaunay(Xp);return Xp,dl.simplices.astype(np.int64),dl
def regge(Xp,S,alphas):
    n=len(S);V=Xp[S];diff=V[:,:,None,:]-V[:,None,:,:];L2=(diff**2).sum(-1);res={}
    vol=np.empty((len(alphas),n));eigr=np.empty((len(alphas),n));keys=[];dep=[];ths={a:[] for a in alphas};ars={a:[] for a in alphas}
    for c,(d,e) in TRI:
        tri=np.sort(S[:,list(c)],axis=1);keys.append(tri[:,0]*N*N+tri[:,1]*N+tri[:,2]);dep.append(np.stack([S[:,d],S[:,e]],1))
    keys=np.concatenate(keys);dep=np.concatenate(dep);sidx=np.tile(np.arange(n),10)
    for ia,a in enumerate(alphas):
        Om=om[S];fac=np.exp(a*(Om[:,:,None]+Om[:,None,:]));L=L2*fac
        G=(L[:,0,1:,None]+L[:,0,None,1:]-L[:,1:,1:])/2;det=np.linalg.det(G);vol[ia]=np.sqrt(np.clip(det,0,None))/24;ev=np.linalg.eigvalsh(G);eigr[ia]=ev[:,0]/ev[:,-1]
        th=[];ar=[]
        for c,(d,e) in TRI:
            A,B,C=c;idx=[B,C,d,e];g=(L[:,A,idx][:,:,None]+L[:,A,idx][:,None,:]-L[:,idx][:,:,idx])/2
            gbc=g[:,:2,:2];gx=g[:,:2,2:];gde=g[:,2:,2:];dt=gbc[:,0,0]*gbc[:,1,1]-gbc[:,0,1]**2;inv=np.stack([np.stack([gbc[:,1,1],-gbc[:,0,1]],-1),np.stack([-gbc[:,0,1],gbc[:,0,0]],-1)],1)/dt[:,None,None]
            gp=gde-np.einsum("nip,nij,njq->npq",gx,inv,gx);cs=gp[:,0,1]/np.sqrt(np.clip(gp[:,0,0]*gp[:,1,1],1e-300,None));th.append(np.arccos(np.clip(cs,-1,1)));ar.append(0.5*np.sqrt(np.clip(dt,0,None)))
        ths[a]=np.concatenate(th);ars[a]=np.concatenate(ar)
    uk,inv_=np.unique(keys,return_inverse=True);H=len(uk);pair=inv_[:,None]*N+dep;pu,pc=np.unique(pair.ravel(),return_counts=True);badh=np.zeros(H,bool);badh[(pu//N)[pc!=2]]=True;closed=~badh
    inc=np.bincount(inv_,minlength=H);hv=np.stack([uk//(N*N),(uk//N)%N,uk%N],1)
    nbad=np.bincount(hv[badh].ravel(),minlength=N);valid=(nbad==0);covered=np.zeros(N,bool);covered[S.ravel()]=True;valid&=covered
    res["valid"]=valid;res["closed_frac"]=float(closed.mean());res["n_hinges"]=int(H);res["vol"]=vol;res["eigr"]=eigr
    for ia,a in enumerate(alphas):
        sumth=np.bincount(inv_,weights=ths[a],minlength=H);delta=2*np.pi-sumth;area=np.bincount(inv_,weights=ars[a],minlength=H)/inc
        c_h=np.where(closed,delta*area/3,0.);num=sum(np.bincount(hv[:,k],weights=c_h,minlength=N) for k in range(3))
        Vi=np.bincount(S.ravel(),weights=np.repeat(vol[ia],5),minlength=N)/5;res[f"R_{a}"]=2*num/Vi;res[f"star_{a}"]=Vi;res[f"delta_mean_{a}"]=float(delta[closed].mean());res[f"delta_std_{a}"]=float(delta[closed].std())
    return res
# ---- seed 1
t=time.time();Xp,S,dl=tri_complex(1);R1=regge(Xp,S,ALPH);out["seed1"]={"simplices":int(len(S)),"seconds":time.time()-t,"closed_hinge_frac":R1["closed_frac"],"n_valid_vertices":int(R1["valid"].sum())}
# degeneracy before perturbation
dl0=Delaunay(X0);S0=dl0.simplices;P=X0[S0]-X0[S0[:,0]][:,None,:];v0=np.abs(np.linalg.det(P[:,1:,:]))/24;out["unperturbed"]={"simplices":int(len(S0)),"flat_frac":float((v0<1e-8).mean()),"flat_frac_r_le_4.2":float(((v0<1e-8)&(rpar[S0].max(1)<=4.2)).sum()/max(1,(rpar[S0].max(1)<=4.2).sum()))}
isb=np.zeros(N,bool);isb[bdry]=True;hasb=isb[S].any(1)
out["G4"]={"min_eigratio_per_alpha":[float(R1["eigr"][i].min()) for i in range(3)],"n_simplices_with_boundary_site":int(hasb.sum()),"min_eigratio_boundary_simplices":[float(R1["eigr"][i][hasb].min()) for i in range(3)],
 "vol_min":[float(R1["vol"][i].min()) for i in range(3)],"vol_median":[float(np.median(R1["vol"][i])) for i in range(3)],"degenerate_frac_1e-12":[float((R1["eigr"][i]<=1e-12).mean()) for i in range(3)]}
out["G4"]["pass"]=bool(all(x>1e-12 for x in out["G4"]["min_eigratio_per_alpha"]))
# ---- seed 2 replicate
Xp2,S2,_=tri_complex(2);R2=regge(Xp2,S2,(0.0,));both=R1["valid"]&R2["valid"]&(rpar<=4.2);rr=spearmanr(R1["R_0.0"][both],R2["R_0.0"][both])[0]
out["G5"]={"n_common_valid":int(both.sum()),"spearman_R_seed1_seed2":float(rr),"pass":bool(rr>=0.9)}
# ---- sample
valid=R1["valid"]&(rpar<=4.2);idx=np.where(valid)[0];out["sample"]={"n":int(len(idx)),"boundary_sites_in_sample":int(isb[idx].sum())}
# Delaunay 1-skeleton (seed 1)
pr=np.unique(np.sort(np.concatenate([S[:,[a,b]] for a in range(5) for b in range(a+1,5)]),axis=1),axis=0);dgd=np.bincount(pr.ravel(),minlength=N)
nbrs=[[] for _ in range(N)]
for a,b in pr:nbrs[a].append(b);nbrs[b].append(a)
rg=[[] for _ in range(N)]
for a,b in zip(I,J):rg[a].append(b);rg[b].append(a)
# exact Voronoi volumes
t=time.time();vv=np.full(N,np.nan);nfail=0
for i in idx:
    q=np.array(sorted(set(nbrs[i])|set(rg[i])));d=X0[q]-X0[i];b=-((X0[q]**2).sum(1)-(X0[i]**2).sum())/2;hs=np.c_[d,b]
    try:vv[i]=ConvexHull(HalfspaceIntersection(hs,X0[i]).intersections).volume
    except Exception:nfail+=1
out["voronoi"]={"seconds":time.time()-t,"failures":int(nfail),"mean":float(np.nanmean(vv[idx])),"cv":float(np.nanstd(vv[idx])/np.nanmean(vv[idx])),"expected_inverse_density_note":"mean cell volume = 1/density of the patch"}
# N_a N^a (P1) on root graph
A_=np.r_[I,J];B_=np.r_[J,I];dY=np.linalg.norm(D["Y"][B_]-D["Y"][A_],axis=1);P1=np.bincount(A_,weights=((om[B_]-om[A_])/dY)**2,minlength=N)/np.bincount(A_,minlength=N)
# volume-within-degree variation
okv=idx[np.isfinite(vv[idx])];dgs=dgd[okv];cvs=[float(vv[okv][dgs==d].std()/vv[okv][dgs==d].mean()) for d in np.unique(dgs) if (dgs==d).sum()>=30]
out["voronoi"]["cv_within_exact_delaunay_degree_strata"]={"median":float(np.median(cvs)) if cvs else None,"n_strata":len(cvs)}
def strata_sets(ids):
    dg=dgd[ids];vol=vv[ids];st=vol_t=np.zeros(len(ids),int)
    tert=np.zeros(len(ids),int)
    for d in np.unique(dg):
        m=dg==d
        if m.sum()>=3:tert[m]=np.searchsorted(np.quantile(vol[m],[1/3,2/3]),vol[m],side="right")
    joint=dg*10+tert;vq=np.quantile(vol,np.linspace(0,1,11));vdec=np.clip(np.searchsorted(vq,vol,side="right")-1,0,9);sq=np.quantile(R1["star_0.0"][ids],np.linspace(0,1,11));sdec=np.clip(np.searchsorted(sq,R1["star_0.0"][ids],side="right")-1,0,9)
    return {"degree_x_voronoi_tercile":joint,"degree":dg,"voronoi_deciles":vdec,"star_volume_deciles":sdec}
ids=okv;SS=strata_sets(ids);G6={}
def run(name,val):
    r={}
    for sn,st in SS.items():r[sn]=ST.strat_test(val[ids],om[ids],st,rpar[ids])
    prim=r["degree_x_voronoi_tercile"] if r["degree_x_voronoi_tercile"].get("n_strata",0)>=3 else r["degree"]
    r["PRIMARY_used"]="degree_x_voronoi_tercile" if prim is r["degree_x_voronoi_tercile"] else "degree";r["PRIMARY"]=prim;r["unstratified_spearman_omega"]=float(spearmanr(val[ids],om[ids])[0])
    r["vs_P1_within_strata"]=ST.strat_test(val[ids],P1[ids],SS["degree"],rpar[ids]);G6[name]=r
for a in ALPH:run(f"R_Regge_alpha{a}",R1[f"R_{a}"])
run("star_volume",R1["star_0.0"]);run("voronoi_volume",vv);run("delaunay_degree",dgd.astype(float))
out["Regge_summary"]={f"alpha{a}":{"mean_delta_closed_hinges":R1[f"delta_mean_{a}"],"std_delta":R1[f"delta_std_{a}"],"R_median":float(np.median(R1[f"R_{a}"][ids])),"R_CV_robust_IQR_over_median":float((np.quantile(R1[f"R_{a}"][ids],.75)-np.quantile(R1[f"R_{a}"][ids],.25))/abs(np.median(R1[f"R_{a}"][ids]))) } for a in ALPH}
# ---- Ollivier-Ricci
rng=np.random.default_rng(20261212);ok2=valid&(rpar<=3.0);ed=pr[ok2[pr[:,0]]&ok2[pr[:,1]]];omb=(om[ed[:,0]]+om[ed[:,1]])/2;qs=np.quantile(omb,np.linspace(0,1,11));bn=np.clip(np.searchsorted(qs,omb,side="right")-1,0,9)
pick=np.concatenate([rng.choice(np.where(bn==b)[0],size=min(240,int((bn==b).sum())),replace=False) for b in range(10)]);ed=ed[pick];omb=omb[pick]
def elen(a,b,alpha):return np.linalg.norm(Xp[a]-Xp[b])*np.exp(alpha*(om[a]+om[b])/2)
def ricci(i,j,alpha):
    Ni=nbrs[i];Nj=nbrs[j];nodes=np.array(sorted(set(Ni)|set(Nj)|{i,j}));loc={v:k for k,v in enumerate(nodes)};r_=[];c_=[];w_=[]
    for v in nodes:
        for u in nbrs[v]:
            if u in loc:r_.append(loc[v]);c_.append(loc[u]);w_.append(elen(v,u,alpha))
    Dm=dijkstra(csr_matrix((w_,(r_,c_)),shape=(len(nodes),)*2),directed=False)
    def meas(s):
        m=np.zeros(len(nodes));m[loc[s]]=.5
        for u in nbrs[s]:m[loc[u]]+=.5/len(nbrs[s])
        return m
    a=meas(i);b=meas(j);sa=np.where(a>0)[0];sb=np.where(b>0)[0];C=Dm[np.ix_(sa,sb)];na,nb=len(sa),len(sb)
    Aeq=np.zeros((na+nb,na*nb))
    for p in range(na):Aeq[p,p*nb:(p+1)*nb]=1
    for q_ in range(nb):Aeq[na+q_,q_::nb]=1
    r=linprog(C.ravel(),A_eq=Aeq,b_eq=np.r_[a[sa],b[sb]],bounds=(0,None),method="highs");return 1-r.fun/elen(i,j,alpha)
OR={};t=time.time()
for a in ALPH:OR[a]=np.array([ricci(i,j,a) for i,j in ed]);out.setdefault("OR_seconds",{})[str(a)]=time.time()-t
dmin=np.minimum(dgd[ed[:,0]],dgd[ed[:,1]]);dmax=np.maximum(dgd[ed[:,0]],dgd[ed[:,1]]);shell=np.maximum(rpar[ed[:,0]],rpar[ed[:,1]]);p1=(P1[ed[:,0]]+P1[ed[:,1]])/2
vm=(vv[ed[:,0]]+vv[ed[:,1]])/2;dsum=dgd[ed[:,0]]+dgd[ed[:,1]];dq=np.clip(np.searchsorted(np.quantile(dsum,np.linspace(0,1,11)),dsum,side="right")-1,0,9)
for a in ALPH:
    kk=OR[a];r={"kappa_mean":float(kk.mean()),"kappa_std":float(kk.std()),"unstratified_spearman_omega":float(spearmanr(kk,omb)[0]),"n_edges":int(len(kk))}
    pairs=dmin*1000+dmax;r["degree_pair_exact"]=ST.strat_test(kk,omb,pairs,shell,min_n=30);r["degree_sum_deciles"]=ST.strat_test(kk,omb,dq,shell,min_n=30);r["vs_P1_degree_sum_deciles"]=ST.strat_test(kk,p1,dq,shell,min_n=30)
    r["PRIMARY"]=r["degree_pair_exact"] if r["degree_pair_exact"].get("n_strata",0)>=3 else r["degree_sum_deciles"];G6[f"kappa_OR_alpha{a}"]=r
out["G6"]=G6;out["seconds"]=time.time()-T0
json.dump(out,open("e8x_grav_r2_regge.json","w"),indent=1,default=float)
print({k:out[k] for k in ("seed1","unperturbed","G4","G5","sample","voronoi","Regge_summary")})
for k,r in G6.items():
    pr_=r["PRIMARY"];print(k,"unstrat",round(r["unstratified_spearman_omega"],3),"PRIMARY",pr_.get("status"),{x:(round(pr_[x],4) if isinstance(pr_[x],float) else pr_[x]) for x in ("rho_weighted","perm_p","n_strata","sign_consistency","half_rho") if x in pr_})
print("seconds",round(out["seconds"]))
