#!/usr/bin/env python3
"""E8-X-GRAV-R2C step 3: within-true-degree test of the exact moment ratios q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4 against the exact window depth Omega, on the G-classes of the infinite E8 model set (|x|^2 <= 60, scripts 20 and 21).
Scope: exact local moments; no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered before any class beyond |x|^2 = 25.9 was computed; no gate relaxed.
Definitions: a family = all classes (including split sub-classes) with the same failure-band degree d; only families with >= 3 classes are tested.  Per family and ratio: Spearman rho and Pearson r against Omega, exact permutation p (all n! permutations if n <= 8, else 20000 random, seed 20261212).  Controls (same statistics): |y|^2 and |x|^2; and Spearman(Omega, |y|^2) inside each family (if |rho| = 1 in every family, Omega is not separable from |y|^2 on this set and any verdict is qualified accordingly).
Pooled within-degree rank correlation: centre the ranks of Omega and of the ratio inside each family, pool all classes, Pearson correlation of the pooled centred ranks; p from 20000 permutations of Omega within families (seed 20261212), two-sided.
Verdict (fixed): CONFIRMED iff, for all three ratios, pooled |rho| >= 0.5 and p < 0.01 and at least 75% of the testable families have the family-level Spearman sign of the pooled rho, and the pooled signs agree across the three ratios.  REFUTED-BOUNDED iff for all three ratios the pooled p >= 0.05.  Otherwise MIXED.  Required for any verdict: at least 4 families with >= 3 classes, gates D1 (rep spread < 1e-14) and D2 (|m2 - d| < 1e-9) pass; otherwise the test is reported as INCOMPLETE.
Output e8x_grav_r2c_within_degree.json.
AMENDMENT 2026-12-13: first evaluation on the |x|^2 <= 60 classes gave INCOMPLETE (3 families); the final evaluation on the |x|^2 <= 100 classes (72 classes) is the one recorded.  Runtime 150 s."""
import json,glob,itertools,time,numpy as np
from scipy.stats import spearmanr,pearsonr,rankdata
T0=time.time();res=[]
for f in sorted(glob.glob("e8x_grav_r2c_moments_*.json")):res+=json.load(open(f))
enum=json.load(open("e8x_grav_r2c_enum.json"));out={"scope":"exact local moments; no continuum/OS/mass-gap claim","n_classes_enumerated":enum["n_classes"],"n_classes_computed":len(res),"E1":enum["E1"],"E2":enum["E2"],"E2_pass":enum["E2_pass"]}
un=[r for r in res if not r["split"]];out["D1_max_spread_unsplit"]=max(r["rep_spread"] for r in un) if un else None;out["D1_pass"]=bool(out["D1_max_spread_unsplit"]<1e-14);out["n_split_classes"]=int(sum(r["split"] for r in res))
out["D2_max_abs"]=max(abs(r["m2_minus_degree"]) for r in res);out["D2_pass"]=bool(out["D2_max_abs"]<1e-9)
fam={}
for r in res:fam.setdefault(r["degree"],[]).append(r)
test={d:sorted(L,key=lambda r:r["omega"]) for d,L in fam.items() if len(L)>=3};out["families_ge3"]={str(d):len(L) for d,L in sorted(test.items())};out["n_families_ge3"]=len(test)
rng=np.random.default_rng(20261212)
def perm_p(a,b,stat):
    n=len(a);obs=abs(stat(a,b))
    perms=itertools.permutations(range(n)) if n<=8 else (rng.permutation(n) for _ in range(20000));c=t=0
    for p in perms:
        t+=1;c+=abs(stat(a,b[list(p)]))>=obs-1e-12
    return c/t
def rho(a,b):
    return 0.0 if np.ptp(a)==0 or np.ptp(b)==0 else float(spearmanr(a,b)[0])
R={};
for d,L in test.items():
    om=np.array([r["omega"] for r in L]);fr={}
    for nm in ("q4","q6","q8"):
        q=np.array([r[nm] for r in L]);fr[nm]=dict(spearman_omega=rho(om,q),pearson_omega=float(pearsonr(om,q)[0]),perm_p=perm_p(om,q,rho),spearman_y2=rho(np.array([r["y2"] for r in L]),q),spearman_x2=rho(np.array([r["x2"] for r in L]),q))
    fr["omega_vs_y2_spearman"]=rho(om,np.array([r["y2"] for r in L]));fr["classes"]=[(r["x2"],r["y2"],r["omega"],r["q4"]) for r in L];R[str(d)]=fr
out["families"]=R
def pooled(var):
    out_={}
    for nm in ("q4","q6","q8"):
        A=[];B=[];idx=[]
        for d,L in test.items():
            a=rankdata([r[var] for r in L]);b=rankdata([r[nm] for r in L]);A.append(a-a.mean());B.append(b-b.mean());idx.append(len(L))
        A0=np.concatenate(A);B0=np.concatenate(B);obs=float(np.corrcoef(A0,B0)[0,1]);c=0
        for _ in range(20000):
            P=[];o=0
            for d,L in test.items():
                a=rankdata(rng.permutation([r[var] for r in L]));P.append(a-a.mean())
            c+=abs(np.corrcoef(np.concatenate(P),B0)[0,1])>=abs(obs)-1e-12
        fs=[np.sign(R[str(d)][nm]["spearman_omega"] if var=="omega" else R[str(d)][nm]["spearman_"+var]) for d in test]
        out_[nm]=dict(pooled_rho=obs,perm_p=(c+1)/20001,share_families_same_sign=float(np.mean([s==np.sign(obs) for s in fs])) if len(fs) else None)
    return out_
if len(test):
    out["pooled_omega"]=pooled("omega");out["pooled_y2_control"]=pooled("y2");out["pooled_x2_control"]=pooled("x2")
    out["omega_equals_y2_rank_in_all_families"]=bool(all(abs(R[d]["omega_vs_y2_spearman"])>0.9999 for d in R))
po=out.get("pooled_omega",{})
conf=bool(po) and all(abs(po[n]["pooled_rho"])>=0.5 and po[n]["perm_p"]<0.01 and po[n]["share_families_same_sign"]>=0.75 for n in po) and len({np.sign(po[n]["pooled_rho"]) for n in po})==1
ref=bool(po) and all(po[n]["perm_p"]>=0.05 for n in po)
ok=out["n_families_ge3"]>=4 and out["D1_pass"] and out["D2_pass"]
out["verdict"]=("INCOMPLETE" if not ok else ("CONFIRMED" if conf else ("REFUTED-BOUNDED" if ref else "MIXED")));out["gates_ok"]=ok;out["seconds"]=time.time()-T0
json.dump(out,open("e8x_grav_r2c_within_degree.json","w"),indent=1,default=float)
print({k:out[k] for k in ("n_classes_enumerated","n_classes_computed","E1","E2_pass","D1_max_spread_unsplit","D1_pass","D2_max_abs","D2_pass","n_split_classes","families_ge3","n_families_ge3","verdict")})
for k in ("pooled_omega","pooled_y2_control","pooled_x2_control"):print(k,json.dumps(out.get(k)))
print("omega==y2 rank all families",out.get("omega_equals_y2_rank_in_all_families"))
for d,v in R.items():print(d,{n:(round(v[n]["spearman_omega"],3),round(v[n]["perm_p"],4)) for n in ("q4","q6","q8")},"om~y2",v["omega_vs_y2_spearman"])
