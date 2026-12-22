#!/usr/bin/env python3
"""E8-X-SYMMETRY: exact block-diagonal symmetries, reflections and inflation of the E8 -> H4+H4' model set, and what the window W and its boundary do to them.

DOMAIN.  The 240 E8 roots alpha = (alpha_par, alpha_perp) in R^4 x R^4 and the closed window W (1200 facets) of scripts/e8_r2d_inputs.json; the model set is
{(x, y) in the E8 lattice : y in W}, neighbours are s + alpha with y + alpha_perp in W.  Everything below is exact algebra checked numerically to 1e-9 plus counts
on the enumerated patch |x|^2 <= 25 (12,001 sites, E8-X-WINDOW).  No gauge action, no measure, no continuum limit and no mass gap statement is made here.

PRE-REGISTERED DEFINITIONS AND TESTS (fixed before the first run; later changes only as dated amendments).
 S1  Block-diagonal root-system symmetries.  Let Stab = {(A, B) in O(4) x O(4) : (A alpha_par, B alpha_perp) is a root for every root alpha}.  A is found by
     back-tracking over the images of four independent vectors of the 120-vector shell |alpha_par|^2 = 1.4472, kept iff it permutes the 240 parallel parts;
     B is the unique solution of B alpha_perp = (image root)_perp, accepted iff orthogonal and consistent for all 240 roots (residual < 1e-9).
     Reported: |Stab|, the distribution of (det A, det B), the number of elements (A, B) with -(A, B) in Stab (central -1), the effective order |Stab| / 2, the number of
     reflections (A^2 = 1, trace A = 2) and whether det A = det B for every element.
 S2  Window action.  For every (A, B) in Stab: does B map the facet set {(n_i, b_i)} of W to itself?  Verdict W_INVARIANT iff this holds for all elements; otherwise the
     number of failing elements is reported.  (If it holds, every (A, B) maps the model set to itself.)  Also checked directly on the patch: the image of every site with
     |x|^2 <= 14.4 under 20 fixed elements (seeded) is a site of the patch (patch is complete to |x| = 5.09, images have the same |x|).
 S3  Other candidate maps on R^8 and whether they permute the root set: -1 (x, y); x -> -x only; y -> -y only; swap (x, y) -> (y, x); and the Galois-type rescaled swap
     (x, y) -> (c y, x / c) with c^2 = 1.4472 / 0.5528 (the ratio of the two shell norms).  Verdict per map: ROOTS_PRESERVED or NOT_PRESERVED (number of roots whose image is a root).
 S4  Reflection hyperplanes.  For a reflection (A, B) in Stab with normal n in R^4 (parallel space), the plane x.n = 0 through the origin:
     on the sites with |x|^2 <= 14.4 (neighbours stay inside the complete patch), count sites on the plane; links (site, site + alpha) classified as: both endpoints
     strictly on one side; both on the plane; one endpoint on the plane; strictly crossing (endpoints strictly on opposite sides, |x.n| > 1e-9).  Also the number of
     off-plane sites with 0 < |x.n| < 0.02, 0.05, 0.10 and the smallest positive |x.n|.  The standard SUFFICIENT condition for lattice reflection positivity of a
     nearest-neighbour action across a hyperplane (no link joins strictly opposite sides of the plane) is reported as MET or NOT_MET.  NOT_MET does not show that
     reflection positivity is false for any particular action; it shows that this standard argument does not apply.
 S5  Affine reflections.  For every root r whose parallel part is parallel to n (reflection (A, B) with normal n), the map f(x, y) = (A x + r_par, B y + r_perp) is a
     lattice automorphism (a Stab element composed with a lattice translation).  It is a reflection of x in the plane x.n = |r_par|/2 (bond midplane).  Report the fraction of
     sites with |x|^2 <= 14.4 whose image has y' in W (is a site) and the number of roots r tried.  The identity-plane (c = 0) value from S2 is the reference.
 S6  Inflation.  Phi = diag(phi I4, -phi^-1 I4) in the (x, y) split (phi = 1.618...) and the sign variants: does Phi map the E8 lattice onto itself (lattice basis found by
     selecting eight roots with Gram determinant 1; integer coordinates to 1e-6)?  If yes: fraction of patch sites with Phi(site) a site (y -> -y/phi, in W) and
     fraction of patch sites that have a site as Phi-preimage (y -> -phi y in W).  Reported as numbers; the direction of the inclusion is read from them.
 Verdict labels (fixed): per item as stated above.  Nothing is relaxed after a run.
USAGE   python3 verify_e8_symmetry_actions.py [--out research/evidence/PF_E8X_SYMMETRY_<date>.json]
"""
import argparse, importlib.util, itertools, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
# R2D is only needed for main() (the top-level audit).  find_stab() runs
# without it.  Make the import lazy/optional so the stage2-offline package
# does not need to ship the whole R2D chain.
R2D = None
try:
    _r2d_path = os.path.join(HERE, "run_e8_boundary_hierarchy_r2d.py")
    if os.path.exists(_r2d_path):
        _s = importlib.util.spec_from_file_location("r2d", _r2d_path)
        R2D = importlib.util.module_from_spec(_s); _s.loader.exec_module(R2D)
