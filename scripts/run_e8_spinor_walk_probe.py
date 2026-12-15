#!/usr/bin/env python3
"""E8-X-SPINOR-WALK: exact spinor-weighted closed-walk decomposition of the fourth moment of D0 and its use against the empirical W fits for q4, q6, q8.

DOMAIN.  The 255-class table of E8-X-INVARIANTS (one stored representative per class; the two multi-orbit keys are included as rows exactly as in E8-X-WALK-PROBE), the lattice Dirac
operator D0 of E8-X-GRAV-R2D (link block 0.5 i (n.Gamma), n = unit parallel-space direction of the link, Gamma = the four Euclidean gamma matrices of R2D inputs), the neighbour rule
"y + alpha_perp in W".  m_{2k} = tr (D0^{2k})_{00} (R2D.moments), m2 = degree.  q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4.

THE QUESTION.  Is the high empirical W for q4, q6, q8 (E8-X-WALK-PROBE: 0.987, 0.930, 0.829) the shadow of an exact algebraic relation between walk data and the moments, or only a
cross-validated statistical fit?  Two different statements are kept apart:
 (S1) EXACT IDENTITY (zero fitted parameters).  Each step a->b of a walk carries 0.5 i (n_ab . Gamma), so a closed walk with unit step directions u1..u4 carries
      (1/16) tr[(u1.G)(u2.G)(u3.G)(u4.G)] = (1/4) [ (u1.u2)(u3.u4) - (u1.u3)(u2.u4) + (u1.u4)(u2.u3) ]   (Clifford algebra, {Gamma_a, Gamma_b} = 2 delta_ab).
      Splitting the closed 4-walks o->a->b->c->o by shape (b = o: backtrack, c arbitrary; c = a with b != o: nested backtrack; else: oriented 4-cycle) each backtracking walk has weight 1/4:
          m4 = (1/4) [ d^2 + sum_{a ~ o} (d_a - 1) + L4 ],   L4 = sum over oriented 4-cycles o,a,b,c of [ (u1.u2)(u3.u4) - (u1.u3)(u2.u4) + (u1.u4)(u2.u3) ],
      d = degree of o, d_a = degree of a.  This is predicted to hold to machine precision on every class.  Equivalent form q4 = 1/4 + T2 + L, T2 = sum_a (d_a - 1)/(4 d^2), L = L4/(4 d^2).
 (S2) STATISTICAL.  Cross-validated within-tie variance explained W (same machinery as the earlier records) of q4, q6, q8 with the exact terms T2, L (and the unweighted 4-cycle density
      C4 = #oriented 4-cycles / d^2) added to the base of E8-X-WALK-PROBE.  No exact decomposition of m6 or m8 is claimed or attempted here; the only exact statement used for them is locality
      (m_{2k} is a function of the k-hop ball, gate E4).

PRE-REGISTERED GATES AND LABELS (fixed before the first run; changes only as dated amendments).
 E1  max over the 255 rows of |q4_formula - q4_R2D| / q4_R2D < 1e-10, with q4_R2D from R2D.moments(rep, 2).  Label of S1: EXACT_IDENTITY iff E1 passes, else NOT_EXACT.
 E2  rep invariance: for every class with a second stored representative whose index is a multiple of 8 the formula value of q4 agrees to 1e-9 relative.
 E3  Clifford gate: {Gamma_a, Gamma_b} = 2 delta_ab to 1e-12 for the gamma matrices read from the R2D inputs.
 E4  locality: for the first 6 classes (rows 0, 40, 80, 120, 160, 200) m4 from a 2-hop ball equals m4 from a 3-hop ball and m6 from a 3-hop ball equals m6 from a 4-hop ball, to 1e-11 relative.
 If E2, E3 or E4 fails the corresponding result is withdrawn and the failure is reported; a failing gate is never relaxed.
 Variance bookkeeping (descriptive): within the 74 equal-|y|^2 groups, the share of the within-group variance of q4 carried by T2, by L and by their covariance (shares sum to 1; q4 = 1/4 + T2 + L is exact).
 S2 test: ridge 1, leave-one-group-out over the 74 groups, W = within-group variance explained; base = ALL(19) + ORB(17) + NEW (WALK, DIR, FAIL as in E8-X-WALK-PROBE with every cosine-histogram
   feature removed, as amended there).  Block EXACT = (T2, L, C4).  Gain = W(base+EXACT) - W(base); null = rows of EXACT permuted across classes (500 permutations, seed 20261219); p = (1 + #{gain_null >= gain})/501.
   Labels per ratio q6, q8 (fixed): CLOSES_GAP iff W(base+EXACT) >= 0.9 and p < 0.01; IMPROVES iff gain >= 0.05 and p < 0.01; else NO_GAIN.  For q4 the S2 numbers are reported but the S1 identity, not the
   regression, is the statement (ridge shrinks coefficients of an exact linear relation).
AMENDMENT 2026-12-15 (before the results were recorded): in the first execution the descriptive variance shares were computed with rows outside the 74 tie groups left un-demeaned, so the two shares summed to 0.73
   instead of 1.  The demeaning now zeroes those rows.  No gate, label or S2 number depends on this function; E1-E4 and S2 were identical in the first execution.
USAGE   python3 run_e8_spinor_walk_probe.py [--tag 2026_12_14] [--out-tag 2026_12_15] [--workers 2] [--nnull 500]
"""
import argparse, importlib.util, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
WP = _load("wp", "run_e8_walk_probe.py"); ORBM = WP.ORBM; TIE = WP.TIE; SYM = WP.SYM; R2D = WP.R2D
T0 = time.time()


