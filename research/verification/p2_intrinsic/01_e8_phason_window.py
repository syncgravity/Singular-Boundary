"""P2 script 01 -- TEST 2: acceptance-window boundary dW and global phason shifts on the E8->H4 model set.
Window W = projection of the E8 Voronoi cell (LP test from 03). Phason shift delta in R^4_perp: patch_delta = {x: |x_par|<=R, y-delta in W}.
Zero-field graph Dirac D0 (p1_chiral/01 build_dirac), links = E8 roots, no external fields.
Measured: (a) entry/exit flip counts vs |delta|; (b) spectral change = mean |Q0(u)-Qs(u)|/mean|E| over |E| quantiles u in (0,1)
 and near-zero fraction n0 (eps = 0.05*Emax of base); (c) vertex stratification by exit threshold tau(y)=min over K directions of the
 shift distance at which the vertex leaves W; near-zero LDOS per vertex in base patch for shell (tau<TAU_C) vs bulk; (d) controls:
 RANDFLIP = same number of exits/entries at random vertices (not at dW); Z4 = Z4 ball with the same fractional random swap.
PRE-REGISTERED RULE (fixed before run), per |delta| in {0.10,0.20,0.40}, over 6 random directions:
  dW-LOCALISED if (i) flips grow ~linearly in |delta| (slope of log-log in [0.7,1.3]) AND (ii) LDOS0 shell/bulk ratio is outside [0.5,2]
  with permutation-null z>=3 (shuffle tau among vertices, 2000 draws) AND (iii) spectral change under dW-flips differs from RANDFLIP
  null mean by >=3 sd (10 draws). Z4 swap result reported as comparator only.  Otherwise record NULL/INCONCLUSIVE.
  TAU_C = 20th percentile of tau (AMENDED 2026-12-06 after a first run with shifts 0.02-0.10 produced zero flips and an empty tau<0.05 shell; no spectral result had been seen). Directions are random unit vectors in R^4_perp (rng seed 7). Phason shifts are global and rigid: they do not
  test the phason FIELD dynamics of the framework, only window sensitivity of a static D0.
Usage (dir with roots8.npy and icosian files): P2_R=2.0 python3 01_e8_phason_window.py
"""
import importlib.util,numpy as np,os,json,time,itertools
from scipy.optimize import linprog
sp=importlib.util.spec_from_file_location("m",os.path.join(os.path.dirname(os.path.abspath(__file__)),"../p1_chiral/01_dirac_e8_counter_rotating.py"))
m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
from scipy.linalg import eigh
R=float(os.environ.get("P2_R",2.0)); SH=[0.10,0.20,0.40]; ND=6; K=6; TAU_C=None; rng=np.random.default_rng(7)
R8=np.load("roots8.npy"); n4=set()
for i in range(len(R8)):
    for j in np.where(np.abs(R8@R8[i])<1e-7)[0]: n4.add(tuple(np.round(R8[i]+R8[j],6)))
rel=np.vstack([R8,np.array(sorted(n4))]); half=(rel**2).sum(1)/2
def inwin(y):
    return linprog(np.zeros(4),A_ub=rel[:,:4],b_ub=half-rel[:,4:]@y,bounds=[(None,None)]*4,method="highs").status==0
keyf=lambda x:tuple(np.round(x,5)); ymax=1.0+max(SH)+0.02
S={keyf(np.zeros(8))}; cand=[np.zeros(8)]; fr=[np.zeros(8)]
while fr:
    nf=[]
    for x in fr:
        for r in R8:
            z=x+r; k=keyf(z)
            if k in S: continue
            if np.linalg.norm(z[4:])<=ymax and np.linalg.norm(z[:4])<=R+0.01:
                S.add(k); nf.append(z); cand.append(z)
    fr=nf
cand=np.array(cand); print("candidates",len(cand),flush=True)
def patch(delta): return np.array([inwin(c[4:]-delta) for c in cand])
def links(P):
    idx={keyf(x):i for i,x in enumerate(P)}; I=[];J=[]
    for i,x in enumerate(P):
        for r in R8:
            j=idx.get(keyf(x+r))
            if j is not None and j>i: I.append(i);J.append(j)
    return np.array(I),np.array(J)
def spec(P):
    I,J=links(P); E=np.linalg.eigvalsh(m.build_dirac(P[:,:4],I,J,np.zeros(len(I)))); return E
def qdist(E0,E1):
    u=np.linspace(0.01,0.99,99); a=np.quantile(np.abs(E0),u); b=np.quantile(np.abs(E1),u); return float(np.abs(a-b).mean()/np.abs(E0).mean())
m0=patch(np.zeros(4)); P0=cand[m0]; E0=spec(P0); eps=0.05*np.abs(E0).max(); n0=lambda E:float((np.abs(E)<eps).mean())
print("base N",len(P0),"n0",n0(E0),flush=True)
# exit threshold tau per base vertex
dirs=rng.normal(size=(K,4)); dirs/=np.linalg.norm(dirs,axis=1)[:,None]
def tau(y):
    best=1.0
    for u in dirs:
        lo,hi=0.0,0.5
        if inwin(y-hi*u): continue
        for _ in range(7):
            mid=(lo+hi)/2
            if inwin(y-mid*u): lo=mid
            else: hi=mid
        best=min(best,hi)
    return best
