#!/usr/bin/env python3
"""E8-X-GRAV-R2C step 1: enumerate the sites of the INFINITE E8 -> H4 model set up to |x|^2 <= XMAX2 (default 60) by breadth-first search with the window rule (neighbours = site + root alpha with y + alpha_perp in the closed window W), then group the sites into G-classes.
Scope: lattice combinatorics only; no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered before the run.
Completeness: BFS restricted to |x|^2 <= XMAX2 can in principle miss points reachable only through larger |x|; the independent check that exists (05_patch_completeness.py) covers |x| <= 5.09 only.  Checks here: (E1) the BFS set restricted to |x| <= 5.09 equals the stored patch P8 exactly (12001 sites, key = coordinates rounded to 5 decimals); (E2) the counts N(<= R) follow the model-set law N ~ rho (pi^2/2) R^4: N/R^4 at R = 3, 4, 5, 6, 7, 7.746 is reported and must agree within 3% from R = 5 on (bounded fluctuation of a model set; a missing family of points would show as a deficit).  This is a consistency check, NOT a proof of completeness beyond 5.09; the record says so.
Class key = (|x|^2, |y|^2 rounded to 4 decimals, Omega rounded to 6 decimals, failure-band degree d = #{alpha : y + alpha_perp in W}) with Omega = depth/r_in; the true degree is patch independent.  Output: e8x_grav_r2c_sites.npz (class table with up to 6 random representatives per class, seed 20261212) and e8x_grav_r2c_enum.json.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json.
AMENDMENT 2026-12-13: first run (XMAX2 = 60, 67,441 sites, 37 classes) found only 3 families with >= 3 classes (degrees 47, 58, 68); E2 FAILED (N/R^4 = 19.20, 18.43, 17.69, 18.73 at R = 5, 6, 7, 7.746, deviation up to 7.9% from the R = 5 value; the 3% bound is not relaxed).  The directive allows continuing until 4 families exist, so the run was repeated with XMAX2 = 100 (184,321 sites, 72 classes, 10 families with >= 3 classes, 1724 s logged); the frontier is processed in chunks of 15000 sites (memory only).  E1 passes in both runs; the first 37 class keys are identical in both runs.  The E2 table lists R up to 7.746 only (cap of the BFS is R = 10); completeness beyond |x| = 5.09 is NOT independently verified; the moments do not depend on it, only the list of classes (and so the number of families) does."""
import os,sys,json,time,importlib.util,numpy as np
here=os.path.dirname(os.path.abspath(__file__));T0=time.time();XMAX2=float(sys.argv[1]) if len(sys.argv)>1 else 60.0
s=importlib.util.spec_from_file_location("gc",os.path.join(here,"12_grav_common.py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);D=m.load()
R8,eq,rin=D["R8"],D["eq"],D["rin"];nrm=eq[:,:4];bb=eq[:,4];RA=R8[:,:4];RP=R8[:,4:]
def depth(Yc):
    out=np.empty(len(Yc))
    for a in range(0,len(Yc),20000):out[a:a+20000]=np.min(-(Yc[a:a+20000]@nrm.T+bb[None,:]),axis=1)
    return out
mult=np.random.default_rng(7).integers(1,2**31,size=8,dtype=np.int64)
def hsh(C):return (np.rint(C*1e5).astype(np.int64)*mult[None,:]).sum(1)
sites=[np.zeros((1,8))];vis=hsh(sites[0]);frontier=sites[0];layers=0
while len(frontier):
    parts=[];hp=[];seen=vis
    for a in range(0,len(frontier),15000):
        cand=(frontier[a:a+15000,None,:]+R8[None,:,:]).reshape(-1,8);cand=cand[(cand[:,:4]**2).sum(1)<=XMAX2+1e-9];cand=cand[depth(cand[:,4:])>=-1e-9]
        h=hsh(cand);_,ui=np.unique(h,return_index=True);cand=cand[ui];h=h[ui];new=~np.isin(h,seen);cand=cand[new];h=h[new]
        if len(cand):parts.append(cand);hp.append(h);seen=np.concatenate([seen,h])
    if not parts:break
    cand=np.concatenate(parts);h=np.concatenate(hp)
    sites.append(cand);vis=np.concatenate([vis,h]);frontier=cand;layers+=1;print("layer",layers,len(cand),int(time.time()-T0),"s",flush=True)
S=np.concatenate(sites);N=len(S);X=S[:,:4];Y=S[:,4:];x2=(X**2).sum(1);print("sites",N,flush=True)
out={"scope":"lattice enumeration; no continuum/OS/mass-gap statement","XMAX2":XMAX2,"n_sites":int(N),"layers":layers}
P8=D["P"];kA=set(map(tuple,np.round(P8,5)));sel=S[x2<=5.09**2+1e-9];kB=set(map(tuple,np.round(sel,5)));out["E1"]={"patch":len(kA),"bfs_restricted":len(kB),"missing_from_bfs":len(kA-kB),"extra_in_bfs":len(kB-kA),"pass":bool(kA==kB)}
out["E2"]={str(R):float((x2<=R*R).sum()/R**4) for R in (3,4,5,6,7,7.746)}
r5=out["E2"]["5"];out["E2_pass"]=bool(all(abs(out["E2"][k]/r5-1)<0.03 for k in ("6","7","7.746")))
om=np.clip(depth(Y)/rin,0,None);deg=np.zeros(N,int)
for k in range(240):deg+=(depth(Y+RP[k][None,:])>=-1e-9)
key=np.c_[np.round(x2,4),np.round((Y**2).sum(1),4),np.round(om,6),deg];u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();rng=np.random.default_rng(20261212);reps=[];cnt=[]
for c in range(len(u)):
    mem=np.where(inv==c)[0];cnt.append(len(mem));reps.append(rng.choice(mem,size=min(6,len(mem)),replace=False))
fam={}
for k in u:fam.setdefault(int(k[3]),[]).append(1)
out["n_classes"]=int(len(u));out["degrees"]={str(d):len(v) for d,v in sorted(fam.items())};out["families_ge3"]=[d for d,v in sorted(fam.items()) if len(v)>=3]
np.savez("e8x_grav_r2c_sites.npz",key=u,count=np.array(cnt),reps=np.array([np.pad(r,(0,6-len(r)),constant_values=-1) for r in reps]),S=S[np.unique(np.concatenate(reps))],idx=np.unique(np.concatenate(reps)),allS=S[np.concatenate(reps)],)
cls=[dict(x2=float(k[0]),y2=float(k[1]),omega=float(k[2]),degree=int(k[3]),n=int(c)) for k,c in zip(u,cnt)];out["classes"]=cls;out["seconds"]=time.time()-T0
json.dump(out,open("e8x_grav_r2c_enum.json","w"),indent=1)
print({k:out[k] for k in ("n_sites","E1","E2","E2_pass","n_classes","degrees","families_ge3")})
