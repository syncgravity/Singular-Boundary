"""Kogut-Susskind SU(2) Hamiltonian on small clusters of the product complex, Peter-Weyl truncation j in {0, 1/2} on every link (5 states).
H = (g^2/2) sum_l C_l + (1/g^2) sum_p w_p (2 - Re Tr U_p) + lambda sum_v sum_a (G_v^a)^2   (the last term removes non-gauge-invariant states).
Link operators are built by exact quadrature over the 120 elements of the binary icosahedral group (an 11-design on S^3).
Run from the repository root: python3 research/verification/p0_z8/16_ks_hamiltonian_cluster.py"""
import sys, itertools, pathlib, json, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import eigsh
ROOT = pathlib.Path(__file__).resolve().parents[3]
phi = (1+5**.5)/2
def group2I():
    P=[]
    for i in range(4):
        for s in (1,-1): v=[0,0,0,0]; v[i]=s; P.append(v)
    P += [list(s) for s in itertools.product((.5,-.5),repeat=4)]
    base=(0,1,phi,1/phi)
    perms=[p for p in itertools.permutations(range(4)) if sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))%2==0]
    for p in perms:
        for sg in itertools.product((1,-1),repeat=3):
            v=[0]*4; vals=[0.5*0, .5*sg[0]*1, .5*sg[1]*phi, .5*sg[2]/phi]
            for i in range(4): v[p[i]]=vals[i]
            P.append(v)
    P=np.unique(np.round(np.array(P,float),9),axis=0); return P
Q=group2I(); assert len(Q)==120, len(Q)
def Dm(q): return np.array([[q[0]+1j*q[3], 1j*q[1]+q[2]],[1j*q[1]-q[2], q[0]-1j*q[3]]])
Dall=np.array([Dm(q) for q in Q])                       # (120,2,2)
assert abs((abs(Dall[:,0,0])**2).mean()-0.5)<1e-9 and abs((abs(Dall[:,0,0])**4).mean()-1/3)<1e-9   # Haar moments of SU(2)
# link basis: 0 = |0>, 1+2*m+n = sqrt2 D_{mn}
Fv=np.zeros((120,5),complex); Fv[:,0]=1
for m in range(2):
    for n in range(2): Fv[:,1+2*m+n]=np.sqrt(2)*Dall[:,m,n]
Mop={(a,b):(Fv.conj().T*Dall[:,a,b])@Fv/120 for a in range(2) for b in range(2)}   # multiplication by D_ab in the truncated space
Cas=np.diag([0,.75,.75,.75,.75]).astype(complex)
sig=[np.array([[0,1],[1,0]],complex),np.array([[0,-1j],[1j,0]],complex),np.array([[1,0],[0,-1]],complex)]
def emb(A,left):
    M=np.zeros((5,5),complex); M[1:,1:]=np.kron(A,np.eye(2)) if left else np.kron(np.eye(2),A); return M
Ktail=[emb(s/2,True) for s in sig]; Khead=[emb(-(s/2).T,False) for s in sig]
class Cluster:
    def __init__(s, links, plaqs):
        """links: list of (tail, head); plaqs: list of [(link index, sign)] x4 in cyclic order"""
        s.links=links; s.plaqs=plaqs; s.L=len(links); s.dim=5**s.L
    def op(s,M,l): return sp.kron(sp.kron(sp.identity(5**l,format="csr"),sp.csr_matrix(M),format="csr"),sp.identity(5**(s.L-l-1),format="csr"),format="csr")
    def trU(s,p):
        L=s.L; terms=None; idx=[(0,1,2),(1,2,3)]
        tot=sp.csr_matrix((s.dim,s.dim),dtype=complex)
        for ids in itertools.product(range(2),repeat=4):          # U1_{ab} U2_{bc} U3_{cd} U4_{da}
            a,b,c,d=ids; pairs=[(a,b),(b,c),(c,d),(d,a)]; T=sp.identity(s.dim,format="csr",dtype=complex)
            for (l,sg),(i,j) in zip(p,pairs):
                M=Mop[(i,j)] if sg>0 else Mop[(j,i)].conj().T
                T=T@s.op(M,l)
            tot=tot+T
        return tot
    def build(s,g2,w,lam=20.0):
        H=(g2/2)*sum(s.op(Cas,l) for l in range(s.L))
        if not hasattr(s,'trs'): s.trs=[s.trU(p) for p in s.plaqs]
        for wp,T in zip(w,s.trs): H=H+(wp/g2)*(2*sp.identity(s.dim)-0.5*(T+T.conj().T))
        if not hasattr(s,'gauss'): s.gauss=[]
        for v in sorted({x for l in s.links for x in l}):
            Gs=[sum((s.op(Ktail[a],i) if t==v else 0*sp.identity(s.dim)) + (s.op(Khead[a],i) if h==v else 0*sp.identity(s.dim)) for i,(t,h) in enumerate(s.links)) for a in range(3)]
            if len(s.gauss)<len({x for l in s.links for x in l}): s.gauss.append(Gs)
        Pen=sum(G@G for Gs in s.gauss for G in Gs)
        return (H+lam*Pen).tocsr(), Pen.tocsr()
    def spectrum(s,g2,w,k=6,lam=20.0):
        H,Pen=s.build(g2,w,lam); vals,vecs=eigsh(H,k=k,which="SA")
        o=np.argsort(vals); vals=vals[o]; vecs=vecs[:,o]
        gl=[float(np.real(np.vdot(vecs[:,i],Pen@vecs[:,i]))) for i in range(k)]
        return vals,gl
