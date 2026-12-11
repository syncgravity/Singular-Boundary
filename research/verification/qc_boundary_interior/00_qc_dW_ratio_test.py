"""qc_boundary_interior 00: Non-Continuum (Quasicrystalline) Test — boundary dW versus interior W0 spectral ratio across M2 = M1^2 inflation generations.
PRE-REGISTRATION. Written 2026-12-10 BEFORE any spectrum or sweep on the registered ladder; AMENDED 2026-12-10 (A1, see AMENDMENTS) after the first G1 run. This docstring is locked: `python3 00_qc_dW_ratio_test.py lock`
prints its SHA-256; `run`/`job` refuse to execute unless called with --docstring-sha equal to that value, so the approved text cannot change silently.
Any change after approval is an AMENDMENT recorded in the section AMENDMENTS at the end of this docstring, with the reason, never a silent edit.

SCOPE GUARDRAIL (copied into the results note and every JSON): zero-field single-particle spectral test on finite open patches of the E8 to H4 model set
(acceptance window W in perpendicular space, boundary dW, interior W0, perpendicular coordinate x_perp). It does NOT establish continuum Yang-Mills existence, rotational or
translational restoration, OS positivity, SC-1 refinement or a mass gap. "Holographic" is interpretive framing only; no holographic claim is tested. Three-point ladders are
weak evidence and the verdicts are not extrapolations.

QUESTION. Does the heat-kernel weight per site on the sites closest to the window boundary (dW sector) differ from that of the deepest-interior sites (W0 sector) by a
ratio that is (a) not 1, (b) stable under phi-inflation steps (M1) and the phi^2 step (M2), (c) not reproduced by a degree-preserving randomisation of the same data,
and (d) not reproduced by a Z^4 graph of equal size with a radial outer/inner split?

PATCHES AND EXACT phi-POWER CUTS. E8 patch(R) = model-set sites with |x_par| <= R + 1e-7 (inputs: research/verification/e8_inputs, five .npy arrays, SHA-256 in SHA256SUMS.txt),
links = the 240 E8 roots joining two sites. Exact radii (never rounded decimals): series A = {phi, phi^2, phi^3} = {1.618.., 2.618.., 4.236..};
series B = {2/phi, 2, 2 phi} = {1.236.., 2, 3.236..}. Known counts from rg_inflation_m2 (to be re-measured and written to the JSON as N, links, mean degree):
A: N = 121, 961, 7561; B: N = 121, 241, 1681 (2/phi and phi give the same graph, N = 121; that point is shared by both series and computed once).
M1 steps: consecutive radii in a series (factor phi). M2 pairs (phi^2 step, M2 = M1^2): A: phi -> phi^3, B: 2/phi -> 2 phi, reported as two-point comparisons.

WINDOW DEPTH AND SECTORS. Depth of site i: d_i = min_k ( h_k - u_k . y_i ), the support-function proxy of the window W (projection of the E8 Voronoi cell onto perpendicular
space) with K = 1500 directions from research/verification/p5_dynamical_phason/00_phason_coupled_pilot.py `support(1500)` (rng seed 5, deterministic). (A1) PRIMARY sectors use the depth RESIDUAL after removing vertex degree: with deg_i the patch degree, fit d_i = a + b deg_i by ordinary least squares over all sites of the patch
(np.linalg.lstsq) and set r_i = d_i - (a + b deg_i); r is exactly uncorrelated with degree. Sites are ranked by r_i ascending with deterministic
tie-breaks: np.lexsort on (round(r, 9), then y coordinates, then x coordinates). Sector dW_res = lowest ceil(0.30 N) sites by r; sector W0_res = highest ceil(0.30 N); the middle 40% is unused.
The raw-depth sectors of the original text (rank of round(d, 9), same tie-breaks) are still built and their ratio R_raw is REPORTED (never used in a verdict), so the degree confound
and the degree inversion between radii stay visible.
Gate G3: proxy depth >= -1e-9 for every site (else INDETERMINATE for that radius, proxy outside W). Gate G4: N_dW_res and N_W0_res >= 30 (else INDETERMINATE for that radius).
Reported per radius (for the residual sectors AND the raw-depth sectors): N, N_dW, N_W0, mean degrees of each sector and of the patch, total-variation distance between the two sectors' degree histograms, depth thresholds at the sector edges,
the regression coefficients (a, b) and corr(d, deg).
(Sector definition by rank, not by a fixed depth threshold, so that sector sizes are comparable across radii; the depth thresholds are reported, not used.)

OBSERVABLE (locked). Dirac D0 on the patch as in p2/rg_inflation_m2 (H_xy = (i/2) gamma . n_hat, 4 components per site). Heat time t = 4 t_tilde / dbar with dbar the patch mean degree
(the same t for both sectors), t_tilde in {0.25, 1, 4}. Per-site heat diagonal h_i(t_tilde) = sum over the 4 components of [exp(-t D0^2)]_{ic,ic}.
Sector value k_S = sum_{i in S} h_i / (4 N_S). PRIMARY RATIO R(t_tilde) = k_dW_res / k_W0_res (report-only: R_raw from the raw-depth sectors, R_rad from radial sectors). Verdicts are per t_tilde with no pooling across t_tilde or series.
Report-only secondary (dense radii only, never in a verdict): sector weight of states with |E| <= 0.1 Emax per site, ratio dW/W0; sector weight of the 4 exact zero modes, ratio dW/W0.

SOLVERS AND GATES. N <= 961: dense eigh (exact, SE = 0). R = 3.236 and 4.236: KPM, Jackson kernel, NM = 400, plain Chebyshev recursion on Rademacher probes,
F = sum_k c_k T_k with c_k = a_k g_k per t_tilde; h_i estimated by the probe average of v_i* (F v)_i; per-probe sector sums give a bootstrap standard error (400 resamples) of R.
NV = max(200, ceil((1.58/0.0015)^2 / (4 N_S,min))).
G1 (KPM validation, fixed before the run): at R = 2.0 and R = phi^2, KPM with NV = 1600 versus dense must agree to <= 0.2% relative error in k_dW and k_W0 at each t_tilde;
a t_tilde that fails is dropped (INDETERMINATE) at the KPM radii, as in rg_inflation_m2.
G2: production SE(R)/R <= 0.3% at KPM radii, else INDETERMINATE for that point. G5: 7200 s wall-clock per job, else INDETERMINATE for that radius; no interrupted result is used.

CONTROL (A1; replaces the exact-degree shuffle). PRIMARY control = size-matched random partition: from the same h_i, M = 500 times draw uniformly at random two disjoint sets of ceil(0.30 N) sites each from the whole patch
and form the ratio of their mean h; R_ctrl = mean and sd_ctrl over the draws (rng seed fixed per radius and t_tilde). It tests whether R_res differs from what two same-size site sets of this patch give by chance, including
patch-wide heterogeneity. REPORT-ONLY diagnostic control = residual permutation: permute the residual values r_i uniformly within each exact-degree stratum, re-rank, re-form the sectors, and take the ratio (M = 500); this keeps each
degree stratum's residual distribution and degree content while breaking the link between residual and site. The superseded exact-degree label shuffle is also reported (report-only) so that its degeneracy stays on record
(first G1 run: sd = 0, TV = 1.0 at R = 2.0). A required check at the G1 radii: sd_ctrl > 0 for the primary control (it is by construction for M = 500 distinct draws; reported, not a verdict input).
Limit: the random partition does not remove the degree composition of the sectors by itself; that is handled by the residual definition, and the degree diagnostics of the sectors are reported so a residual imbalance is visible.

Z^4 COMPARATORS (size-matched, no perpendicular depth exists). C1: nearest-neighbour hypercubic graph, degree 8, 164-284 exact zero modes at the small radii (known); C2: |r|^2 <= 2 neighbours, degree 32.
Patch = integer-radius ball with N closest to the E8 N (z4_match), sectors by radial rank: outer 30% versus inner 30% (lexsort on rounded |x|^2 then coordinates), R_Z4 = k_outer / k_inner.
Report-only like-for-like: the E8 patch with the same radial sectors, R_E8,rad. The E8 depth ratio is compared with R_Z4 for each comparator.

CRITERIA (locked; "series" = A or B; "point" = one radius):
 NONTRIVIAL: |R - 1| >= 0.05 at all three points and the same sign of (R - 1).
 STABLE: every M1 step |R_next - R| / R <= 0.05 and the M2 pair |R_third - R_first| / R_first <= 0.05.
 CONTROL BROKEN: |R_res - R_ctrl| >= max(3 sd_ctrl, 0.03) at every point (R_ctrl from the primary random-partition control).
 DISTINCT FROM Z^4: |R_res - R_Z4| / R_res >= 0.05 at every point for both comparators.
VERDICT per t_tilde:
 Any failed or missing gate at any of the six points -> INDETERMINATE (reasons listed).
 Else QUASICRYSTALLINE SUPPORTED iff NONTRIVIAL, STABLE, CONTROL BROKEN and DISTINCT FROM Z^4 hold in BOTH series.
 Else REFUTED-BOUNDED iff, in either series, the control reproduces R (CONTROL BROKEN fails) at >= 2 of 3 points, or any M1 step exceeds 15%.
 Else INDETERMINATE (the unmet criteria are listed).
Labels: "Quasicrystalline Supported", "Refuted-Bounded", "Indeterminate". No threshold (0.05, 0.15, 0.03, 0.2%, 0.3%, 30% sectors, K = 1500, NM = 400, M = 500) may be changed after the first run.

NO POST-HOC RELAXATION. Failing gates are reported as failures. A re-validation (for example NM = 800 at t_tilde = 4) is allowed only as a recorded amendment approved before it is run.

TESTING BEFORE APPROVAL. Only `selftest` (synthetic data and a tiny Z^4 patch; no E8 spectrum, no registered radius) may be run before this docstring is approved.

USAGE. Directory containing icosian_basis.npy xi.npy roots8.npy cand.npy mask.npy (see e8_inputs/README.md):
  python3 00_qc_dW_ratio_test.py selftest | lock
  python3 00_qc_dW_ratio_test.py validate --docstring-sha <sha>            # G1: R=2.0, phi^2 dense vs KPM
  python3 00_qc_dW_ratio_test.py job E8|C1|C2 <R> --docstring-sha <sha>    # one radius (Z4 uses the E8 N at that R)
  python3 00_qc_dW_ratio_test.py verdict --docstring-sha <sha>             # reads the job JSONs, applies the criteria

AMENDMENTS
A1 (2026-12-10, user-directed, before any radius other than 2.0 and phi^2 was run). Original docstring SHA-256 1364d1eb425f056ea5ee2bdc6f95615afb5b2155472b5c682ccb3e379515fa07. In the first G1 run (record/qc-boundary-interior-spec 0c1ab09) the exact-degree
shuffle was degenerate (sectors share no degree value at R = 2.0, TV 1.0; at phi^2 TV 0.834; control = R, sd 0) and mean sector degree inverted between the two radii (46.0 / 26.3 then 29.0 / 57.1). A1 changes: (i) primary sectors by depth residual after OLS removal of degree;
(ii) raw-depth R reported; (iii) control replaced by size-matched random partition, with residual permutation and the old shuffle as report-only. G1-G5, the 30% size, t_tilde values, solvers, NM, NV, M, the verdict thresholds (0.05, 0.15, 0.03), the Z4 comparators and the scope guardrail are UNCHANGED.
Disclosure: A1 was written after seeing the old-control results at R = 2.0 and phi^2, which are therefore SUPERSEDED (kept in the repository as evidence of the first run) and are re-run under the new hash; the amendment was fixed before any other radius was run.
Pending after A1: re-run G1 at R = 2.0 and phi^2 under the new hash, then user sign-off, then the remaining radii (R = 2/phi = 1.236, phi = 1.618, 3.236, 4.236).
"""
import os,sys,json,time,math,hashlib,itertools,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
PHI=(1+5**.5)/2
GUARD="Zero-field single-particle spectral test on finite open E8-model-set patches. Does NOT establish continuum Yang-Mills existence, rotational/translational restoration, OS positivity, SC-1 refinement or a mass gap."
TT=(0.25,1.0,4.0);FRAC=0.30;NSH=500;NM=400;BOOT=400
SER={'A':[PHI,PHI**2,PHI**3],'B':[2/PHI,2.0,2*PHI]}
def doc_sha():return hashlib.sha256((__doc__ or "").strip().encode()).hexdigest()
def need_lock(a):
    if "--docstring-sha" not in a or a[a.index("--docstring-sha")+1]!=doc_sha():sys.exit("refused: docstring not approved (run `lock`, pass its SHA-256 via --docstring-sha)")
