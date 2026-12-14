#!/usr/bin/env python3
"""E8-X-SLICE, task 2: E8 model-set graph versus the Z5 x Z5 product graph on matched patches, and the G-equivariance of the A4* integer-lift Sturmian level rule.
Scope: finite patches and lattice algebra; the Z5 factor is the repository's PF-I9 direct builder with the generic phason offset of the source; no continuum, OS or mass-gap statement.
Pre-registered (written before the run; no gate relaxed afterwards):
 (B1) Root kinds.  For each of the 240 roots, the squared norms of its components in L* and L'* (the two A4 factors).  Directive claim to test: each of the 200 glue roots has a component equal to a unit weight +-w_j (norm 4/5, one of the 10
      vectors +-w_j of the factor simplex) in exactly one factor.  Expectation: 100 roots per factor with that property, the other component of norm 6/5.  Outcome reported either way.
 (B2) E8 patch (R = 2.618, 3.236; stored sites): link and degree statistics for all roots, the 40 intra roots only (graph components counted), the 200 glue roots only; triangles per link (A@A) for the full graph.
 (B3) Product patch (matched): vertices (x-position (c z1(a), c' z1(b)) with c, c' the scale constants fitted as in script 10, |x| <= R), links = unit steps +-e_j in one factor, degree distribution, number of mixed squares, triangles per link.
 (B4) Kernel of the zero-field D0 (H = (i/2) w gamma.n, n the unit direction of the 4D difference): E8 full (expect 4 from E8-X-ZEROMODES), E8 intra only, E8 glue only, product graph.  Count |E| < 1e-9 from sparse shift-invert (sigma = 1e-6, k = 60; 'complete' only if the 60th eigenvalue |E| exceeds 1e-6).
 (B5) Sturmian rule (p0_z8/12 convention: canonical integer lift with sum in 0..4, level m_a of the +w_a step, weight tA = 1 if floor((l+1)/phi) != floor(l/phi) else tB = 1/phi^2; intra roots average the two unit-step weights; the choice of simplex +W versus -W is the author's 'sign').
      For each of the 7200 effective group elements g = (u,v), compare the weight of every link with that of its image link: report, for sign = +1 and -1, the number of g leaving all link weights invariant, split by whether g preserves L and L' (order 100), swaps them (100), or neither.  Also the fraction of links changed (min, median, max).
 (B6) Kernel of D_w with the Sturmian weights (sign +1 and -1) at R = 2.618, 3.236: reported without prediction.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json (as for 07).  About 10 minutes.  Output e8x_slice_product_vs_e8.json."""
import sys,os,json,time,itertools,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.linalg as sla,scipy.sparse.csgraph as cg
here=os.path.dirname(os.path.abspath(__file__));T0=time.time()
src=open(os.path.join(here,"07_z5_slice_exact.py")).read().split('out["S3"]=')[0]
g07={"__file__":os.path.join(here,"07_z5_slice_exact.py"),"__name__":"s07"};exec(compile(src,"07_head","exec"),g07)
M,Q,L,R8,E,S1,S2,U,Uc,qm=[g07[k] for k in ("M","Q","L_","R8","E","S1","S2","U","Uc","qm")]
PHI=(1+5**.5)/2;GAM=L.G;w5=np.exp(2j*np.pi/5)
Sm=[S.T@np.linalg.pinv(S@S.T)@S for S in (S1,S2)]
out={"scope":"finite patches and lattice algebra; no continuum/OS/mass-gap statement"}
# ---- B1
rp=[R8@Sm[0],R8@Sm[1]];rn=[(rp[0]**2).sum(1),(rp[1]**2).sum(1)]
pairs={}
for a,b in zip(np.round(rn[0],4),np.round(rn[1],4)):pairs[f"{a},{b}"]=pairs.get(f"{a},{b}",0)+1
def simplex(f):
    q=rp[f][np.isclose(rn[f],0.8)];V=np.unique(np.round(q,6),axis=0);assert len(V)==10
    w0=V[0];Sx=[w0]+[v for v in V if np.isclose(v@w0,-0.2)];assert len(Sx)==5;return np.array(Sx)
Wf=[simplex(0),simplex(1)]
unit_is_w=[];
for f in (0,1):
    ok=0
    for r in np.where(np.isclose(rn[f],0.8))[0]:
        d=np.concatenate([np.abs(Wf[f]-rp[f][r]).max(1),np.abs(Wf[f]+rp[f][r]).max(1)]);ok+=int(d.min()<1e-5)
    unit_is_w.append(ok)