def exact4(rep):
    """returns degree, sum_a (d_a-1), L4 (Clifford-weighted oriented 4-cycles through the origin), number of oriented 4-cycles."""
    rep = np.asarray(rep, float); nd, Ei, Ej = R2D.ball(rep[:4], rep[4:], 2); n = len(nd); A = np.zeros((n, n), bool); A[Ei, Ej] = 1; A[Ej, Ei] = 1; X = nd[:, :4]
    u = lambda i, j: (X[j] - X[i]) / np.linalg.norm(X[j] - X[i], axis=-1, keepdims=True)
    No = np.where(A[0])[0]; deg = len(No); nest = 0; loop = 0.0; ncyc = 0
    for a in No:
        B = np.where(A[a])[0]; nest += len(B) - 1; u1 = u(0, a)
        for b in B:
            if b == 0: continue
            cs = np.where(A[b] & A[0])[0]; cs = cs[cs != a]
            if len(cs) == 0: continue
            u2 = u(a, b); u3 = u(b, cs); u4 = u(cs, 0)
            w = (u1 @ u2) * (u3 * u4).sum(1) - (u3 @ u1) * (u4 @ u2) + (u4 @ u1) * (u3 @ u2); loop += w.sum(); ncyc += len(cs)
    return deg, nest, float(loop), ncyc


def task(a):
    i, rep0, rep1 = a; deg, nest, loop, ncyc = exact4(rep0); m = R2D.moments(np.asarray(rep0[:4], float), np.asarray(rep0[4:], float), 2)
    out = dict(i=i, deg=deg, nest=nest, loop=loop, ncyc=ncyc, m2=m[0], m4=m[1]); out["m4_formula"] = (deg ** 2 + nest + loop) / 4.0
    if rep1 is not None and i % 8 == 0:
        d1, n1, l1, c1 = exact4(rep1); out["rep_formula_rel"] = abs((d1 ** 2 + n1 + l1) / 4.0 - out["m4_formula"]) / out["m4_formula"]
    return out


