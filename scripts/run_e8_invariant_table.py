#!/usr/bin/env python3
"""E8-X-INVARIANTS: first-wave orbit-invariant table for the E8 -> H4+H4' model set, and an explanatory-power test on q4, q6, q8.

DOMAIN.  The 256 orbit-class keys of E8-X-GRAV-R2D (|x|^2, |y|^2, Omega, degree) with their exact moment ratios q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4.
Per class, invariants are computed on stored representative sites (research/evidence/PF_E8X_GRAV_R2D_REPS_2026_12_14.json) by the same neighbour rule as R2D
('site + root alpha is a site iff y + alpha_perp lies in the closed window W', 1200 facets, tolerance 1e-9).  No continuum, gauge, reflection or gap statement is made or tested.

PRE-REGISTERED DEFINITIONS (fixed before the first run; later changes only as dated amendments below).
 Feature groups, all functions of the site's position y in the window and of the model-set neighbour graph, so all should be constant on a 2I x 2I orbit:
  BASE   degree d, Omega = depth(y)/r_in, |y|^2, |x|^2 (the class key).
  NB1    over the d neighbours of the site: mean, std, min, max of their degrees; fraction of neighbours with Omega = 0 (on dW); mean neighbour Omega.
  NB2    over the DISTINCT sites at graph distance exactly 2 (not the site, not a 1-neighbour; sites identified by (x,y) rounded to 1e-6): count, mean and std of their
         degrees, fraction on dW, mean Omega.
  DEPTH  G-invariant boundary-distance profile from the 1200 facet depths t_i(y) = -(n_i . y + b_i) sorted ascending (t_1 = Omega r_in): gap2 = (first depth larger than
         t_1 + 1e-9) - t_1; ncontact = #{i : t_i <= t_1 + 1e-9}; p12 = mean(t_1..t_12) - t_1; p60 = mean(t_1..t_60) - t_1; med = median(t_i) - t_1.
         The raw coordinates of y are NOT orbit invariants (G rotates y), so 'full x_perp' enters only through |y|^2 (BASE) and this profile.
 Orbit-invariance gate (G1): every feature of rep 0 and rep 1 must agree to relative 1e-9 (NB2 only for every 8th class in key order, counting from 0).  Classes with one stored representative (orbit size 1) have G1 satisfied trivially and are counted as single_rep.  A class failing G1
   is flagged and excluded from all tests, with its reason listed; the single R2D-split key is excluded a priori (its two orbits share one key; the table cannot assign reps).
 Analysis table = all non-excluded rows; q's come from the R2D class table.
 Tests.  Targets q4, q6, q8 (each separately).  10-fold cross-validation grouped by equal |y|^2 (4 decimals; seed 20261215); OLS on standardized columns with ridge 1e-3.
  Models:  M0 [d, d^2]; M1 M0+Omega; M2 M0+|y|^2; M3 M0+Omega+|y|^2+|x|^2; M4 M3+NB1; M5 M4+NB2; M6 M5+DEPTH; M7 M0+NB1+NB2+DEPTH' (no Omega, |y|^2, |x|^2;
  DEPTH' = p12, p60, med only); M8 M0+NB1.  Reported: out-of-fold R^2 (pooled).
  A. Reproduction: within-degree pooled rank correlation of q with Omega on the analysis table (families with >= 3 classes), permutation nperm=20000, seed 20261212;
     R2D values (-0.42, -0.69, -0.75) must be reproduced within 0.05, else REPRO_FAIL is printed and flagged.
  B. Absorption of the Omega trend.  For model k in {MB, M8, M7} (MB = M0 + |y|^2 + |x|^2, a baseline without Omega) let r = q - out-of-fold prediction of model k;
     compute the within-degree pooled rank correlation of r with Omega (families with >= 3 classes), permutation p.  Label per ratio:
     EXPLAINED iff |rho(M7)| < 0.15 and p(M7) >= 0.01; PARTIAL iff |rho(M7)| <= 0.5 |rho(MB)| and not EXPLAINED; else NOT_EXPLAINED.
     Because Omega is a function of depth and depth is partially encoded in DEPTH' (p12, p60, med are offsets from t_1 and not equal to it), a small residual correlation is evidence
     that these profiles carry the Omega information, not that Omega has a separate cause.  The statement is limited to that.
  C. R2E split.  Tie groups = equal |y|^2 (4 decimals), >= 2 classes in the analysis table.  For each model, within-group variance explained
     W = 1 - SSE_w(q - oof_pred) / SSE_w(q), SSE_w = sum over tie groups of squared deviation from the group mean.  Label (model M6): EXPLAINED_WITHIN_TIES iff W >= 0.9 for the ratio and
     max relative residual spread over groups < 1%; PARTIAL iff W >= 0.5; else NOT_EXPLAINED.  The groups with the largest residual spread are listed (what remains unexplained).
  D. Collision check.  Rows with identical rounded (6 d.p.) vectors of [d, Omega, NB1, NB2, DEPTH] (|x|^2 and |y|^2 excluded) whose q differs by relative > 1e-9: if any, INVARIANTS_INSUFFICIENT.
     No collision does not prove sufficiency: with continuous features collisions are expected to be rare.
 AMENDMENT 2026-12-15 (after the first run; no gate or threshold changed): gap2 is undefined when all 1200 facets are equidistant from y (the origin, Omega = 1, all depths equal);
   the first run returned NaN there and made M6 uncomputable.  gap2 is set to 0 for such a class (no gap above the minimum) and the affected keys are listed in the output.
 No gate or label threshold is changed after a run.  The table is written to research/evidence/PF_E8X_INVARIANTS_<date>.json and a text log is printed.
USAGE   python3 run_e8_invariant_table.py [--tag 2026_12_14] [--nperm 20000] [--workers 2] [--features-only]
"""
import argparse, importlib.util, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
_s = importlib.util.spec_from_file_location("r2d", os.path.join(HERE, "run_e8_boundary_hierarchy_r2d.py")); R2D = importlib.util.module_from_spec(_s); _s.loader.exec_module(R2D)
FEATS = ["nb1_mean", "nb1_std", "nb1_min", "nb1_max", "nb1_fracdW", "nb1_omega",
         "nb2_count", "nb2_mean", "nb2_std", "nb2_fracdW", "nb2_omega",
         "gap2", "ncontact", "p12", "p60", "med"]