def _imp(rel,name):
    s=importlib.util.spec_from_file_location(name,os.path.join(HERE,rel));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def lib():return _imp("../rg_inflation_m2/01_rg_lib.py","rglib")
# ---------- pure helpers (unit-tested) ----------
def sector_labels(order_keys,N,frac=FRAC):
    """order_keys: tuple of 1-D arrays, LAST is primary (np.lexsort convention). Returns labels 0=low sector, 1=middle, 2=high sector and the rank order."""
    order=np.lexsort(order_keys);m=int(math.ceil(frac*N));lab=np.ones(N,int);lab[order[:m]]=0;lab[order[N-m:]]=2;return lab,order
def depth_keys(X,Y,d):return (X[:,3],X[:,2],X[:,1],X[:,0],Y[:,3],Y[:,2],Y[:,1],Y[:,0],np.round(d,9))
def radial_keys(X):return (X[:,3],X[:,2],X[:,1],X[:,0],np.round((X**2).sum(1),9))
def degrees(N,I,J):return np.bincount(np.r_[I,J],minlength=N)
def tv_hist(da,db):
    k=np.arange(0,max(da.max(),db.max())+2);pa=np.bincount(da,minlength=len(k))/len(da);pb=np.bincount(db,minlength=len(k))/len(db);return float(0.5*np.abs(pa-pb).sum())
