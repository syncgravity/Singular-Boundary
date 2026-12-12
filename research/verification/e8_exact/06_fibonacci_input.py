"""e8_exact 06: the Fibonacci coupling input on the E8 model set (ledger target E8-X-FIBINPUT).
Scope: exact root-length algebra and finite-patch linear algebra of the zero-field D0 with link weights.  No gauge field, continuum limit, OS positivity or mass-gap statement.
The record's 'Fibonacci coupling' has two parts: (i) the two projected root lengths (ratio phi) and weights phi^2 : 1 (p4b), and (ii) a Sturmian level rule on the A4* level (p0_z8/12), an author-side choice.
This script treats (i) exactly and tests how (i) and non-class rules interact with the symmetry argument of E8-X-ZEROMODES.
Pre-registered statements (before the run; no gate relaxed afterwards):
 (F1) EXACT.  The 240 roots (integer lattice coordinates m = r E^-1, exact icosian entries) fall into exactly two classes by x_par length; with xi, xs from xi.npy the exact |x|^2 values a < b lie in Q(sqrt5), b/a = phi^2 exactly, and |y|^2 = 2 - |x|^2 in each class.  120 roots per class.
 (F2) The two classes are exactly the two orbits of the 2I x 2I action on the roots (sizes 120 and 120).
 (F3) Equivariance.  For any link weight w that depends only on the root class, D_w = (i/2) sum w_link gamma.n_hat commutes with the spin-lifted action of G, so the equivariant-index lower bound of E8-X-ZEROMODES (dim ker >= 4 on a G-invariant patch containing the origin) holds for D_w.
      Numerical test on patches R = 1.236, 2.0, phi^2, 3.236 (dense eigvalsh, |E| < 1e-9): dim ker D_w >= 4 for w = (short 1, long phi^2) and for w = (short phi^2, long 1); and equals 4.
 (F4) CONTROLS (report only, no prediction): (a) i.i.d. random link weights with the same two values and the same class fractions (seed 0); (b) a coordinate-Sturmian rule: weight phi^2 if floor((m+1)/phi) != floor(m/phi), m = first lattice coordinate of the lower-index site, else 1.  Neither is G-invariant in general.
Run in a directory with the five e8_inputs arrays (about 4 min).  Output e8x_fib_input.json.
"""
import sys,os,json,time,importlib.util,numpy as np,sympy as sp,scipy.sparse as sps,scipy.linalg as sl
HERE=os.path.dirname(os.path.abspath(__file__))
s=importlib.util.spec_from_file_location("m02",os.path.join(HERE,"02_zero_modes_symmetry.py"));M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
U,Uc,qm,Q,L,PHI,GAM=M.U,M.Uc,M.qm,M.Q,M.L,M.PHI,M.GAM;PHIC=(1-5**.5)/2
t0=time.time();Bi=np.load("icosian_basis.npy");u0,v0,k0=np.load("xi.npy");xi=(u0+v0*PHI)/k0;xs=(u0+v0*PHIC)/k0
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E=np.hstack([np.array([emb(r,PHI) for r in Bi])*np.sqrt(xi),np.array([emb(r,PHIC) for r in Bi])*np.sqrt(xs)]);Einv=np.linalg.inv(E);R8=np.load("roots8.npy");out={"scope":"root-length algebra and weighted D0 on finite patches; no continuum/OS/mass-gap statement"}
m=np.rint(R8@Einv).astype(int);assert np.allclose(m@E,R8,atol=1e-6)
ph=(1+sp.sqrt(5))/2;phc=(1-sp.sqrt(5))/2;XI=(int(u0)+int(v0)*ph)/int(k0);XS=(int(u0)+int(v0)*phc)/int(k0)
cl={}
for r,mm in zip(R8,m):
    key=round(float(r[:4]@r[:4]),6);cl.setdefault(key,[]).append(mm)
assert len(cl)==2,cl.keys()
ex={}
for key,lst in cl.items():
    mm=lst[0];q=[[int(sum(mm[i]*int(Bi[i].reshape(4,2)[k][a]) for i in range(8))) for a in (0,1)] for k in range(4)]
    qq=sum(((a+b*ph)/2)**2 for a,b in q);qs=sum(((a+b*phc)/2)**2 for a,b in q);x2=sp.radsimp(sp.simplify(XI*qq));y2=sp.radsimp(sp.simplify(XS*qs));ex[key]=(x2,y2,len(lst))
