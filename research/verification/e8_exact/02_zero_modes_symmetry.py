"""e8_exact 02: explicit symmetry group action on the E8 model-set patches and a symmetry-resolved count of the kernel of D0 (ledger target E8-X-ZEROMODES, part 2).
Scope: linear algebra of the zero-field D0 on finite open patches. No gauge field, continuum limit, OS positivity or mass-gap statement.
Setting: the icosian lattice is a two-sided module over the binary icosahedral group 2I (120 unit icosians u).  A site is q with x = sqrt(xi) q (physical embedding, phi) and
 y = sqrt(xi') sigma(q) (Galois conjugate, phi -> 1 - phi).  g = (u,v) acts by x -> u x v, y -> sigma(u) y sigma(v) (Hamilton quaternion products; sigma applied to the exact (A,B) entries).
 (u,v) and (-u,-v) act identically; the effective group has order 7200.  It preserves the quadratic form, hence the 240 roots and the Voronoi window.
Pre-registered statements (written before the final run; no gate relaxed post hoc):
 (T1) For all 120 left and all 120 right multiplications every site of every patch (R in {1.236, 2, phi^2, 3.236, phi^3}) has an image site in the patch (0 missing).
 (T2) Orbits (connected components under the 240 maps) and stabilisers (enumerated over all 14400 pairs at one representative per orbit).  Fix(x) = common fixed space in R^4 of the stabiliser's rotation matrices.
      For f invariant under G, V_x = sum_y f_y n_xy lies in Fix(x).  Unknowns: n_orb invariant values.  Equations: sum over non-origin orbits of dim Fix (origin: Fix = 0, vacuous).
      Prediction: dim Fix = 1 for every non-origin orbit at R <= 3.236 (so an invariant solution exists: n_orb - (n_orb - 1) >= 1); the same count at phi^3 is reported, not predicted.
 (T3) Spin lift: S(g) solves S gamma_mu S^dagger = sum_nu O_{nu mu} gamma_nu (unitary, det 1).  U_g psi_{g x} = S psi_x commutes with D0 (residual < 1e-12).  Abelian subgroup <(u1,1),(1,v1)>, u1, v1 of order 10 (real part phi/2),
      is diagonalised exactly (complex Schur per orbit); D0 is block-diagonalised into joint-eigen sectors; the sector sizes sum to 4N and the block residual |H B - B H_s| < 1e-10.
      The kernel dimension is the sum over sectors of #(|E| < 1e-9).  Prediction: 4 at R <= 3.236 (validates the method against the dense counts of 01).  At phi^3 the outcome is NOT predicted; the 10 smallest |E| are reported
      (an eigenvalue is called an exact zero only if < 1e-9; the reported gap to the next level decides between zero and 'small but nonzero').
Run in a directory with the five e8_inputs arrays: python 02_zero_modes_symmetry.py [--skip-phi3].  About 10 min with phi^3.  Output e8x_zero_modes_symmetry.json.
"""
import sys,os,json,time,itertools,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.csgraph as cg,scipy.linalg as sl
HERE=os.path.dirname(os.path.abspath(__file__));QD=os.path.join(HERE,"../qc_boundary_interior");sys.path.insert(0,QD)
s=importlib.util.spec_from_file_location("qc",os.path.join(QD,"00_qc_dW_ratio_test.py"));Q=importlib.util.module_from_spec(s);s.loader.exec_module(Q);L=Q.lib();PHI=Q.PHI;PHIC=(1-5**.5)/2;GAM=L.G
def twoI():
    els=set()
    for i in range(4):
        for sg in (1,-1):
            v=[(0,0)]*4;v[i]=(2*sg,0);els.add(tuple(v))
    for sg in itertools.product((1,-1),repeat=4):els.add(tuple((a,0) for a in sg))
    base=[(0,1),(1,0),(-1,1),(0,0)]
    for p in itertools.permutations(range(4)):
        if sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])%2:continue
        for sg in itertools.product((1,-1),repeat=3):
            vals=[(sg[k]*base[k][0],sg[k]*base[k][1]) for k in range(3)]+[(0,0)];v=[None]*4
            for i in range(4):v[p[i]]=vals[i]
            els.add(tuple(v))
    els=sorted(els);f=lambda q,F:np.array([(c[0]+c[1]*F)/2 for c in q]);return np.array([f(q,PHI) for q in els]),np.array([f(q,PHIC) for q in els])
