#!/usr/bin/env python3
"""E8-X-GRAV-R2D: checkpointed, resumable boundary-to-interior hierarchy of the exact E8 -> H4+H4' model set.

SCOPE.  Exact local moments of a lattice operator (the zero-field Dirac operator D0 on the infinite model set) and combinatorial
statistics of the 2I x 2I orbit classes.  NO continuum Yang-Mills, Osterwalder-Schrader positivity, mass-gap or gravity statement.
The Clay Yang-Mills problem is open and unclaimed.  Nothing in this script relaxes any pre-registered E8-X-GRAV-R2C definition.

PRE-REGISTERED DEFINITIONS (written before any R2D run; they may not be changed after a run, only amended in-file with a dated note).
 Model set: sites (x, y) in R^4 x R^4 reached from the origin by the 240 E8 roots (alpha_par, alpha_perp); the neighbour rule is
   "site + root alpha is a site iff y + alpha_perp lies in the closed window W" (1200 facets, 720 vertices, inradius r_in = 0.90918, tolerance 1e-9).
 Class key (unchanged from R2C) = (|x|^2 to 4 decimals, |y|^2 to 4 decimals, Omega to 6 decimals, failure-band degree d), with
   Omega = depth(y)/r_in (clipped at 0) and d = #{roots alpha : y + alpha_perp in W}.  Up to 6 representatives per class (seeded by the key).
 Moments: m_{2k} = ||H^k V||^2 for k = 1..4 (and k = 5 with --with-m10), H = spinor-traced D0 hopping on the 4- (5-) hop ball, links de-duplicated,
   V = identity spinor at the origin of the ball; ratios q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4, q10 = m10/m2^5.
 Gates (unchanged): D1  relative spread of (m2, m4, m6, m8) between the first two representatives < 1e-14 (m10: < 1e-12, else m10 is withheld
   for that class and flagged); D2  |m2 - d| < 1e-9.  If D1 fails the class key merges different orbits: up to six representatives are computed and
   the class is split by clustering on m4 (relative tolerance 1e-9); each split is reported as its own class, flagged 'split'.
 E1  (new, exact) the sites with |x|^2 <= 5.09^2 number exactly 12001 (the independently verified complete patch, E8-X-WINDOW).
 Completeness audit  N(R)/R^4 is recorded at every block bound R = sqrt(X_k).  The enumeration is called STABLE at the final bound iff the last four
   block-bound values lie within 1.5% of their mean; otherwise it is reported as not converged.  'late finds' = sites found in a later block with
   |x|^2 <= an earlier bound; late_finds > 0 at the end means earlier shells were not closed at the time they were recorded.  A radius-restricted
   breadth-first search can miss sites reachable only through larger |x|; this script cannot prove exhaustiveness beyond |x| = 5.09 and says so.
 Hierarchy bands (fixed): B0 Omega < 1e-9 (the locus dW); B1 (0, 0.1]; B2 (0.1, 0.4]; B3 (0.4, 0.7]; B4 > 0.7 (deep interior).  Per band: site count,
   class count, degree range, mean q4/q6/q8, and for B0 the degree histogram and the (|x|^2, |y|^2) orbit list.
 Within-degree tests (R2C definitions, applied separately to families with >= 3, >= 4 and >= 5 classes): per family Spearman rho of q against Omega,
   exact/20000-sample permutation p (seed 20261212); pooled within-degree rank correlation (centred ranks, permutation of Omega inside families, nperm per --nperm);
   controls |y|^2 and |x|^2; share of families with the pooled sign.  Verdict per threshold: CONFIRMED iff for all ratios |pooled rho| >= 0.5, p < 0.01,
   >= 75% of families with the pooled sign and the same sign across ratios; REFUTED-BOUNDED iff all pooled p >= 0.05; otherwise MIXED.  At least 4 families,
   D1 and D2 are required for any verdict, otherwise INCOMPLETE.  Moment progression: |pooled rho| for q4, q6, q8 (q10) and whether it increases strictly.
 Separation of Omega from |y|^2 and |x|^2 (new, fixed here):
   (S1) pooled partial rank correlation of q with Omega inside degree families controlling for the centred ranks of |y|^2 and |x|^2 (OLS residuals,
        permutation of Omega inside families); flagged NOT_SEPARABLE if the covariates explain > 98% of the variance of the centred Omega ranks.
   (S2) cross-degree: q is replaced by its residual after an OLS fit on [1, d, d^2] over all classes; then pooled centred-rank Spearman of the residual with |y|^2
        inside Omega bins of width 0.02 (bins with >= 3 classes) and with Omega inside |y|^2 bins of width 0.04 (bins with >= 3 classes); permutation p inside bins.
        INSUFFICIENT if fewer than 3 eligible bins.
 The cos 36 deg = phi/2 identity is NOT tested here: its definition for this operator is not fixed in the record.  The class table keeps the raw m2..m8 so it can be tested later.

USAGE
  python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir R2D_RUN --max-x2 250 --step-x2 25 --time-limit-sec 36000 [--workers 6] [--with-m10]
  python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir R2D_RUN --resume ...      # continue; same --step-x2 and --with-m10 are required
  python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir R2D_RUN --analyze-only --nperm 20000    # final statistics from whatever is checkpointed
Needs numpy and scipy and the file e8_r2d_inputs.json next to this script (roots, 1200 window facets, gamma matrices).  Output files in the checkpoint dir:
  state.json (progress, block table, N/R^4), blocks/block_XXXX.npz + .json (sites and class table of a block), classes.jsonl (one line per class with moments),
  families_summary.json (statistics; provisional after each block, final with --analyze-only or at completion).
"""
import argparse, itertools, json, os, sys, time
import numpy as np
import scipy.sparse as sps
from scipy.stats import rankdata, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261212
RMAX = 1.21            # > the longest root |alpha_par| = sqrt(1 + sqrt5/5) = 1.2031
T0 = time.time()
_D = None