def share(tg, q, t2, L):
    """within-group variance shares of q4 = 1/4 + T2 + L."""
    def dm(v): v = np.array(v, float); out = np.zeros_like(v); [out.__setitem__(g, v[g] - v[g].mean()) for g in tg]; return out
    a, b, c = dm(t2), dm(L), dm(q); tot = float((c ** 2).sum())
    return dict(T2=float((a * c).sum() / tot), L=float((b * c).sum() / tot), note="share_X = sum(dm(X) * dm(q4)) / sum(dm(q4)^2); shares of T2 and L sum to 1 because q4 = 1/4 + T2 + L")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--out-tag", default="2026_12_15"); ap.add_argument("--workers", type=int, default=2); ap.add_argument("--nnull", type=int, default=500); A = ap.parse_args()
    D = R2D.load_inputs(); nrm, bb = D["nrm"], D["bb"]; _, stab = SYM.find_stab(D["RA"], D["RP"]); GAM = D["GAM"]; out = dict(schema="E8-X-SPINOR-WALK/1", tag=A.tag)
    cl = max(float(np.abs(GAM[a] @ GAM[b] + GAM[b] @ GAM[a] - 2 * (a == b) * np.eye(4)).max()) for a in range(4) for b in range(4)); out["E3_clifford_max_abs"] = cl; print("E3 Clifford", cl); assert cl < 1e-12
    reps = {tuple(c["key"]): c for c in json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]}
    tab = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json")))["table"]; out["n_rows"] = len(tab)
    for r in tab:
        c = reps[(r["x2"], r["y2"], r["omega"], r["degree"])]; f, gy, gs = ORBM.signature(c["reps"][0], stab, nrm, bb); r.update(f); r["n_orbits"] = c["count"] * gs / 14400.0
    feats = json.load(open(os.path.join(EV, f"PF_E8X_WALK_PROBE_FEATURES_{A.tag}.json")))["features"]
    for r, e in zip(tab, feats): r.update(e["feats"])
    jobs = [(i, reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"][0], (reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"] + [None, None])[1]) for i, r in enumerate(tab)]
    with Pool(A.workers) as P: res = P.map(task, jobs, chunksize=2)
    print(f"exact 4-walk decomposition for {len(res)} classes in {time.time() - T0:.0f} s")
    q4 = np.array([r["q4"] for r in tab]); q4f = np.array([e["m4_formula"] / e["m2"] ** 2 for e in res]); m4 = np.array([e["m4"] for e in res])
    e1 = float(np.max(np.abs(np.array([e["m4_formula"] for e in res]) - m4) / m4)); out["E1_max_rel_err_m4"] = e1; out["E1_max_rel_err_q4_vs_table"] = float(np.max(np.abs(q4f - q4) / q4))
    out["E2_max_rel_rep_diff"] = max([e["rep_formula_rel"] for e in res if "rep_formula_rel" in e] + [0.0]); out["E2_n_checked"] = sum("rep_formula_rel" in e for e in res)
    out["S1_label"] = "EXACT_IDENTITY" if (e1 < 1e-10 and out["E2_max_rel_rep_diff"] < 1e-9) else "NOT_EXACT"
    print(f"E1 max rel err m4: {e1:.2e}; q4 table check {out['E1_max_rel_err_q4_vs_table']:.2e}; E2 {out['E2_max_rel_rep_diff']:.2e} on {out['E2_n_checked']} classes -> {out['S1_label']}")
    # locality
    loc = []
    for i in (0, 40, 80, 120, 160, 200):
        r = np.asarray(reps[(tab[i]["x2"], tab[i]["y2"], tab[i]["omega"], tab[i]["degree"])]["reps"][0], float)
        a2 = R2D.moments(r[:4], r[4:], 2)[1]; a3 = R2D.moments(r[:4], r[4:], 3); a4 = R2D.moments(r[:4], r[4:], 4)
        loc.append(dict(row=i, m4_rel=abs(a2 - a3[1]) / a2, m6_rel=abs(a3[2] - a4[2]) / a3[2]))
    out["E4_locality"] = loc; out["E4_max_rel"] = max(max(l["m4_rel"], l["m6_rel"]) for l in loc); print("E4 locality max rel", out["E4_max_rel"])
    d = np.array([e["deg"] for e in res], float); t2 = np.array([e["nest"] for e in res]) / (4 * d ** 2); L = np.array([e["loop"] for e in res]) / (4 * d ** 2); C4 = np.array([e["ncyc"] for e in res]) / d ** 2
    out["term_sizes"] = dict(pair_term_mean=0.25, T2_mean=float(t2.mean()), L_mean=float(L.mean()), q4_mean=float(q4.mean()), C4_mean=float(C4.mean()))
    for r, a, b, c in zip(tab, t2, L, C4): r.update(T2=float(a), Lterm=float(b), C4=float(c))
    tg = TIE.tie_groups(tab); out["variance_shares_q4"] = share(tg, q4, t2, L); print("within-tie variance shares of q4:", out["variance_shares_q4"])
    # S2
    NEW = [f for f in WP.NEWF if not f.startswith("ch")]; Q = {k: np.array([r[k] for r in tab]) for k in ("q4", "q6", "q8")}
    X0 = np.array([[r[f] for f in TIE.ALL] for r in tab], float); XO = np.array([[r[f] for f in ORBM.ORB] for r in tab], float); XN = np.array([[r[f] for f in NEW] for r in tab], float)
    XB = np.c_[X0, XO, XN]; XE = np.array([[r["T2"], r["Lterm"], r["C4"]] for r in tab], float); rng = np.random.default_rng(20261219); out["S2"] = {}
    for qn, q in Q.items():
        Wb = TIE.logo_W(XB, q, tg)[0]; W = TIE.logo_W(np.c_[XB, XE], q, tg)[0]; gain = W - Wb; c = 0
        for _ in range(A.nnull): c += (TIE.logo_W(np.c_[XB, XE[rng.permutation(len(XE))]], q, tg)[0] - Wb) >= gain
        p = (c + 1) / (A.nnull + 1); Wx = TIE.logo_W(XE, q, tg)[0]; Wxe = TIE.logo_W(np.c_[X0, XE], q, tg)[0]
        lab = "CLOSES_GAP" if (W >= 0.9 and p < 0.01) else ("IMPROVES" if (gain >= 0.05 and p < 0.01) else "NO_GAIN")
        out["S2"][qn] = dict(W_base=float(Wb), W_base_plus_exact=float(W), gain=float(gain), p_gain=p, W_exact_alone=float(Wx), W_ALL_plus_exact=float(Wxe), label=lab)
        print(f"{qn}: W base {Wb:.3f} -> +EXACT {W:.3f} (gain {gain:+.3f}, p {p:.3f}); EXACT alone {Wx:.3f}; ALL+EXACT {Wxe:.3f} -> {lab}")
    out["seconds"] = time.time() - T0; tag = A.out_tag
    open(os.path.join(EV, f"PF_E8X_SPINOR_WALK_{tag}.json"), "w").write(json.dumps(out, indent=1, default=float)); print("wrote", f"PF_E8X_SPINOR_WALK_{tag}.json", f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    main()