def qm(a,b):
    a0,a1,a2,a3=np.moveaxis(a,-1,0);b0,b1,b2,b3=np.moveaxis(b,-1,0)
    return np.stack([a0*b0-a1*b1-a2*b2-a3*b3,a0*b1+a1*b0+a2*b3-a3*b2,a0*b2-a1*b3+a2*b0+a3*b1,a0*b3+a1*b2-a2*b1+a3*b0],-1)
U,Uc=twoI();assert len(U)==120
E4=np.eye(4)
def sitemap(X,Y,iu,iv,idx):
    Xn=qm(qm(U[iu][None],X),U[iv][None]);Yn=qm(qm(Uc[iu][None],Y),Uc[iv][None])
    return np.array([idx.get(tuple(np.round(np.r_[a,b],4)),-1) for a,b in zip(Xn,Yn)])
def Omat(iu,iv):return np.stack([qm(qm(U[iu],E4[k]),U[iv]) for k in range(4)],1)
def spin(O):
    cols=[]
    for a in range(4):
        for b in range(4):
            S=np.zeros((4,4),complex);S[a,b]=1;r=[]
            for m in range(4):
                Gm=sum(O[n,m]*GAM[n] for n in range(4));r.append((S@GAM[m]-Gm@S).ravel())
            cols.append(np.concatenate(r))
    u,sv,vh=np.linalg.svd(np.array(cols).T);assert sv[-1]<1e-10 and sv[-2]>1e-6,sv[-3:]
    S=vh[-1].conj().reshape(4,4);S=S/np.linalg.det(S)**0.25;assert np.allclose(S@S.conj().T,np.eye(4),atol=1e-9);return S
def order10(side):
    for i in range(120):
        if abs(U[i][0]-PHI/2)<1e-9:return i
