"""P2 script 00 -- intrinsic (A=0) Dirac operator on E8->H4 patches: TEST 1 only (near-zero band, heat kernel).
Tests 2 (phason shift of dW) and 3 (inflation M2=M1^2) are NOT implemented here; see note.
Operator: D0 = zero-field graph Dirac of p1_chiral/00 (H_xy=(i/2)gamma.n_xy), no background field.
Comparator: Z4 ball of equal N, nearest-neighbour links.
Pre-registered rule (before run): near-zero interior weight F0(frac_in) with eps = 0.05*Emax.
  BULK-INTRINSIC  if for every R, F0(R_in/R=0.4) >= 0.8*F0(R_in/R=1.0)   (does not vanish when boundary shells are stripped)
  BOUNDARY-ARTEFACT if F0(0.4) <= 0.5*F0(1.0) at the largest R.   Otherwise INCONCLUSIVE.
  Stability: nearzero fraction n0(R)=#(|E|<eps)/4N must vary <20% across R for a 'stable density' statement.
Heat kernel k(t)=Tr exp(-t D0^2)/4N at t in {0.05,0.2,1,5}; ratio E8/Z4 reported (not a rule item).
Usage: run from dir with cand.npy mask.npy roots8.npy:  P2_RS=1.6,2.0,2.5 python3 00_e8_spectral_inflation.py
"""
import importlib.util,numpy as np,os,json,time
sp=importlib.util.spec_from_file_location("m",os.path.join(os.path.dirname(os.path.abspath(__file__)),"../p1_chiral/01_dirac_e8_counter_rotating.py"))
m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
from scipy.linalg import eigh
def spec(X,I,J):
    E,V=eigh(m.build_dirac(X,I,J,np.zeros(len(I)))); return E,V
def stats(X,E,V,eps,Rfull):
    N=len(X); r=np.linalg.norm(X,axis=1); sel=np.abs(E)<eps; res={}
    for f in (0.4,0.6,0.8,1.0):
        inn=np.repeat(r<=f*Rfull,4); w=(np.abs(V)**2)[inn].sum(0); res[str(f)]=float(w[sel].sum()/w.sum())
    return res
RS=[float(x) for x in os.environ.get("P2_RS","1.6,2.0,2.5").split(",")]; out={}
for R in RS:
    t=time.time(); X,I,J=m.e8_patch(R); N=len(X); Z,ZI,ZJ=m.z4_patch(N,half_span=6)
    d={}
    for tag,(P,a,b) in {"E8":(X,I,J),"Z4":(Z,ZI,ZJ)}.items():
        E,V=spec(P,a,b); eps=0.05*np.abs(E).max(); Rf=np.linalg.norm(P,axis=1).max()
        d[tag]=dict(N=len(P),links=len(a),Emax=float(np.abs(E).max()),n0=float((np.abs(E)<eps).sum()/len(E)),F0=stats(P,E,V,eps,Rf),
                    heat={str(tt):float(np.exp(-tt*E**2).mean()) for tt in (0.05,0.2,1,5)})
    out[str(R)]=d; print(f"R={R} N={N} E8 n0={d['E8']['n0']:.3f} F0={ {k:round(v,3) for k,v in d['E8']['F0'].items()} } | Z4 n0={d['Z4']['n0']:.3f} F0={ {k:round(v,3) for k,v in d['Z4']['F0'].items()} } heat E8={ {k:round(v,3) for k,v in d['E8']['heat'].items()} } ({time.time()-t:.0f}s)",flush=True)
json.dump(out,open(os.environ.get("P2_OUT","p2_test1.json"),"w"),indent=1)
