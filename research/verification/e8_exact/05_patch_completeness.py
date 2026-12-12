"""e8_exact 05: independent completeness check of the stored E8 model-set patches (ledger target E8-X-WINDOW, follow-up to gate W4).
Scope: counting lattice points; no gauge field, continuum, OS-positivity or mass-gap statement.
Method (independent of the BFS that produced cand.npy): enumerate EVERY E8 lattice vector z = c E (c in Z^8, basis from icosian_basis.npy) with |z|^2 <= R_max^2 + 1 by an LLL-reduced Fincke-Pohst search,
 keep those with |x|^2 <= R_max^2 and y in W, where W = convex hull of the two vertex orbits found in 04 (rebuilt here from the exact rational lattice coordinates of one representative per orbit, acted on by 2I x 2I; planes from the hull, tolerance 1e-9),
 and compare with the stored set P8 = cand[mask] restricted to |x| <= R_max (keys = coordinates rounded to 5 decimals).
Pre-registered statement (before the run): (C1) the enumerated set equals the stored set exactly for R_max = 5.09 (zero points missing from either side), the number of E8 vectors enumerated equals the theta-series count
 240 * sum_{n <= floor(max norm / 2)} sigma_3(n) + 1 (the sanity check on the enumeration).  If points are missing from the stored set, they are listed by shell; no gate is relaxed.  Boundary convention: closed window (as in the builder).
Run in a directory with the five e8_inputs arrays.  Output e8x_patch_completeness.json.
"""
import sys,os,json,time,importlib.util,numpy as np
from scipy.spatial import ConvexHull
HERE=os.path.dirname(os.path.abspath(__file__))
s=importlib.util.spec_from_file_location("m02",os.path.join(HERE,"02_zero_modes_symmetry.py"));M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
U,Uc,qm,PHI=M.U,M.Uc,M.qm,M.PHI;PHIC=(1-5**.5)/2;RMAX=float(sys.argv[1]) if len(sys.argv)>1 else 5.09
t0=time.time();Bi=np.load("icosian_basis.npy");u0,v0,k0=np.load("xi.npy");xi=(u0+v0*PHI)/k0;xs=(u0+v0*PHIC)/k0
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E=np.hstack([np.array([emb(r,PHI) for r in Bi])*np.sqrt(xi),np.array([emb(r,PHIC) for r in Bi])*np.sqrt(xs)]);G=np.rint(E@E.T);assert np.allclose(E@E.T,G,atol=1e-7)
# window from exact vertex representatives (lattice coordinates from 04, e8x_window_exact.json)
W=json.load(open(os.path.join(HERE,"e8x_window_exact.json")))["W3"]["vertex_orbits"];from fractions import Fraction
reps=[np.array([float(Fraction(x)) for x in o["lattice_coords"]])@E for o in W]
one=[i for i in range(120) if abs(U[i]-np.array([1,0,0,0])).max()<1e-12][0];ia=M.order10(0);ib=[i for i in range(120) if abs(U[i][0]-0.5)<1e-9][0]
pts={}
def add(Z):
    for z in Z:pts.setdefault(tuple(np.round(z[4:],6)),z)
add(np.array(reps))
for _ in range(60):
    n=len(pts);Zs=np.array(list(pts.values()))
    for (a,b) in ((ia,one),(ib,one),(one,ia),(one,ib)):
        Y=Zs[:,4:];add(np.hstack([Zs[:,:4],np.hstack([qm(qm(Uc[a][None],Y),Uc[b][None])])]))
    if len(pts)==n:break
Vy=np.array(list(pts.values()))[:,4:];hull=ConvexHull(Vy);eq=hull.equations;nv=len(Vy)
import scipy.sparse as sps,scipy.sparse.csgraph as cg
from scipy.spatial import cKDTree
prs=cKDTree(eq).query_pairs(1e-6,output_type='ndarray');nc_,lab_=cg.connected_components(sps.coo_matrix((np.ones(len(prs)),(prs[:,0],prs[:,1])),shape=(len(eq),len(eq))),directed=False);eq=np.array([eq[lab_==c].mean(0) for c in range(nc_)])
# LLL
def lll(B,delta=0.99):
    B=B.copy();n=len(B)
    def gs(B):
        Bs=np.zeros_like(B);mu=np.zeros((n,n))
        for i in range(n):
            Bs[i]=B[i]
            for j in range(i):mu[i,j]=B[i]@Bs[j]/(Bs[j]@Bs[j]);Bs[i]-=mu[i,j]*Bs[j]
        return Bs,mu
    T=np.eye(n);k=1
    while k<n:
        Bs,mu=gs(B)
        for j in range(k-1,-1,-1):
            q=round(mu[k,j])
            if q:B[k]-=q*B[j];T[k]-=q*T[j];Bs,mu=gs(B)
        if Bs[k]@Bs[k]>=(delta-mu[k,k-1]**2)*(Bs[k-1]@Bs[k-1]):k+=1
        else:B[[k,k-1]]=B[[k-1,k]];T[[k,k-1]]=T[[k-1,k]];k=max(k-1,1)
    return B,np.rint(T)
