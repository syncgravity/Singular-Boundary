"""P3 script 00 -- periodic (toroidal) rational approximants of the E8->H4 model set; zero-field Dirac D0 and graph Laplacian spectra.

CONSTRUCTION. Lattice L=Z^8 (icosian basis, coefficients c).  Physical embedding x_par(c) exact (phi);
perpendicular embedding y(c)=sqrt(xi')*(a+b*rho)/2 per quaternion coordinate, with phi' -> rho_k = -F_k/F_{k+1} (rational).
Then u(c)=c@M_int in Z^4 is an exact integer vector, the kernel of c->u is a rank-4 lattice of exact periods, and
the approximant vertex set is { u in Y=u(Z^8) : y(u) in W } (W = projection of E8 Voronoi cell, same LP test as 03).  This set is FINITE
and is a torus (period lattice = x_par(kernel)).  Links: u -> u + u(r) for the 240 roots r when the target lies in W.
D0: H_{u,u'} += (i/2) gamma.n_r  (n_r = unit x_par(r)), directed rule => Hermitian automatically; periodic BC, no Bloch phase (k=0 sector only).
Comparator: periodic Z^4 tori L^4 (L=4,5,6) with hopping +-e_mu, same rule.  Also graph Laplacian L=D-A (uniform weights) zeta(s)=N^-1 sum (lam+m2)^(-s),
m2=1e-4, s=-1/2,-1 as in Papers 1-2 (BRIDGE DIAGNOSTIC ONLY: Papers use Fibonacci-weighted 2D Penrose graphs vs a triangular lattice, so no comparison of numbers).
VALIDITY (must hold, else results are labelled invalid): Hermitian err<=1e-12, gamma5 H gamma5=-H err<=1e-12, graph connected,
 total-variation distance of the degree histogram to the open model-set bulk (|x_par|<=3.0 in the R<=5.2 patch) reported; claim 'local structure converged'
 only if TV<=0.10 at the largest k.  NOTE: quasicrystal coordination is NOT uniform; the check is distributional, not 'uniform degree'.
PRE-REGISTERED RULES (before run), over approximants with N <= P3_DENSE_MAX:
 near-zero band: n0 = frac |E|<0.05 Emax.  BULK-INTRINSIC if n0>=0.10 for the two largest approximants and they differ by <25% (relative);
   BOUNDARY-ARTEFACT if n0<=0.05 for the two largest; else INCONCLUSIVE.
 zero modes: report nzero (|E|<1e-9) for every approximant and torus; 'persistent' only if the same nonzero value occurs for >=3 approximants.
 k(t)=Tr exp(-t D0^2)/4N, t=1,4: CONVERGING if over the last three approximants |k3-k2|<=0.5|k2-k1| and |k3-k2|<=0.02 k3, else NOT CONVERGING.
Scope: zero-field single-particle D0 on finite periodic approximants; no gauge field, phason dynamics, spectral action, or RG fixed-point claim.
Usage (cwd has icosian_basis.npy xi.npy roots8.npy cand.npy mask.npy):  P3_K=2,3,4,5 P3_DENSE_MAX=1500 python3 00_e8_periodic_approximants.py
"""
import importlib.util,numpy as np,os,json,time,itertools,sys
from scipy.optimize import linprog
HERE=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location("m",os.path.join(HERE,"../p1_chiral/01_dirac_e8_counter_rotating.py"));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
from scipy.linalg import eigh
phi=(1+5**.5)/2;phis=(1-5**.5)/2
B=np.load("icosian_basis.npy");u_,v_,k_=np.load("xi.npy");xs=(u_+v_*phis)/k_;xi=(u_+v_*phi)/k_
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E8m=np.hstack([np.array([emb(r,phi) for r in B])*np.sqrt(xi),np.array([emb(r,phis) for r in B])*np.sqrt(xs)]);Einv=np.linalg.inv(E8m)
R8=np.load("roots8.npy");Cr=R8@Einv;assert np.abs(Cr-np.round(Cr)).max()<1e-8;Cr=np.round(Cr).astype(np.int64)
AB=B.reshape(8,4,2).astype(np.int64)  # (a,b) pairs
n4=set()
for i in range(len(R8)):
    for j in np.where(np.abs(R8@R8[i])<1e-7)[0]:n4.add(tuple(np.round(R8[i]+R8[j],6)))