t=time.time(); TAU=np.array([tau(p[4:]) for p in P0]); print("tau done %.0fs; min %.3f median %.3f max %.3f"%(time.time()-t,TAU.min(),np.median(TAU),TAU.max()),flush=True)
# LDOS0 per vertex of near-zero states
I,J=links(P0); H=m.build_dirac(P0[:,:4],I,J,np.zeros(len(I))); E,V=eigh(H); sel=np.abs(E)<eps
ldos=(np.abs(V[:,sel])**2).reshape(len(P0),4,-1).sum((1,2)); TAU_C=float(np.quantile(TAU,0.2)); shell=TAU<=TAU_C
ratio=ldos[shell].mean()/ldos[~shell].mean() if shell.any() and (~shell).any() else float("nan")
perm=[]; 
for _ in range(2000):
    s=rng.permutation(shell); perm.append(ldos[s].mean()/ldos[~s].mean())
zr=(ratio-np.mean(perm))/np.std(perm); print("LDOS0 shell/bulk ratio %.3f (perm null %.3f+-%.3f) z=%.2f; nshell %d"%(ratio,np.mean(perm),np.std(perm),zr,shell.sum()),flush=True)
res={"R":R,"N0":len(P0),"n0":n0(E0),"ldos_ratio":ratio,"ldos_z":float(zr),"nshell":int(shell.sum()),"by_s":{}}
inpatch=np.where(~m0)[0]
for s in SH:
    rows=[]
    for d in range(ND):
        u=rng.normal(size=4); u/=np.linalg.norm(u); ms=patch(s*u); ex=int((m0&~ms).sum()); en=int((ms&~m0).sum())
        Es=spec(cand[ms]); rows.append(dict(exit=ex,enter=en,qd=qdist(E0,Es),n0=n0(Es),N=int(ms.sum())))
    fl=np.mean([r["exit"]+r["enter"] for r in rows]); qd=np.array([r["qd"] for r in rows])
    rf=[]
    for _ in range(10):
        ex=int(np.mean([r["exit"] for r in rows])); en=int(np.mean([r["enter"] for r in rows]))
        keep=np.ones(len(P0),bool); keep[rng.choice(len(P0),ex,replace=False)]=False
        add=cand[rng.choice(np.where(~m0)[0],min(en,(~m0).sum()),replace=False)]; Q=np.vstack([P0[keep],add]); rf.append(qdist(E0,spec(Q)))
    z4=[]
    g=np.array(list(itertools.product(range(-5,6),repeat=4)),float); g=g[np.argsort(np.linalg.norm(g,axis=1),kind="stable")]; Z=g[:len(P0)]; Zout=g[len(P0):len(P0)+400]
    def zspec(Zp):
        lk={tuple(v):i for i,v in enumerate(Zp)};a=[];b=[]
        for i,v in enumerate(Zp):
            for ax in range(4):
                w=v.copy();w[ax]+=1;j=lk.get(tuple(w))
                if j is not None:a.append(i);b.append(j)
        return np.linalg.eigvalsh(m.build_dirac(Zp,np.array(a),np.array(b),np.zeros(len(a))))
    Ez=zspec(Z)
    for _ in range(10):
        ex=int(np.mean([r["exit"] for r in rows])); en=int(np.mean([r["enter"] for r in rows]))
        keep=np.ones(len(Z),bool); keep[rng.choice(len(Z),ex,replace=False)]=False; add=Zout[rng.choice(len(Zout),en,replace=False)]
        z4.append(qdist(Ez,zspec(np.vstack([Z[keep],add]))))
    zz=(qd.mean()-np.mean(rf))/max(np.std(rf,ddof=1),1e-12)
    res["by_s"][str(s)]=dict(flips_mean=float(fl),qd_dW=float(qd.mean()),qd_dW_sd=float(qd.std(ddof=1)),qd_randflip=float(np.mean(rf)),qd_randflip_sd=float(np.std(rf,ddof=1)),z_vs_randflip=float(zz),qd_Z4=float(np.mean(z4)),n0_mean=float(np.mean([r["n0"] for r in rows])),rows=rows)
    print("s=%.2f flips %.1f qd(dW) %.4f+-%.4f randflip %.4f+-%.4f z=%.1f Z4 %.4f n0 %.3f"%(s,fl,qd.mean(),qd.std(ddof=1),np.mean(rf),np.std(rf,ddof=1),zz,np.mean(z4),res["by_s"][str(s)]["n0_mean"]),flush=True)
fl=[res["by_s"][str(s)]["flips_mean"] for s in SH]; res["flip_loglog_slope"]=float(np.polyfit(np.log(SH),np.log(np.maximum(fl,1e-9)),1)[0]); print("flip slope",res["flip_loglog_slope"])
json.dump(res,open(os.environ.get("P2_OUT","p2_test2.json"),"w"),indent=1)