def residual_depth(d,deg):
    A=np.c_[np.ones(len(d)),deg.astype(float)];c=np.linalg.lstsq(A,d,rcond=None)[0];return d-A@c,c
def random_partition_control(h,nS,M=NSH,seed=0):
    rng=np.random.default_rng(seed);N=len(h);out=np.empty(M)
    for m in range(M):
        p=rng.permutation(N);out[m]=h[p[:nS]].mean()/h[p[nS:2*nS]].mean()
    return float(out.mean()),float(out.std(ddof=1))
def residual_permutation_control(r,h,deg,N,M=NSH,seed=0,X=None,Y=None):
    rng=np.random.default_rng(seed);out=np.empty(M);strata=[np.where(deg==g)[0] for g in np.unique(deg)]
    for m in range(M):
        rr=r.copy()
        for ix in strata:rr[ix]=rng.permutation(r[ix])
        lab,_=sector_labels((np.arange(N),np.round(rr,9)),N);out[m]=ratio(h,lab)
    return float(out.mean()),float(out.std(ddof=1))
def ratio(h,lab,lo=0,hi=2):
    a=h[lab==lo];b=h[lab==hi];return float(a.sum()/len(a))/float(b.sum()/len(b))
def shuffle_control(h,lab,deg,M=NSH,seed=0,lo=0,hi=2):
    rng=np.random.default_rng(seed);out=np.empty(M)
    strata=[np.where(deg==g)[0] for g in np.unique(deg)]
    for m in range(M):
        l=lab.copy()
        for ix in strata:l[ix]=rng.permutation(lab[ix])
        out[m]=ratio(h,l,lo,hi)
    return float(out.mean()),float(out.std(ddof=1))
