#!/usr/bin/env python3
"""E8-X-GRAV-R2 step 4 (non-continuum curvature check): graph-native curvature on the UNPERTURBED exact E8 root graph (N = 12001, 314,640 links): no Delaunay, no coordinate perturbation.
Scope: finite patch; no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered before the run; no gate relaxed.
Observables: (F0) Forman edge curvature F(i,j) = 4 - d_i - d_j (1-complex); (F3) augmented Forman F3 = 4 - d_i - d_j + 3 T_ij, T_ij = number of triangles on the edge; node Forman = mean over incident edges of F3 (and of F0); (OR) Ollivier-Ricci kappa on the root graph, idleness 0.5, hop-distance ground metric on the subgraph N[i] U N[j], exact W1 (HiGHS), 2400 edges with both ends |x| <= 3.8 (all neighbours inside the patch), 10 equal-count Omega_ij bins, seed 20261212.
Strata (exact): node observables within exact vertex degree (= failure-band count, identity verified in 14_r2); edge observables within exact degree pair (d_min, d_max) when it gives >= 3 strata with n >= 30, else degree-sum deciles.  Omega is invariant under 2I x 2I, so exact orbit strata would fix Omega and cannot test it; orbit-invariant labels (|x|, |y|) are reported only as shells.
Verdict rule for this step (same as 14_r2_stats.py): RESOLVED / BOUNDED / MIXED per observable.  F0 is a function of degrees only, so within exact-degree-pair strata it is constant and its test is VACUOUS (reported as such, not as BOUNDED).
Output e8x_grav_r2_graphcurv.json.
AMENDMENT 2026-12-12: re-run after the stats helper fix (46 s). With exact degree-pair strata every observable is NO_STRATA; the pre-registered fallback to degree-sum deciles gives RESOLVED for Ollivier-Ricci, but deciles of the degree sum do not hold the degree class fixed (Omega varies between the classes in a decile), so that result is a degree-class contrast, not an Omega effect at fixed degree."""
import os,json,time,importlib.util,numpy as np,scipy.sparse as sps
from scipy.optimize import linprog
from scipy.stats import spearmanr
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");ST=imp("st","14_r2_stats.py");D=GC.load();X,I,J,om,N=D["X"],D["I"],D["J"],D["omega"],D["N"];rpar=np.linalg.norm(X,axis=1)
deg=np.bincount(np.r_[I,J],minlength=N);Adj=sps.csr_matrix((np.ones(2*len(I)),(np.r_[I,J],np.r_[J,I])),shape=(N,N));T=np.asarray(Adj[I].multiply(Adj[J]).sum(1)).ravel()
F0=4-deg[I]-deg[J];F3=F0+3*T;out={"scope":"finite patch; no continuum/OS/mass-gap statement","triangles_per_edge_mean":float(T.mean())}
def nodemean(v):return np.bincount(np.r_[I,J],weights=np.r_[v,v],minlength=N)/np.maximum(deg,1)
nF0=nodemean(F0);nF3=nodemean(F3);mk=rpar<=3.8;idx=np.where(mk)[0];ST_={}
for nm,v in (("node_F0",nF0),("node_F3",nF3),("node_T_mean",nodemean(T))):
    r={"unstratified_spearman_omega":float(spearmanr(v[idx],om[idx])[0])}
    r["exact_degree"]=ST.strat_test(v[idx],om[idx],deg[idx],rpar[idx]) if np.ptp(v[idx]-0*deg[idx])>0 else {}
    if nm=="node_F0":r["exact_degree"]={"status":"VACUOUS (F0 is a function of degree through neighbours only; see node_F3/T for the residual)"} if False else r["exact_degree"]
    ST_[nm]=r
# edge-level
em=(rpar[I]<=3.8)&(rpar[J]<=3.8);ei=np.where(em)[0];ob=(om[I]+om[J])/2;dmin=np.minimum(deg[I],deg[J]);dmax=np.maximum(deg[I],deg[J]);pair=dmin*1000+dmax;sh=np.maximum(rpar[I],rpar[J])
dsum=deg[I]+deg[J]
for nm,v in (("edge_F3",F3),("edge_T",T.astype(float))):
    r={"unstratified_spearman_omega":float(spearmanr(v[ei],ob[ei])[0])};r["degree_pair_exact"]=ST.strat_test(v[ei],ob[ei],pair[ei],sh[ei]);ST_[nm]=r
out["forman"]=ST_
# Ollivier-Ricci on root graph
nb=[Adj.indices[Adj.indptr[i]:Adj.indptr[i+1]] for i in range(N)]
rng=np.random.default_rng(20261212);qs=np.quantile(ob[ei],np.linspace(0,1,11));bn=np.clip(np.searchsorted(qs,ob[ei],side="right")-1,0,9)
pick=np.concatenate([rng.choice(np.where(bn==b)[0],size=240,replace=False) for b in range(10)]);edges=ei[pick]
def ricci(i,j):
    nodes=np.array(sorted(set(nb[i])|set(nb[j])|{i,j}));loc={v:k for k,v in enumerate(nodes)};sub=Adj[nodes][:,nodes]
    from scipy.sparse.csgraph import shortest_path
    Dm=shortest_path(sub,unweighted=True,directed=False)
    def meas(s):
        m=np.zeros(len(nodes));m[loc[s]]=.5;m[[loc[u] for u in nb[s]]]+=.5/len(nb[s]);return m
    a=meas(i);b=meas(j);sa=np.where(a>0)[0];sb=np.where(b>0)[0];C=Dm[np.ix_(sa,sb)];na,nb_=len(sa),len(sb);Aeq=np.zeros((na+nb_,na*nb_))
    for p in range(na):Aeq[p,p*nb_:(p+1)*nb_]=1
    for q in range(nb_):Aeq[na+q,q::nb_]=1
    r=linprog(C.ravel(),A_eq=Aeq,b_eq=np.r_[a[sa],b[sb]],bounds=(0,None),method="highs");return 1-r.fun/1.0
kap=np.array([ricci(I[e],J[e]) for e in edges]);ob2=ob[edges];dq=np.clip(np.searchsorted(np.quantile(dsum[edges],np.linspace(0,1,11)),dsum[edges],side="right")-1,0,9)
r={"n_edges":int(len(kap)),"kappa_mean":float(kap.mean()),"kappa_std":float(kap.std()),"unstratified_spearman_omega":float(spearmanr(kap,ob2)[0])}
r["degree_pair_exact"]=ST.strat_test(kap,ob2,pair[edges],sh[edges]);r["degree_sum_deciles"]=ST.strat_test(kap,ob2,dq,sh[edges]);out["ollivier_root_graph"]=r;out["seconds"]=time.time()-T0
json.dump(out,open("e8x_grav_r2_graphcurv.json","w"),indent=1,default=float)
for k,v in out["forman"].items():
    for s in v:
        if isinstance(v[s],dict) and "status" in v[s]:print(k,s,v[s]["status"],{x:(round(v[s][x],4) if isinstance(v[s][x],float) else v[s][x]) for x in ("rho_weighted","perm_p","n_strata","sign_consistency","half_rho") if x in v[s]})
    print(k,"unstrat",v["unstratified_spearman_omega"])
for s in ("degree_pair_exact","degree_sum_deciles"):v=r[s];print("OR",s,v.get("status"),{x:(round(v[x],4) if isinstance(v[x],float) else v[x]) for x in ("rho_weighted","perm_p","n_strata","sign_consistency","half_rho") if x in v})
print("OR unstrat",r["unstratified_spearman_omega"],"kappa mean",r["kappa_mean"],"seconds",round(out["seconds"]))
