#!/usr/bin/env python3
"""E8-X-GRAV-R2 step 5 (diagnostic, descriptive only, no gate): how much of the window depth Omega is fixed by the exact degree and by the G-invariant shell labels (|x|^2, |y|^2) on the complete patch.
Reports for the mask r_par <= 3.8, <= 4.2 and the full patch: number of sites, distinct degrees, distinct Omega values (rounded 1e-9), distinct (|x|^2,|y|^2) shells, eta^2 of Omega explained by exact degree, number of exact-degree strata with n >= 30 whose Omega is non-constant (ptp > 1e-9) -- the only strata in which a degree-stratified Omega test is informative.  Output e8x_grav_r2_orbits.json."""
import os,json,importlib.util,numpy as np
here=os.path.dirname(os.path.abspath(__file__))
s=importlib.util.spec_from_file_location("gc",os.path.join(here,"12_grav_common.py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);D=m.load()
I,J,N,om,X,Y=D["I"],D["J"],D["N"],D["omega"],D["X"],D["Y"];deg=np.bincount(np.r_[I,J],minlength=N);r=np.linalg.norm(X,axis=1);out={}
for nm,mk in (("r_par<=3.8",r<=3.8),("r_par<=4.2",r<=4.2),("full_patch",r<=1e9)):
    ix=np.where(mk)[0];o=om[ix];d=deg[ix];sh=np.round((X[ix]**2).sum(1),6)*1e3+np.round((Y[ix]**2).sum(1),6)
    eta=1-sum(((o[d==k]-o[d==k].mean())**2).sum() for k in np.unique(d))/((o-o.mean())**2).sum()
    inf=[(int(k),int((d==k).sum())) for k in np.unique(d) if (d==k).sum()>=30 and np.ptp(o[d==k])>1e-9]
    out[nm]=dict(sites=int(len(ix)),distinct_degrees=int(len(np.unique(d))),distinct_omega=int(len(np.unique(np.round(o,9)))),distinct_shells_x2_y2=int(len(np.unique(sh))),eta2_omega_by_degree=float(eta),informative_degree_strata=inf,
      degree_classes={int(k):dict(n=int((d==k).sum()),omega_ptp=float(np.ptp(o[d==k]))) for k in np.unique(d)} if nm=="r_par<=3.8" else None)
json.dump(out,open("e8x_grav_r2_orbits.json","w"),indent=1)
for k,v in out.items():print(k,{a:b for a,b in v.items() if a!="degree_classes"})
print(out["r_par<=3.8"]["degree_classes"])