def classify(table):
    """table[ser] = list of 3 dicts(R,ctrl,sd,z4c1,z4c2,gate_ok,gate_msg) for ONE t_tilde. Returns (label, reasons)."""
    reasons=[]
    for s in table:
        for p in table[s]:
            if not p['gate_ok']:reasons.append(f"gate: {s} R={p.get('Rrad')}: {p['gate_msg']}")
    if reasons:return "Indeterminate",reasons
    unmet=[];refuted=[]
    for s,pts in table.items():
        R=[p['R'] for p in pts]
        nontriv=all(abs(r-1)>=0.05 for r in R) and len({np.sign(r-1) for r in R})==1
        steps=[abs(R[i+1]-R[i])/R[i] for i in range(2)];m2=abs(R[2]-R[0])/R[0]
        stable=max(steps)<=0.05 and m2<=0.05
        cb=[abs(p['R']-p['ctrl'])>=max(3*p['sd'],0.03) for p in pts]
        dist=all(abs(p['R']-p[c])/p['R']>=0.05 for p in pts for c in ('z4c1','z4c2'))
        if not nontriv:unmet.append(f"{s}: NONTRIVIAL")
        if not stable:unmet.append(f"{s}: STABLE (steps {[round(x,4) for x in steps]}, M2 {m2:.4f})")
        if not all(cb):unmet.append(f"{s}: CONTROL BROKEN at {sum(cb)}/3")
        if not dist:unmet.append(f"{s}: DISTINCT FROM Z4")
        if sum(1 for c in cb if not c)>=2 or max(steps)>0.15:refuted.append(s)
    if not unmet:return "Quasicrystalline Supported",[]
    if refuted:return "Refuted-Bounded",[f"series {','.join(refuted)}: control reproduces R at >=2/3 points or an M1 step >15%"]+unmet
    return "Indeterminate",unmet
