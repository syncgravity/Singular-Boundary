import numpy as np, itertools, collections, scipy.sparse as sp
from scipy.linalg import eigvalsh
exec(open("08_e8_glue_classes.py").read().split("cand=np.load")[0])   # E, XL, XLp, coords ...
coords=lambda X,Xb: X@Xb.T@np.linalg.inv(Xb@Xb.T)
cand=np.load("cand.npy"); mask=np.load("mask.npy"); R8=np.load("roots8.npy")
P=cand[mask]
def cls(X,Xb):
    c=np.round(coords(X,Xb)*5).astype(int)%5; return c
c1R=cls(R8,XL); c2R=cls(R8,XLp)
intra=(c1R.sum(1)==0)&(c2R.sum(1)==0)
print("roots class-preserving (A4+A4):",int(intra.sum()),"class-changing:",int((~intra).sum()))
keyf=lambda x:tuple(np.round(x,5)); idx={keyf(x):i for i,x in enumerate(P)}
def graph(Rint):
    inner=np.where(np.linalg.norm(P[:,:4],axis=1)<=Rint)[0]; pos={i:n for n,i in enumerate(inner)}
    I=[];J=[];T=[]
    for i in inner:
        for r,t in zip(R8,intra):
            j=idx.get(keyf(P[i]+r))
            if j is not None and j in pos and pos[j]>pos[i]: I.append(pos[i]);J.append(pos[j]);T.append(t)
    return len(inner),np.array(I),np.array(J),np.array(T)
def lap(N,I,J,w):
    A=sp.coo_matrix((np.r_[w,w],(np.r_[I,J],np.r_[J,I])),shape=(N,N)).tocsr()
    return np.diag(np.asarray(A.sum(1)).ravel())-A.toarray()
def ratio(lq,lc,s=-0.5,m2=1e-4):
    f=lambda l:np.mean((l[l>1e-10]+m2)**(-s)); return f(lq)/f(lc)
# comparators: finite patches of D4 and Z^4 with N points nearest the origin, uniform hopping = mean QC weight
def patch(kind,N):
    g=np.array(list(itertools.product(range(-6,7),repeat=4)))
    if kind=="D4": g=g[g.sum(1)%2==0]
    d=np.linalg.norm(g,axis=1); g=g[np.argsort(d,kind="stable")[:N]]
    s={tuple(x):i for i,x in enumerate(g)}
    steps=[np.array(v) for v in itertools.product((-1,0,1),repeat=4) if any(v)]
    if kind=="D4": steps=[v for v in steps if sum(abs(x) for x in v)==2]
    else: steps=[v for v in steps if sum(abs(x) for x in v)==1]
    I=[];J=[]
    for x,i in s.items():
        for v in steps:
            j=s.get(tuple(np.array(x)+v))
            if j is not None and j>i: I.append(i);J.append(j)
    return np.array(I),np.array(J)
for Rint in (3.2,4.0):
    N,I,J,T=graph(Rint)
    print(f"\ninterior radius {Rint}: N={N}, links={len(I)} (class-preserving {int(T.sum())}, class-changing {int((~T).sum())}), mean degree {2*len(I)/N:.1f}")
    comp={}
    for kind in ("D4","Z4"):
        ci,cj=patch(kind,N); comp[kind]=(ci,cj)
    rows=[]
    for a in (1.0,0.5,0.2,0.05):
        w=np.where(T,1.0,a); lq=np.sort(eigvalsh(lap(N,I,J,w)))
        zero=int((lq<1e-8).sum()); tmean=w.mean()
        out=[]
        for kind,(ci,cj) in comp.items():
            lc=np.sort(eigvalsh(lap(N,ci,cj,np.full(len(ci),tmean)))); out.append(ratio(lq,lc))
        # comparator-free: same graph with all weights set to their mean
        lu=np.sort(eigvalsh(lap(N,I,J,np.full(len(I),tmean)))); 
        print(f"  alpha={a:4.2f}: zero modes {zero}, R(-1/2) vs D4 patch {out[0]:.3f}, vs Z4 patch {out[1]:.3f}; weighted/uniform-same-graph {ratio(lq,lu):.4f}; R(-1) vs D4 {ratio(lq,np.sort(eigvalsh(lap(N,*comp['D4'],np.full(len(comp['D4'][0]),tmean)))),-1.0):.3f}")
