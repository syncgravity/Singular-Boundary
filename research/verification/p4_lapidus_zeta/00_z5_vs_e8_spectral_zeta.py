"""P4 script 00 -- spectral-zeta benchmark: reproduce the Paper 2/3 coupled-Z^5 ratio R(s)=zeta_QC/zeta_Per, then ask the same question on E8->H4 patches.
Reference code (user's own, unchanged): ref_paper3_coupled_compute.py (tiling, coupled Z^5 Laplacian with Fibonacci hopping tA/tB=phi^2, open triangular comparator with
 hopping t_avg and matched N, zeta(s)=mean (lam+m2)^(-s) over lam>1e-10, m2=1e-4).  Reference values: ref_paper3_coupled_summary.json.
PART A (reproduction gate, pre-registered): N_grid in {7,10,12}; R(-1/2) and R(-1) must match the stored values to |diff|<=0.002; also verify the exact factorisation
 R = H_eff*D_eff with zeta_uni (uniform hopping t_avg on the same Z^5 graph) to 1e-10.  If the gate fails, Part B is NOT run.
PART B (E8 question, pre-registered): E8 open patches R in {1.618,2.0,2.618} (N=121,241,961), uniform weights, Neumann diagonal (D=row sum), versus a matched-N open Z^4 ball (nearest-
 neighbour links, same weight) -- the same construction as Part A's periodic comparator in spirit, NOT identical (4D, no triangular lattice).  Operators: scalar Laplacian L=D-W and
 the squared graph Dirac D0^2 (eigenvalues E^2>1e-10).  Report raw ratio R_E8(s)=zeta_E8/zeta_Z4 and MEAN-NORMALISED ratio (each spectrum divided by its mean eigenvalue, removing
 the coordination/overall-scale factor).  Claim 'same suppression mechanism as Z^5' only if the mean-normalised Laplacian ratio at s=-1/2 lies in [0.78,0.89] at all three radii; otherwise
 record the numbers without any Z^5 equivalence claim.  Hopping on E8 is uniform (no Fibonacci weights), so B(s)/O(s) factors of the paper are not tested.
Scope: zero-field spectra of finite open patches; no gravity/one-loop physical claim (Laplacian-vs-Laplace-Beltrami identification is open per Paper 1 section 13).
Usage: dir with cand.npy mask.npy roots8.npy:  python3 00_z5_vs_e8_spectral_zeta.py
"""
import importlib.util,numpy as np,os,json,time,itertools
HERE=os.path.dirname(os.path.abspath(__file__))
def load(path,name):
    sp=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod);return mod
ref=load(os.path.join(HERE,"ref_paper3_coupled_compute.py"),"ref");refv=json.load(open(os.path.join(HERE,"ref_paper3_coupled_summary.json")))
p1=load(os.path.join(HERE,"../p1_chiral/01_dirac_e8_counter_rotating.py"),"p1")
from scipy.linalg import eigvalsh
M2=1e-4
def zeta(lam,s,m2=M2):
    l=lam[lam>1e-10];return float(np.mean((l+m2)**(-s)))
res={"A":{},"B":{}};ok=True
tA=1.0;tB=tA/ref.PHI**2;tavg=(tA+tB)/2
for ng in (7,10,12):
    t=time.time();til=ref.build_penrose_tiling(ng);inte=ref.select_interior_vertices(til)
    Lc,N,ne,na,nb=ref.build_coupled_z5_laplacian(til,inte,tA,tB);lq=np.sort(eigvalsh(Lc));Lp,Np=ref.build_periodic_laplacian(N,tavg);lp=np.sort(eigvalsh(Lp))
    # uniform-hopping Laplacian on the same graph
    Lu,_,_,_,_=ref.build_coupled_z5_laplacian(til,inte,tavg,tavg);lu=np.sort(eigvalsh(Lu))
    out={}
    for s in (-0.5,-1.0):
        r=zeta(lq,s)/zeta(lp,s);ref_r=refv["oneloop_ratio_s_half" if s==-0.5 else "oneloop_ratio_s_one"][str(ng)]
        H=zeta(lq,s)/zeta(lu,s);D=zeta(lu,s)/zeta(lp,s);out[str(s)]=dict(R=r,ref=ref_r,diff=r-ref_r,H_eff=H,D_eff=D,fact_err=abs(r-H*D));ok&=abs(r-ref_r)<=0.002 and abs(r-H*D)<=1e-10
    res["A"][str(ng)]=dict(N=N,Nper=Np,edges=ne,**out);print("A N_grid",ng,"N",N,{k:{a:round(b,5) for a,b in v.items()} for k,v in out.items()},"%.0fs"%(time.time()-t),flush=True)
res["gateA"]=bool(ok);print("GATE A","PASSED" if ok else "FAILED",flush=True)
if ok:
    cand=np.load("cand.npy");mask=np.load("mask.npy");R8=np.load("roots8.npy");P=cand[mask];key=lambda x:tuple(np.round(x,5))
    def e8(R):
        Q=P[np.linalg.norm(P[:,:4],axis=1)<=R];ix={key(x):i for i,x in enumerate(Q)};I=[];J=[]
        for i,x in enumerate(Q):
            for r in R8:
                j=ix.get(key(x+r))
                if j is not None and j>i:I.append(i);J.append(j)
        return Q[:,:4],np.array(I),np.array(J)
    def lapl(N,I,J):
        W=np.zeros((N,N));W[I,J]=1;W[J,I]=1;return np.diag(W.sum(1))-W
    def spectra(X,I,J):
        lam=np.sort(eigvalsh(lapl(len(X),I,J)));E=np.linalg.eigvalsh(p1.build_dirac(X,I,J,np.zeros(len(I))));return lam,np.sort(E**2),float(2*len(I)/len(X))
    mn=lambda l:l/np.mean(l)
    for R in (1.618,2.0,2.618):
        t=time.time();X,I,J=e8(R);N=len(X);Z,ZI,ZJ=p1.z4_patch(N,half_span=7);lE,dE,degE=spectra(X,I,J);lZ,dZ,degZ=spectra(Z,ZI,ZJ)
        row=dict(N=N,deg_E8=degE,deg_Z4=degZ)
        for name,(a,b) in {"Lap":(lE,lZ),"Dirac2":(dE,dZ)}.items():
            for s in (-0.5,-1.0):row[f"{name}_raw_s{s}"]=zeta(a,s)/zeta(b,s);row[f"{name}_norm_s{s}"]=zeta(mn(a),s)/zeta(mn(b),s)
        res["B"][str(R)]=row;print("B R",R,{k:(round(v,4) if isinstance(v,float) else v) for k,v in row.items()},"%.0fs"%(time.time()-t),flush=True)
    vals=[res["B"][str(R)]["Lap_norm_s-0.5"] for R in (1.618,2.0,2.618)];res["verdictB"]="SAME-MECHANISM-CANDIDATE" if all(0.78<=v<=0.89 for v in vals) else "NO Z5 EQUIVALENCE CLAIM";print(res["verdictB"],np.round(vals,4))
json.dump(res,open(os.environ.get("P4_OUT","p4_zeta.json"),"w"),indent=1)
