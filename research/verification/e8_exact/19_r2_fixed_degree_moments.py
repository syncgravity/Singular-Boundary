#!/usr/bin/env python3
"""E8-X-GRAV-R2b: fixed-degree depth check with EXACT local spectral moments of the zero-field Dirac operator D0 on the INFINITE E8 model set, built site by site from the window rule (no finite-patch truncation).
Scope: exact local moments of a lattice operator; no continuum Yang-Mills, OS positivity or mass-gap statement; no continuum curvature claim.  Pre-registered before the run; no gate relaxed.
Why: in the R <= 5.09 patch the 'degree 61' stratum of 2640 sites is two shells: |x| = 3.371 (1200 sites, Omega 0.1246, complete neighbourhoods) and |x| = 4.183 (1440 sites, Omega 0.2361) whose neighbourhoods are truncated: its patch degree is 61 but its failure-band degree #{alpha : y + alpha_perp in W} is 67.  A patch-degree match across shells is therefore partly a truncation coincidence.
Method: a site is a pair (x, y).  Its neighbours in the infinite model set are (x + a_par, y + a_perp) for the 240 roots a with y + a_perp in W (closed window, depth >= -1e-9).  For a representative of each G-class (class key = (|x|^2, |y|^2, Omega, failure-band degree), two random representatives per class, seed 20261212) a 4-hop ball is generated and H = zero-field D0 (unit weights, H = (i/2) gamma.n on links, links generated from nodes of hop <= 3) applied to the four spinor vectors at the site: m_{2k} = sum_s ||H^k e_s||^2 for k = 1..4 (spinor-traced, exact up to double precision).  Then q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4, and the heat-kernel diagonal from the moment series k(t) = (1/4) sum_{n<=4} (-t)^n m_{2n}/n! at t = 4 t~/d-bar, d-bar = 52.4356 (the patch mean, a fixed unit), t~ in {0.05, 0.1}; slope s = -(ln k(0.1) - ln k(0.05))/(t(0.1) - t(0.05)).  Truncation error is estimated by the size of the last retained term (reported).
Gates: (D1) G-invariance: relative spread of m4, m6, m8 between the two representatives of a class < 1e-9.  (D2) m2 equals the failure-band degree for every class (identity).  (D3) fixed-degree test: for every failure-band degree shared by >= 2 classes with complete 4-hop balls, report differences in q4, q6, q8 and slope; 'dependence at fixed degree EXISTS' if |dq4|/q4 > 1e-6, 'ABSENT to 1e-9' if all relative differences < 1e-9, otherwise reported as intermediate.  With one pair there is no statistic; a pair differs in Omega, |x| and |y| together, so an EXISTS result is a shell effect at fixed degree and is NOT attributed to Omega alone.  Descriptive only (no gate): Spearman of q4 and slope against Omega over all classes, raw and after removing a quadratic fit in degree (14 classes: low power).
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.  Output e8x_grav_r2b_moments.json.
AMENDMENT 2026-12-13: first launch doubled every link (edges were recorded from both endpoints; m2 = 4 x degree) and was killed after one class; links are now de-duplicated, then the run was completed (430 s logged).  After the run: the moment series k(t) is truncated at m8 and its last retained term is 1.0e-3 to 4.2e-3 at t~ = 0.1, the same size as the class-to-class differences of k (7e-4 at degree 68), so the heat-kernel value and slope differences are NOT resolved and are not claimed; the verdict rests on the exact moments q4, q6, q8 only."""
import os,json,time,importlib.util,numpy as np,scipy.sparse as sps
from scipy.stats import spearmanr
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");m02=imp("m02","02_zero_modes_symmetry.py");GAM=m02.L.G
D=GC.load();P,X,Y,om,N,R8,dep,eq=D["P"],D["X"],D["Y"],D["omega"],D["N"],D["R8"],D["depth"],D["eq"]
nrm=eq[:,:4];bb=eq[:,4];RA=R8[:,:4];RP=R8[:,4:]
def inW(Yc):return np.min(-(Yc@nrm.T+bb[None,:]),axis=1)>=-1e-9
def fb_degree(y):return int(sum(inW(y[None,:]+RP[k][None,:])[0] for k in range(240)))
def ball(x0,y0,K=4):
    nodes=[np.r_[x0,y0]];key=lambda c:tuple(np.round(c*1e6).astype(np.int64));idx={key(nodes[0]):0};hop=[0];E_i=[];E_j=[];frontier=[0]
    for h in range(K):
        new=[]
        for a in range(0,len(frontier),400):
            fr=np.array(frontier[a:a+400]);C=np.array([nodes[i] for i in fr]);Yc=(C[:,None,4:]+RP[None,:,:]).reshape(-1,4);ok=np.array([inW(Yc[b:b+20000]) for b in range(0,len(Yc),20000)],dtype=object);ok=np.concatenate(list(ok)) if len(ok)>1 else ok[0]
            ok=ok.reshape(len(fr),240)
            for r,i in enumerate(fr):
                for k in np.where(ok[r])[0]:
                    c=nodes[i]+np.r_[RA[k],RP[k]];kk=key(c)
                    if kk not in idx:idx[kk]=len(nodes);nodes.append(c);hop.append(h+1);new.append(idx[kk])
                    E_i.append(i);E_j.append(idx[kk])
        frontier=new
    pr=np.unique(np.sort(np.stack([np.array(E_i),np.array(E_j)],1),axis=1),axis=0)
    return np.array(nodes),pr[:,0],pr[:,1],np.array(hop)
