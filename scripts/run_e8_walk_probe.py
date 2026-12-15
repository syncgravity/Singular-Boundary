#!/usr/bin/env python3
"""E8-X-WALK-PROBE: multi-hop walk counts and directional (angular) neighbour and failure-set invariants as predictors of the equal-|y|^2 variation of q4, q6, q8;
and a separate look at the two class keys that hold more than one G-orbit.

DOMAIN.  The 255-class table of E8-X-INVARIANTS, representatives from research/evidence/PF_E8X_GRAV_R2D_REPS_<tag>.json, the group of E8-X-SYMMETRY, the ORB features of
E8-X-ORBIT-SIGNATURES (recomputed here by importing that script), and the neighbour rule of E8-X-GRAV-R2D.  No gauge action, limit or gap statement is made.
The hypotheses tested (angular arrangement inside W, multi-hop branching) are working hypotheses; the identity q4/q2 = cos 36 deg = phi/2 is NOT tested because its definition for this operator is not fixed in the record.

PRE-REGISTERED DEFINITIONS (fixed before the first run; later changes only as dated amendments).
 Ball: the 3-hop ball of the site in the model-set neighbour graph (R2D.ball, links de-duplicated); adjacency A; a_k = A^k e_0 (k = 0..3).
 WALK   closed-walk counts w_l = (A^l)_{00} for l = 3, 4, 5, 6 (from a_i . a_j with i + j = l; w_2 = degree) as natural logs; clustering = w_3 / (d (d - 1));
        sphere sizes |S_2|, |S_3| (graph distance exactly 2, 3); mean and standard deviation of the degrees of the sites at distance 3.
 DIR    neighbour directions: with alpha_par, alpha_perp the parallel and perpendicular parts of the d links at the site: sorted eigenvalues (4 each) of
        (1/d) sum alpha_par alpha_par^T and of (1/d) sum alpha_perp alpha_perp^T; sorted singular values (4) of (1/d) sum alpha_par alpha_perp^T; mean of (u.v)^2 and (u.v)^4
        over distinct pairs of unit parallel directions; an 8-bin histogram (fractions) of the pair cosines on [-1, 1].
 FAIL   failing roots F = {alpha : y + alpha_perp not in W} (240 - d of them): sorted eigenvalues (4) of (1/|F|) sum alpha_perp alpha_perp^T over F (0 if F is empty);
        c_nb, c_fail_mean, c_fail_max = mean cosine of y with the link directions alpha_perp, and mean and maximum cosine of y with the failing alpha_perp (0 when |y| < 1e-9);
        cy_mean, cy_min, cy_max = mean, min, max cosine between y and the unit normals of the facets within 0.10 of the nearest facet.
 All are functions of (x, y) built from G-equivariant objects, so they must be orbit invariants.  Gate W1: two representatives agree to 1e-9 relative on every class with a second
   representative whose index is a multiple of 8 (NB: ball and eigen computations are exact to about 1e-12).  A failing class is flagged and listed.
 Test (same machinery as E8-X-TIE-ABLATION / E8-X-ORBIT-SIGNATURES): group-demeaned q, ridge 1, leave-one-group-out over the 74 equal-|y|^2 groups, W = within-group variance explained.
   Base = ALL(19) + ORB(17).  Gain of a block = W(base + block) - W(base); null = rows of the block permuted across classes (500 permutations, seed 20261218); p = (1 + #{gain_null >= gain}) / 501.
   Blocks: WALK, DIR, FAIL, NEW = all three.  Labels (fixed) per ratio on NEW: EXPLAINED iff W(base+NEW) >= 0.9 and p < 0.01; PARTIAL iff gain >= 0.10 and p < 0.01; else NO_GAIN.
   Sensitivity (fixed): the same test without the two multi-orbit keys.  The 17 sub-groups sharing |y|^2 and Omega: for all pairs inside them the Pearson correlation of the predicted and
   actual within-pair difference of q and the number of pairs with the correct sign, for the base model and for base+NEW (descriptive only).
 Multi-orbit keys (|x|^2 = 207.7536, degree 74; |x|^2 = 243.6421, degree 71): their six stored representatives (research/evidence/PF_E8X_GRAV_R2D_MULTIORBIT_REPS_<tag>.json) are grouped into
   G-orbits by (g_site, rounded facet-depth spectrum); for every distinct orbit the exact moments m2..m8 (R2D.moments, 4 hops) and the ratios q4, q6, q8 are computed and all features above.
   Verdict per key: SINGLE_VALUED_q iff the relative spread of q4, q6, q8 across its orbits is below 1e-9; otherwise Q_DIFFERS_BETWEEN_ORBITS (the class key of R2D would then merge orbits that D1 did not separate).
AMENDMENT 2026-12-15 (after the first run, whose output is kept as PF_E8X_WALK_PROBE_FIRSTRUN_<tag>.json/.log): gate W1 failed on 31 classes, and only for the eight cosine-histogram
   bins ch0-ch7: pair cosines sit exactly on bin edges (for example 0, +-0.5, +-1) and rounding at 1e-16 moves a pair to the neighbouring bin, so the histogram is not a robust invariant.
   Every other feature passed W1 on every class tested.  The consequence of the gate is applied at the feature level: with --drop-failed (default) every feature that fails W1 on any
   class is removed from DIR and the tests are run again; the first-run results with the histogram are reported as first-run results and not used for the labels.
   The multi-orbit key analysis found that the 243.64 key splits into three G-orbits of sizes 7200, 2400, 3600; this changes no definition above.
USAGE   python3 run_e8_walk_probe.py [--tag 2026_12_14] [--workers 2]
"""
import argparse, importlib.util, json, os, sys, time
from multiprocessing import Pool
import numpy as np
import scipy.sparse as sps
from scipy.sparse.csgraph import shortest_path
from scipy.stats import pearsonr

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ORBM = _load("orb", "run_e8_orbit_signatures.py"); TIE = ORBM.TIE; SYM = ORBM.SYM; R2D = ORBM.R2D
WALK = ["lw3", "lw4", "lw5", "lw6", "clust", "s2", "s3", "d3_mean", "d3_std"]
DIR = [f"dpar{i}" for i in range(4)] + [f"dperp{i}" for i in range(4)] + [f"dx{i}" for i in range(4)] + ["cos2", "cos4"] + [f"ch{i}" for i in range(8)]
FAIL = [f"fe{i}" for i in range(4)] + ["c_nb", "c_fail_mean", "c_fail_max", "cy_mean", "cy_min", "cy_max"]
NEWF = WALK + DIR + FAIL
T = 1e-9