def single_plaquette(): return Cluster([(0,1),(1,2),(3,2),(0,3)],[[(0,1),(1,1),(2,-1),(3,-1)]])
if __name__=="__main__" and len(sys.argv)==1:
    C=single_plaquette(); H,Pen=C.build(1.0,[1.0])
    # gauge-covariance check: plaquette operator commutes with every Gauss generator
    err=max(abs((C.trs[0]@G-G@C.trs[0])).max() for Gs in C.gauss for G in Gs); print("[TrU_p, G_v^a] max |entry| =",err)
    for g2 in (1.0,2.0,4.0,8.0):
        v,gl=C.spectrum(g2,[1.0],k=4); print(f"single plaquette g^2={g2}: lowest levels {np.round(v,4)}  <Gauss^2> {np.round(gl,3)}  gap {v[1]-v[0]:.4f}  strong-coupling 1.5 g^2 = {1.5*g2}")

def clusters_from_product(rad=3.0, n_two=10, n_three=6, seed=3):
    import importlib.util
    sp_=importlib.util.spec_from_file_location("g14",str(ROOT/"research/verification/p0_z8/14_product_su2_wilson.py")); g=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(g)
    cx=g.build(rad); w=cx["w"]; kind=cx["kind"]; cp=np.array([w[[l for l,_ in p]].mean() for p in cx["plaq"]])
    rng=np.random.default_rng(seed); byl={}
    for pi,p in enumerate(cx["plaq"]):
        for l,_ in p: byl.setdefault(l,[]).append(pi)
    out=[]; seen=set()
    def make(ps):
        ls=sorted({l for p in ps for l,_ in cx["plaq"][p]}); li={l:i for i,l in enumerate(ls)}
        links=[tuple(int(x) for x in cx["links"][l]) for l in ls]
        pl=[[(li[l],sg) for l,sg in cx["plaq"][p]] for p in ps]
        return Cluster(links,pl)
    for n,cnt,Lmax in ((2,n_two,7),(3,n_three,8)):
        tries=0; got=0
        while got<cnt and tries<20000:
            tries+=1; ps=[int(rng.integers(len(cx["plaq"])))]
            while len(ps)<n:
                nb=sorted({q for p in ps for l,_ in cx["plaq"][p] for q in byl[l] if q not in ps})
                ps.append(int(rng.choice(nb)))
            key=tuple(sorted(ps)); L=len({l for p in ps for l,_ in cx["plaq"][p]})
            if key in seen or L>Lmax or L<Lmax-1: continue
            if n==3 and len({kind[p] for p in ps})<2: continue
            seen.add(key); got+=1; out.append((ps,make(ps)))
    return cx,cp,kind,out
def weights(variant,ps,cp,kind):
    sel={"uniform":np.zeros(len(cp),bool),"fib_all":np.ones(len(cp),bool),"fib_pure":kind==0,"fib_mixed":kind==1}[variant]
    c=np.ones(len(cp))
    if sel.any(): c[sel]=cp[sel]/cp[sel].mean()
    return [float(c[p]) for p in ps]
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="clusters":
    import time; cx,cp,kind,cl=clusters_from_product(); res=[]
    for ci,(ps,C) in enumerate(cl):
        t=time.time(); rec={"plaquettes":ps,"kinds":[int(kind[p]) for p in ps],"L":C.L,"vertices":len({x for l in C.links for x in l})}
        for g2 in (1.0,2.0,4.0):
            for var in ("uniform","fib_all","fib_pure","fib_mixed"):
                v,gl=C.spectrum(g2,weights(var,ps,cp,kind),k=4); assert gl[0]<1e-6 and gl[1]<1e-6,gl
                rec[f"{var}_g2_{g2}"]={"E0":float(v[0]),"gap":float(v[1]-v[0]),"gap2":float(v[2]-v[0]),"gauss2_low":[round(x,6) for x in gl]}
        res.append(rec); print(ci,"n=",len(ps),"L=",C.L,"kinds",rec["kinds"],"gap uniform/fib_all/fib_pure/fib_mixed at g2=2:",*[round(rec[f"{v}_g2_2.0"]["gap"],4) for v in ("uniform","fib_all","fib_pure","fib_mixed")],f"({time.time()-t:.0f}s)",flush=True)
        json.dump(res,open("ks_clusters.json","w"),indent=1)