# ---------- patch and observables ----------
def e8_patch_y(L,R):
    Q=L.P8[np.linalg.norm(L.P8[:,:4],axis=1)<=R+L.TOL];I,J=L._links(Q,L.R8);return dict(X=Q[:,:4],Y=Q[:,4:],I=I,J=J,R=R,kind="E8")
def window_depth(Y):
    p5=_imp("../p5_dynamical_phason/00_phason_coupled_pilot.py","p5mod");U,H=p5.support(1500);return np.min(H[None,:]-Y@U.T,axis=1)
def dense_site_heat(L,pt):
    from scipy.linalg import eigh
    N=len(pt["X"]);E,V=eigh(L.sparse_H(pt).toarray());W2=(np.abs(V)**2).reshape(N,4,-1).sum(1)
    h={tt:(W2@np.exp(-t*E**2)) for tt,t in L.tlist(pt).items()};return h,E,W2
def kpm_site_heat(L,pt,masks,NV,NM=NM,seed=0,wall=7200.0,bs=32):
    import scipy.sparse.linalg as sla,scipy.sparse as sps
    t0=time.time();Hb=L.sparse_H(pt).tobsr(blocksize=(4,4));N=len(pt["X"]);n=4*N
    Em=abs(sla.eigsh(sps.csr_matrix(Hb),k=1,which="LA",return_eigenvectors=False,tol=1e-6)[0]);scale=1.05*Em;Hs=Hb/scale
    kk=np.arange(NM);g=((NM-kk+1)*np.cos(np.pi*kk/(NM+1))+np.sin(np.pi*kk/(NM+1))/np.tan(np.pi/(NM+1)))/(NM+1)
    C={}
    for tt,t in L.tlist(pt).items():
        a=L._cheb_a(lambda e,t=t:np.exp(-t*e**2),scale,NM);c=a*g;c[0]*=0.5;C[tt]=c
    rng=np.random.default_rng(seed);site=np.zeros((len(C),N));sums=[];done=0
    while done<NV:
        b=min(bs,NV-done);V=rng.choice([-1.,1.],(n,b)).astype(complex);v0=V;v1=Hs@v0;acc={tt:C[tt][0]*v0+C[tt][1]*v1 for tt in C};va,vb=v0,v1
        for k in range(2,NM):
            vn=2*(Hs@vb)-va;va,vb=vb,vn
            for tt in C:acc[tt]+=C[tt][k]*vn
            if k%25==0 and time.time()-t0>wall:raise TimeoutError
        per=[]
        for ti,tt in enumerate(C):
            q=(V.conj()*acc[tt]).real.reshape(N,4,b).sum(1);site[ti]+=q.sum(1);per.append(np.stack([q[masks[0]].sum(0)/masks[0].sum(),q[masks[1]].sum(0)/masks[1].sum()],0))
        sums.append(np.stack(per,0));done+=b
    return site/NV,np.concatenate(sums,2),dict(NV=NV,NM=NM,Emax=float(Em),sec=time.time()-t0)   # sums: (ntt,2,NV)
def boot_R(sums,B=BOOT,seed=1):
    rng=np.random.default_rng(seed);nv=sums.shape[2];out=[]
    for ti in range(sums.shape[0]):
        r=[]
        for _ in range(B):
            ix=rng.integers(0,nv,nv);r.append(sums[ti,0,ix].mean()/sums[ti,1,ix].mean())
        out.append(float(np.std(r,ddof=1)))
    return out