def load_inputs():
    global _D
    if _D is None:
        z = json.load(open(os.path.join(HERE, "e8_r2d_inputs.json")))
        R8, eq = np.array(z["R8"]), np.array(z["eq"])
        _D = dict(R8=R8, RA=R8[:, :4], RP=R8[:, 4:], nrm=eq[:, :4], bb=eq[:, 4], rin=float(z["rin"]), GAM=np.array(z["GAM_real"]) + 1j * np.array(z["GAM_imag"]))
    return _D


def depth(Y):
    D = load_inputs(); out = np.empty(len(Y))
    for a in range(0, len(Y), 6000):
        out[a:a + 6000] = np.min(-(Y[a:a + 6000] @ D["nrm"].T + D["bb"][None, :]), axis=1)
    return out


def inW(Y):
    return depth(Y) >= -1e-9


def degrees(Y):
    D = load_inputs(); d = np.zeros(len(Y), int)
    for k in range(240):
        d += (depth(Y + D["RP"][k][None, :]) >= -1e-9)
    return d


def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


def atomic_savez(path, **kw):
    tmp = path + ".tmp.npz"
    np.savez(tmp, **kw)
    os.replace(tmp, path)


_mult = np.random.default_rng(7).integers(1, 2**31, size=8, dtype=np.int64)


def hsh(C):
    return (np.rint(C * 1e5).astype(np.int64) * _mult[None, :]).sum(1)


