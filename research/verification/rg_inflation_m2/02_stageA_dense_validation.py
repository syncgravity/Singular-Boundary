"""rg_inflation_m2 script 02 -- STAGE A: exact patch counts (fixes the R=3.236 site count), dense observables for all dense radii (N<=961) on E8 and the two size-matched Z^4 comparators,
and the KPM validation gate (pre-registered in 00: rel. error <= 0.2% vs dense eigh at R=2.0 and 2.618, every t~, for BOTH k_tot and k_P; a t~ that fails is dropped for KPM radii).
KPM: Jackson, NM=400, NV=1600 (whole-patch Rademacher), interior by exact unit-vector probes on P; E8 gate-grade; comparators at R=2.618's N matched are validated report-only.
Writes rg_stageA.json.  Scope guardrail: spectral scale refinement of finite patches only; no continuum Yang-Mills, OS positivity or mass-gap claim.
Usage (dir with cand.npy mask.npy roots8.npy): python3 02_stageA_dense_validation.py"""
import importlib.util,os,json,time,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("lib",os.path.join(HERE,"01_rg_lib.py"));L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
out={"counts":{},"dense":{},"kpm_validation":{}}
for R in sorted(set(L.RADII['A']+L.RADII['B'])):
    t=time.time();pt=L.e8_patch(R);N=len(pt["X"]);NP=int(L.interior_mask(pt,R/L.PHI**2).sum());out["counts"][str(R)]=dict(N=N,links=len(pt["I"]),dbar=L.dbar(pt) if N>1 else 0.0,NP=NP,Rin=R/L.PHI**2,f_boundary=1-NP/N,sec=time.time()-t);print("count",R,out["counts"][str(R)],flush=True)
json.dump(out,open("rg_stageA.json","w"),indent=1)
def graphs(R):
    pt=L.e8_patch(R);N=len(pt["X"]);r2,Nz=L.z4_match(N);g={"E8":pt,"C1":L.z4_patch(r2,"C1"),"C2":L.z4_patch(r2,"C2")};return g,dict(r2=r2,Nz=Nz,mismatch=abs(Nz-N)/N)
for R in [r for r in sorted(set(L.RADII['A']+L.RADII['B'])) if 1.2<r<2.7]:
    g,mt=graphs(R);out["dense"][str(R)]={"match":mt}
    for k,pt in g.items():
        Rin=pt["R"]/L.PHI**2;t=time.time();d=L.dense_obs(pt,L.interior_mask(pt,Rin));d["sec"]=time.time()-t;out["dense"][str(R)][k]=d;print("dense",R,k,{a:d[a] for a in ("N","NP","links","dbar","nzero","sec")},{tt:round(v["k_tot"],5) for tt,v in d["obs"].items()},flush=True)
    json.dump(out,open("rg_stageA.json","w"),indent=1)
# KPM validation gate
ok_all=True;drop=set()
for R in (2.0,L.PHI**2):
    g,mt=graphs(R)
    for k in ("E8","C1","C2"):
        if k!="E8" and R!=L.PHI**2:continue
        pt=g[k];Rin=pt["R"]/L.PHI**2;t=time.time();kp=L.kpm_obs(pt,L.interior_mask(pt,Rin),NV=1600);dn=out["dense"][str(R)][k]["obs"];rec={}
        for tt in dn:
            e_t=abs(kp["obs"][tt]["k_tot"]-dn[tt]["k_tot"])/dn[tt]["k_tot"];e_p=abs(kp["obs"][tt]["k_P"]-dn[tt]["k_P"])/dn[tt]["k_P"];rec[tt]=dict(kpm=kp["obs"][tt],dense=dn[tt],err_tot=e_t,err_P=e_p,pass_tot=bool(e_t<=2e-3),pass_P=bool(e_p<=2e-3))
            if k=="E8" and not(e_t<=2e-3 and e_p<=2e-3):ok_all=False;drop.add((tt))
        out["kpm_validation"][f"{k}_{R}"]=dict(rec=rec,sec=kp["sec_total"],NV=1600,NM=400,gate_grade=(k=="E8"));print("kpm",k,R,{tt:(round(r['err_tot']*100,3),round(r['err_P']*100,3)) for tt,r in rec.items()},"%.0fs"%kp["sec_total"],flush=True)
        json.dump(out,open("rg_stageA.json","w"),indent=1)
out["gate"]=dict(all_pass=ok_all,dropped_t_tilde=sorted(drop));json.dump(out,open("rg_stageA.json","w"),indent=1);print("GATE",out["gate"],flush=True)