# ---------- selftest (synthetic / tiny Z4 only) ----------
def selftest():
    rng=np.random.default_rng(0);N=50;d=np.round(rng.normal(size=N),1);X=rng.normal(size=(N,4));Y=rng.normal(size=(N,4))
    lab,o=sector_labels(depth_keys(X,Y,d),N);lab2,_=sector_labels(depth_keys(X,Y,d),N);assert (lab==lab2).all() and (lab==0).sum()==15 and (lab==2).sum()==15
    assert d[lab==0].max()<=d[lab==2].min()
    deg=rng.integers(3,6,N);h=rng.normal(size=N)+5;m,s=shuffle_control(h,lab,deg,M=50)
    l=lab.copy()
    for ix in [np.where(deg==g)[0] for g in np.unique(deg)]:l[ix]=np.random.default_rng(3).permutation(lab[ix])
    for g in np.unique(deg):assert sorted(lab[deg==g])==sorted(l[deg==g])
    assert abs(m-1)<0.3 and s>0
    mk=lambda R,c=1.0,sd=0.01,z=1.4,ok=True:dict(R=R,ctrl=c,sd=sd,z4c1=z,z4c2=z,gate_ok=ok,gate_msg="" if ok else "x",Rrad=0)
    good={s_:[mk(1.2),mk(1.21),mk(1.22)] for s_ in "AB"};assert classify(good)[0]=="Quasicrystalline Supported"
    assert classify({**good,'A':[mk(1.2,ok=False)]+good['A'][1:]})[0]=="Indeterminate"
    assert classify({**good,'A':[mk(1.2,c=1.2),mk(1.2,c=1.2),mk(1.2)]})[0]=="Refuted-Bounded"
    assert classify({**good,'A':[mk(1.2),mk(1.5),mk(1.9)]})[0]=="Refuted-Bounded"       # M1 step > 15%
    assert classify({**good,'A':[mk(1.2),mk(1.27),mk(1.35)]})[0]=="Indeterminate"      # steps 6% and 6%: unmet, not refuted
    assert classify({**good,'A':[mk(1.2,z=1.2),mk(1.21,z=1.2),mk(1.22,z=1.2)]})[0]=="Indeterminate"
    assert abs(tv_hist(np.array([2,2,3]),np.array([2,3,3]))-1/3)<1e-12
    dg=rng.integers(3,9,N);dd=0.3*dg+rng.normal(size=N)*0.05;rr,_c=residual_depth(dd,dg);assert abs(np.corrcoef(rr,dg)[0,1])<1e-9
    m1,s1=random_partition_control(h,15,M=200);assert s1>0 and abs(m1-1)<0.2
    degp=np.r_[np.full(25,4),np.full(25,7)];m2,s2=residual_permutation_control(rr,h,degp,N,M=50);assert s2>0
    assert shuffle_control(h,np.where(degp==4,0,2),degp,M=20)[1]<1e-12      # the superseded control is degenerate when the strata separate the sectors
    L=lib();pt=L.z4_patch(2,'C1');Nn=len(pt['X']);hd,E,_=dense_site_heat(L,pt)
    lab,_=sector_labels(radial_keys(pt['X']),Nn);masks=(lab==0,lab==2);tt=0.25
    hk,sums,info=kpm_site_heat(L,pt,masks,NV=400,NM=NM,seed=2)
    assert abs(hk[0].sum()-hd[tt].sum())/hd[tt].sum()<0.02,(hk[0].sum(),hd[tt].sum())
    print("selftest OK: sectors deterministic, shuffle preserves strata, verdict logic, KPM-vs-dense on a tiny Z4 patch",Nn)