Bred,T=lll(E);Gr=Bred@Bred.T;assert abs(abs(np.linalg.det(T))-1)<1e-9
Lc=np.linalg.cholesky(Gr);Rm=Lc.T   # Gr = R^T R, R upper triangular: |c Bred|^2 = |R c|^2
N2=RMAX**2+1.0+1e-6;n=8
# Fincke-Pohst, vectorised by levels: c has coordinates c_0..c_7; |R c|^2 = sum_i (R_ii c_i + sum_{j>i} R_ij c_j)^2
cur=np.zeros((1,0));partial=np.zeros(1)
for i in range(n-1,-1,-1):
    new=[];newp=[]
    shift=(cur@Rm[i,i+1:][::-1] if cur.shape[1] else np.zeros(1))   # cur columns are c_{n-1},...,c_{i+1}
    rad=np.sqrt(np.maximum(N2-partial,0))
    lo=np.ceil((-rad-shift)/Rm[i,i]-1e-9).astype(int);hi=np.floor((rad-shift)/Rm[i,i]+1e-9).astype(int)
    cnt=np.maximum(hi-lo+1,0);idx=np.repeat(np.arange(len(cur)),cnt);off=np.arange(cnt.sum())-np.repeat(np.cumsum(cnt)-cnt,cnt);ci=lo[idx]+off
    val=(Rm[i,i]*ci+shift[idx])**2;cur=np.hstack([cur[idx],ci[:,None]]);partial=partial[idx]+val;keep=partial<=N2;cur=cur[keep];partial=partial[keep]
Z=cur[:,::-1]@Bred;nvec=len(Z);nn=np.rint((Z**2).sum(1)).astype(int)
from sympy import divisor_sigma
mx=int(nn.max()//2);theta=1+240*sum(int(divisor_sigma(k,3)) for k in range(1,mx+1))
# with the cutoff on norm <= N2 the count is the theta count only if all norms up to floor(N2) are included
mxn=int(np.floor(N2));theta=1+240*sum(int(divisor_sigma(k,3)) for k in range(1,mxn//2+1));full=int((nn<=mxn).sum())
X=Z[:,:4];Y=Z[:,4:];inx=(X**2).sum(1)<=RMAX**2+1e-7;iny=np.concatenate([(Y[a:a+20000]@eq[:,:4].T+eq[:,4][None,:]<=1e-9).all(1) for a in range(0,len(Y),20000)]);sel=inx&iny;E8set={tuple(np.round(z,5)) for z in Z[sel]}
cand=np.load("cand.npy");mask=np.load("mask.npy");P8=cand[mask];st={tuple(np.round(z,5)) for z in P8[np.linalg.norm(P8[:,:4],axis=1)<=RMAX+1e-7]}
miss_stored=E8set-st;miss_enum=st-E8set
sh=lambda S:{str(k):int(v) for k,v in zip(*np.unique(np.round([sum(np.array(z[:4])**2) for z in S],4),return_counts=True))} if S else {}
out=dict(scope="counting lattice points of E8 against the stored model-set patch; no continuum/OS/mass-gap statement",R_max=RMAX,window_vertices=int(nv),window_planes=int(len(eq)),vectors_enumerated=int(nvec),theta_count_up_to_norm=dict(norm=mxn,theta=theta,enumerated_with_norm_le=full,agree=bool(theta==full)),
 enumerated_set_size=len(E8set),stored_set_size=len(st),missing_from_stored=len(miss_stored),missing_from_enumeration=len(miss_enum),missing_from_stored_by_x2=sh(miss_stored),missing_from_enumeration_by_x2=sh(miss_enum),equal=bool(not miss_stored and not miss_enum),seconds=round(time.time()-t0,1))
json.dump(out,open(os.path.join(HERE,"e8x_patch_completeness.json"),"w"),indent=1);print(json.dumps(out,indent=1))
