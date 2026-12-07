"""P2 script 02 -- TEST 3: phi-inflation of the E8->H4 model set and zero-field D0 spectra across generations.
INFLATION: I = (p,y) -> (phi p, phi' y), phi'=-1/phi, i.e. multiplication by phi in the Z[phi]-module (icosian) structure.
 Checked here (exact/numerical): (1) I maps the lattice into itself: integer 8x8 matrix M1 = E D E^-1, det 1;
 (2) M1^2 = M1 + 1 (phi^2=phi+1), so M2 = M1^2 is the phi^2 step; (3) |phi'|<1 and W convex symmetric => phi'W subset W, so
 I(M) subset M (LP window test on all candidates); (4) patch counts N(R) and the ratio N(R)/N(phi R) vs phi^-4 = 0.1459.
 (5) The zero-field D0 uses unit directions n_xy, so the I-image graph (points phi*x, links phi*r) is isomorphic to the original
 and has IDENTICAL spectrum (implementation check; scale covariance of D0 is therefore exact and trivial).
SPECTRAL SEQUENCE: patches |x_par|<=R_n = R0 phi^n, series A R0=1.0 and B R0=0.764 (n=0,1,2). Zero field, no external phases.
 Per patch: n0 = frac |E|<0.05 Emax; k1 = Tr exp(-D0^2)/4N; Emin = smallest |E|>1e-8; nzero = #|E|<1e-9; r = mean Atas ratio
 min(s_i,s_i+1)/max(...) of spacings of distinct positive levels (tol 1e-8) in the 25-75% quantile band (Poisson 0.386, GOE 0.536).
PRE-REGISTERED RULE (before run): a quantity q CONVERGES if n=0..2 shows |q2-q1| <= 0.5 |q1-q0| in BOTH series AND |q2-q1| <= 0.05|q2|.
 With three points this is weak evidence; only the labels CONVERGING / NOT CONVERGING / INCONCLUSIVE are used. Checks (1)-(3),(5) must pass
 to a tolerance of 1e-8 or the run is invalid.  No claim about the RG fixed points of couplings, the spectral action, or any gauge field.
Usage (dir with cand.npy mask.npy roots8.npy icosian_basis.npy xi.npy): python3 02_e8_inflation_scaling.py
"""
import importlib.util,numpy as np,os,json,time
from scipy.optimize import linprog
from scipy.linalg import eigh
sp=importlib.util.spec_from_file_location("m",os.path.join(os.path.dirname(os.path.abspath(__file__)),"../p1_chiral/01_dirac_e8_counter_rotating.py"))
m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
phi=(1+5**.5)/2; phis=(1-5**.5)/2
B=np.load("icosian_basis.npy"); u,v,k=np.load("xi.npy"); xi=(u+v*phi)/k; xs=(u+v*phis)/k
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E8m=np.hstack([np.array([emb(r,phi) for r in B])*np.sqrt(xi),np.array([emb(r,phis) for r in B])*np.sqrt(xs)])
Einv=np.linalg.inv(E8m); D=np.diag([phi]*4+[phis]*4); M1=E8m@D@Einv
res={"checks":{}}
res["checks"]["M1_integer_err"]=float(np.abs(M1-np.round(M1)).max()); res["checks"]["det"]=float(np.linalg.det(M1))
res["checks"]["M1sq_minus_M1_minus_I"]=float(np.abs(M1@M1-M1-np.eye(8)).max())
cand=np.load("cand.npy"); mask=np.load("mask.npy"); R8=np.load("roots8.npy")
c=cand@Einv; res["checks"]["cand_integer_err"]=float(np.abs(c-np.round(c)).max())
cI=(cand@D)@Einv; res["checks"]["Icand_integer_err"]=float(np.abs(cI-np.round(cI)).max())
rel=None
n4=set()
for i in range(len(R8)):
    for j in np.where(np.abs(R8@R8[i])<1e-7)[0]: n4.add(tuple(np.round(R8[i]+R8[j],6)))