# ---------- drivers (refuse without the docstring SHA) ----------
def run_point(L,kind,R,Nforce=None,KPM=False,NV=None):
    t0=time.time()
    if kind=="E8":
        pt=e8_patch_y(L,R);d=window_depth(pt["Y"]);g3=bool((d>=-1e-9).all());N0=len(d);deg0=degrees(N0,pt["I"],pt["J"]);r,coef=residual_depth(d,deg0)
        lab,_=sector_labels(depth_keys(pt["X"],pt["Y"],r),N0);rawlab,_=sector_labels(depth_keys(pt["X"],pt["Y"],d),N0)
        radlab,_=sector_labels(radial_keys(pt["X"]),N0)
    else:
        r2,_=L.z4_match(Nforce);pt=L.z4_patch(r2,kind);d=None;g3=True;lab,_=sector_labels(radial_keys(pt["X"]),len(pt["X"]));radlab=lab;rawlab=lab;r=None;coef=None
    N=len(pt["X"]);deg=degrees(N,pt["I"],pt["J"]);nS=int((lab==0).sum());gate=[]
    if nS<30:gate.append("G4 sector<30")
    if not g3:gate.append("G3 depth<0")
    out=dict(kind=kind,R=float(R),N=N,links=len(pt["I"]),dbar=float(L.dbar(pt)),N_low=nS,N_high=int((lab==2).sum()),deg_low=float(deg[lab==0].mean()),deg_high=float(deg[lab==2].mean()),
        tv_deg=tv_hist(deg[lab==0],deg[lab==2]),depth_edges=None if d is None else [float(np.sort(d)[nS-1]),float(np.sort(d)[N-nS])],scope=GUARD,gate=gate,ratios={},amendment="A1",
        raw_sectors=dict(deg_low=float(deg[rawlab==0].mean()),deg_high=float(deg[rawlab==2].mean()),tv_deg=tv_hist(deg[rawlab==0],deg[rawlab==2])),
        regression=None if d is None else dict(a=float(coef[0]),b=float(coef[1]),corr_d_deg=float(np.corrcoef(d,deg)[0,1]),corr_r_deg=float(np.corrcoef(r,deg)[0,1]),resid_edges=[float(np.sort(r)[nS-1]),float(np.sort(r)[N-nS])]))
    if KPM:
        h,sums,info=kpm_site_heat(L,pt,(lab==0,lab==2),NV);se=boot_R(sums);out.update(solver="kpm",**info);hh={tt:h[i] for i,tt in enumerate(TT)}
    else:
        hh,E,W2=dense_site_heat(L,pt);out["solver"]="dense";se=[0.0]*3
        emax=np.abs(E).max();lo=np.abs(E)<=0.1*emax;z=np.abs(E)<1e-9
        out["report_only"]=dict(lowmode_ratio=float((W2[lab==0][:,lo].sum()/(lab==0).sum())/(W2[lab==2][:,lo].sum()/(lab==2).sum())),nzero=int(z.sum()),
            zeromode_ratio=(float((W2[lab==0][:,z].sum()/(lab==0).sum())/(W2[lab==2][:,z].sum()/(lab==2).sum())) if z.any() and W2[lab==2][:,z].sum()>0 else None))
    for ti,tt in enumerate(TT):
        h=hh[tt];Rr=ratio(h,lab);m,sd=random_partition_control(h,nS,seed=int(100*tt)+int(1000*R));ok=True;msg=""
        sdet=shuffle_control(h,rawlab,deg,seed=int(100*tt));pm=residual_permutation_control(r,h,deg,N,seed=int(100*tt)+7) if r is not None else (None,None)
        if KPM and se[ti]/Rr>0.003:ok=False;msg="G2 SE %.4f"%(se[ti]/Rr)
        out["ratios"][str(tt)]=dict(R=Rr,SE=se[ti],ctrl=m,sd=sd,R_rad=ratio(h,radlab),R_raw=ratio(h,rawlab),exactdeg_shuffle_superseded=dict(mean=sdet[0],sd=sdet[1]),resperm=dict(mean=pm[0],sd=pm[1]),k_low=float(h[lab==0].sum()/(4*nS)),k_high=float(h[lab==2].sum()/(4*nS)),gate_ok=ok,gate_msg=msg)
    out["sec_total"]=time.time()-t0;return out