# ------------------------------------------------------------------ enumeration
def enumerate_block(prev_sites, seen, xprev2, xk2, deadline):
    """Breadth-first closure of the window rule inside |x|^2 <= xk2, seeded by the already known sites near the old bound.
    Returns (new_sites, late_mask) or None if the deadline passed (nothing is saved then)."""
    D = load_inputs(); R8 = D["R8"]
    if prev_sites is None:
        frontier = np.zeros((1, 8)); new = [frontier]; seen = hsh(frontier)
    else:
        lo2 = max(0.0, np.sqrt(xprev2) - RMAX) ** 2
        frontier = prev_sites[(prev_sites[:, :4] ** 2).sum(1) >= lo2 - 1e-9]; new = []
    layers = 0
    while len(frontier):
        parts = []; hp = []
        for a in range(0, len(frontier), 5000):
            cand = (frontier[a:a + 5000, None, :] + R8[None, :, :]).reshape(-1, 8)
            cand = cand[(cand[:, :4] ** 2).sum(1) <= xk2 + 1e-9]; cand = cand[depth(cand[:, 4:]) >= -1e-9]
            h = hsh(cand); _, ui = np.unique(h, return_index=True); cand, h = cand[ui], h[ui]
            pos = np.searchsorted(seen, h); pos[pos >= len(seen)] = len(seen) - 1
            isnew = seen[pos] != h
            if hp:
                prior = np.concatenate(hp); isnew &= ~np.isin(h, prior)
            cand, h = cand[isnew], h[isnew]
            if len(cand): parts.append(cand); hp.append(h)
        if not parts: break
        cand = np.concatenate(parts); h = np.concatenate(hp)
        _, ui = np.unique(h, return_index=True); cand, h = cand[ui], h[ui]
        seen = np.union1d(seen, h); new.append(cand); frontier = cand; layers += 1
        print(f"   layer {layers}: +{len(cand)} sites  ({int(time.time() - T0)} s)", flush=True)
        if time.time() > deadline: return None
    S = np.concatenate(new) if new else np.zeros((0, 8))
    late = (S[:, :4] ** 2).sum(1) <= xprev2 + 1e-9 if prev_sites is not None else np.zeros(len(S), bool)
    return S, int(late.sum()), seen


def classify(S):
    D = load_inputs(); X, Y = S[:, :4], S[:, 4:]
    x2 = (X ** 2).sum(1); y2 = (Y ** 2).sum(1); om = np.clip(depth(Y) / D["rin"], 0, None); deg = degrees(Y)
    key = np.c_[np.round(x2, 4), np.round(y2, 4), np.round(om, 6), deg]
    u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); order = np.argsort(inv, kind="stable")
    starts = np.r_[0, np.cumsum(cnt)]; classes = []
    for c in range(len(u)):
        mem = order[starts[c]:starts[c + 1]]
        rng = np.random.default_rng([SEED, int(round(u[c][0] * 1e4)), int(round(u[c][1] * 1e4)), int(u[c][3])])
        pick = rng.choice(mem, size=min(6, len(mem)), replace=False)
        classes.append(dict(key=[float(u[c][0]), float(u[c][1]), float(u[c][2]), int(u[c][3])], count=int(cnt[c]), reps=S[pick].tolist()))
    return classes


# ------------------------------------------------------------------ moments (R2C definition)
def ball(x0, y0, K):
    D = load_inputs(); RA, RP = D["RA"], D["RP"]
    nodes = [np.r_[x0, y0]]; key = lambda c: tuple(np.round(c * 1e6).astype(np.int64)); idx = {key(nodes[0]): 0}
    Ei = []; Ej = []; frontier = [0]
    for h in range(K):
        new = []
        for a in range(0, len(frontier), 400):
            fr = np.array(frontier[a:a + 400]); C = np.array([nodes[i] for i in fr])
            Yc = (C[:, None, 4:] + RP[None, :, :]).reshape(-1, 4); ok = inW(Yc).reshape(len(fr), 240)
            for r, i in enumerate(fr):
                for k in np.where(ok[r])[0]:
                    c = nodes[i] + np.r_[RA[k], RP[k]]; kk = key(c)
                    if kk not in idx: idx[kk] = len(nodes); nodes.append(c); new.append(idx[kk])
                    Ei.append(i); Ej.append(idx[kk])
        frontier = new
    pr = np.unique(np.sort(np.stack([np.array(Ei), np.array(Ej)], 1), axis=1), axis=0)
    return np.array(nodes), pr[:, 0], pr[:, 1]


def moments(x0, y0, kmax):
    D = load_inputs(); GAM = D["GAM"]
    nd, Ei, Ej = ball(x0, y0, kmax); Xs = nd[:, :4]; n = len(nd); d = Xs[Ej] - Xs[Ei]
    nh = d / np.linalg.norm(d, axis=1)[:, None]; blk = 0.5j * np.einsum("kc,cab->kab", nh, GAM); ar = np.arange(4)
    rows = np.concatenate([(4 * Ei[:, None, None] + ar[None, :, None] + 0 * ar[None, None, :]).ravel(), (4 * Ej[:, None, None] + ar[None, :, None] + 0 * ar[None, None, :]).ravel()])
    cols = np.concatenate([(4 * Ej[:, None, None] + 0 * ar[None, :, None] + ar[None, None, :]).ravel(), (4 * Ei[:, None, None] + 0 * ar[None, :, None] + ar[None, None, :]).ravel()])
    vals = np.concatenate([blk.ravel(), blk.conj().transpose(0, 2, 1).ravel()])
    H = sps.coo_matrix((vals, (rows, cols)), shape=(4 * n, 4 * n)).tocsr(); H.sum_duplicates()
    V = np.zeros((4 * n, 4), complex); V[:4, :] = np.eye(4); cur = V; out = []
    for k in range(1, kmax + 1):
        cur = H @ cur; out.append(float((np.abs(cur) ** 2).sum()))
    return out


