# Z5 control for script 12: H_eff = zeta_fib/zeta_uni at s=-1/2 with the uniform graph at (tA+tB)/2 (author's convention)
# and at the actual mean link weight. Run from research/verification/ (imports the baseline loader).
import numpy as np, sys
from scipy.linalg import eigvalsh
sys.path.insert(0,"..")
import verify_pf_p0_paper3_baseline_2026_12_01 as v
c=v.load("c","paper3_coupled_compute.py"); tA=1.0; tB=1/c.PHI**2
f=lambda l,s=-.5,m2=1e-4:np.mean((l[l>1e-10]+m2)**(-s))
for ng in (8,10,12):
    t=c.build_penrose_tiling(ng); iv=c.select_interior_vertices(t)
    L,N,ne,nA,nB=c.build_coupled_z5_laplacian(t,iv,tA,tB); lq=np.sort(eigvalsh(L))
    ta=(tA+tB)/2; tm=(nA*tA+nB*tB)/(nA+nB); U=lambda x:np.sort(eigvalsh(c.build_coupled_z5_laplacian(t,iv,x,x)[0]))
    print(ng,N,"frac tA",round(nA/(nA+nB),3),"H vs arith",round(f(lq)/f(U(ta)),4),"H vs mean-link",round(f(lq)/f(U(tm)),4))
