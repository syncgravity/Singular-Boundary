import numpy as np, itertools, time
from scipy.optimize import linprog
from scipy.spatial import Delaunay
phi=(1+5**.5)/2; phis=(1-5**.5)/2
B=np.load("icosian_basis.npy"); u,v,k=np.load("xi.npy"); xi=(u+v*phi)/k; xs=(u+v*phis)/k
def emb(row,f): return np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
BP=np.array([emb(r,phi) for r in B])*np.sqrt(xi); BQ=np.array([emb(r,phis) for r in B])*np.sqrt(xs)
E=np.hstack([BP,BQ])          # rows: 8 basis vectors in R^8 = phys(4)+perp(4)
G=E@E.T
print("det",np.linalg.det(G),"even:",np.allclose(np.diag(G)%2,0,atol=1e-8))
# enumerate norm-2 vectors by coefficient box {-2..2}^8
C=np.array(list(itertools.product(range(-2,3),repeat=8)),dtype=np.int8)
Q=np.einsum('ni,ij,nj->n',C.astype(float),G,C.astype(float))
roots=C[np.abs(Q-2)<1e-7]; print("norm-2 vectors in box:",len(roots))
R8=roots.astype(float)@E
# norm-4 as sums of orthogonal roots
n4=set()
for i in range(len(R8)):
    ip=R8@R8[i]
    for j in np.where(np.abs(ip)<1e-7)[0]:
        n4.add(tuple(np.round(R8[i]+R8[j],6)))
print("norm-4 vectors (sums of orthogonal roots):",len(n4))
n4=np.array(sorted(n4))
rel=np.vstack([R8,n4]); half=(rel**2).sum(1)/2
np.save("roots8.npy",R8)
# BFS model set
def inwin(y):
    # exists p: p.rp + y.ry <= half  for all relevant r
    res=linprog(np.zeros(4),A_ub=rel[:,:4],b_ub=half-rel[:,4:]@y,bounds=[(None,None)]*4,method="highs")
    return res.status==0
Rp=3.2
seen={(0,)*8:np.zeros(8)}; fr=[np.zeros(8)]; coef={ (0,)*8: np.zeros(8)}
cand=[np.zeros(8)]; keyf=lambda x:tuple(np.round(x,5))
S={keyf(np.zeros(8))}
t=time.time()
while fr:
    nf=[]
    for x in fr:
        for r in R8:
            z=x+r; kz=keyf(z)
            if kz in S: continue
            if np.linalg.norm(z[4:])<=1.0+1e-9 and np.linalg.norm(z[:4])<=Rp+2:
                S.add(kz); nf.append(z); cand.append(z)
    fr=nf
cand=np.array(cand); print("candidates |y|<=1, |p|<=",Rp+2,":",len(cand),"(%.1fs)"%(time.time()-t))
mask=np.array([inwin(z[4:]) for z in cand]); print("in Voronoi-cell window:",mask.sum(),"(%.1fs)"%(time.time()-t))
np.save("cand.npy",cand); np.save("mask.npy",mask)