def class_task(args):
    cls, with_m10 = args; kmax = 5 if with_m10 else 4; key = cls["key"]; reps = np.array(cls["reps"]); t = time.time()
    mo = np.array([moments(r[:4], r[4:], kmax) for r in reps[:2]])
    spread = float(np.max(np.abs(mo[0, :4] - mo[-1, :4]) / np.abs(mo[0, :4]))) if len(mo) > 1 else 0.0
    spread10 = float(abs(mo[0, 4] - mo[-1, 4]) / abs(mo[0, 4])) if (with_m10 and len(mo) > 1) else 0.0
    split = False; groups = [(mo[0], len(mo))]
    if spread >= 1e-14 and len(reps) > 2:
        split = True; mo = np.array([moments(r[:4], r[4:], kmax) for r in reps]); groups = []; used = np.zeros(len(mo), bool)
        for i in range(len(mo)):
            if used[i]: continue
            g = np.abs(mo[:, 1] - mo[i, 1]) / mo[i, 1] < 1e-9; used |= g; groups.append((mo[i], int(g.sum())))
    res = []
    for gi, (m, ng) in enumerate(groups):
        r = dict(x2=key[0], y2=key[1], omega=key[2], degree=key[3], n_sites=cls["count"], sub=gi, split=split, m2=m[0], m4=m[1], m6=m[2], m8=m[3],
                 q4=m[1] / m[0] ** 2, q6=m[2] / m[0] ** 3, q8=m[3] / m[0] ** 4, rep_spread=spread, m2_minus_degree=float(m[0] - key[3]), seconds=time.time() - t)
        if with_m10:
            if spread10 < 1e-12 and not split: r.update(m10=m[4], q10=m[4] / m[0] ** 5, m10_spread=spread10)
            else: r.update(m10=None, q10=None, m10_spread=spread10)
        res.append(r)
    return res


# ------------------------------------------------------------------ statistics
def centred_rank(v):
    r = rankdata(v); return r - r.mean()


def fam_split(rows):
    fam = {}
    for r in rows: fam.setdefault(r["degree"], []).append(r)
    return fam


def pooled(fams, qn, var, rng, nperm):
    A = []; B = []; sizes = []
    for L in fams:
        A.append(centred_rank([r[var] for r in L])); B.append(centred_rank([r[qn] for r in L])); sizes.append(len(L))
    A0 = np.concatenate(A); B0 = np.concatenate(B)
    if A0.std() == 0 or B0.std() == 0: return dict(pooled_rho=None, perm_p=None)
    obs = float(np.corrcoef(A0, B0)[0, 1]); c = 0
    for _ in range(nperm):
        P = np.concatenate([rng.permutation(a) for a in A])
        c += abs(np.corrcoef(P, B0)[0, 1]) >= abs(obs) - 1e-12
    signs = [np.sign(np.sum(a * b)) for a, b in zip(A, B)]
    return dict(pooled_rho=obs, perm_p=(c + 1) / (nperm + 1), share_families_same_sign=float(np.mean([s == np.sign(obs) for s in signs])))