def features(rep):
    D = R2D.load_inputs(); R8, RA, RP, nrm, bb = D["R8"], D["RA"], D["RP"], D["nrm"], D["bb"]; rep = np.asarray(rep, float); x0, y0 = rep[:4], rep[4:]
    nd, Ei, Ej = R2D.ball(x0, y0, 3); n = len(nd); Am = sps.coo_matrix((np.ones(len(Ei) * 2), (np.r_[Ei, Ej], np.r_[Ej, Ei])), shape=(n, n)).tocsr(); Am.data[:] = 1
    e0 = np.zeros(n); e0[0] = 1; a = [e0]
    for _ in range(3): a.append(Am @ a[-1])
    d = float(a[1] @ a[1]); w = {3: a[1] @ a[2], 4: a[2] @ a[2], 5: a[2] @ a[3], 6: a[3] @ a[3]}
    dist = shortest_path(Am, unweighted=True, indices=0); s2 = float((dist == 2).sum()); s3 = float((dist == 3).sum()); Y3 = nd[dist == 3][:, 4:]; d3 = R2D.degrees(Y3).astype(float)
    f = dict(lw3=np.log(w[3]), lw4=np.log(w[4]), lw5=np.log(w[5]), lw6=np.log(w[6]), clust=w[3] / (d * (d - 1)), s2=s2, s3=s3, d3_mean=d3.mean(), d3_std=d3.std())
    nb = nd[dist == 1]; ap, aq = nb[:, :4] - x0, nb[:, 4:] - y0
    ep = np.sort(np.linalg.eigvalsh(ap.T @ ap / len(ap)))[::-1]; eq = np.sort(np.linalg.eigvalsh(aq.T @ aq / len(aq)))[::-1]; sv = np.sort(np.linalg.svd(ap.T @ aq / len(ap), compute_uv=False))[::-1]
    u = ap / np.linalg.norm(ap, axis=1)[:, None]; C = u @ u.T; iu = np.triu_indices(len(u), 1); cp = C[iu]; h, _ = np.histogram(cp, bins=8, range=(-1, 1)); h = h / h.sum()
    for i in range(4): f[f"dpar{i}"] = ep[i]; f[f"dperp{i}"] = eq[i]; f[f"dx{i}"] = sv[i]
    f["cos2"] = float((cp ** 2).mean()); f["cos4"] = float((cp ** 4).mean())
    for i in range(8): f[f"ch{i}"] = float(h[i])
    inW = R2D.depth(y0[None, :] + RP) >= -T; F = RP[~inW]; ny = np.linalg.norm(y0)
    if len(F): ef = np.sort(np.linalg.eigvalsh(F.T @ F / len(F)))[::-1]
    else: ef = np.zeros(4)
    for i in range(4): f[f"fe{i}"] = ef[i]
    cosy = lambda V: (V @ y0) / (np.linalg.norm(V, axis=1) * ny) if ny > T and len(V) else np.zeros(max(len(V), 1))
    cn = cosy(RP[inW]); cf = cosy(F) if len(F) else np.zeros(1)
    f.update(c_nb=float(cn.mean()), c_fail_mean=float(cf.mean()), c_fail_max=float(cf.max()))
    tt = -(y0 @ nrm.T + bb); idx = np.where(tt <= tt.min() + 0.10)[0]; N = nrm[idx] / np.linalg.norm(nrm[idx], axis=1)[:, None]
    cy = (N @ y0) / ny if ny > T else np.zeros(len(idx)); f.update(cy_mean=float(cy.mean()), cy_min=float(cy.min()), cy_max=float(cy.max()))
    return {k: float(v) for k, v in f.items()}


