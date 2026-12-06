"""Weak-coupling (Gaussian) limit of the Wilson action on the product complex: exact plaquette-plaquette correlator, no Monte Carlo noise.
S = 1/2 sum_p beta_p (B a)_p^2, B = oriented plaquette-link incidence. <F F^T> = B (B^T W B)^+ B^T, solved by conjugate gradient for chosen source plaquettes.
Continuum (free Maxwell, Feynman gauge): for two plaquettes in the same plane (both pure-A, tangent to the z1 plane),
  <F_12(x) F_12(0)> = (1/4 pi^2)(4 - 8 cos^2(theta)) / R^4,   cos(theta) = |Delta z1| / R,
so with the lattice flux theta_p = Area_p F (uniform coupling; with varying couplings c_p theta_p is the smooth field, and c_p c_q G_pq is used), c_p c_q G_pq / (Area_p Area_q) * R^4 = a (1 - 2 cos^2 theta) with one amplitude a. Only R below about 0.95 x radius is used; free boundaries contaminate larger R (radius 4 is too small). Tests: (i) the angular shape b/a -> -2 (rotational restoration in the z1-plane vs the z2-plane
embedding assumed here), (ii) the power -4 in R, for uniform, fib and linkshuf couplings (arrangement test with long-range correlations, exactly).
Run from the repository root: python3 research/verification/p0_z8/18_free_photon_isotropy.py RADIUS [NSOURCES]   (numpy, scipy)
ARR_SRCMAX=S selects sources within S of the patch centre in each plane and limits R to (patch extent - S - 1.5), so no pair is within 1.5 of the patch edge (without it the sources span the central 30% of plaquettes by 4D distance, which at radius 8 reaches 6.6 of an extent of 7.85, and every bin at R >= 2 is affected by the boundary).
ARR_AXPHASE=0,3,11,17,29 shifts the Sturmian level of axis j by the j-th integer (a deviation from the source, which uses one sequence for all axes): it removes the coherent level = 0 core and makes the pure-A mean coupling flat to about 10% (1.15, 1.04, 1.03, 0.96, 0.97 in z1 offset bins of 1.5).
ARR_LOCAL=3.0 divides each coupling by the mean over its 3 x 3 x 3 x 3 cell (per kind): the Sturmian level is an absolute integer coordinate, so the mean fib coupling varies with position (pure-A: 0.51 within 1.5 of the centre, 1.13 at 3 to 4.5, 0.91 at 6 to 7.5, while random link weights are flat), which confounds any fib / random comparison at fixed positions.
ARR_ONLYA=1 skips the pure-B class (the two classes agree to 0.004 in b/a at radius 8). Edges: the largest R bin is limited to 0.95 x radius."""
import sys, time, json, pathlib, importlib.util, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import cg
ROOT = pathlib.Path(__file__).resolve().parents[3]
_s = importlib.util.spec_from_file_location("g14", str(ROOT/"research/verification/p0_z8/14_product_su2_wilson.py")); g = importlib.util.module_from_spec(_s); _s.loader.exec_module(g)
RMAX_CLEAN = [None]
def prep(rad):
    cx = g.build(rad); PL = np.array([[l for l, _ in p] for p in cx["plaq"]]); PS = np.array([[sg for _, sg in p] for p in cx["plaq"]])
    n = len(PL); nl = len(cx["links"]); B = sp.csr_matrix((PS.ravel().astype(float), (np.repeat(np.arange(n), 4), PL.ravel())), shape=(n, nl))
    L = cx["links"]; pos = cx["pos"]
    corners = np.stack([L[PL[:, 0], 0], L[PL[:, 0], 1], L[PL[:, 1], 1], L[PL[:, 3], 1]], 1)
    cp = pos[corners]                                  # (n,4,4)
    cen = cp.mean(1); kind = cx["kind"]
    def area(c):                                       # signed shoelace areas in the z1 plane (coords 0,1) and the z2 plane (2,3)
        a1 = 0.5*sum(c[:, i, 0]*c[:, (i+1) % 4, 1]-c[:, (i+1) % 4, 0]*c[:, i, 1] for i in range(4)); a2 = 0.5*sum(c[:, i, 2]*c[:, (i+1) % 4, 3]-c[:, (i+1) % 4, 2]*c[:, i, 3] for i in range(4)); return a1, a2
    a1, a2 = area(cp)
    # pure plaquette class: A (nonzero z1 area, zero z2 area) or B
    cls = np.where(kind == 1, 2, np.where(np.abs(a1) > 1e-9, 0, 1))
    return cx, B, cen, a1, a2, cls