both=int((np.isclose(rn[0],0.8)&np.isclose(rn[1],0.8)).sum())
out["B1"]=dict(norm_pairs_L_Lp=pairs,roots_unit_in_L=int(np.isclose(rn[0],0.8).sum()),roots_unit_in_Lp=int(np.isclose(rn[1],0.8).sum()),roots_unit_in_both=both,unit_components_equal_pm_w=unit_is_w,
  intra_roots=int((np.isclose(rn[0],0)|np.isclose(rn[1],0)).sum()))
# ---- sites, links
keyf=lambda x:tuple(np.round(x,5));ridx={keyf(r):i for i,r in enumerate(L.R8)}
def patch(R):
    pt=Q.e8_patch_y(L,R);P=np.c_[pt["X"],pt["Y"]];I,J=pt["I"],pt["J"];r=np.array([ridx[keyf(d)] if keyf(d) in ridx else ridx[keyf(-d)] for d in P[J]-P[I]]);return pt,P,I,J,r
# map L.R8 to R8 order (same set up to order) -> kind arrays by value
r8idx={keyf(r):i for i,r in enumerate(R8)}
kind_of=np.array([r8idx[keyf(r)] for r in L.R8])
def kindarr(sel):return sel[kind_of]
isunit=[kindarr(np.isclose(rn[f],0.8)) for f in (0,1)];isintra=kindarr(np.isclose(rn[0],0)|np.isclose(rn[1],0))
Rs=[kindarr(np.c_[rp[0],rp[1]][:,:0].shape[0]*0==0) if False else None]
def bsr(pt,I,J,sel_link,w=None):
    return sps.csr_matrix((np.ones(sel_link.sum()),(I[sel_link],J[sel_link])),shape=(len(pt["X"]),)*2)