def partial_pooled(fams, qn, rng, nperm):
    Q = []; O = []; Z = []
    for L in fams:
        Q.append(centred_rank([r[qn] for r in L])); O.append(centred_rank([r["omega"] for r in L]))
        Z.append(np.c_[centred_rank([r["y2"] for r in L]), centred_rank([r["x2"] for r in L])])
    q = np.concatenate(Q); o = np.concatenate(O); Zm = np.vstack(Z)
    Hm = np.linalg.pinv(Zm); res = lambda a: a - Zm @ (Hm @ a)
    rq = res(q); r2 = 1 - (res(o) ** 2).sum() / (o ** 2).sum()
    if r2 > 0.98 or rq.std() == 0: return dict(status="NOT_SEPARABLE", covariate_R2_of_omega=float(r2))
    obs = float(np.corrcoef(rq, res(o))[0, 1]); c = 0
    for _ in range(nperm):
        P = np.concatenate([rng.permutation(a) for a in O]); c += abs(np.corrcoef(rq, res(P))[0, 1]) >= abs(obs) - 1e-12
    return dict(status="OK", partial_rho=obs, perm_p=(c + 1) / (nperm + 1), covariate_R2_of_omega=float(r2))


def binned_test(vals, other, q, width, rng, nperm):
    """pooled centred-rank Spearman of q with `other` inside bins of `vals` (bins with >= 3 classes)."""
    b = np.floor(np.asarray(vals) / width).astype(int); A = []; B = []
    for k in np.unique(b):
        m = b == k
        if m.sum() >= 3 and np.ptp(other[m]) > 1e-9 and np.ptp(q[m]) > 0: A.append(centred_rank(other[m])); B.append(centred_rank(q[m]))
    if len(A) < 3: return dict(status="INSUFFICIENT", eligible_bins=len(A))
    A0 = np.concatenate(A); B0 = np.concatenate(B); obs = float(np.corrcoef(A0, B0)[0, 1]); c = 0
    for _ in range(nperm):
        P = np.concatenate([rng.permutation(a) for a in A]); c += abs(np.corrcoef(P, B0)[0, 1]) >= abs(obs) - 1e-12
    return dict(status="OK", eligible_bins=len(A), classes=int(len(A0)), pooled_rho=obs, perm_p=(c + 1) / (nperm + 1))


def verdict(po, nfam, d1, d2):
    ok = nfam >= 4 and d1 and d2
    if not ok: return "INCOMPLETE"
    if any(v.get("pooled_rho") is None for v in po.values()): return "INCOMPLETE"
    conf = all(abs(v["pooled_rho"]) >= 0.5 and v["perm_p"] < 0.01 and v["share_families_same_sign"] >= 0.75 for v in po.values()) and len({np.sign(v["pooled_rho"]) for v in po.values()}) == 1
    ref = all(v["perm_p"] >= 0.05 for v in po.values())
    return "CONFIRMED" if conf else ("REFUTED-BOUNDED" if ref else "MIXED")


def read_classes(cdir):
    rows = []; p = os.path.join(cdir, "classes.jsonl")
    if os.path.exists(p):
        for line in open(p):
            try: rows.append(json.loads(line))
            except json.JSONDecodeError: pass   # a half-written last line after a crash
    return rows


def merged_class_table(cdir):
    tab = {}
    for f in sorted(os.listdir(os.path.join(cdir, "blocks"))) if os.path.isdir(os.path.join(cdir, "blocks")) else []:
        if f.endswith(".json"):
            for c in json.load(open(os.path.join(cdir, "blocks", f)))["classes"]:
                k = tuple(c["key"])
                if k in tab: tab[k]["count"] += c["count"]
                else: tab[k] = dict(count=c["count"], key=c["key"])
    return tab