def moments(x0,y0):
    nd,Ei,Ej,hop=ball(x0,y0);Xs=nd[:,:4];n=len(nd);d=Xs[Ej]-Xs[Ei];nh=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*np.einsum("kc,cab->kab",nh,GAM);ar=np.arange(4)
    rows=np.concatenate([(4*Ei[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*Ej[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()]);cols=np.concatenate([(4*Ej[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*Ei[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    vals=np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]);H=sps.coo_matrix((vals,(rows,cols)),shape=(4*n,4*n)).tocsr();H.sum_duplicates()
    V=np.zeros((4*n,4),complex);V[:4,:]=np.eye(4);m=[];cur=V;vs=[V]
    for k in range(1,5):cur=H@cur;vs.append(cur)
    return [float((np.abs(vs[k])**2).sum()) for k in range(1,5)],n
dbar=52.43563036413632;ts={tt:4*tt/dbar for tt in (0.05,0.1)}
def series(m):
    mm=[4.0]+list(m);out={}
    for tt,t in ts.items():
        terms=[(-t)**k*mm[k]/np.math.factorial(k) if False else (-t)**k*mm[k]/float(np.prod(range(1,k+1))) for k in range(5)];out[tt]=(sum(terms)/4,abs(terms[-1])/4)
    return out
rng=np.random.default_rng(20261212);dgb=np.array([fb_degree(Y[i]) for i in range(N)])
key=[(round(float((X[i]**2).sum()),4),round(float((Y[i]**2).sum()),4),round(float(om[i]),6),int(dgb[i])) for i in range(N)];cls={}
for i,k in enumerate(key):cls.setdefault(k,[]).append(i)
res=[];print(len(cls),"classes",flush=True)
for k,mem in sorted(cls.items()):
    reps=rng.choice(mem,size=min(2,len(mem)),replace=False);mo=[];nb=[]
    for r in reps:m,n=moments(X[r],Y[r]);mo.append(m);nb.append(n)
    mo=np.array(mo);sp=float(np.max(np.abs(mo[0]-mo[-1])/mo[0])) if len(mo)>1 else None;m=mo[0];s=series(m)
    sl=-(np.log(s[0.1][0])-np.log(s[0.05][0]))/(ts[0.1]-ts[0.05])
    res.append(dict(x2=k[0],y2=k[1],omega=k[2],fb_degree=k[3],n_sites=len(mem),patch_degree_values=sorted(set(int(np.bincount(np.r_[D["I"],D["J"]],minlength=N)[i]) for i in mem)),m2=m[0],m4=m[1],m6=m[2],m8=m[3],q4=m[1]/m[0]**2,q6=m[2]/m[0]**3,q8=m[3]/m[0]**4,k_t0_05=s[0.05][0],k_t0_1=s[0.1][0],trunc_err_t0_1=s[0.1][1],slope=sl,rel_spread_between_reps=sp,ball_nodes=int(nb[0])))
    print(res[-1]["x2"],res[-1]["omega"],res[-1]["fb_degree"],"m2",round(m[0],6),"q4",round(res[-1]["q4"],6),"slope",round(sl,4),"spread",sp,int(time.time()-T0),"s",flush=True)
out={"scope":"exact local moments, infinite model set from the window rule; no continuum/OS/mass-gap/curvature claim","classes":res}
out["D1_max_rep_spread"]=max(r["rel_spread_between_reps"] or 0 for r in res);out["D1_pass"]=bool(out["D1_max_rep_spread"]<1e-9)
out["D2_max_abs_m2_minus_degree"]=max(abs(r["m2"]-r["fb_degree"]) for r in res);out["D2_pass"]=bool(out["D2_max_abs_m2_minus_degree"]<1e-8)
pairs=[];by={}
for r in res:by.setdefault(r["fb_degree"],[]).append(r)
for d,L in sorted(by.items()):
    if len(L)>=2:
        for a in range(len(L)):
            for b in range(a+1,len(L)):
                A,B=L[a],L[b];rel=lambda u:abs(A[u]-B[u])/abs(A[u]);pairs.append(dict(degree=d,class_a=[A["x2"],A["y2"],A["omega"],A["n_sites"]],class_b=[B["x2"],B["y2"],B["omega"],B["n_sites"]],rel_diff_q4=rel("q4"),rel_diff_q6=rel("q6"),rel_diff_q8=rel("q8"),slope_diff=A["slope"]-B["slope"],verdict="EXISTS" if rel("q4")>1e-6 else ("ABSENT to 1e-9" if max(rel("q4"),rel("q6"),rel("q8"))<1e-9 else "intermediate")))
out["D3_pairs"]=pairs
om_=np.array([r["omega"] for r in res]);dg=np.array([r["fb_degree"] for r in res],float);w=np.array([r["n_sites"] for r in res])
def resid(y):
    Z=np.c_[np.ones_like(dg),dg,dg**2];return y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
out["descriptive"]={nm:dict(spearman_raw=float(spearmanr(om_,np.array([r[nm] for r in res]))[0]),spearman_after_quadratic_degree=float(spearmanr(om_,resid(np.array([r[nm] for r in res])))[0])) for nm in ("q4","q6","slope")};out["descriptive"]["n_classes"]=len(res)
out["seconds"]=time.time()-T0;json.dump(out,open("e8x_grav_r2b_moments.json","w"),indent=1,default=float)
print("D1",out["D1_pass"],out["D1_max_rep_spread"],"D2",out["D2_pass"],out["D2_max_abs_m2_minus_degree"]);print("D3",json.dumps(pairs,default=float));print(out["descriptive"]);print("seconds",round(out["seconds"]))
