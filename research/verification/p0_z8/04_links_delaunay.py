import numpy as np, itertools
from scipy.spatial import Delaunay, cKDTree
from collections import Counter
phi=(1+5**.5)/2
cand=np.load("cand.npy"); mask=np.load("mask.npy"); R8=np.load("roots8.npy")
P=cand[mask]; keyf=lambda x:tuple(np.round(x,5))
idx={keyf(x):i for i,x in enumerate(P)}
Rin=3.2
inner=np.linalg.norm(P[:,:4],axis=1)<=Rin
print("model-set points |p|<=%.1f: %d"%(Rin,inner.sum()))
# links: x -> x+r for root r, both in model set
deg=np.zeros(len(P),int); lens=[]
for i,x in enumerate(P):
    if not inner[i]: continue
    for r in R8:
        j=idx.get(keyf(x+r))
        if j is not None: deg[i]+=1; lens.append(np.linalg.norm(r[:4]))
d=deg[inner]; print("root-link degree: min %d max %d mean %.2f"%(d.min(),d.max(),d.mean()))
print("degree histogram:",sorted(Counter(d).items()))
L=np.array(lens); print("physical link lengths: min %.3f max %.3f; distinct (rounded):"%(L.min(),L.max()),sorted(set(np.round(L,3)))[:12])
# nearest-neighbour distances in physical R^4
tree=cKDTree(P[:,:4]); dd,_=tree.query(P[inner][:,:4],k=2); print("nearest-neighbour phys. dist: min %.3f max %.3f"%(dd[:,1].min(),dd[:,1].max()))
# Delaunay in physical R^4 (relatively dense => bounded cells)
D=Delaunay(P[:,:4],qhull_options='Qbb Qc Qz'); S=D.simplices
cen=P[S][:,:,:4]
# circumradius of each 4-simplex
def circ(s):
    A=2*(s[1:]-s[0]); b=((s[1:]**2).sum(1)-(s[0]**2).sum()); 
    if abs(np.linalg.det(A))<1e-9: return np.nan
    c=np.linalg.solve(A,b); return np.linalg.norm(c-s[0])
ok=[i for i,s in enumerate(S) if np.linalg.norm(P[s][:,:4].mean(0))<=Rin-1.0]
rad=np.array([circ(P[S[i]][:,:4]) for i in ok]); print('degenerate (flat) simplices:',int(np.isnan(rad).sum()),'of',len(rad)); rad=rad[~np.isnan(rad)]
print("Delaunay 4-simplices in interior: %d; circumradius min %.3f max %.3f"%(len(ok),rad.min(),rad.max()))
# C5 symmetry: elements a x b of icosian action on physical R^4 with angles (72,144); check it maps model set to itself via perp conjugate
# build quaternion mult matrices
def qmul(p,q):
    a1,b1,c1,d1=p;a2,b2,c2,d2=q
    return np.array([a1*a2-b1*b2-c1*c2-d1*d2,a1*b2+b1*a2+c1*d2-d1*c2,a1*c2-b1*d2+c1*a2+d1*b2,a1*d2+b1*c2-c1*b2+d1*a2])
# generate 2I quaternions numerically
els=set()
els|={tuple(np.round(s*np.eye(4)[i],9)) for i in range(4) for s in (1,-1)}
els|={tuple(np.array(sg)/2) for sg in itertools.product((1,-1),repeat=4)}
base=np.array([phi,1,1/phi,0])/2
for p in itertools.permutations(range(4)):
    inv=sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])
    if inv%2: continue
    for s in itertools.product((1,-1),repeat=3):
        vals=np.array([s[0]*base[0],s[1]*base[1],s[2]*base[2],0]); v=np.zeros(4)
        for i in range(4): v[p[i]]=vals[i]
        els.add(tuple(np.round(v,9)))
els=np.array(sorted(els)); print("2I:",len(els))
sel=lambda ang:[e for e in els if abs(e[0]-np.cos(ang))<1e-9]
A=sel(3*np.pi/5); Bq=sel(np.pi/5); print("order-10 candidates a:",len(A),"b:",len(Bq))
def lm(a): return np.array([qmul(a,e) for e in np.eye(4)]).T
def rm(b): return np.array([qmul(e,b) for e in np.eye(4)]).T
g=lm(A[0])@rm(Bq[0]); ev=np.linalg.eigvals(g)
print("g=a x b eigen-angles (units 2pi/5):",sorted(np.round(np.abs(np.angle(ev))/(2*np.pi)*5,4)), "g^5=1:",np.allclose(np.linalg.matrix_power(g,5),np.eye(4)))
# is the *lattice* mapped to itself: apply (g on physical, Galois-conjugate on perp). Test via the E8 root set invariance:
# conjugate action on perp: replace phi->-1/phi in entries of a,b
sig=lambda q: np.array([ (x if abs(x*2-round(x*2))<1e-9 else x) for x in q])  # placeholder
print("note: lattice invariance of (g, sigma(g)) is automatic for a,b in 2I (I is a two-sided ideal-like ring); verified next on roots")
