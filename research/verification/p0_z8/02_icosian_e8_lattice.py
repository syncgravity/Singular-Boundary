import numpy as np, itertools, sympy
from sympy import Matrix
phi=(1+5**.5)/2; phis=(1-5**.5)/2   # sigma(phi)
# 2I as quaternions with components (A+B*phi)/2, stored as ints (A,B) per component
def comp(A,B): return (A,B)
els=set()
# Hurwitz: (±1,0,0,0) perms; (±1/2)^4
for i in range(4):
    for s in (1,-1):
        v=[(0,0)]*4; v[i]=(2*s,0); els.add(tuple(v))
for sg in itertools.product((1,-1),repeat=4):
    els.add(tuple((s,0) for s in sg))
# even perms of 1/2 (±phi, ±1, ±1/phi, 0); 1/phi = phi-1 -> (A+B phi)/2 with 1/phi*... use (A,B):
# value x/2 where x in {±phi, ±1, ±(phi-1), 0}: phi->(0,1); 1->(1... 
# component=(A+B phi)/2 : x/2 with x=phi ->(0,1); x=1 ->(1,0); x=phi-1 ->(-1,1)
def evenperms():
    for p in itertools.permutations(range(4)):
        inv=sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])
        if inv%2==0: yield p
base=[(0,1),(1,0),(-1,1),(0,0)]
for p in evenperms():
    for s in itertools.product((1,-1),repeat=3):
        vals=[(s[0]*base[0][0],s[0]*base[0][1]),(s[1]*base[1][0],s[1]*base[1][1]),(s[2]*base[2][0],s[2]*base[2][1]),(0,0)]
        v=[None]*4
        for i in range(4): v[p[i]]=vals[i]
        els.add(tuple(v))
els=sorted(els); print("2I elements:",len(els))
def val(c,f): return (c[0]+c[1]*f)/2
def vec(q,f): return np.array([val(c,f) for c in q])
# check norms =1 in physical embedding
assert all(abs(vec(q,phi)@vec(q,phi)-1)<1e-9 for q in els)
# Z-span of g and phi*g.  phi*(A+B phi)=B+(A+B)phi
def mulphi(q): return tuple((c[1],c[0]+c[1]) for c in q)
gens=set(els)|{mulphi(q) for q in els}
M=Matrix([[x for c in q for x in c] for q in sorted(gens)])
from sympy.matrices.normalforms import hermite_normal_form
H=hermite_normal_form(M.T).T   # rows basis
B=np.array(H.tolist(),dtype=np.int64); print("basis shape",B.shape)
if B.shape[0]!=8: B=B[:8]
np.save("icosian_basis.npy",B)
def phys(row,f): 
    r=row.reshape(4,2); return np.array([(a+b*f)/2 for a,b in r])
BP=np.array([phys(r,phi) for r in B]); BQ=np.array([phys(r,phis) for r in B])
# search xi=(u+v phi)/k totally positive so that Q(q)=xi|q|^2+sigma(xi)|sigma q|^2 gives even lattice, min 2, count 240
best=None
for k in (1,2,3,4,5,6,10):
  for u in range(-12,13):
    for v in range(-12,13):
        xi=(u+v*phi)/k; xs=(u+v*phis)/k
        if xi<=0 or xs<=0: continue
        Gm=xi*BP@BP.T+xs*BQ@BQ.T
        d=np.linalg.det(Gm)
        if abs(d-1)>1e-6: continue
        # enumerate coefficient combos
        C=np.array(list(itertools.product((-1,0,1),repeat=8)))
        Q=np.einsum('ni,ij,nj->n',C,Gm,C)
        Q=Q[Q>1e-9]
        if abs(Q.min()-2)<1e-6 and (np.abs(Q/2-np.round(Q/2))<1e-6).all():
            n=int((abs(Q-2)<1e-6).sum()); 
            print("xi=(%d+%d phi)/%d det=%.4f min2 count(in {-1,0,1}^8 box)=%d"%(u,v,k,d,n)); best=(u,v,k); break
    if best: break
  if best: break
np.save("xi.npy",np.array(best))