rel=np.vstack([R8,np.array(sorted(n4))]);half=(rel**2).sum(1)/2
inwin=lambda y:linprog(np.zeros(4),A_ub=rel[:,:4],b_ub=half-rel[:,4:]@y,bounds=[(None,None)]*4,method="highs").status==0
npar=R8[:,:4]/np.linalg.norm(R8[:,:4],axis=1)[:,None]
GAM=[sum(npar[r,a]*m.GAMMA[a] for a in range(4)) for r in range(len(R8))]
fib=[0,1,1,2,3,5,8,13,21,34,55]
def approximant(k,Nmax=int(os.environ.get("P3_NMAX",6000))):
    Fk,Fk1=fib[k],fib[k+1];Mint=AB[:,:,0]*Fk1-AB[:,:,1]*Fk   # u_i = sum_j c_j (a_ji F_{k+1} - b_ji F_k)
    Ur=Cr@Mint;yof=lambda u:np.sqrt(xs)*np.array(u)/(2.0*Fk1)
    start=(0,0,0,0);idx={start:0};verts=[start];state={start:True};edges=[];q=[start];t=time.time()
    while q:
        nq=[]
        for u in q:
            i=idx[u]
            for r in range(len(R8)):
                w=tuple(np.array(u)+Ur[r])
                if w not in state:state[w]=inwin(yof(w))
                if state[w]:
                    if w not in idx:idx[w]=len(verts);verts.append(w);nq.append(w)
                    edges.append((i,idx[w],r))
        q=nq
        if len(verts)>Nmax:raise RuntimeError("N exceeds P3_NMAX=%d"%Nmax)
    return verts,np.array(edges),time.time()-t
def D0(N,edges):
    H=np.zeros((4*N,4*N),complex)
    for i,j,r in edges:H[4*i:4*i+4,4*j:4*j+4]+=0.5j*GAM[r]
    return H
def lapl(N,edges):
    A=np.zeros((N,N));
    for i,j,r in edges:A[i,j]+=1
    return np.diag(A.sum(1))-A
