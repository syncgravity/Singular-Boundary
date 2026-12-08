"""P4 script 01 -- Fibonacci-weighted hopping on E8->H4 patches: does the Paper 2/3 suppression mechanism appear?
INTRINSIC WEIGHT RULE: the 240 E8 roots split into exactly two projected-length classes (verified: |r_par| = 0.7435 (120 roots) and 1.2030 (120 roots), ratio phi; |r_perp| swapped
 by Galois conjugation).  Link weight t = phi^2 for class A, 1 for class B, then divided by the mean link weight of the patch (unit mean weight).  Two orientations:
 SHORTFAV (short |r_par| -> phi^2) and LONGFAV (long |r_par| -> phi^2).
OPERATORS/DEFINITIONS as Paper 3 reference: L=D-W (Neumann, D=row sum), zeta(s)=mean (lam+1e-4)^-s over lam>1e-10.  H_eff=zeta_fib/zeta_uni(same graph, unit weights),
 D_eff=zeta_uni/zeta_comp(uniform), R=H_eff*D_eff=zeta_fib/zeta_comp.  COMPARATOR: random geometric graph in R^4 (N uniform points in the 4-ball, link if distance<=r with r tuned so mean degree equals
 the E8 patch's), weights = the same multiset of E8 weights randomly assigned to its links (matched weight distribution), 5 seeds, averaged. NULL: degree-preserving shuffle of the E8 weight multiset across the E8 links (NSH draws).
PRE-REGISTERED GATE (before run): GENUINE geometric modulation iff for BOTH orientations considered separately the best orientation satisfies
 (a) |H_eff(-1/2) - mean_null|/sd_null >= 3 at all three radii R=1.618,2.0,2.618, AND
 (b) R(-1/2) vs the degree-matched comparator moves monotonically with R toward and ends inside [0.78,0.89].
Otherwise: NULL for static E8 Laplacian suppression (no claim the Z^5 16.7% mechanism is present on E8).  The shuffle null controls generic bandwidth widening; it cannot test arrangement-independent
 effects beyond that.  Zero-field graph Laplacian of finite open patches only; no gravity/one-loop claim.  Usage: dir with cand.npy mask.npy roots8.npy.
"""
import numpy as np,os,json,time
from scipy.linalg import eigvalsh
phi=(1+5**.5)/2;M2=1e-4
R8=np.load("roots8.npy");cand=np.load("cand.npy");mask=np.load("mask.npy");P=cand[mask];key=lambda x:tuple(np.round(x,5))
rp=np.linalg.norm(R8[:,:4],axis=1);short=rp<np.median(rp)
assert short.sum()==120 and (~short).sum()==120
def zeta(lam,s):l=lam[lam>1e-10];return float(np.mean((l+M2)**(-s)))
def patch(R):
    Q=P[np.linalg.norm(P[:,:4],axis=1)<=R];ix={key(x):i for i,x in enumerate(Q)};I=[];J=[];C=[]
    for i,x in enumerate(Q):
        for r in range(len(R8)):
            j=ix.get(key(x+R8[r]))
            if j is not None and j>i:I.append(i);J.append(j);C.append(short[r])
    return Q[:,:4],np.array(I),np.array(J),np.array(C)
def lam(N,I,J,w):
    W=np.zeros((N,N));W[I,J]=w;W[J,I]=w;return np.linalg.eigvalsh(np.diag(W.sum(1))-W)
def rgg(N,meandeg,rng):
    X=rng.normal(size=(N,4));X/=np.linalg.norm(X,axis=1)[:,None];X*=rng.uniform(0,1,N)[:,None]**.25
    D=np.linalg.norm(X[:,None]-X[None],axis=2);iu=np.triu_indices(N,1);d=D[iu];k=int(meandeg*N/2);rr=np.partition(d,k)[k];sel=d<=rr
    return iu[0][sel],iu[1][sel]
rng=np.random.default_rng(11);res={};NSH={1.618:200,2.0:100,2.618:30}
for R in (1.618,2.0,2.618):
    t=time.time();X,I,J,C=patch(R);N=len(X);deg=2*len(I)/N;row={"N":N,"links":len(I),"mean_deg":deg,"n_short_links":int(C.sum())}
    lu=lam(N,I,J,np.ones(len(I)))
    comps=[rgg(N,deg,rng) for _ in range(5)]
    for orient in ("SHORTFAV","LONGFAV"):
        w=np.where(C if orient=="SHORTFAV" else ~C,phi**2,1.0);w/=w.mean();lf=lam(N,I,J,w);o={}
        for s in (-0.5,-1.0):
            H=zeta(lf,s)/zeta(lu,s)
            nul=[]
            for _ in range(NSH[R]):nul.append(zeta(lam(N,I,J,rng.permutation(w)),s)/zeta(lu,s))
            zc=[]
            for (a,b) in comps:
                wc=rng.permutation(np.resize(w,len(a)) if len(a)>=len(w) else rng.choice(w,len(a)));wc=wc/wc.mean();zc.append(zeta(lam(N,a,b,wc),s))
            Rr=zeta(lf,s)/np.mean(zc);Du=zeta(lu,s)/np.mean([zeta(lam(N,a,b,np.ones(len(a))),s) for a,b in comps])
            o[str(s)]=dict(H_eff=H,null_mean=float(np.mean(nul)),null_sd=float(np.std(nul,ddof=1)),z=float((H-np.mean(nul))/max(np.std(nul,ddof=1),1e-12)),R_vs_RGG=float(Rr),D_eff_vs_RGG=float(Du),fact_err=float(abs(Rr-H*Du)))
        row[orient]=o
    res[str(R)]=row;print("R",R,"N",N,"deg %.1f"%deg,{ori:{s:{k:round(v,4) for k,v in d.items()} for s,d in row[ori].items()} for ori in("SHORTFAV","LONGFAV")},"%.0fs"%(time.time()-t),flush=True)
ver={}
for orient in ("SHORTFAV","LONGFAV"):
    zs=[res[str(R)][orient]["-0.5"]["z"] for R in (1.618,2.0,2.618)];Rs=[res[str(R)][orient]["-0.5"]["R_vs_RGG"] for R in (1.618,2.0,2.618)]
    a=all(abs(z)>=3 for z in zs);mono=(Rs[0]>Rs[1]>Rs[2] and Rs[2]<=0.89 and Rs[2]>=0.78) or (Rs[0]<Rs[1]<Rs[2] and 0.78<=Rs[2]<=0.89)
    ver[orient]=dict(z=zs,R_vs_RGG=Rs,gate_a=bool(a),gate_b=bool(mono),genuine=bool(a and mono))
res["verdict"]=ver;res["overall"]="GENUINE GEOMETRIC MODULATION" if any(v["genuine"] for v in ver.values()) else "NULL";print(json.dumps(ver),res["overall"])
json.dump(res,open(os.environ.get("P4B_OUT","p4b_fib.json"),"w"),indent=1)