def Hmat(X,I,J,w):
    d=X[J]-X[I];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4);N=len(X)
    rows=np.concatenate([(4*I[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()])
    cols=np.concatenate([(4*J[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*N,4*N))
def kernel(H):
    k=min(60,H.shape[0]-2)
    ev=np.sort(np.abs(sla.eigsh(H.tocsc(),k=k,sigma=1e-6,which="LM",return_eigenvectors=False)))
    return dict(dim_ker=int((ev<1e-9).sum()),largest_of_k=float(ev[-1]),complete=bool(ev[-1]>1e-6),smallest_nonzero=float(ev[ev>=1e-9][0]) if (ev>=1e-9).any() else None)
def deg_hist(A):
    d=np.asarray((A+A.T).sum(1)).ravel().astype(int);u,c=np.unique(d,return_counts=True);return {int(a):int(b) for a,b in zip(u,c)}
def tri_per_link(A):
    S=(A+A.T).tocsr();S.data[:]=1;T=(S@S).multiply(S);T=sps.triu(T,1);vals=np.asarray(T.data).astype(int);u,c=np.unique(vals,return_counts=True);return {int(a):int(b) for a,b in zip(u,c)}
# ---- B2 / B4 (E8)
out["B2_B4_E8"]={}
for R in (2.618,3.236):
    pt,P,I,J,r=patch(R);N=len(P);rec={"N":int(N),"links_all":int(len(I))}
    ia=isintra[r];gl=~ia
    for name,sel in (("all",np.ones(len(I),bool)),("intra40",ia),("glue200",gl)):
        A=sps.csr_matrix((np.ones(sel.sum()),(I[sel],J[sel])),shape=(N,N));nc,_=cg.connected_components(A,directed=False)
        e=dict(links=int(sel.sum()),components=int(nc),degree_hist=deg_hist(A),mean_degree=float(2*sel.sum()/N))
        if name=="all":e["triangles_per_link_hist"]=tri_per_link(A)
        e["D0_kernel"]=kernel(Hmat(pt["X"],I[sel],J[sel],np.ones(sel.sum())))
        rec[name]=e
    out["B2_B4_E8"][str(R)]=rec;print("E8 R",R,{k:(v["links"],v["components"],v["D0_kernel"]["dim_ker"]) for k,v in rec.items() if isinstance(v,dict)},round(time.time()-T0),"s",flush=True)
# ---- B3 / B4 (product)
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);real=os.makedirs;os.makedirs=lambda *a,**k:None
    try:spec.loader.exec_module(mod)
    finally:os.makedirs=real
    return mod
ROOT=os.path.abspath(os.path.join(here,"../../.."));i9=load("i9",os.path.join(ROOT,"research/scripts/verify_pf_i9_source_cut_project_bridge.py"));src9=load("src9",os.path.join(ROOT,"sources/originals/session-2026-12-01/paper3_coupled_compute.py"))
gamma=src9.GAMMA_GENERIC.copy()
cfit=json.load(open(os.path.join(here,"e8x_slice_z5_window_match.json")))["A1"]["abs_c_x_values"]
c1=cfit[0];c2=c1                              # same scale for both factors: the fit of script 10 for L; see A1 note in the ledger (L' fit not run separately)
out["B3_B4_product"]={"c_x_used":c1}
for R in (2.0,2.618):
    Rf=R/c1+1.0;d=i9.build_direct(Rf+4,gamma);Fl=sorted(k for k in d["labels"] if np.linalg.norm(np.asarray(k)@i9.PAR)<=Rf);Fidx={k:i for i,k in enumerate(Fl)}
    zf=np.array([np.asarray(k)@i9.PAR for k in Fl])*c1;nF=len(Fl);verts=[(a,b) for a in range(nF) for b in range(nF) if (zf[a]**2).sum()+(zf[b]**2).sum()<=R*R+1e-9]
    vid={v:i for i,v in enumerate(verts)};Xp=np.array([np.r_[zf[a],zf[b]] for a,b in verts]);N=len(verts)
    nb=[[ (Fidx.get(tuple(np.array(k)+s*np.eye(5,dtype=int)[j])),j,s) for j in range(5) for s in (1,-1)] for k in Fl]
    I=[];J=[];mix=0
    for (a,b),i in vid.items():
        for (a2,j,s) in nb[a]:
            if a2 is not None and (a2,b) in vid and vid[(a2,b)]>i:I.append(i);J.append(vid[(a2,b)])
        for (b2,j,s) in nb[b]:
            if b2 is not None and (a,b2) in vid and vid[(a,b2)]>i:I.append(i);J.append(vid[(a,b2)])
    I=np.array(I);J=np.array(J);A=sps.csr_matrix((np.ones(len(I)),(I,J)),shape=(N,N));nc,_=cg.connected_components(A,directed=False)
    pos=set(vid)
    for (a,b) in verts:
        for ja,sa,a2 in [(j,s,Fidx.get(tuple(np.array(Fl[a])+np.eye(5,dtype=int)[j]))) for j in range(5) for s in (1,)]:
            if a2 is None:continue
            for jb in range(5):
                b2=Fidx.get(tuple(np.array(Fl[b])+np.eye(5,dtype=int)[jb]))
                if b2 is not None and (a2,b) in pos and (a,b2) in pos and (a2,b2) in pos:mix+=1
    rec=dict(factor_patch_labels=int(nF),vertices=int(N),links=int(len(I)),components=int(nc),degree_hist=deg_hist(A),mean_degree=float(2*len(I)/N),mixed_squares=int(mix),triangles_per_link_hist=tri_per_link(A),link_x_length=float(np.linalg.norm(Xp[J[0]]-Xp[I[0]])))
    rec["D0_kernel"]=kernel(Hmat(Xp,I,J,np.ones(len(I))));out["B3_B4_product"][str(R)]=rec;print("product R",R,N,len(I),rec["D0_kernel"],round(time.time()-T0),"s",flush=True)
# ---- B5 / B6 Sturmian
def lifts(P,f,sign):
    q=P@Sm[f];fj=sign*(q@Wf[f].T);s=np.rint((-5*fj[:,0])%5).astype(int)%5;m=np.rint(fj+s[:,None]/5).astype(int);assert np.allclose(m,fj+s[:,None]/5,atol=1e-6) and (m.sum(1)==s).all();return m
stur=lambda lv:np.floor((lv+1)/PHI)!=np.floor(lv/PHI)
def sturm_w(P,I,J,r,sign):
    tA=1.0;tB=1/PHI**2;m=[lifts(P,0,sign),lifts(P,1,sign)];W=np.zeros(len(I));rr=R8[kind_of[r]] if False else L.R8[r]
    Rl=[rr@Sm[0],rr@Sm[1]]
    for f in (0,1):
        un=isunit[f][r];idx=np.where(un)[0]
        if len(idx):
            v=sign*(Rl[f][idx]@Wf[f].T);a=np.argmax(np.abs(v),axis=1);up=v[np.arange(len(idx)),a]>0;base=np.where(up,I[idx],J[idx]);lv=m[f][base,a];W[idx]=np.where(stur(lv),tA,tB)
    for f in (0,1):
        it=np.where(isintra[r]&(np.isclose(rn[1][kind_of[r]],0) if f==0 else np.isclose(rn[0][kind_of[r]],0)))[0]
        if len(it):
            v=sign*(Rl[f][it]@Wf[f].T);a=np.argmax(v,axis=1);b=np.argmin(v,axis=1);ar=np.arange(len(it));la=m[f][I[it],a];lb=m[f][I[it],b]-1;W[it]=0.5*(np.where(stur(la),tA,tB)+np.where(stur(lb),tA,tB))
    return W
R=3.236;pt,P,I,J,r=patch(R);N=len(P);out["B5_B6"]={"R":R,"N":int(N),"links":int(len(I))}
idxmap={keyf(p):i for i,p in enumerate(P)}
UU=np.array([[qm(U[a][None],np.array([[1,0,0,0.]]))[0]] for a in range(120)])[:,0]
neg=[int(np.argmin(np.abs(U+U[a]).max(1))) for a in range(120)]
Zb=np.vstack([g07["BL"]@E,g07["BLp"]@E]);inS=lambda Z,S_:np.linalg.norm(Z-Z@S_,axis=1).max()<1e-7
def img(a,b,Z):return np.hstack([qm(qm(U[a][None],Z[:,:4]),U[b][None]),qm(qm(Uc[a][None],Z[:,4:]),Uc[b][None])])
rows=np.r_[I,J];cols=np.r_[J,I]
for sign in (1,-1):
    w=sturm_w(P,I,J,r,sign);Wd=np.zeros((N,N));Wd[I,J]=w;Wd[J,I]=w;wl=Wd[rows,cols];res={"frac_tA":float(np.isclose(w,1).mean()),"n_distinct":int(len(np.unique(np.round(w,9))))}
    stats={"preserve":[],"swap":[],"other":[]};nbad=0;done=0
    for a in range(120):
        if a>neg[a]:continue
        for b in range(120):
            Xn=qm(qm(U[a][None],P[:,:4]),U[b][None]);Yn=qm(qm(Uc[a][None],P[:,4:]),Uc[b][None]);Pn=np.hstack([Xn,Yn])
            p=np.array([idxmap.get(keyf(x),-1) for x in Pn])
            if (p<0).any():nbad+=1;continue
            ch=float((~np.isclose(Wd[p[rows],p[cols]],wl,atol=1e-9)).mean());Zi=img(a,b,Zb)
            cl="preserve" if inS(Zi[:4],Sm[0]) and inS(Zi[4:],Sm[1]) else ("swap" if inS(Zi[:4],Sm[1]) and inS(Zi[4:],Sm[0]) else "other");stats[cl].append(ch);done+=1
    summ={}
    for k,v in stats.items():
        v=np.array(v);summ[k]=dict(n=int(len(v)),n_invariant=int((v==0).sum()),frac_changed_min=float(v.min()) if len(v) else None,median=float(np.median(v)) if len(v) else None,max=float(v.max()) if len(v) else None)
    res.update(group_elements_tested=int(done),sites_not_mapped=int(nbad),by_class=summ);out["B5_B6"][f"sign{sign:+d}"]=res
    H=Hmat(pt["X"],I,J,w);res["D_w_kernel"]=kernel(H);print("sturmian sign",sign,res["by_class"],res["D_w_kernel"],round(time.time()-T0),"s",flush=True)
for R2 in (2.618,):
    pt2,P2,I2,J2,r2=patch(R2)
    for sign in (1,-1):out["B5_B6"][f"D_w_kernel_R{R2}_sign{sign:+d}"]=kernel(Hmat(pt2["X"],I2,J2,sturm_w(P2,I2,J2,r2,sign)))
out["seconds"]=round(time.time()-T0,1)
json.dump(out,open(os.path.join(here,"e8x_slice_product_vs_e8.json"),"w"),indent=1);print("done",out["seconds"])