def analyse(cdir, nperm, state):
    rows = read_classes(cdir); tab = merged_class_table(cdir); rng = np.random.default_rng(SEED)
    q_names = ["q4", "q6", "q8"] + (["q10"] if state.get("with_m10") else [])
    rows = [dict(r, n_sites=tab.get((r["x2"], r["y2"], r["omega"], r["degree"]), {}).get("count", r["n_sites"])) for r in rows]
    out = dict(scope="exact local moments and orbit-class statistics; no continuum Yang-Mills, OS positivity or mass-gap claim; Clay problem open and unclaimed",
               provisional=bool(nperm < 20000), nperm=nperm, n_classes_enumerated=len(tab), n_classes_with_moments=len(rows),
               n_sites=int(sum(c["count"] for c in tab.values())), max_x2_enumerated=state.get("x2_done"))
    un = [r for r in rows if not r["split"]]
    out["D1_max_spread_unsplit"] = max([r["rep_spread"] for r in un], default=None); out["D1_pass"] = bool(out["D1_max_spread_unsplit"] is not None and out["D1_max_spread_unsplit"] < 1e-14)
    out["n_split_classes"] = int(sum(r["split"] for r in rows)); out["D2_max_abs"] = max([abs(r["m2_minus_degree"]) for r in rows], default=None)
    out["D2_pass"] = bool(out["D2_max_abs"] is not None and out["D2_max_abs"] < 1e-9)
    # completeness audit
    bl = state.get("blocks", []); out["N_over_R4_by_block"] = [(b["x2_bound"], b["N_cum"], b["N_over_R4"], b["late_finds"]) for b in bl]
    last = [b["N_over_R4"] for b in bl[-4:]]
    out["completeness"] = dict(E1_12001_within_5p09=state.get("E1"), late_finds_total=int(sum(b["late_finds"] for b in bl)),
                               stable=bool(len(last) == 4 and max(abs(v / np.mean(last) - 1) for v in last) <= 0.015), last_four=last,
                               note="radius-restricted BFS; exhaustiveness beyond |x| = 5.09 is not independently proved")
    # hierarchy bands
    edges = [(0, "B0: Omega=0 (dW)"), (1, "B1: (0,0.1]"), (2, "B2: (0.1,0.4]"), (3, "B3: (0.4,0.7]"), (4, "B4: >0.7")]
    band = lambda o: 0 if o < 1e-9 else (1 if o <= 0.1 else (2 if o <= 0.4 else (3 if o <= 0.7 else 4)))
    H = {}
    for c in tab.values():
        k = band(c["key"][2]); h = H.setdefault(k, dict(sites=0, classes=0, degrees=set()))
        h["sites"] += c["count"]; h["classes"] += 1; h["degrees"].add(c["key"][3])
    for k, name in edges:
        if k in H:
            rr = [r for r in rows if band(r["omega"]) == k]; h = H[k]
            H[k] = dict(name=name, sites=h["sites"], classes=h["classes"], degree_range=[min(h["degrees"]), max(h["degrees"])], classes_with_moments=len(rr),
                        mean_q={n: float(np.mean([r[n] for r in rr if r.get(n) is not None])) for n in q_names} if rr else None)
    out["bands"] = {str(k): v for k, v in H.items()}
    b0 = [c for c in tab.values() if c["key"][2] < 1e-9]
    out["boundary_locus"] = dict(sites=int(sum(c["count"] for c in b0)), classes=len(b0), degree_histogram={str(d): int(sum(c["count"] for c in b0 if c["key"][3] == d)) for d in sorted({c["key"][3] for c in b0})},
                                 orbits=[dict(x2=c["key"][0], y2=c["key"][1], degree=c["key"][3], sites=c["count"]) for c in sorted(b0, key=lambda c: c["key"])])
    # families
    fam = fam_split(rows); out["family_sizes"] = {str(d): len(L) for d, L in sorted(fam.items())}; out["thresholds"] = {}
    for thr in (3, 4, 5):
        fams = [sorted(L, key=lambda r: r["omega"]) for d, L in sorted(fam.items()) if len(L) >= thr]
        T = dict(n_families=len(fams), n_classes=int(sum(len(L) for L in fams)))
        if fams:
            T["per_family"] = {str(L[0]["degree"]): {n: dict(rho_omega=(None if np.ptp([r["omega"] for r in L]) < 1e-9 else float(spearmanr([r["omega"] for r in L], [r[n] for r in L])[0])),
                                                             rho_y2=float(spearmanr([r["y2"] for r in L], [r[n] for r in L])[0]), rho_x2=float(spearmanr([r["x2"] for r in L], [r[n] for r in L])[0])) for n in q_names} for L in fams}
            T["omega_vs_y2_spearman_per_family"] = {str(L[0]["degree"]): float(spearmanr([r["omega"] for r in L], [r["y2"] for r in L])[0]) for L in fams}
            T["pooled_omega"] = {n: pooled(fams, n, "omega", rng, nperm) for n in q_names}
            T["pooled_y2_control"] = {n: pooled(fams, n, "y2", rng, nperm) for n in q_names}
            T["pooled_x2_control"] = {n: pooled(fams, n, "x2", rng, nperm) for n in q_names}
            T["partial_omega_given_y2_x2"] = {n: partial_pooled(fams, n, rng, nperm) for n in q_names}
            T["verdict"] = verdict({n: T["pooled_omega"][n] for n in q_names[:3]}, len(fams), out["D1_pass"], out["D2_pass"])
            ab = [abs(T["pooled_omega"][n]["pooled_rho"]) if T["pooled_omega"][n].get("pooled_rho") is not None else None for n in q_names]
            T["abs_pooled_rho_progression"] = ab
            T["strictly_increasing_with_moment_order"] = bool(None not in ab and all(a < b for a, b in zip(ab, ab[1:])))
        out["thresholds"][str(thr)] = T
    # cross-degree separation (S2)
    if rows:
        d = np.array([r["degree"] for r in rows], float); Xd = np.c_[np.ones(len(d)), d, d ** 2]; om = np.array([r["omega"] for r in rows]); y2 = np.array([r["y2"] for r in rows])
        S2 = {}
        for n in q_names:
            q = np.array([r[n] if r.get(n) is not None else np.nan for r in rows]); m = np.isfinite(q)
            if m.sum() < 6: continue
            beta = np.linalg.lstsq(Xd[m], q[m], rcond=None)[0]; resid = q[m] - Xd[m] @ beta
            S2[n] = dict(resid_vs_y2_in_omega_bins=binned_test(om[m], y2[m], resid, 0.02, rng, nperm), resid_vs_omega_in_y2_bins=binned_test(y2[m], om[m], resid, 0.04, rng, nperm))
        out["cross_degree_S2"] = S2
    out["interpretation_note"] = "Verdict labels follow the pre-registered R2C rule; they are not claims about continuum Yang-Mills. NOT_SEPARABLE or INSUFFICIENT mean the data cannot separate Omega from |y|^2."
    return out