def couplings(cx, variant, seed=0):
    w = cx["w"]; kind = cx["kind"]
    import os
    if variant == "linkshuf":
        rng = np.random.default_rng(1000+seed)
        if os.environ.get('ARR_LOCAL'):      # permute link weights only within 3-cells of the link tail, so the local mean and distribution of the weights are those of fib
            Lk = np.asarray(cx["links"]); tp = cx["pos"][Lk[:, 0]]; cell = np.floor((tp - tp.mean(0))/float(os.environ['ARR_LOCAL'])).astype(int)
            grp = np.unique(cell, axis=0, return_inverse=True)[1].ravel(); w = w.copy()
            for gidx in np.unique(grp):
                ii = np.where(grp == gidx)[0]; w[ii] = w[rng.permutation(ii)]
        else: w = rng.permutation(w)
    cp = np.array([w[[l for l, _ in p]].mean() for p in cx["plaq"]]); c = np.ones(len(cp))
    if variant != "uniform":
        for k in (0, 1): sel = kind == k; c[sel] = cp[sel]/cp[sel].mean()
    import os
    if os.environ.get('ARR_LOCAL') and variant != "uniform":       # remove the position dependence of the mean coupling: divide by the mean over 3 x 3 x 3 x 3 cells, per kind
        pos = cx["pos"]; L = np.asarray(cx["links"]); cen = pos[L[:, 0]].reshape(-1, 4)[:0]            # placeholder to keep shapes explicit
        PLc = np.array([[l for l, _ in q] for q in cx["plaq"]]); cpos = pos[L[PLc[:, 0], 0]]
        cell = np.floor((cpos - cpos.mean(0))/float(os.environ['ARR_LOCAL'])).astype(int)
        key = np.unique(cell, axis=0, return_inverse=True)[1].ravel()*2 + kind
        sums = np.bincount(key, weights=c); cnt = np.bincount(key); c = c/np.divide(sums, cnt, out=np.ones(len(sums)), where=cnt > 0)[key]
    return c
def solve(B, c, srcs, cols=None):
    W = sp.diags(c); Lop = (B.T @ W @ B).tocsr(); dg = Lop.diagonal(); M = sp.diags(1/np.where(dg > 0, dg, 1))
    out = np.zeros((len(srcs), B.shape[0] if cols is None else len(cols)))
    for i, s in enumerate(srcs):
        rhs = B.T[:, s].toarray().ravel(); x, info = cg(Lop, rhs, rtol=1e-9, maxiter=5000, M=M)
        out[i] = (B @ x) if cols is None else (B @ x)[cols]
    return out
def analyse(G, srcs, cen, area_i, cls_sel, which, cvec, rad):
    ang = (0, 1) if which == 0 else (2, 3)
    res = {}
    import os
    edges = np.array([1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.5, 8.0, 9.5, 11.0])
    if os.environ.get('ARR_SRCMAX'):
        edges = edges[edges <= RMAX_CLEAN[0]]
        if RMAX_CLEAN[0] - edges[-1] > 0.4: edges = np.append(edges, RMAX_CLEAN[0])
    else: edges = edges[edges <= 0.95*rad*1.0]
    for lo, hi in zip(edges[:-1], edges[1:]):
        X = []; Y = []; Rm = []
        for i, s in enumerate(srcs):
            d = cen[cls_sel]-cen[s]; R = np.linalg.norm(d, axis=1); sel = (R >= lo) & (R < hi)
            if not sel.any(): continue
            par = np.linalg.norm(d[sel][:, list(ang)], axis=1)/R[sel]                # |Delta| in the plaquette plane / R
            gv = (G[i][sel]*cvec[s]*cvec[cls_sel][sel])/(area_i[s]*area_i[cls_sel][sel])*R[sel]**4     # c*F is the smooth (H) field when couplings vary
            X.append(par**2); Y.append(gv); Rm.append(R[sel])
        X = np.concatenate(X); Y = np.concatenate(Y); Rm = np.concatenate(Rm)
        if len(X) < 40: continue
        A = np.stack([np.ones_like(X), X], 1); (a, b), *_ = np.linalg.lstsq(A, Y, rcond=None)
        res[f"{lo}-{hi}"] = dict(n=int(len(X)), Rmean=float(Rm.mean()), a=float(a), b_over_a=float(b/a), rms_rel_resid=float(np.sqrt(np.mean((Y-A@[a, b])**2))/abs(a)))
    return res