ks=sorted(ex);a,b=ex[ks[0]][0],ex[ks[1]][0]
out["F1"]=dict(classes=[dict(x2_float=k,x2_exact=str(ex[k][0]),y2_exact=str(ex[k][1]),count=ex[k][2],x2_plus_y2=str(sp.simplify(ex[k][0]+ex[k][1]))) for k in ks],ratio_b_over_a_exact=str(sp.simplify(b/a)),ratio_minus_phi2=str(sp.simplify(b/a-ph**2)),
 ratio_y2_a_over_b_exact=str(sp.simplify(ex[ks[0]][1]/ex[ks[1]][1])),F1_met=bool(sp.simplify(b/a-ph**2)==0 and ex[ks[0]][2]==120 and ex[ks[1]][2]==120 and sp.simplify(ex[ks[0]][0]+ex[ks[0]][1])==2 and sp.simplify(ex[ks[1]][0]+ex[ks[1]][1])==2))
# F2 orbits of roots under G
one=[i for i in range(120) if abs(U[i]-np.array([1,0,0,0])).max()<1e-12][0];ia=M.order10(0);ib=[i for i in range(120) if abs(U[i][0]-0.5)<1e-9][0]
key=lambda z:tuple(np.round(z,5));idx={key(z):i for i,z in enumerate(R8)};par=list(range(240))
def find(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
miss=0
for (c,d) in ((ia,one),(ib,one),(one,ia),(one,ib)):
    Xn=qm(qm(U[c][None],R8[:,:4]),U[d][None]);Yn=qm(qm(Uc[c][None],R8[:,4:]),Uc[d][None])
    for i,(x,y) in enumerate(zip(Xn,Yn)):
        j=idx.get(key(np.r_[x,y]),-1)
        if j<0:miss+=1
        else:par[find(i)]=find(j)
roots_orb=sorted(np.bincount([find(i) for i in range(240)])[np.bincount([find(i) for i in range(240)])>0].tolist());xcls=np.round((R8[:,:4]**2).sum(1),6)
out["F2"]=dict(images_missing=miss,orbit_sizes=roots_orb,orbits_equal_classes=bool(all(len({xcls[i] for i in range(240) if find(i)==r})==1 for r in set(find(i) for i in range(240)))),F2_met=bool(miss==0 and roots_orb==[120,120]))
# F3/F4 weighted dense kernels
def Hw(pt,w):
    X,I,J=pt["X"],pt["I"],pt["J"];N=len(X);d=X[J]-X[I];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4)
    rows=np.concatenate([(4*I[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()]);cols=np.concatenate([(4*J[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*N,4*N))
def kerdim(H):
    E_=sl.eigvalsh(H.toarray());a=np.sort(np.abs(E_));return int((a<1e-9).sum()),float(a[(a>=1e-9)][0]) if (a>=1e-9).any() else None
rng=np.random.default_rng(0);res=[]
for Rr in (1.236,2.0,PHI**2,3.236):
    pt=Q.e8_patch_y(L,Rr);X,Y,I,J=pt["X"],pt["Y"],pt["I"],pt["J"];N=len(X);ln=np.round(np.linalg.norm(X[J]-X[I],axis=1)**2,5);lv=np.unique(ln);assert len(lv)==2
    short=(ln==lv[0]);rec=dict(R=Rr,N=int(N),links=int(len(I)),short_links=int(short.sum()),long_links=int((~short).sum()))
    H0=Hw(pt,np.ones(len(I)));assert abs(H0-L.sparse_H(pt)).max()<1e-12
    rec["unweighted"]=kerdim(H0)
    rec["class_short1_long_phi2"]=kerdim(Hw(pt,np.where(short,1.0,PHI**2)));rec["class_short_phi2_long1"]=kerdim(Hw(pt,np.where(short,PHI**2,1.0)))
    wr=np.where(rng.random(len(I))<(~short).mean(),PHI**2,1.0);rec["control_random_two_values"]=kerdim(Hw(pt,wr))
    c0=np.floor((np.hstack([X,Y])[I]@Einv)[:,0]+0.5).astype(int);fl=lambda k:np.floor(k/PHI).astype(int);ws=np.where(fl(c0+1)!=fl(c0),PHI**2,1.0);rec["control_coordinate_sturmian"]=kerdim(Hw(pt,ws))
    res.append(rec);print(json.dumps(rec),flush=True)
out["F3F4"]=res;out["F3_met"]=bool(all(r["class_short1_long_phi2"][0]==4 and r["class_short_phi2_long1"][0]==4 and r["unweighted"][0]==4 for r in res))
out["seconds"]=round(time.time()-t0,1);json.dump(out,open(os.path.join(HERE,"e8x_fib_input.json"),"w"),indent=1);print(json.dumps({k:out[k] for k in ("F1","F2","F3_met")},indent=1))