def analyse(R):
    pt=Q.e8_patch_y(L,R);X,Y=pt["X"],pt["Y"];N=len(X);idx={tuple(np.round(np.r_[x,y],4)):i for i,(x,y) in enumerate(zip(X,Y))};rec={"R":R,"N":int(N)}
    one=[i for i in range(120) if abs(U[i]-np.array([1,0,0,0])).max()<1e-12][0];rows=[];cols=[];missing=0
    for i in range(120):
        for a,b in ((i,one),(one,i)):
            m=sitemap(X,Y,a,b,idx);missing+=int((m<0).sum());m=np.where(m<0,np.arange(N),m);rows+=list(range(N));cols+=list(m)
    rec["T1_missing_images"]=missing
    nc,lab=cg.connected_components(sps.coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(N,N)),directed=False);sizes=np.bincount(lab)
    UU,VV=np.meshgrid(np.arange(120),np.arange(120),indexing="ij");UU=UU.ravel();VV=VV.ravel();orb=[]
    for c in range(nc):
        s0=np.where(lab==c)[0][0];x,y=X[s0],Y[s0];xn=qm(qm(U[UU],x[None]),U[VV]);yn=qm(qm(Uc[UU],y[None]),Uc[VV])
        st=np.where((np.abs(xn-x).max(1)<1e-8)&(np.abs(yn-y).max(1)<1e-8))[0]
        Mx=np.vstack([E4-Omat(UU[k],VV[k]) for k in st]);fix=int((np.linalg.svd(Mx,compute_uv=False)<1e-8).sum())
        orb.append(dict(size=int(sizes[c]),stab_order=len(st)//2,x2=round(float(x@x),6),y2=round(float(y@y),6),fixdim=fix,orbit_times_stab_eq_7200=bool(sizes[c]*(len(st)//2)==7200)))
    orb.sort(key=lambda o:(o["x2"],o["size"]));rec["orbits"]=orb;rec["n_orbits"]=nc
    eq=sum(o["fixdim"] for o in orb if o["x2"]>0);rec["unknowns"]=nc;rec["equations"]=int(eq);rec["invariant_solutions_lower_bound"]=int(nc-eq)
    # spin lift sector decomposition
    i1=order10(0);g1=(i1,one);g2=(one,i1);H=L.sparse_H(pt).tocsr();perms=[];Us=[]
    for (a,b) in (g1,g2):
        m=sitemap(X,Y,a,b,idx);assert (m>=0).all();S=spin(Omat(a,b));perms.append(m)
        Ug=sps.csr_matrix((np.tile(S.ravel(),N),((4*m[:,None,None]+np.arange(4)[None,:,None]+0*np.arange(4)[None,None,:]).ravel(),(4*np.arange(N)[:,None,None]+0*np.arange(4)[None,:,None]+np.arange(4)[None,None,:]).ravel())),shape=(4*N,4*N));Us.append(Ug)
    rec["T3_commute_with_H"]=[float(abs(Ug@H@Ug.conj().T-H).max()) for Ug in Us];rec["T3_U1U2_commute"]=float(abs(Us[0]@Us[1]-Us[1]@Us[0]).max())
    r2=[];c2=[]
    for m in perms:r2+=list(range(N));c2+=list(m)
    nco,lo=cg.connected_components(sps.coo_matrix((np.ones(len(r2)),(r2,c2)),shape=(N,N)),directed=False);rec["n_abelian_orbits"]=int(nco);sect={}
    for c in range(nco):
        sites=np.where(lo==c)[0];loc={int(s_):k for k,s_ in enumerate(sites)};n=len(sites);Ml=[]
        for m,Ug in zip(perms,Us):
            D=np.zeros((4*n,4*n),complex);Sb=Ug[4*m[sites[0]]:4*m[sites[0]]+4,4*sites[0]:4*sites[0]+4].toarray()
            for s_ in sites:
                t=loc[int(m[s_])];D[4*t:4*t+4,4*loc[int(s_)]:4*loc[int(s_)]+4]=Ug[4*m[s_]:4*m[s_]+4,4*s_:4*s_+4].toarray()
            Ml.append(D)
        T,Z=sl.schur(Ml[0]+0.3719*Ml[1],output="complex");l1=np.diag(Z.conj().T@Ml[0]@Z);l2=np.diag(Z.conj().T@Ml[1]@Z)
        assert np.abs(Z.conj().T@Ml[0]@Z-np.diag(l1)).max()<1e-9 and np.abs(Z.conj().T@Ml[1]@Z-np.diag(l2)).max()<1e-9
        rowsg=(4*sites[:,None]+np.arange(4)[None,:]).ravel()
        for k in range(4*n):
            key=(round(float(np.angle(l1[k])),5)%6.28318,round(float(np.angle(l2[k])),5)%6.28318);key=(round(key[0],4),round(key[1],4))
            sect.setdefault(key,[]).append((rowsg,Z[:,k]))
    tot=0;ev=[];res=0.0;sec=[]
    for key,lst in sect.items():
        r=len(lst);B=sps.lil_matrix((4*N,r),dtype=complex)
        for j,(rg,z) in enumerate(lst):B[rg,j]=z
        B=B.tocsr();HB=H@B;Hs=(B.conj().T@HB).toarray();res=max(res,float(abs(HB-B@sps.csr_matrix(Hs)).max()));w=np.linalg.eigvalsh((Hs+Hs.conj().T)/2);tot+=r;ev.append(w);sec.append((key,r,int((np.abs(w)<1e-9).sum())))
    w=np.sort(np.abs(np.concatenate(ev)));rec["sectors"]=len(sect);rec["sector_dims_sum_eq_4N"]=bool(tot==4*N);rec["block_residual"]=res
    rec["dimker_D0"]=int((w<1e-9).sum());rec["smallest_abs_E"]=[float(v) for v in w[:10]];rec["zero_by_sector"]=[(list(k),r,z) for k,r,z in sec if z];rec["max_sector_dim"]=max(r for _,r,_ in sec)
    return rec
if __name__=="__main__":
    out={"scope":"symmetry action and sector-resolved kernel of D0 on finite E8 patches; no continuum/OS/mass-gap statement","results":[]}
    for R in [1.236,2.0,PHI**2,3.236]+([] if "--skip-phi3" in sys.argv else [PHI**3]):
        t0=time.time();rec=analyse(R);rec["seconds"]=round(time.time()-t0,1);out["results"].append(rec);print(json.dumps({k:v for k,v in rec.items() if k!="orbits"}),flush=True)
        for o in rec["orbits"]:print("   ",o,flush=True)
    json.dump(out,open(os.path.join(HERE,"e8x_zero_modes_symmetry.json"),"w"),indent=1)