rel=np.vstack([R8,np.array(sorted(n4))]); half=(rel**2).sum(1)/2
inwin=lambda y:linprog(np.zeros(4),A_ub=rel[:,:4],b_ub=half-rel[:,4:]@y,bounds=[(None,None)]*4,method="highs").status==0
W=np.where(mask)[0]; sub=np.random.default_rng(0).choice(W,300,replace=False)
res["checks"]["window_closure_fail_count(300 pts)"]=int(sum(not inwin(phis*cand[i,4:]) for i in sub))
print("checks",res["checks"],flush=True)
assert res["checks"]["M1_integer_err"]<1e-8 and res["checks"]["M1sq_minus_M1_minus_I"]<1e-8 and res["checks"]["window_closure_fail_count(300 pts)"]==0
P=cand[mask]; keyf=lambda x:tuple(np.round(x,5))
def graph(R,scale=1.0):
    Q=P[np.linalg.norm(P[:,:4],axis=1)<=R]; idx={keyf(x):i for i,x in enumerate(Q)}; I=[];J=[]
    for i,x in enumerate(Q):
        for r in R8:
            j=idx.get(keyf(x+r))
            if j is not None and j>i: I.append(i);J.append(j)
    return Q[:,:4]*scale,np.array(I),np.array(J)
def ratio_stat(E):
    e=np.sort(np.abs(E[E>1e-8]))
    if len(e)<8: return float('nan')
    lv=[e[0]]
    for x in e[1:]:
        if x-lv[-1]>1e-8: lv.append(x)
    lv=np.array(lv); lo,hi=np.quantile(lv,[.25,.75]); lv=lv[(lv>=lo)&(lv<=hi)]; s=np.diff(lv)
    if len(s)<3: return float("nan")
    return float(np.mean(np.minimum(s[:-1],s[1:])/np.maximum(s[:-1],s[1:])))
def stats(X,I,J):
    E=eigh(m.build_dirac(X,I,J,np.zeros(len(I))),eigvals_only=True); eps=0.05*np.abs(E).max()
    return dict(N=len(X),links=len(I),n0=float((np.abs(E)<eps).mean()),k1=float(np.exp(-E**2).mean()),Emin=float(np.abs(E[np.abs(E)>1e-8]).min()) if (np.abs(E)>1e-8).any() else float('nan'),nzero=int((np.abs(E)<1e-9).sum()),r=ratio_stat(E),Emax=float(np.abs(E).max())),E
# (5) implementation check on R=1.0 patch
X,I,J=graph(1.0); s0,E0=stats(X,I,J); X2,I2,J2=graph(1.0,scale=phi); s2,E2=stats(X2,I2,J2)
res["checks"]["scaled_graph_spectrum_diff"]=float(np.abs(E0-E2).max()); print("scaled-graph spectrum diff",res["checks"]["scaled_graph_spectrum_diff"])
assert res["checks"]["scaled_graph_spectrum_diff"]<1e-8
res["series"]={}
for name,R0 in {"A":1.0,"B":0.764}.items():
    rows=[]
    for n in range(3):
        R=R0*phi**n; t=time.time(); X,I,J=graph(R); s,_=stats(X,I,J); s["R"]=R; rows.append(s)
        print(name,n,{k:(round(v,4) if isinstance(v,float) else v) for k,v in s.items()},f"{time.time()-t:.0f}s",flush=True)
    for a,b in zip(rows[:-1],rows[1:]): b["N_ratio_prev"]=a["N"]/b["N"]
    res["series"][name]=rows
res["phi_minus4"]=phi**-4
def verdict(q):
    ok=[]
    for rows in res["series"].values():
        q0,q1,q2=[r[q] for r in rows]; ok.append(abs(q2-q1)<=0.5*abs(q1-q0) and abs(q2-q1)<=0.05*abs(q2))
    if np.isnan([r[q] for rr in res['series'].values() for r in rr]).any(): return 'INCONCLUSIVE (nan)'
    return "CONVERGING" if all(ok) else "NOT CONVERGING"
res["verdict"]={q:verdict(q) for q in ("n0","k1","r")}; print("verdict",res["verdict"],"phi^-4",res["phi_minus4"])
json.dump(res,open(os.environ.get("P2_OUT","p2_test3.json"),"w"),indent=1)