def task(a):
    i, rep0, rep1 = a; f0 = features(rep0); bad = []
    if rep1 is not None and i % 8 == 0:
        f1 = features(rep1); bad = [k for k in f0 if abs(f0[k] - f1[k]) > 1e-9 * max(1.0, abs(f0[k]))]
    return dict(i=i, feats=f0, w1_bad=bad)


def run_tests(tab, X0, XO, XN, tg, Q, nnull, seed):
    rng = np.random.default_rng(seed); out = {}; XB = np.c_[X0, XO]
    blocks = dict(WALK=[NEWF.index(f) for f in WALK if f in NEWF], DIR=[NEWF.index(f) for f in DIR if f in NEWF], FAIL=[NEWF.index(f) for f in FAIL if f in NEWF], NEW=list(range(len(NEWF))))
    for qn, q in Q.items():
        Wb = TIE.logo_W(XB, q, tg)[0]; out[qn] = dict(W_base=float(Wb), W_ALL_only=float(TIE.logo_W(X0, q, tg)[0]), W_NEW_alone=float(TIE.logo_W(XN, q, tg)[0]), blocks={})
        for b, ix in blocks.items():
            W = TIE.logo_W(np.c_[XB, XN[:, ix]], q, tg)[0]; gain = W - Wb; c = 0
            for _ in range(nnull):
                P = XN[rng.permutation(len(XN))][:, ix]; c += (TIE.logo_W(np.c_[XB, P], q, tg)[0] - Wb) >= gain
            out[qn]["blocks"][b] = dict(W=float(W), gain=float(gain), p_gain=(c + 1) / (nnull + 1))
        nw = out[qn]["blocks"]["NEW"]; out[qn]["label"] = "EXPLAINED" if (nw["W"] >= 0.9 and nw["p_gain"] < 0.01) else ("PARTIAL" if (nw["gain"] >= 0.10 and nw["p_gain"] < 0.01) else "NO_GAIN")
        pred, qd = TIE.logo_pred(np.c_[XB, XN], q, tg); sp = [float(((qd[g] - pred[g]).max() - (qd[g] - pred[g]).min()) / q[g].mean()) for g in tg]; out[qn]["max_resid_spread_base+NEW"] = max(sp)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--workers", type=int, default=2); ap.add_argument("--nnull", type=int, default=500); ap.add_argument("--no-drop", action="store_true"); A = ap.parse_args(); t0 = time.time()
    D = R2D.load_inputs(); nrm, bb = D["nrm"], D["bb"]; _, stab = SYM.find_stab(D["RA"], D["RP"])
    reps = {tuple(c["key"]): c for c in json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]}
    J = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json"))); tab = J["table"]; out = dict(schema="E8-X-WALK-PROBE/1", tag=A.tag, n_rows=len(tab))
    for r in tab:
        c = reps[(r["x2"], r["y2"], r["omega"], r["degree"])]; f, gy, gs = ORBM.signature(c["reps"][0], stab, nrm, bb); r.update(f); r["n_orbits"] = c["count"] * gs / 14400.0
    cache = os.path.join(EV, f"PF_E8X_WALK_PROBE_FEATURES_{A.tag}.json")
    if os.path.exists(cache): res = json.load(open(cache))["features"]; print("features loaded from cache")
    else:
        jobs = [(i, reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"][0], (reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"] + [None, None])[1]) for i, r in enumerate(tab)]
        with Pool(A.workers) as P: res = P.map(task, jobs, chunksize=2)
        open(cache, "w").write(json.dumps(dict(schema="E8-X-WALK-PROBE-features/1", features=res, seconds=time.time() - t0)))
        print(f"features computed for {len(res)} classes in {time.time() - t0:.0f} s")
    bad = [[tab[r["i"]]["x2"], tab[r["i"]]["degree"], r["w1_bad"]] for r in res if r["w1_bad"]]; out["W1_failures"] = bad; print("W1 failures:", len(bad), bad[:4])
    for r, e in zip(tab, res): r.update(e["feats"])
    global NEWF
    failed = sorted({k for e in res for k in e["w1_bad"]}); out["W1_failed_features"] = failed
    if not A.no_drop and failed: NEWF = [f for f in NEWF if f not in failed]; print("dropping features that fail W1:", failed)
    ALL = TIE.ALL; ORB = ORBM.ORB; Q = {k: np.array([r[k] for r in tab]) for k in ("q4", "q6", "q8")}; tg = TIE.tie_groups(tab)
    X0 = np.array([[r[f] for f in ALL] for r in tab], float); XO = np.array([[r[f] for f in ORB] for r in tab], float); XN = np.array([[r[f] for f in NEWF] for r in tab], float)
    out["tests"] = run_tests(tab, X0, XO, XN, tg, Q, A.nnull, 20261218)
    for qn, v in out["tests"].items():
        print(f"{qn}: base W {v['W_base']:.3f} | NEW alone {v['W_NEW_alone']:.3f} | " + " | ".join(f"+{b} {x['W']:.3f} (gain {x['gain']:+.3f}, p {x['p_gain']:.3f})" for b, x in v["blocks"].items()) + f" -> {v['label']}; max resid {v['max_resid_spread_base+NEW']:.3f}")
    # sensitivity without multi-orbit keys
    keep = np.array([abs(r["n_orbits"] - round(r["n_orbits"])) < 1e-9 for r in tab]); sub = [r for r, k in zip(tab, keep) if k]
    tg2 = TIE.tie_groups(sub); Q2 = {k: v[keep] for k, v in Q.items()}; out["tests_without_multiorbit_keys"] = run_tests(sub, X0[keep], XO[keep], XN[keep], tg2, Q2, A.nnull, 20261218); out["n_rows_without_multiorbit"] = int(keep.sum())
    for qn, v in out["tests_without_multiorbit_keys"].items(): print(f"[no multi-orbit, n={int(keep.sum())}] {qn}: base {v['W_base']:.3f}; +NEW {v['blocks']['NEW']['W']:.3f} (gain {v['blocks']['NEW']['gain']:+.3f}, p {v['blocks']['NEW']['p_gain']:.3f}) -> {v['label']}")
    # 17 sub-groups
    subg = {}
    for i, r in enumerate(tab): subg.setdefault((r["y2"], round(r["omega"], 6)), []).append(i)
    subg = [v for v in subg.values() if len(v) >= 2]; pairs = [(g[a], g[b]) for g in subg for a in range(len(g)) for b in range(a + 1, len(g))]; P17 = {"n_pairs": len(pairs)}
    for qn, q in Q.items():
        P17[qn] = {}
        for lab, XM in (("base", np.c_[X0, XO]), ("base+NEW", np.c_[X0, XO, XN])):
            pred, qd = TIE.logo_pred(XM, q, tg); dp = np.array([pred[i] - pred[j] for i, j in pairs]); da = np.array([q[i] - q[j] for i, j in pairs])
            P17[qn][lab] = dict(pearson_r=float(pearsonr(dp, da)[0]), sign_correct=int((np.sign(dp) == np.sign(da)).sum()))
        print(f"17-subgroup pairs {qn}: base r={P17[qn]['base']['pearson_r']:+.2f} sign {P17[qn]['base']['sign_correct']}/{len(pairs)} | +NEW r={P17[qn]['base+NEW']['pearson_r']:+.2f} sign {P17[qn]['base+NEW']['sign_correct']}/{len(pairs)}")
    out["subgroup_pairs"] = P17
    # multi-orbit keys
    mo = json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_MULTIORBIT_REPS_{A.tag}.json")))["classes"]; M = []
    for c in mo:
        orbits = {}
        for rep in c["reps"]:
            f, gy, gs = ORBM.signature(rep, stab, nrm, bb); k = (gs, round(f["sp_mean"], 6), round(f["sp_std"], 6)); orbits.setdefault(k, rep)
        ent = []
        for k, rep in orbits.items():
            m = R2D.moments(np.asarray(rep[:4]), np.asarray(rep[4:]), 4); q4, q6, q8 = m[1] / m[0] ** 2, m[2] / m[0] ** 3, m[3] / m[0] ** 4
            ent.append(dict(g_site=k[0], orbit_size=14400 // k[0], m2=m[0], q4=q4, q6=q6, q8=q8, features=features(rep)))
        spread = {q: float((max(e[q] for e in ent) - min(e[q] for e in ent)) / np.mean([e[q] for e in ent])) for q in ("q4", "q6", "q8")}
        M.append(dict(key=c["key"], count=c["count"], n_reps=len(c["reps"]), n_distinct_orbits_seen=len(ent), orbit_sizes=[e["orbit_size"] for e in ent], sum_orbit_sizes=int(sum(e["orbit_size"] for e in ent)),
                      q_spread_across_orbits=spread, verdict="SINGLE_VALUED_q" if max(spread.values()) < 1e-9 else "Q_DIFFERS_BETWEEN_ORBITS", orbits=ent))
        print("multi-orbit key", c["key"], "orbits seen", len(ent), "sizes", [e["orbit_size"] for e in ent], "sum", sum(e["orbit_size"] for e in ent), "of", c["count"], "| q spread", {k: f"{v:.2e}" for k, v in spread.items()}, "->", M[-1]["verdict"])
    out["multi_orbit_keys"] = M; out["seconds"] = time.time() - t0; path = os.path.join(EV, f"PF_E8X_WALK_PROBE_{A.tag}.json"); open(path, "w").write(json.dumps(out)); print("wrote", path, f"{out['seconds']:.0f} s"); return 0


if __name__ == "__main__":
    sys.exit(main())