def verdict(a):
    """Applies the locked A1 criteria (classify) to qc_out/job_*.json. Code only; the docstring above is unchanged."""
    d=a[a.index("--dir")+1] if "--dir" in a else "qc_out"
    def get(kind,R):
        f=os.path.join(d,f"job_{kind}_{R:.3f}.json");return json.load(open(f)) if os.path.exists(f) else None
    ladder={'A':[PHI,PHI**2,PHI**3],'B':[2/PHI,2.0,2*PHI]};res={};flags=[];rows={}
    for s,Rs in ladder.items():
        for R in Rs:
            e,c1,c2=get("E8",R),get("C1",R),get("C2",R);rows[f"{s}:{R:.3f}"]=dict(E8=e,C1=c1,C2=c2)
            if e and e["tv_deg"]>=0.999:flags.append(f"R={R:.3f} ({s}): degree-disjoint sectors (TV={e['tv_deg']:.3f}); any control separation may be a degree effect, not window depth")
    for tt in TT:
        k=str(tt);table={}
        for s,Rs in ladder.items():
            pts=[]
            for R in Rs:
                e,c1,c2=get("E8",R),get("C1",R),get("C2",R)
                if not(e and c1 and c2):pts.append(dict(R=1,ctrl=1,sd=1,z4c1=1,z4c2=1,gate_ok=False,gate_msg="missing job",Rrad=R));continue
                q=e["ratios"][k];ok=(not e["gate"]) and q["gate_ok"]
                pts.append(dict(R=q["R"],ctrl=q["ctrl"],sd=q["sd"],z4c1=c1["ratios"][k]["R"],z4c2=c2["ratios"][k]["R"],gate_ok=ok,gate_msg="; ".join(e["gate"]+([q["gate_msg"]] if q["gate_msg"] else [])),Rrad=round(R,3)))
            table[s]=pts
        lab,why=classify(table);res[k]=dict(label=lab,reasons=why,table=table)
    diag=[]
    for key,v in rows.items():
        e=v["E8"]
        if e:diag.append(dict(point=key,N=e["N"],links=e["links"],N_sector=e["N_low"],deg_low_res=e["deg_low"],deg_high_res=e["deg_high"],tv_res=e["tv_deg"],deg_low_raw=e["raw_sectors"]["deg_low"],deg_high_raw=e["raw_sectors"]["deg_high"],tv_raw=e["raw_sectors"]["tv_deg"],
            solver=e["solver"],R_res={t:e["ratios"][t]["R"] for t in e["ratios"]},R_raw={t:e["ratios"][t]["R_raw"] for t in e["ratios"]},R_rad={t:e["ratios"][t]["R_rad"] for t in e["ratios"]},ctrl={t:(e["ratios"][t]["ctrl"],e["ratios"][t]["sd"]) for t in e["ratios"]},
            resperm={t:e["ratios"][t]["resperm"] for t in e["ratios"]},exactdeg={t:e["ratios"][t]["exactdeg_shuffle_superseded"] for t in e["ratios"]},SE={t:e["ratios"][t]["SE"] for t in e["ratios"]},
            Z4_C1={t:v["C1"]["ratios"][t]["R"] for t in e["ratios"]} if v["C1"] else None,Z4_C2={t:v["C2"]["ratios"][t]["R"] for t in e["ratios"]} if v["C2"] else None,
            N_Z4=(v["C1"]["N"] if v["C1"] else None),size_mismatch=(abs(v["C1"]["N"]-e["N"])/e["N"] if v["C1"] else None)))
    out=dict(docstring_sha=doc_sha(),amendment="A1",scope=GUARD,verdicts={k:dict(label=v["label"],reasons=v["reasons"]) for k,v in res.items()},degree_disjoint_flags=flags,per_radius=diag)
    json.dump(out,open(os.path.join(d,"VERDICT.json"),"w"),indent=1)
    print("SCOPE:",GUARD)
    for k,v in res.items():print(f"t_tilde={k}: {v['label']}");[print("   -",x) for x in v["reasons"]]
    for f in flags:print("FLAG:",f)
    for x in diag:print(x["point"],"N",x["N"],"deg res %.1f/%.1f TV %.3f | raw %.1f/%.1f TV %.3f"%(x["deg_low_res"],x["deg_high_res"],x["tv_res"],x["deg_low_raw"],x["deg_high_raw"],x["tv_raw"]),"R_res",{t:round(r,4) for t,r in x["R_res"].items()})
def main(a):
    if len(a)<2:sys.exit(__doc__[:400])
    c=a[1]
    if c=="selftest":return selftest()
    if c=="lock":print(doc_sha());return
    need_lock(a);L=lib();os.makedirs("qc_out",exist_ok=True)
    if c=="job":
        kind=a[2];R=float(eval(a[3],{"phi":PHI}));kpm=R>3.0;N=len(e8_patch_y(L,R)["X"])
        NV=None
        if kpm:
            nS=int(math.ceil(FRAC*N));NV=max(200,int(math.ceil((1.58/0.0015)**2/(4*nS))))
        o=run_point(L,kind,R,Nforce=N,KPM=kpm,NV=NV);json.dump(o,open(f"qc_out/job_{kind}_{R:.3f}.json","w"),indent=1);print(kind,R,N,"done",round(o["sec_total"],1),"s")
    elif c=="validate":
        res={}
        for R in (2.0,PHI**2):
            pt=e8_patch_y(L,R);d=window_depth(pt["Y"]);N=len(d);r_,_c=residual_depth(d,degrees(N,pt["I"],pt["J"]));lab,_=sector_labels(depth_keys(pt["X"],pt["Y"],r_),N);hd,_,_=dense_site_heat(L,pt)
            hk,sums,info=kpm_site_heat(L,pt,(lab==0,lab==2),1600);nS=int((lab==0).sum());r={}
            for i,tt in enumerate(TT):
                for nm,l in (("low",0),("high",2)):
                    kd=hd[tt][lab==l].sum()/(4*nS);kk=hk[i][lab==l].sum()/(4*nS);r[f"{tt}:{nm}"]=dict(dense=float(kd),kpm=float(kk),rel=float(abs(kk-kd)/kd),ok=bool(abs(kk-kd)/kd<=0.002))
            res[f"{R:.3f}"]=r
        json.dump(dict(G1=res,scope=GUARD),open("qc_out/G1_validation.json","w"),indent=1);print(json.dumps({k:{kk:v['ok'] for kk,v in r.items()} for k,r in res.items()}))
    elif c=="verdict":
        verdict(a)
if __name__=="__main__":main(sys.argv)
