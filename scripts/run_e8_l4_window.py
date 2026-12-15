#!/usr/bin/env python3
"""E8-X-L4-WINDOW: the four-window (closed 4-walk) overlap structure that governs the Clifford 4-cycle term of D0, and its Galois pairing.

DOMAIN.  Same model set, window W, 240 roots (alpha_par, alpha_perp) and neighbour rule "y + alpha_perp in W" as E8-X-GRAV-R2D; gamma-matrix inputs through the exact m4 identity of E8-X-SPINOR-WALK.
Not a statement about any limit or action.  This script replaces the pair-level proxy of E8-X-GALOIS-WALK (<d>, <d^2>) by the object itself.

EXACT STRUCTURE.  A closed 4-walk o -> a -> b -> c -> o with root steps (a1,a2,a3,a4), a1+a2+a3+a4 = 0 in R^8, exists at a site with perpendicular coordinate y iff the four points
 y, y+s1, y+s2, y+s3 lie in W (s1 = a1, s2 = a1+a2, s3 = a1+a2+a3 = -a4, all taken in perpendicular space).  With link vectors v_i the walk weight is
 w(T) = (1/4)[(v1.v2)(v3.v4) - (v1.v3)(v2.v4) + (v1.v4)(v2.v3)], and  m4^X(y) = sum over sum-zero root 4-tuples T of w_X(T) * 1[y in W_T],  W_T = W n (W - s1) n (W - s2) n (W - s3).
 Variants X: Pn (v = unit alpha_par = D0 itself), P (alpha_par), Gn (unit alpha_perp), G (alpha_perp).  Uniform-W expectation: <m4^X>_W = sum_T w_X(T) rho(T), rho(T) = vol(W_T)/vol(W)
 (the four-window overlap fraction), estimated here by uniform sampling of W (N = 16000, seed 20261215), the same sample for every tuple.

PRE-REGISTERED GATES AND LABELS (fixed before the first run; changes only as dated amendments).
 L1  Exactness of the tuple enumeration.  At the 255 class representatives (y from the stored representative of E8-X-GRAV-R2D) the tuple sum for Pn, P and G reproduces the stored m4 of E8-X-INVARIANTS
     (Pn) and of E8-X-GALOIS-WALK (P, G) to 1e-9 relative on every class.  Else the window-side object is withdrawn.
 L2  Uniform-W expectation against the class-table patch.  <m4^Pn>_W (and <L4>_W = 4<m4>_W - <d^2> - <sum(d_a - 1)>_W is not formed; only <m4^Pn>_W is compared) against the site-weighted patch mean of m4 of the table.
     AGREES iff relative difference < 1.0 percent and the Monte Carlo standard error is below 0.3 percent; else DISAGREES (or INCONCLUSIVE if the standard error is 0.3 percent or more).  Tolerance not changed afterwards.
     Reported alongside: the same comparison for <d> and <d^2> from this sample (consistency with E8-X-GALOIS-WALK diagnostic).
 L3  Galois pairing of four-window classes.  Ordered tuples are classed by (parallel Gram of (a1..a4), perpendicular Gram of (a1..a4)), the six pairwise inner products each, rounded to 1e-6.  The Galois partner of class c has
     parallel Gram = perp Gram of c and perp Gram = parallel Gram of c.  For every class c with a distinct partner present, rho_c is the mean of rho(T) over the tuples of c.  The pair (c, partner) MATCHES iff
     |rho_c - rho_partner| < 4 sqrt(rho_bar (1 - rho_bar)/N) with rho_bar their mean.  Label GALOIS_PAIRED iff all evaluated pairs match; PARTIAL iff at least half; NOT_HELD otherwise (counts reported).
 L4  Galois conjugate relation at the expectation level (descriptive, no gate): the numbers <m4^P>_W, <m4^G>_W, <m4^Pn>_W, <m4^Gn>_W and their ratios.
 Verdict (fixed): L4_WINDOW_LINK iff L1 passes, L2 AGREES and L3 is GALOIS_PAIRED.  Otherwise the verdict is the triple (L1, L2, L3) as reported; L1 failing makes L2-L3 void.
USAGE   python3 run_e8_l4_window.py [--tag 2026_12_14] [--out-tag 2026_12_15] [--n 16000]
"""
import argparse, json, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence"); T0 = time.time()
LUT = np.array([bin(i).count("1") for i in range(256)], np.uint16)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--out-tag", default="2026_12_15"); ap.add_argument("--n", type=int, default=16000); A = ap.parse_args()
    zz = json.load(open(os.path.join(HERE, "e8_r2d_inputs.json"))); R8 = np.array(zz["R8"]); RA, RP = R8[:, :4], R8[:, 4:]; eq = np.array(zz["eq"]); NW, bW = eq[:, :4], eq[:, 4]
    inW = lambda Y: ((Y @ NW.T + bW) <= 1e-12).all(1)
    # --- sum-zero tuples
    key = lambda X: np.round(X * 1e4).astype(np.int64) @ np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)
    rk = key(R8); order = np.argsort(rk); rks = rk[order]; assert len(np.unique(rk)) == 240
    def ridx(K):
        pos = np.searchsorted(rks, K); pos = np.clip(pos, 0, 239); ok = rks[pos] == K; return np.where(ok, order[pos], -1)
    neg = ridx(key(-R8)); assert (neg >= 0).all()
    T = []; S2vec = {}
    for a1 in range(240):
        S = R8[a1][None, :] + R8                      # (240 a2, 8)
        for a2 in range(240):
            s = S[a2]; X = s[None, :] + R8; a4n = ridx(key(X))   # key of s+a3 equals root -a4 ... index of -a4 is a4n
            for a3 in np.where(a4n >= 0)[0]: T.append((a1, a2, a3, neg[a4n[a3]]))
    T = np.array(T, np.int32); n = len(T); print("sum-zero root 4-tuples:", n, f"{time.time() - T0:.0f} s")
    s2key = key(R8[T[:, 0]] + R8[T[:, 1]]); u2, s2id = np.unique(s2key, return_inverse=True)
    first = np.zeros(len(u2), int); first[s2id] = np.arange(n); S2perp = (RP[T[first, 0]] + RP[T[first, 1]]); s3 = neg[T[:, 3]]   # a1+a2+a3 = -a4
    # --- weights for four variants
    def gram(V): return V @ V.T
    un = lambda V: V / np.linalg.norm(V, axis=1, keepdims=True)
    G = dict(Pn=gram(un(RA)), P=gram(RA), Gn=gram(un(RP)), G=gram(RP)); W = {}
    a1, a2, a3, a4 = T.T
    for k, g in G.items(): W[k] = 0.25 * (g[a1, a2] * g[a3, a4] - g[a1, a3] * g[a2, a4] + g[a1, a4] * g[a2, a3])
    # --- evaluate sum over tuples at a set of y points; also column means (rho)
    def evaluate(Y, want_rho=False, chunk=4000):
        N = len(Y); M1 = np.stack([inW(Y + RP[k]) for k in range(240)], 1); M2 = np.stack([inW(Y + S2perp[j]) for j in range(len(S2perp))], 1)
        out = {k: np.zeros(N) for k in W}; rho = np.zeros(n) if want_rho else None; wm = np.stack([W[k] for k in W], 1).astype(np.float64)
        for i in range(0, n, chunk):
            sl = slice(i, i + chunk); B = (M1[:, T[sl, 0]] & M2[:, s2id[sl]] & M1[:, s3[sl]])
            r = B.astype(np.float32).astype(np.float64) @ wm[sl]
            for c, k in enumerate(W): out[k] += r[:, c]
            if want_rho: rho[sl] = B.mean(0)
        d1 = M1.sum(1).astype(float); return out, rho, d1
    # --- L1 at the 255 representatives
    reps = {tuple(c["key"]): c for c in json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]}
    tab = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json")))["table"]; gw = json.load(open(os.path.join(EV, "PF_E8X_GALOIS_WALK_2026_12_15.json")))["per_class"]
    Yr = np.array([reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"][0][4:] for r in tab])
    ev, _, _ = evaluate(Yr); ref = dict(Pn=np.array([r["m4"] for r in tab]), P=np.array([g["mP"] for g in gw]), G=np.array([g["mG"] for g in gw]))
    e1 = {k: float(np.max(np.abs(ev[k] - ref[k]) / np.abs(ref[k]))) for k in ref}; L1 = "PASS" if max(e1.values()) < 1e-9 else "FAIL"; print("L1", L1, e1, f"{time.time() - T0:.0f} s")
    out = dict(schema="E8-X-L4-WINDOW/1", n_tuples=int(n), n_s2=int(len(S2perp)), L1=L1, L1_max_rel=e1)
    if L1 == "FAIL": out["verdict"] = "L1_FAILED"; json.dump(out, open(os.path.join(EV, f"PF_E8X_L4_WINDOW_{A.out_tag}.json"), "w"), indent=1); return
    # --- uniform sample of W
    rng = np.random.default_rng(20261215); P = []; tot = 0
    while sum(len(p) for p in P) < A.n:
        y = rng.uniform(-1.6, 1.6, (20000, 4)); tot += len(y); P.append(y[inW(y)])
    Y = np.vstack(P)[:A.n]; ev, rho, d1 = evaluate(Y, want_rho=True); print("uniform-W evaluated", f"{time.time() - T0:.0f} s")
    mean = {k: float(v.mean()) for k, v in ev.items()}; se = {k: float(v.std() / np.sqrt(len(v))) for k, v in ev.items()}
    w = np.array([r["n_sites"] for r in tab], float); pm4 = float((w * ref["Pn"]).sum() / w.sum()); pd = float((w * np.array([r["degree"] for r in tab])).sum() / w.sum()); pd2 = float((w * np.array([r["degree"] for r in tab], float) ** 2).sum() / w.sum())
    rel = abs(mean["Pn"] - pm4) / pm4; sr = se["Pn"] / pm4; L2 = ("AGREES" if rel < 0.01 else "DISAGREES") if sr < 0.003 else "INCONCLUSIVE"
    out["L2"] = dict(m4_W=mean["Pn"], m4_patch=pm4, rel=rel, mc_se_rel=sr, label=L2, d_W=float(d1.mean()), d_patch=pd, d2_W=float((d1 ** 2).mean()), d2_patch=pd2); print("L2", out["L2"])
    out["L4_means"] = dict(mean=mean, se=se, ratio_P_over_G=mean["P"] / mean["G"], ratio_Pn_over_Gn=mean["Pn"] / mean["Gn"])
    # --- L3: Galois pairing of tuple classes
    gp, gq = G["P"], G["G"]; idx = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    kp = np.round(np.stack([gp[T[:, i], T[:, j]] for i, j in idx], 1), 6); kq = np.round(np.stack([gq[T[:, i], T[:, j]] for i, j in idx], 1), 6)
    keys = [tuple(a) + tuple(b) for a, b in zip(kp, kq)]; cls = {}
    for t, k in enumerate(keys): cls.setdefault(k, []).append(t)
    rc = {k: float(rho[v].mean()) for k, v in cls.items()}; ev_pairs = []; selfp = 0
    for k in cls:
        kb = k[6:] + k[:6]
        if kb == k: selfp += 1; continue
        if kb in cls and k < kb: ev_pairs.append((k, kb))
    m = 0; rows = []
    for k, kb in ev_pairs:
        rb = 0.5 * (rc[k] + rc[kb]); tol = 4 * np.sqrt(max(rb * (1 - rb), 1e-12) / len(Y)); ok = abs(rc[k] - rc[kb]) < tol; m += ok; rows.append(dict(rho=rc[k], rho_partner=rc[kb], n=len(cls[k]), n_partner=len(cls[kb]), match=bool(ok)))
    L3 = "NOT_EVALUATED" if not ev_pairs else ("GALOIS_PAIRED" if m == len(ev_pairs) else ("PARTIAL" if 2 * m >= len(ev_pairs) else "NOT_HELD"))
    out["L3"] = dict(n_classes=len(cls), n_self_partner=selfp, n_pairs=len(ev_pairs), n_match=int(m), label=L3, pairs_head=rows[:20]); print("L3", {k: v for k, v in out["L3"].items() if k != "pairs_head"})
    out["verdict"] = "L4_WINDOW_LINK" if (L1 == "PASS" and L2 == "AGREES" and L3 == "GALOIS_PAIRED") else f"NOT_ESTABLISHED (L1={L1}, L2={L2}, L3={L3})"; print("verdict", out["verdict"])
    out["seconds"] = time.time() - T0; json.dump(out, open(os.path.join(EV, f"PF_E8X_L4_WINDOW_{A.out_tag}.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