T = 1e-9


def site_features(s, with_nb2):
    D = R2D.load_inputs(); R8, RP, rin = D["R8"], D["RP"], D["rin"]; s = np.asarray(s, float); y = s[4:]
    t = -(y @ D["nrm"].T + D["bb"]); ts = np.sort(t); t1 = ts[0]
    gt = ts[ts > t1 + T]; gap2 = float(gt[0] - t1) if len(gt) else float("nan")
    f = dict(gap2=gap2, ncontact=float((ts <= t1 + T).sum()), p12=float(ts[:12].mean() - t1), p60=float(ts[:60].mean() - t1), med=float(np.median(ts) - t1))
    ok = R2D.depth(y[None, :] + RP) >= -T; Nb = s[None, :] + R8[ok]; Yn = Nb[:, 4:]
    dn = R2D.degrees(Yn).astype(float); on = np.clip(R2D.depth(Yn) / rin, 0, None)
    f.update(nb1_mean=dn.mean(), nb1_std=dn.std(), nb1_min=dn.min(), nb1_max=dn.max(), nb1_fracdW=float((on < T).mean()), nb1_omega=float(on.mean()))
    f["degree_check"] = int(ok.sum())
    if with_nb2:
        key = lambda C: [tuple(r) for r in np.rint(C * 1e6).astype(np.int64)]
        known = set(key(s[None, :])) | set(key(Nb))
        cand = (Nb[:, None, :] + R8[None, :, :]).reshape(-1, 8); cand = cand[R2D.depth(cand[:, 4:]) >= -T]
        ck = key(cand); seen = {}
        for k, c in zip(ck, cand):
            if k not in known and k not in seen: seen[k] = c
        S2 = np.array(list(seen.values())); d2 = R2D.degrees(S2[:, 4:]).astype(float); o2 = np.clip(R2D.depth(S2[:, 4:]) / rin, 0, None)
        f.update(nb2_count=float(len(S2)), nb2_mean=d2.mean(), nb2_std=d2.std(), nb2_fracdW=float((o2 < T).mean()), nb2_omega=float(o2.mean()))
    return f


