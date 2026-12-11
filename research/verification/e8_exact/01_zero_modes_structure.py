"""e8_exact 01: structure of the exact zero modes of the zero-field graph Dirac operator D0 on E8 cut-and-project patches (ledger target E8-X-ZEROMODES).
Scope: linear algebra of D0 = H_xy = (i/2) gamma.n_xy on finite patches only. No gauge field, continuum limit, OS positivity or mass-gap statement.
Pre-registered statements (written before the final run; gates are not relaxed post hoc):
 (S1) ALGEBRA (exact). H = (i/2) sum_mu gamma_mu (x) A_mu with A_mu real antisymmetric, (A_mu)_xy = n^mu_xy. For psi = f (x) chi (f real on sites, chi in C^4):
      H psi = 0  <=>  sum_y f_y n_xy = 0 for every site x  <=>  f in common kernel of {A_mu}. Hence dim ker H >= 4 * dim(common kernel).
 (S2) NUMERIC, radii R in {1.236, 2.0, phi^2, 3.236}: dim common kernel = 1; at R in {1.236, 2.0, phi^2} dim ker H (dense eigh, |E|<1e-9) = 4 = 4*1 (no non-product kernel vectors).
      Gate: residual |H (f (x) e_c)| < 1e-12.
 (S3) f is constant on classes (|x_par|^2,|y|^2) (rounded 6 d.p.), not globally constant. Gate: within-class spread < 1e-10.
 (S4) For random class-constant f, V_x = sum_y f_y n_xy is parallel to x_par for every site (max sin angle < 1e-9) at R <= 3.236.  Then the 4N equations reduce to
      (#classes - 1) scalar equations in #classes unknowns, so a nonzero solution exists. [Argument is conditional on S4 holding; the underlying symmetry
      group (H4-type orbit structure) is NOT constructed here.]
 (S5) NEGATIVE: at R = phi^3 (N=7561) S4 fails (classes with multiple orbits) and the smallest eigenvalue of sum_mu A_mu^T A_mu is > 1e-6, i.e. NO f (x) chi zero modes.
      Whether a non-product kernel exists at phi^3 is NOT tested (H dimension 30244; dense infeasible here).
AMENDMENT 11 Dec (after running 02_zero_modes_symmetry.py; no gate changed): S5 stays true as stated (no product zero modes at phi^3), but 02 finds dim ker D0 = 4 at phi^3, so the 4 modes there are NON-product.
Run: python 01_zero_modes_structure.py [--skip-phi3]   (phi^3 dense eigh ~50 s). Output: e8x_zero_modes.json.
"""
import sys,os,json,time,importlib.util,numpy as np,scipy.sparse as sps,scipy.linalg as sl
HERE=os.path.dirname(os.path.abspath(__file__));QD=os.path.join(HERE,"../qc_boundary_interior");sys.path.insert(0,QD)
s=importlib.util.spec_from_file_location("qc",os.path.join(QD,"00_qc_dW_ratio_test.py"));Q=importlib.util.module_from_spec(s);s.loader.exec_module(Q);L=Q.lib();PHI=Q.PHI
def build(R):
    pt=Q.e8_patch_y(L,R);X=pt["X"];N=len(X);I,J=pt["I"],pt["J"];D=X[J]-X[I];n=D/np.linalg.norm(D,axis=1)[:,None]
    A=[]
    for m in range(4):
        a=sps.coo_matrix((n[:,m],(I,J)),shape=(N,N)).tocsr();A.append(a-a.T)
    return pt,X,N,I,J,n,A
def classes(pt,N):
    X=pt["X"];key=np.round(np.c_[(X**2).sum(1)] ,6)
    y=pt.get("Y");
    k2=np.round((X**2).sum(1),6)
    if y is not None: k3=np.round((np.asarray(y)**2).sum(1),6);keys=list(zip(k2,k3))
    else: keys=list(k2)
    u={};cl=np.array([u.setdefault(k,len(u)) for k in keys]);return cl,len(u)
out={"scope":"linear algebra of D0 on finite E8 patches; no continuum/OS/mass-gap statement","radii":{}}
radii=[1.236,2.0,PHI**2,3.236]+([] if "--skip-phi3" in sys.argv else [PHI**3])
for R in radii:
    t0=time.time();pt,X,N,I,J,n,A=build(R);rec={"N":int(N)};big=R>4
    M=sum((a.T@a).toarray() for a in A)
    w=sl.eigh(M,eigvals_only=True,subset_by_index=[0,3]);rec["smallest_eig_sum_AtA"]=[float(v) for v in w]
    rec["common_kernel_dim"]=int((w<1e-9).sum())
    cl,nc=classes(pt,N);sizes=np.bincount(cl);rec["n_classes"]=int(nc);rec["class_sizes"]=[int(v) for v in sizes]
    if not big:
        ww,V=np.linalg.eigh(M);f=V[:,0];rec["f_class_spread_max"]=float(max(np.ptp(f[cl==c]) for c in range(nc)))
        rec["f_globally_constant"]=bool(np.ptp(f)<1e-9)
        Hs=L.sparse_H(pt)
        if N<=1000:
            E=np.linalg.eigvalsh(Hs.toarray());rec["dimker_H_dense"]=int((np.abs(E)<1e-9).sum());rec["min_nonzero_absE"]=float(np.sort(np.abs(E))[rec["dimker_H_dense"]])
            rec["spectrum_symmetric"]=bool(np.allclose(np.sort(E),np.sort(-E),atol=1e-9))
        res=0.0
        for c in range(4):
            e=np.zeros(4,complex);e[c]=1;psi=np.kron(f.astype(complex)[:,None],e[None,:]).reshape(-1)
            # ordering check: Hs acts on (site,spinor) flattened site-major
            res=max(res,float(np.linalg.norm(Hs@psi)))
        rec["resid_H_f_chi"]=res
    # S4 parallelism for random class-constant f
    rng=np.random.default_rng(0);fr=rng.standard_normal(nc)[cl];V=np.zeros((N,4))
    for m in range(4):V[:,m]=A[m]@fr
    V=-V   # sum_y f_y n_xy = (A f)_x up to sign convention
    xp=X/np.maximum(np.linalg.norm(X,axis=1),1e-300)[:,None];nv=np.linalg.norm(V,axis=1)
    ang=np.linalg.norm(V-(V*xp).sum(1)[:,None]*xp,axis=1)/np.maximum(nv,1e-300);ang[np.linalg.norm(X,axis=1)<1e-12]=0
    rec["parallel_max_sin_angle"]=float(ang.max());rec["parallel_holds"]=bool(ang.max()<1e-9)
    rec["seconds"]=round(time.time()-t0,1);out["radii"][f"{R:.3f}"]=rec;print(f"R={R:.3f}",json.dumps(rec),flush=True)
json.dump(out,open(os.path.join(HERE,"e8x_zero_modes.json"),"w"),indent=1)
