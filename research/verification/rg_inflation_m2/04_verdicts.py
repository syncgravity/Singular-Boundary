"""rg_inflation_m2 script 04 -- STAGE B aggregator: unpooled per-observable flow tables and the pre-registered labels (plan 00 criteria applied unchanged).
Inputs: rg_stageA.json (dense radii, KPM validation gate) and rg_kpm_<graph>_<R>.json (KPM radii 3.236, 4.236).  Series A = R in {phi, phi^2, phi^3}, series B = {2/phi, 2, 2 phi}; R=1.0 and 2/phi^2 have N=1 (trivial) and R=2/phi, phi share the N=121 graph.
Regions: whole patch (tot), interior |x|<=R/phi^2 (P), shell, plus REPORT-ONLY k_O (return amplitude at the origin, a fixed one-site region).  Observables: k(t~) for t~ in {0.25,1,4} per graph (E8, C1, C2) and Q_c = k_E8/k_Zc.
LABEL RULE (per series, three points q0,q1,q2; d1=q1-q0, d2=q2-q1; delta1=|d1|/|q1|, delta2=|d2|/|q2|):
 sign(d1)!=sign(d2) -> OSCILLATING;  same sign: delta2<2% and delta2<=0.5 delta1 -> CANDIDATE;  delta2>=2% and delta2>0.5 delta1 -> DRIFTING;
 the two remaining same-sign cases (delta2>=2% but halving; delta2<2% but not halving) are not named by the plan and are labelled INDETERMINATE with the reason;  missing/undetermined point or dropped t~ -> INDETERMINATE/UNDETERMINED.
 Combined label (plan: 'in BOTH series'): CANDIDATE only if both series CANDIDATE; both DRIFTING -> DRIFTING; both OSCILLATING -> OSCILLATING; otherwise 'SERIES DISAGREE' (A=..., B=...), which is INDETERMINATE for the verdict.
 The interior region is flagged P_SET_CHANGES when N_P differs among the three radii of a series (the interior set is quantized in |x_par|).  No pooling across observables, t~, regions or graphs.
Scope guardrail: spectral scale refinement of finite patches; no continuum Yang-Mills, OS positivity or mass-gap claim; four-radius ladders are weak evidence, labels only.  Usage: python3 04_verdicts.py -> PF_RG_INFLATION_M2_FLOW_TABLES.json"""
import importlib.util,os,json,glob,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("lib",os.path.join(HERE,"01_rg_lib.py"));L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
A=json.load(open("rg_stageA.json"));PHI=L.PHI;SER={"A":[PHI,PHI**2,PHI**3],"B":[2/PHI,2.0,2*PHI]};dropped=set(A.get("gate",{}).get("dropped_t_tilde",[]))
def get(R,g,tt,reg):
    if R<2.7:
        d=A["dense"][str(R)][g];return d["obs"][tt][reg],d["NP"],d["N"]
    lab="3.236" if R<3.5 else "4.236";f="rg_kpm_%s_%s.json"%(g,lab)
    if not os.path.exists(f):return None,None,None
    d=json.load(open(f))
    if d.get("status")!="ok" or tt in dropped:return None,d.get("NP"),d.get("N")
    return d["obs"][tt][reg],d["NP"],d["N"]
def label(q):
    if any(x is None for x in q):return "INDETERMINATE (missing/undetermined point or dropped t~)"
    d1=q[1]-q[0];d2=q[2]-q[1];e1=abs(d1)/abs(q[1]);e2=abs(d2)/abs(q[2])
    if d1*d2<0:return "OSCILLATING"
    if e2<0.02 and e2<=0.5*e1:return "CANDIDATE"
    if e2>=0.02 and e2>0.5*e1:return "DRIFTING"
    return "INDETERMINATE (%s)"%("delta_last>=2% but halving" if e2>=0.02 else "delta_last<2% but not halving")
tab={};lab={}
for reg in ("k_tot","k_P","k_shell","k_O"):
    for tt in ("0.25","1.0","4.0"):
        for ser,Rs in SER.items():
            vals={g:[get(R,g,tt,reg)[0] for R in Rs] for g in ("E8","C1","C2")};NPs=[get(R,"E8",tt,reg)[1] for R in Rs]
            for g in ("E8","C1","C2"):
                key="%s|t~=%s|series %s|%s"%(reg,tt,ser,g);tab[key]=dict(R=Rs,values=vals[g],NP_E8=NPs);lab[key]=label(vals[g])
            for c in ("C1","C2"):
                q=[None if (a is None or b is None or b==0) else a/b for a,b in zip(vals["E8"],vals[c])];key="Q(%s)|t~=%s|series %s|E8/%s"%(reg,tt,ser,c);tab[key]=dict(R=Rs,values=q,NP_E8=NPs);lab[key]=label(q)
comb={}
for reg in ("k_tot","k_P","k_shell","k_O"):
    for tt in ("0.25","1.0","4.0"):
        for g in ("E8","C1","C2","Q(C1)","Q(C2)"):
            ks=[("%s|t~=%s|series %s|%s"%(reg,tt,s,g)) if not g.startswith("Q") else ("Q(%s)|t~=%s|series %s|E8/%s"%(reg,tt,s,g[2:4])) for s in ("A","B")]
            la,lb=lab[ks[0]].split(" (")[0],lab[ks[1]].split(" (")[0]
            c=la if la==lb and la in ("CANDIDATE","DRIFTING","OSCILLATING") else ("INDETERMINATE (both series: %s / %s)"%(la,lb) if la==lb else "SERIES DISAGREE (A=%s, B=%s)"%(la,lb))
            comb["%s|t~=%s|%s"%(reg,tt,g)]=dict(label=c,A=lab[ks[0]],B=lab[ks[1]],P_SET_CHANGES=bool(reg=="k_P" and any(len(set(tab[k]["NP_E8"]))>1 for k in ks)),report_only=(reg=="k_O"))
json.dump(dict(tables=tab,series_labels=lab,combined=comb,gate=A.get("gate"),radii=SER),open("PF_RG_INFLATION_M2_FLOW_TABLES.json","w"),indent=1,default=float)
from collections import Counter
print(Counter(v["label"].split(" (")[0] for k,v in comb.items() if not v["report_only"]));
for k,v in comb.items():print(k,"->",v["label"],"| A:",v["A"][:28],"| B:",v["B"][:28],"| Pchg" if v["P_SET_CHANGES"] else "")