def task(a):
    i, key, reps, split = a; t0 = time.time()
    if split: return dict(i=i, key=key, excluded="split key", feats=None)
    f0 = site_features(reps[0], True)
    single = len(reps) < 2; f1 = f0 if single else site_features(reps[1], i % 8 == 0)
    bad = []
    for k in f1:
        if k in f0 and abs(f0[k] - f1[k]) > 1e-9 * max(1.0, abs(f0[k])): bad.append(k)
    return dict(i=i, key=key, excluded=("G1 fail: " + ",".join(bad)) if bad else None, feats=f0, g1_nb2_checked=bool(i % 8 == 0 and not single), single_rep=single, seconds=time.time() - t0)


# ------------------------------------------------------------------ statistics
def design(rows, cols):
    X = np.array([[r[c] for c in cols] for r in rows], float); mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1; return (X - mu) / sd


def oof(X, q, groups, seed, folds=10):
    n = len(q); ug = np.unique(groups); rng = np.random.default_rng(seed); perm = rng.permutation(len(ug)); fold_of = {g: k % folds for k, g in zip(range(len(ug)), ug[perm])}
    f = np.array([fold_of[g] for g in groups]); pred = np.zeros(n); A = np.c_[np.ones(n), X]
    for k in range(folds):
        tr, te = f != k, f == k; M = A[tr]; P = np.eye(A.shape[1]) * 1e-3; P[0, 0] = 0
        co = np.linalg.solve(M.T @ M + P, M.T @ q[tr]); pred[te] = A[te] @ co
    return pred


def r2(q, p): return float(1 - np.sum((q - p) ** 2) / np.sum((q - q.mean()) ** 2))