# ------------------------------------------------------------------ driver
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("USAGE")[0][:400])
    ap.add_argument("--max-x2", type=float, default=250.0); ap.add_argument("--step-x2", type=float, default=25.0)
    ap.add_argument("--checkpoint-dir", default="R2D_RUN"); ap.add_argument("--time-limit-sec", type=float, default=0.0, help="0 = no limit; checked between layers, classes and blocks")
    ap.add_argument("--resume", action="store_true"); ap.add_argument("--workers", type=int, default=1); ap.add_argument("--with-m10", action="store_true")
    ap.add_argument("--nperm", type=int, default=2000, help="permutations for provisional statistics after each block"); ap.add_argument("--analyze-only", action="store_true")
    a = ap.parse_args(); cdir = a.checkpoint_dir; os.makedirs(os.path.join(cdir, "blocks"), exist_ok=True); sp = os.path.join(cdir, "state.json")
    deadline = T0 + a.time_limit_sec if a.time_limit_sec > 0 else float("inf")
    if os.path.exists(sp):
        if not (a.resume or a.analyze_only): sys.exit("checkpoint exists; use --resume (or choose a new --checkpoint-dir)")
        state = json.load(open(sp))
        if not a.analyze_only and (state["step_x2"] != a.step_x2 or state["with_m10"] != a.with_m10): sys.exit("--step-x2 and --with-m10 must match the checkpoint")
    else:
        if a.resume or a.analyze_only: sys.exit("nothing to resume in " + cdir)
        state = dict(schema="e8x-grav-r2d-v1", step_x2=a.step_x2, with_m10=a.with_m10, seed=SEED, x2_done=0.0, blocks=[], E1=None, phase="start")
    save = lambda: atomic_write(sp, json.dumps(state, indent=1, default=float))
    if a.analyze_only:
        out = analyse(cdir, a.nperm, state); atomic_write(os.path.join(cdir, "families_summary.json"), json.dumps(out, indent=1, default=float)); print(json.dumps({k: out[k] for k in ("n_classes_enumerated", "n_classes_with_moments", "D1_pass", "D2_pass", "completeness")}, default=float)); return
    load_inputs()
    # reload all sites
    prev = None; seen = np.zeros(0, np.int64)
    for f in sorted(os.listdir(os.path.join(cdir, "blocks"))):
        if f.endswith(".npz"):
            S = np.load(os.path.join(cdir, "blocks", f))["sites"]; prev = S if prev is None else np.vstack([prev, S])
    if prev is not None: seen = np.unique(hsh(prev))
    pool = None
    if a.workers > 1:
        import multiprocessing as mp
        pool = mp.get_context("spawn" if sys.platform == "darwin" else "fork").Pool(a.workers)
    stop = False
    while not stop:
        # (1) moments for every enumerated class that lacks them (also after a crash between enumeration and moments)
        tab = merged_class_table(cdir); done = {(r["x2"], r["y2"], r["omega"], r["degree"]) for r in read_classes(cdir)}
        todo = []
        for f in sorted(os.listdir(os.path.join(cdir, "blocks"))):
            if f.endswith(".json"):
                for c in json.load(open(os.path.join(cdir, "blocks", f)))["classes"]:
                    k = tuple(c["key"])
                    if k not in done and k in tab and all(k != tuple(t["key"]) for t in todo): todo.append(dict(c, count=tab[k]["count"]))
        if todo:
            print(f"moments for {len(todo)} classes ({int(time.time() - T0)} s)", flush=True)
            gen = ((c, a.with_m10) for c in todo)
            def feed():
                for t in gen:
                    if time.time() > deadline: return
                    yield t
            it = pool.imap_unordered(class_task, feed()) if pool else map(class_task, feed())
            with open(os.path.join(cdir, "classes.jsonl"), "a") as fh:
                for res in it:
                    for r in res: fh.write(json.dumps(r, default=float) + "\n")
                    fh.flush(); os.fsync(fh.fileno())
                    print(f"  class x2={res[0]['x2']:.3f} d={res[0]['degree']} q4={res[0]['q4']:.6f} spread={res[0]['rep_spread']:.1e} {res[0]['seconds']:.0f}s", flush=True)
            if time.time() > deadline: state["phase"] = "paused (time limit during moments)"; save(); print("time limit reached; resume with --resume"); break
            out = analyse(cdir, a.nperm, state); atomic_write(os.path.join(cdir, "families_summary.json"), json.dumps(out, indent=1, default=float))
            print("provisional summary written; verdicts:", {t: v.get("verdict") for t, v in out["thresholds"].items()}, flush=True)
        # (2) next block
        if state["x2_done"] >= a.max_x2 - 1e-9: state["phase"] = "complete"; save(); break
        xk = min(a.max_x2, state["x2_done"] + a.step_x2); bi = len(state["blocks"]) + 1; t0 = time.time()
        if bl := state["blocks"]:
            est = bl[-1]["seconds"] * (xk / max(bl[-1]["x2_bound"], 1)) ** 2
            if time.time() + est > deadline: print(f"stopping before block {bi}: estimated {int(est)} s exceeds the remaining budget"); state["phase"] = "paused (budget)"; save(); break
        print(f"block {bi}: |x|^2 in ({state['x2_done']}, {xk}]", flush=True)
        r = enumerate_block(prev, seen, state["x2_done"], xk, deadline)
        if r is None: print("time limit reached during enumeration; the unfinished block is discarded; resume with --resume"); state["phase"] = "paused (time limit during enumeration)"; save(); break
        S, late, seen = r; classes = classify(S) if len(S) else []
        atomic_savez(os.path.join(cdir, "blocks", f"block_{bi:04d}.npz"), sites=S)
        atomic_write(os.path.join(cdir, "blocks", f"block_{bi:04d}.json"), json.dumps(dict(x2_bound=xk, classes=classes), default=float))
        prev = S if prev is None else np.vstack([prev, S]); N = int(len(prev))
        state["blocks"].append(dict(block=bi, x2_bound=xk, n_new=int(len(S)), N_cum=N, N_over_R4=float(N / xk ** 2), late_finds=late, seconds=time.time() - t0)); state["x2_done"] = xk
        if state["E1"] is None and xk >= 5.09 ** 2: state["E1"] = dict(count=int(((prev[:, :4] ** 2).sum(1) <= 5.09 ** 2 + 1e-9).sum()), expected=12001)
        state["phase"] = "running"; save(); print(f"block {bi} done: N = {N}, N/R^4 = {N / xk ** 2:.4f}, late finds {late}, {int(time.time() - t0)} s", flush=True)
    if pool: pool.close()
    print("finished" if state.get("phase") == "complete" else "paused", int(time.time() - T0), "s")


if __name__ == "__main__":
    main()
