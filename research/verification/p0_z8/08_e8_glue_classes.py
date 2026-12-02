import numpy as np, itertools, collections
src=open("06_z5_slice_a4_a4.py").read().split("# g acts on each slice")[0]
exec(src)    # defines E, S1, S2, Xs, Cs, Qs, inspan, ...
import sympy
from sympy.matrices.normalforms import hermite_normal_form
def basis(S):
    m=inspan(Xs,S); Cm=Cs[m]; H=hermite_normal_form(sympy.Matrix(Cm.astype(int).tolist()).T).T
    Hb=np.array(H.tolist(),dtype=float)[:4]; return Hb@E
XL=basis(S1); XLp=basis(S2)
print("Gram dets L, L':",np.linalg.det(XL@XL.T),np.linalg.det(XLp@XLp.T))
cand=np.load("cand.npy"); mask=np.load("mask.npy"); P=cand[mask]
def coords(X,Xb):
    return X@Xb.T@np.linalg.inv(Xb@Xb.T)       # coefficients in the basis of L (rational, denominators 5)
c1=coords(P,XL); c2=coords(P,XLp)
# each E8 point lies in L*+L'* : coefficients are multiples of 1/5
assert np.allclose(c1*5,np.round(c1*5),atol=1e-6) and np.allclose(c2*5,np.round(c2*5),atol=1e-6)
k1=np.round(c1*5).astype(int)%5; k2=np.round(c2*5).astype(int)%5
cls1=sorted(set(map(tuple,k1))); cls2=sorted(set(map(tuple,k2)))
print("glue classes in L*/L:",len(cls1),cls1,"  in L'*/L':",len(cls2))
# generator-based labels
g1=[c for c in cls1 if any(c)][0]; lab1={tuple((n*np.array(g1))%5):n for n in range(5)}
g2=[c for c in cls2 if any(c)][0]; lab2={tuple((n*np.array(g2))%5):n for n in range(5)}
K1=np.array([lab1[tuple(r)] for r in k1]); K2=np.array([lab2[tuple(r)] for r in k2])
tab=collections.Counter(zip(K1,K2)); print("class pairs (k,k') -> points (all in window):",sorted(tab.items()))
inner=np.linalg.norm(P[:,:4],axis=1)<=3.2; vol=np.pi**2/2*3.2**4
tab_in=collections.Counter(zip(K1[inner],K2[inner])); print("in ball |p|<=3.2:",sorted(tab_in.items()),"vol",round(vol,1))
print("E8 densities per class pair (points per unit 4-volume):",{k:round(v/vol,3) for k,v in sorted(tab_in.items())},"total",round(inner.sum()/vol,3))
np.save("K1.npy",K1);np.save("K2.npy",K2)