def within_var_explained(q, pred, groups):
    ug = np.unique(groups); num = den = 0.0
    for g in ug:
        m = groups == g
        if m.sum() < 2: continue
        num += np.sum(((q[m] - pred[m]) - (q[m] - pred[m]).mean()) ** 2); den += np.sum((q[m] - q[m].mean()) ** 2)
    return float(1 - num / den) if den > 0 else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--nperm", type=int, default=20000)
    ap.add_argument("--workers", type=int, default=2); ap.add_argument("--features-only", action="store_true"); ap.add_argument("--cache", default=None); A = ap.parse_args()
    reps = json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]
    rows = [json.loads(l) for l in open(os.path.join(EV, f"PF_E8X_GRAV_R2D_CLASSES_{A.tag}.jsonl"))]
    cache = A.cache or os.path.join(EV, f"PF_E8X_INVARIANTS_FEATURES_{A.tag}.json")
    if os.path.exists(cache):
        res = json.load(open(cache))["features"]; print("features loaded from", cache)
    else:
        nsub = {}
        for r in rows: k = (r["x2"], r["y2"], r["omega"], r["degree"]); nsub[k] = nsub.get(k, 0) + 1
        jobs = [(i, c["key"], c["reps"], nsub[tuple(c["key"])] > 1) for i, c in enumerate(reps)]; t0 = time.time()
        with Pool(A.workers) as P: res = P.map(task, jobs, chunksize=2)
        open(cache, "w").write(json.dumps(dict(schema="E8-X-INVARIANTS-features/1", features=res, seconds=time.time() - t0)))
        print(f"features computed for {len(res)} keys in {time.time() - t0:.0f} s")
    nang = [r["key"] for r in res if r["feats"] and r["feats"]["gap2"] != r["feats"]["gap2"]]
    for r in res:
        if r["feats"] and r["feats"]["gap2"] != r["feats"]["gap2"]: r["feats"]["gap2"] = 0.0
    print("gap2 undefined -> 0 for", nang)
    exc = [(r["key"], r["excluded"]) for r in res if r["excluded"]]; ok = {tuple(r["key"]): r["feats"] for r in res if not r["excluded"]}
    print(f"G1/ split exclusions: {len(exc)}", exc); nb2c = sum(1 for r in res if r.get("g1_nb2_checked")); print("NB2 G1 checked on", nb2c, "classes")
    if A.features_only: return 0
    tab = []
    for r in rows:
        k = (r["x2"], r["y2"], r["omega"], r["degree"])
        if k in ok and not r["split"]: tab.append({**r, **ok[k]})
    n = len(tab); print("analysis rows:", n)
    q = {k: np.array([r[k] for r in tab]) for k in ("q4", "q6", "q8")}; grp = np.array([r["y2"] for r in tab])
    for r in tab: r["y2_"] = r["y2"]
    sets = dict(M0=["degree", "degree2"], M1=["degree", "degree2", "omega"], M2=["degree", "degree2", "y2"], M3=["degree", "degree2", "omega", "y2", "x2"],
                MB=["degree", "degree2", "y2", "x2"], M8=["degree", "degree2"] + FEATS[:6])
    nb1, nb2, dp = FEATS[:6], FEATS[6:11], ["gap2", "ncontact", "p12", "p60", "med"]
    sets["M4"] = sets["M3"] + nb1; sets["M5"] = sets["M4"] + nb2; sets["M6"] = sets["M5"] + dp
    sets["M7"] = ["degree", "degree2"] + nb1 + nb2 + ["p12", "p60", "med"]
    for r in tab: r["degree2"] = float(r["degree"]) ** 2
    out = dict(schema="E8-X-INVARIANTS/1", tag=A.tag, n_rows=n, exclusions=exc, gap2_set_zero=nang, G1_nb2_checked=nb2c, models={}, tests={})
    preds = {}
    for m, cols in sets.items():
        X = design(tab, cols); out["models"][m] = dict(cols=cols)
        for qn in q:
            p = oof(X, q[qn], grp, 20261215); preds[(m, qn)] = p
            out["models"][m][qn] = dict(oof_R2=r2(q[qn], p), within_tie_explained=within_var_explained(q[qn], p, grp))
    print("\nOOF R^2 / within-tie variance explained")
    print("model " + " ".join(f"{qn:>16s}" for qn in q))
    for m in sets: print(f"{m:5s} " + " ".join(f"{out['models'][m][qn]['oof_R2']:7.3f}/{(out['models'][m][qn]['within_tie_explained'] or 0):7.3f}" for qn in q))
    # A reproduction
    fams = [L for L in R2D.fam_split(tab).values() if len(L) >= 3]; rng = np.random.default_rng(20261212); A_ = {}
    for qn, ref in (("q4", -0.42), ("q6", -0.69), ("q8", -0.75)):
        p = R2D.pooled(fams, qn, "omega", rng, A.nperm); A_[qn] = dict(**p, r2d_reference=ref, repro_ok=bool(abs(p["pooled_rho"] - ref) <= 0.05))
    out["tests"]["A_reproduction"] = dict(n_families=len(fams), n_classes=sum(len(L) for L in fams), **A_)
    print("\nA reproduction:", {k: (round(v["pooled_rho"], 3), v["perm_p"], v["repro_ok"]) for k, v in A_.items()})
    # B absorption: residual of oof prediction vs Omega within degree
    B = {}
    for qn in q:
        B[qn] = {}
        for m in ("MB", "M8", "M7"):
            for r, v in zip(tab, q[qn] - preds[(m, qn)]): r["res"] = float(v)
            fl = [L for L in R2D.fam_split(tab).values() if len(L) >= 3]; p = R2D.pooled(fl, "res", "omega", np.random.default_rng(20261212), A.nperm); B[qn][m] = p
        rm, r7 = abs(B[qn]["MB"]["pooled_rho"]), abs(B[qn]["M7"]["pooled_rho"])
        lab = "EXPLAINED" if (r7 < 0.15 and B[qn]["M7"]["perm_p"] >= 0.01) else ("PARTIAL" if r7 <= 0.5 * rm else "NOT_EXPLAINED"); B[qn]["label"] = lab
        print(f"B {qn}: resid-vs-Omega pooled rho  MB {B[qn]['MB']['pooled_rho']:+.3f} (p {B[qn]['MB']['perm_p']:.1e})  M8 {B[qn]['M8']['pooled_rho']:+.3f}  M7 {B[qn]['M7']['pooled_rho']:+.3f} (p {B[qn]['M7']['perm_p']:.1e})  -> {lab}")
    out["tests"]["B_absorption"] = B
    # C R2E ties
    ug, cnt = np.unique(grp, return_counts=True); tie = [g for g, c in zip(ug, cnt) if c >= 2]; C = {}
    for qn in q:
        pr = preds[("M6", qn)]; res = q[qn] - pr; W = out["models"]["M6"][qn]["within_tie_explained"]; sp = []
        for g in tie:
            m = grp == g; v = res[m]; mean_q = q[qn][m].mean(); sp.append(dict(y2=float(g), n=int(m.sum()), raw_spread=float((q[qn][m].max() - q[qn][m].min()) / mean_q), resid_spread=float((v.max() - v.min()) / mean_q)))
        mx = max(s["resid_spread"] for s in sp); lab = "EXPLAINED_WITHIN_TIES" if (W is not None and W >= 0.9 and mx < 0.01) else ("PARTIAL" if (W is not None and W >= 0.5) else "NOT_EXPLAINED")
        C[qn] = dict(n_tie_groups=len(tie), within_tie_explained_M6=W, max_resid_spread=mx, median_raw_spread=float(np.median([s["raw_spread"] for s in sp])),
                     median_resid_spread=float(np.median([s["resid_spread"] for s in sp])), worst=sorted(sp, key=lambda s: -s["resid_spread"])[:8], label=lab)
        print(f"C {qn}: tie groups {len(tie)}  M6 within-tie variance explained {W:.3f}  median spread raw {C[qn]['median_raw_spread']:.4f} -> resid {C[qn]['median_resid_spread']:.4f}  max resid {mx:.4f}  -> {lab}")
    out["tests"]["C_R2E_ties"] = C
    # D collisions
    cols = ["degree", "omega"] + FEATS; seen = {}; coll = []
    for r in tab:
        k = tuple(np.round([r[c] for c in cols], 6))
        if k in seen and any(abs(r[x] - seen[k][x]) > 1e-9 * abs(seen[k][x]) for x in ("q4", "q6", "q8")): coll.append([seen[k]["x2"], r["x2"]])
        seen.setdefault(k, r)
    out["tests"]["D_collisions"] = dict(distinct_vectors=len(seen), collisions_with_different_q=len(coll), pairs=coll[:20], label="INVARIANTS_INSUFFICIENT" if coll else "NO_COLLISION_FOUND")
    print("D distinct feature vectors", len(seen), "of", n, "; collisions with different q:", len(coll))
    out["table"] = [{k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in r.items() if k not in ("res", "y2_")} for r in tab]
    path = os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json"); open(path, "w").write(json.dumps(out)); print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