except Exception:
    R2D = None  # find_stab will still work; main() will fail cleanly if invoked
PHI = (1 + 5 ** 0.5) / 2
TOL = 1e-9


def key(C): return [tuple(r) for r in np.rint(np.atleast_2d(C) * 1e6).astype(np.int64)]


def find_stab(RA, RP):
    S = {k for k in key(RA)}
    n2 = (RA ** 2).sum(1); shell = np.where(n2 > 1.0)[0]; V = RA[shell]
    # four independent vectors of the shell
    basis = [0]
    for i in range(1, len(V)):
        if np.linalg.matrix_rank(V[basis + [i]], tol=1e-8) == len(basis) + 1: basis.append(i)
        if len(basis) == 4: break
    Bm = V[basis].T; Binv = np.linalg.inv(Bm); G = V[basis] @ V[basis].T
    cand = []
    for a in basis:
        cand.append(np.where(np.abs(((V * V).sum(1)) - (V[a] @ V[a])) < 1e-8)[0])
    out = []
    def rec(lv, ch):
        if lv == 4:
            C = V[ch].T; A = C @ Binv
            if np.abs(A.T @ A - np.eye(4)).max() > 1e-8: return
            img = key(RA @ A.T)
            if all(k in S for k in img): out.append(A)
            return
        for c in cand[lv]:
            ok = all(abs(V[c] @ V[ch[j]] - G[lv, j]) < 1e-8 for j in range(lv))
            if ok: rec(lv + 1, ch + [c])
    rec(0, [])
    # B for each A
    lut = {k: i for i, k in enumerate(key(RA))}; pinv = np.linalg.pinv(RP); res = []
    for A in out:
        perm = np.array([lut[k] for k in key(RA @ A.T)])
        B = (pinv @ RP[perm]).T
        if np.abs(B.T @ B - np.eye(4)).max() < 1e-8 and np.abs(RP @ B.T - RP[perm]).max() < 1e-9: res.append((A, B))
    return out, res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(EV, "PF_E8X_SYMMETRY_2026_12_15.json")); A_ = ap.parse_args(); t0 = time.time()
    D = R2D.load_inputs(); R8, RA, RP, nrm, bb = D["R8"], D["RA"], D["RP"], D["nrm"], D["bb"]; rin = D["rin"]; out = dict(schema="E8-X-SYMMETRY/1")
    # ---- S1
    Alist, stab = find_stab(RA, RP); N = len(stab)
    dets = {};
    for A, B in stab: k = (int(round(np.linalg.det(A))), int(round(np.linalg.det(B)))); dets[k] = dets.get(k, 0) + 1
    negs = sum(1 for A, B in stab if np.abs(A + np.eye(4)).max() < 1e-9 and np.abs(B + np.eye(4)).max() < 1e-9)
    refl = [(A, B) for A, B in stab if abs(np.trace(A) - 2) < 1e-8 and np.abs(A @ A - np.eye(4)).max() < 1e-8]
    out["S1"] = dict(n_A_preserving_parallel_parts=len(Alist), stab_order=N, det_pairs={f"{k[0]},{k[1]}": v for k, v in dets.items()}, has_minus_one=bool(negs == 1),
                     effective_order=N // 2 if negs == 1 else N, n_reflections=len(refl), det_A_equals_det_B_always=bool(all(k[0] == k[1] for k in dets)))
    print("S1", out["S1"])
    # ---- S2
    def preserves(B):
        F = np.c_[nrm @ B.T, bb]; k0 = set(key(np.c_[nrm, bb])); return all(k in k0 for k in key(F))
    wi = [preserves(B) for A, B in stab]; out["S2"] = dict(n_elements=N, n_window_preserving=int(sum(wi)), verdict="W_INVARIANT" if all(wi) else "W_NOT_INVARIANT")
    print("S2", out["S2"])
    # patch
    r = R2D.enumerate_block(None, None, 0.0, 25.0, time.time() + 3600); P = r[0]; hk = {k for k in key(P)}
    assert len(P) == 12001
    x2 = (P[:, :4] ** 2).sum(1); Q = P[x2 <= 14.4 + 1e-9]; nQ = len(Q)
    rng = np.random.default_rng(20261215); pick = rng.choice(N, size=min(20, N), replace=False); ok_patch = 0
    for i in pick:
        A, B = stab[i]; img = np.c_[Q[:, :4] @ A.T, Q[:, 4:] @ B.T]; ok_patch += all(k in hk for k in key(img))
    out["S2"]["patch_images_are_sites_20_elements"] = int(ok_patch); out["S2"]["patch_sites_tested"] = int(nQ); print("S2 patch", ok_patch, "/ 20 elements, sites", nQ)
    # ---- S3
    rk = {k for k in key(R8)}; c = np.sqrt(1.4472135955 / 0.5527864045); cmap = {}
    maps = {"-1": lambda R: -R, "-x only": lambda R: np.c_[-R[:, :4], R[:, 4:]], "-y only": lambda R: np.c_[R[:, :4], -R[:, 4:]], "swap": lambda R: np.c_[R[:, 4:], R[:, :4]],
            "rescaled swap (c y, x/c)": lambda R: np.c_[c * R[:, 4:], R[:, :4] / c], "rescaled swap (y/c, c x)": lambda R: np.c_[R[:, 4:] / c, c * R[:, :4]]}
    S3 = {}
    for nme, f in maps.items():
        n_in = sum(1 for k in key(f(R8)) if k in rk); S3[nme] = dict(roots_mapped_to_roots=int(n_in), verdict="ROOTS_PRESERVED" if n_in == 240 else "NOT_PRESERVED")
    out["S3"] = S3; print("S3", {k: v["roots_mapped_to_roots"] for k, v in S3.items()})
    # ---- S4  reflection plane
    A0, B0 = refl[0]; w, v = np.linalg.eigh(A0); n = v[:, np.argmin(w)]; n = n / np.linalg.norm(n)
    u = Q[:, :4] @ n; on = np.abs(u) < TOL; lut = {k: i for i, k in enumerate(key(P))}; ux = P[:, :4] @ n
    cnt = dict(same_side=0, both_on_plane=0, one_on_plane=0, crossing=0); tot = 0
    for i in range(nQ):
        s = Q[i]; ok = R2D.depth(s[4:][None, :] + RP) >= -TOL; Nb = s[None, :] + R8[ok]
        for t in Nb:
            j = lut.get(key(t)[0]); assert j is not None
            a, b = u[i], ux[j]; tot += 1
            if abs(a) < TOL and abs(b) < TOL: cnt["both_on_plane"] += 1
            elif abs(a) < TOL or abs(b) < TOL: cnt["one_on_plane"] += 1
            elif a * b < 0: cnt["crossing"] += 1
            else: cnt["same_side"] += 1
    off = np.abs(u[~on]); strip = {f"{e}": int(((off < e)).sum()) for e in (0.02, 0.05, 0.10)}
    out["S4"] = dict(normal=n.tolist(), n_sites=int(nQ), sites_on_plane=int(on.sum()), links_total_counted_from_each_site=int(tot), link_classes=cnt,
                     crossing_fraction=cnt["crossing"] / tot, off_plane_strip_counts=strip, min_positive_abs_u=float(off.min()),
                     reflection_maps_patch_to_itself=bool(all(k in hk for k in key(np.c_[Q[:, :4] @ A0.T, Q[:, 4:] @ B0.T]))),
                     standard_sufficient_condition="MET" if cnt["crossing"] == 0 else "NOT_MET")
    print("S4", {k: out["S4"][k] for k in ("sites_on_plane", "link_classes", "crossing_fraction", "off_plane_strip_counts", "min_positive_abs_u", "reflection_maps_patch_to_itself", "standard_sufficient_condition")})
    # ---- S5 affine reflections
    S5 = []
    for k in range(240):
        rp = RA[k]; nr = np.linalg.norm(rp)
        if abs(abs(rp @ n) - nr) < 1e-8:
            f = np.c_[Q[:, :4] @ A0.T + rp, Q[:, 4:] @ B0.T + RP[k]]; inw = R2D.depth(f[:, 4:]) >= -TOL
            S5.append(dict(root=int(k), par_norm2=float(nr ** 2), plane_offset=float(nr / 2), fraction_image_is_site=float(inw.mean())))
    out["S5"] = dict(n_roots_tried=len(S5), results=S5, reference_through_origin=1.0 if out["S2"]["verdict"] == "W_INVARIANT" else None)
    print("S5", [(s["par_norm2"], round(s["fraction_image_is_site"], 4)) for s in S5])
    # ---- S6 inflation
    for _ in range(2000):
        idx = rng.choice(240, size=8, replace=False); Mb = R8[idx]
        if abs(np.linalg.det(Mb @ Mb.T) - 1) < 1e-6: break
    else: Mb = None
    S6 = {}
    if Mb is not None:
        Binv = np.linalg.inv(Mb); unim = abs(np.linalg.det(Mb @ Mb.T) - 1) < 1e-6
        for nme, (a, b) in {"(phi, -1/phi)": (PHI, -1 / PHI), "(phi, +1/phi)": (PHI, 1 / PHI), "(1/phi, -phi)": (1 / PHI, -PHI), "(-phi, 1/phi)": (-PHI, 1 / PHI)}.items():
            Phi = np.diag([a] * 4 + [b] * 4); co = (R8 @ Phi) @ Binv; lat = bool(np.abs(co - np.rint(co)).max() < 1e-6)
            e = dict(maps_lattice_to_itself=lat)
            if lat:
                im = Q.copy(); im[:, :4] *= a; im[:, 4:] *= b; e["fraction_site_image_is_site"] = float((R2D.depth(im[:, 4:]) >= -TOL).mean())
                inv = Q.copy(); inv[:, :4] /= a; inv[:, 4:] /= b; e["fraction_site_preimage_is_site"] = float((R2D.depth(inv[:, 4:]) >= -TOL).mean())
            S6[nme] = e
    out["S6"] = dict(root_basis_gram_det_is_1=Mb is not None, variants=S6); print("S6", S6)
    out["seconds"] = time.time() - t0; open(A_.out, "w").write(json.dumps(out, indent=1)); print("wrote", A_.out, f"{out['seconds']:.0f} s"); return 0


if __name__ == "__main__":
    sys.exit(main())