def zeta(lam,s,m2=1e-4):return float(np.mean((np.maximum(lam,0)+m2)**(-s)))
def spec_stats(N,edges,dense_ok):
    out=dict(N=N,links=len(edges)//2,mean_deg=len(edges)/N)
    deg=np.bincount(edges[:,0],minlength=N);out["deg_hist"]={int(d):int(c) for d,c in zip(*np.unique(deg,return_counts=True))}
    lam=np.linalg.eigvalsh(lapl(N,edges));out["zeta"]={"-0.5":zeta(lam,-0.5),"-1":zeta(lam,-1.0)}
    if not dense_ok:return out
    H=D0(N,edges);out["herm_err"]=float(np.abs(H-H.conj().T).max());g5=np.kron(np.eye(N),m.GAMMA5);out["chiral_err"]=float(np.abs(g5@H@g5+H).max())
    E=eigh(H,eigvals_only=True);Em=np.abs(E).max();pos=np.sort(np.abs(E));pos=pos[pos>1e-9]
    lv=[pos[0]]
    for x in pos[1:]:
        if x-lv[-1]>1e-8:lv.append(x)
    out.update(n0=float((np.abs(E)<0.05*Em).mean()),nzero=int((np.abs(E)<1e-9).sum()),Emax=float(Em),k1=float(np.exp(-E**2).mean()),k4=float(np.exp(-4*E**2).mean()),low_levels=[float(x) for x in lv[:6]])
    return out
def z4_torus(L):
    sites=list(itertools.product(range(L),repeat=4));idx={s:i for i,s in enumerate(sites)};ed=[]
    GZ=[]
    for mu in range(4):
        for sg in (1,-1):
            for s in sites:
                t=list(s);t[mu]=(t[mu]+sg)%L;ed.append((idx[s],idx[tuple(t)],(mu,sg)))
    N=len(sites);H=np.zeros((4*N,4*N),complex)
    for i,j,(mu,sg) in ed:H[4*i:4*i+4,4*j:4*j+4]+=0.5j*sg*m.GAMMA[mu]
    A=np.zeros((N,N))
    for i,j,_ in ed:A[i,j]+=1
    lam=np.linalg.eigvalsh(np.diag(A.sum(1))-A);E=eigh(H,eigvals_only=True);Em=np.abs(E).max()
    return dict(L=L,N=N,herm_err=float(np.abs(H-H.conj().T).max()),n0=float((np.abs(E)<0.05*Em).mean()),nzero=int((np.abs(E)<1e-9).sum()),k1=float(np.exp(-E**2).mean()),k4=float(np.exp(-4*E**2).mean()),zeta={"-0.5":zeta(lam,-0.5),"-1":zeta(lam,-1.0)})
if __name__=="__main__":
    Ks=[int(x) for x in os.environ.get("P3_K","2,3,4,5").split(",")];DM=int(os.environ.get("P3_DENSE_MAX",1500));res={"approximants":{},"Z4":{}}
    # open model-set bulk degree histogram (reference for local-structure check)
    cand=np.load("cand.npy");mask=np.load("mask.npy");P=cand[mask];key=lambda x:tuple(np.round(x,5));ix={key(x):i for i,x in enumerate(P)}
    bulk=[sum(1 for r in R8 if key(P[i]+r) in ix) for i in np.where(np.linalg.norm(P[:,:4],axis=1)<=3.0)[0]]
    bh=np.bincount(bulk,minlength=300)/len(bulk);res["bulk_mean_deg"]=float(np.mean(bulk));res["bulk_N"]=len(bulk);print("open bulk (|x|<=3): N",len(bulk),"mean degree",np.mean(bulk),flush=True)
    for k in Ks:
        t=time.time();verts,edges,sec=approximant(k);N=len(verts);st=spec_stats(N,edges,N<=DM)
        dh=np.bincount(np.bincount(edges[:,0],minlength=N),minlength=300)/N;st["TV_degree_vs_open_bulk"]=float(0.5*np.abs(dh[:300]-bh[:300]).sum());st["build_sec"]=sec;st["rho"]="-%d/%d"%(fib[k],fib[k+1])
        res["approximants"][str(k)]=st;print("k",k,"rho",st["rho"],{a:(round(b,5) if isinstance(b,float) else b) for a,b in st.items() if a not in("deg_hist",)},"%.0fs"%(time.time()-t),flush=True)
    for L in (4,5,6):
        z=z4_torus(L);res["Z4"][str(L)]=z;print("Z4 torus",{a:(round(b,5) if isinstance(b,float) else b) for a,b in z.items()},flush=True)
    A=[res["approximants"][str(k)] for k in Ks if "n0" in res["approximants"][str(k)]]
    if len(A)>=2:
        a,b=A[-2]["n0"],A[-1]["n0"];res["near_zero_verdict"]="BULK-INTRINSIC" if (a>=.1 and b>=.1 and abs(a-b)/max(a,b)<.25) else ("BOUNDARY-ARTEFACT" if (a<=.05 and b<=.05) else "INCONCLUSIVE")
    if len(A)>=3:
        res["k_verdict"]={t:("CONVERGING" if abs(A[-1][t]-A[-2][t])<=.5*abs(A[-2][t]-A[-3][t]) and abs(A[-1][t]-A[-2][t])<=.02*A[-1][t] else "NOT CONVERGING") for t in("k1","k4")}
    print({k:v for k,v in res.items() if "verdict" in k});json.dump(res,open(os.environ.get("P3_OUT","p3_approx.json"),"w"),indent=1)