if __name__ == "__main__":
    rad = float(sys.argv[1]); ns = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    cx, B, cen, a1, a2, cls = prep(rad); print(f"radius {rad}: plaquettes {B.shape[0]} links {B.shape[1]}; pure-A {int((cls==0).sum())}, pure-B {int((cls==1).sum())}, mixed {int((cls==2).sum())}", flush=True)
    out = {}
    cenpt = cen.mean(0); rng = np.random.default_rng(5)
    import os
    for which, name in ((0, "A"),) if os.environ.get('ARR_ONLYA') else ((0, "A"), (1, "B")):
        pool = np.where(cls == which)[0]; dc = np.linalg.norm(cen[pool]-cenpt, axis=1); cand = pool[dc < np.percentile(dc, 30)]
        if os.environ.get('ARR_SRCMAX'):      # clean-buffer mode: sources within S of the patch centre in each plane; R only up to (patch extent - S - 1.5)
            S = float(os.environ['ARR_SRCMAX']); off1 = np.linalg.norm(cen[pool][:, :2]-cenpt[:2], axis=1); off2 = np.linalg.norm(cen[pool][:, 2:]-cenpt[2:], axis=1)
            cand = pool[(off1 <= S) & (off2 <= S)]; ext = min(np.linalg.norm(cen[:, :2]-cenpt[:2], axis=1).max(), np.linalg.norm(cen[:, 2:]-cenpt[2:], axis=1).max()); RMAX_CLEAN[0] = ext-S-1.5
            print(f"clean-buffer mode: {len(cand)} candidate sources within {S} of the centre in each plane; R up to {RMAX_CLEAN[0]:.2f} (patch extent {ext:.2f})", flush=True)
        srcs = np.sort(rng.choice(cand, size=min(ns, len(cand)), replace=False)); area_i = a1 if which == 0 else a2
        for variant, seed in (("uniform", 0), ("fib", 0), ("linkshuf", 0), ("linkshuf", 1)):
            t = time.time(); cv = couplings(cx, variant, seed); Gp = solve(B, cv, srcs, pool); r = analyse(Gp, srcs, cen, area_i, pool, which, cv, rad); out[f"{name}_{variant}{seed}"] = r
            print(f"pure-{name} {variant}{seed}  ({time.time()-t:.0f}s)   bins: R, b/a (continuum -2), rms residual/a, amplitude a*R^4-power check", flush=True)
            for k, v in r.items(): print(f"   R {k:8s} <R> {v['Rmean']:.2f} n {v['n']:6d}  b/a {v['b_over_a']:7.3f}  resid {v['rms_rel_resid']:.3f}  a {v['a']:.3e}")
            ks = list(r); 
            if len(ks) >= 3:
                Rs = np.array([r[k]['Rmean'] for k in ks]); As = np.array([abs(r[k]['a']) for k in ks]); sl = np.polyfit(np.log(Rs), np.log(As), 1)[0]
                print(f"   amplitude a(R) of G R^4 varies as R^{sl:+.2f} (continuum: 0)")
    if 'A_fib0' in out and 'A_linkshuf0' in out and 'A_linkshuf1' in out:
        print("fib / linkshuf amplitude ratio by R (a deficit that grows with R, with the shuffle seeds agreeing, is an arrangement effect; saturation means a constant effective-coupling change):")
        for k in out['A_fib0']:
            ls = (out['A_linkshuf0'][k]['a']+out['A_linkshuf1'][k]['a'])/2
            print(f"   R {k:8s} <R> {out['A_fib0'][k]['Rmean']:.2f}  fib/linkshuf {out['A_fib0'][k]['a']/ls:.4f}   seed spread {abs(out['A_linkshuf0'][k]['a']-out['A_linkshuf1'][k]['a'])/ls:.4f}   b/a fib-linkshuf {out['A_fib0'][k]['b_over_a']-(out['A_linkshuf0'][k]['b_over_a']+out['A_linkshuf1'][k]['b_over_a'])/2:+.4f}")
    json.dump(out, open(f"free_photon_r{rad}.json", "w"), indent=1)
