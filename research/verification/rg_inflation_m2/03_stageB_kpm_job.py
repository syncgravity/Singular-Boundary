"""rg_inflation_m2 script 03 -- STAGE B job: KPM observables for ONE (radius, graph) of the ladder (R in {3.236, 4.236} x {E8, C1, C2}; the Z^4 comparators are size-matched to the E8 patch at that R).
Only run after Stage A's KPM validation gate (rg_stageA.json 'gate'); t~ values that failed the gate are dropped before use (04_verdicts.py does this).  No shift-invert (OOM-killed at 7 GB in p2).
NV (whole-patch Rademacher probes) is set so that the Hutchinson error estimate sqrt(2/(NV*dim*0.1)) <= 0.15% (k_min=0.1 conservative; recorded), with floor 200; NM=400; interior and origin traces use exact unit-vector probes.
Stop rule: 7200 s wall-clock per job (TimeoutError -> UNDETERMINED recorded).  Usage: python3 03_stageB_kpm_job.py <R_label: 3.236|4.236> <E8|C1|C2>   -> rg_kpm_<graph>_<R>.json"""
import importlib.util,os,json,sys,time,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("lib",os.path.join(HERE,"01_rg_lib.py"));L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
lab=sys.argv[1];kind=sys.argv[2];R={"3.236":2*L.PHI,"4.236":L.PHI**3}[lab];pe=L.e8_patch(R);N=len(pe["X"])
if kind=="E8":pt=pe;match=None
else:
    r2,Nz=L.z4_match(N);pt=L.z4_patch(r2,kind);match=dict(r2=r2,Nz=Nz,mismatch=abs(Nz-N)/N)
n=4*len(pt["X"]);NV=int(max(200,np.ceil(2/((1.5e-3)**2*n*0.1))));Rin=pt["R"]/L.PHI**2;Pm=L.interior_mask(pt,Rin)
print(lab,kind,"N",len(pt["X"]),"links",len(pt["I"]),"NP",int(Pm.sum()),"NV",NV,flush=True)
t=time.time()
try:
    res=L.kpm_obs(pt,Pm,NV=NV,wall=7200.0);res.update(status="ok",match=match,R=R,kind=kind,hutchinson_err_est=float(np.sqrt(2/(NV*n*0.1))))
except TimeoutError:
    res=dict(status="UNDETERMINED: exceeded 7200 s wall-clock stop rule",N=len(pt["X"]),kind=kind,R=R,NV=NV,match=match)
res["sec"]=time.time()-t;json.dump(res,open("rg_kpm_%s_%s.json"%(kind,lab),"w"),indent=1);print("DONE",lab,kind,res["status"],"%.0fs"%res["sec"],{k:v for k,v in res.get("obs",{}).items()},flush=True)
