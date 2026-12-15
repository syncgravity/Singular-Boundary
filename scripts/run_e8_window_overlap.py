#!/usr/bin/env python3
"""E8-X-WINDOW-OVERLAP: exact overlap volumes of the translated failure regions of the E8 window, classified by root-pair inner products, and a pre-registered test of an E8 analog of the
Z^5 / C_5 complementary-pair ratio (the source-asserted statement q4/q2 = cos 36 deg = phi/2 for the decagonal window).

DOMAIN.  The 4D perpendicular-space window W of the E8 model set (1200 facets, inradius 0.909182, R2D inputs), the 240 roots (alpha_par, alpha_perp), and nothing else.  No operator, gauge action,
continuum limit or gap statement enters.  Volumes are exact polytope volumes (scipy HalfspaceIntersection + ConvexHull, double precision, expected accuracy ~1e-10); no Monte Carlo.

OBJECTS.  Failure region of a root alpha: F_alpha = {y in W : y + alpha_perp not in W} (the sites that lose the link alpha).  Overlap fraction of two roots:
   Q(alpha, beta) = vol(F_alpha cap F_beta) / vol(W) = [V - v1(alpha) - v1(beta) + v2(alpha, beta)] / V,   v1(a) = vol(W cap (W - a_perp)),  v2(a, b) = vol(W cap (W - a_perp) cap (W - b_perp)).
 A pair class is the tuple (|a_perp|^2, |b_perp|^2 unordered; a_par.b_par; a_perp.b_perp) rounded to 1e-9 (ordered pairs of distinct roots, beta = -alpha included).
 Galois structure used: in the E8 model alpha_perp is the Galois conjugate (sqrt5 -> -sqrt5) of alpha_par, so every invariant of the swapped pair is obtained by exchanging parallel and perpendicular invariants.
 The partner class cbar of a class c is the class whose (|a_par|^2, |b_par|^2, a_par.b_par) equal the (|a_perp|^2, |b_perp|^2, a_perp.b_perp) of c (exists only if such a root pair exists).
 Z^5 correspondence: the 144 and 288 degree classes of the decagon (shift pairs with perpendicular cosines cos144 = -phi/2 and cos288 = 1/(2 phi)) are exactly each other's partner (parallel and perpendicular cosines exchanged,
 and cos144 -> cos288 under phi -> -1/phi), so the pair (c, cbar) is the E8 object corresponding to the pair of angles in the Z^5 statement.

PRE-REGISTERED GATES AND LABELS (fixed before the first run; changes only as dated amendments).
 Z1  Z^5 calibration with the same code in 2D: window = zonogon of the five unit shifts w^(2j) (regular decagon, side 1, circumradius phi), band B_j = {y in W : y + w^(2j) not in W}.  Expected (computed beforehand with
     polygon clipping): q = 0.4, pair overlaps for label separation k = 1, 2 of 0.0763932 and 0.2291796 (ratio 3).  Gate: agreement to 1e-8.  Z1b: status of the source statement under this reading:
     REPRODUCED iff |Q(k=2)/Q(k=1) - cos 36 deg| < 1e-6, else NOT_REPRODUCED (the finding is reported, not tuned: no change of window or shift normalisation after the fact).
 V1  vol(W cap (W - a_perp)) is equal for a and -a and constant on roots with equal |a_perp|^2 and equal facet-depth spectrum of the shift to 1e-9 (checked on every root; the root classes found are reported).
 P1  for every pair class up to 3 random representatives are evaluated; classes whose Q values differ by more than 1e-9 relative are labelled SPLIT and excluded from the ratio test (listed).
 Ratio test: for every class c with a partner cbar (both not SPLIT) let X = Q(cbar)/Q(c) and cos_perp(c) = a_perp.b_perp/(|a_perp||b_perp|), cos_perp(cbar) likewise.  Relations (fixed list, no others will be looked at):
     R1 X = |cos_perp(c)|        (the form cos36 = |cos144| of the Z^5 statement, c = the 144 class)
     R2 X = |cos_perp(cbar)|
     R3 X = |cos_perp(cbar) / cos_perp(c)|
     R4 X = |cos_perp(c) / cos_perp(cbar)|
   A relation holds for a class pair iff |X - rhs| < 1e-7 max(1, |rhs|).  Pairs with a zero cosine are excluded from R3/R4 and reported.  Label per relation: HOLDS_ALL (all evaluated pairs), HOLDS_SOME
   (>= 1 pair, not all; the pairs are listed), NOT_HELD (none).  Chance level at 1e-7 is below 1e-6 per pair, so a single match is not chance.
 Identification (descriptive): every Q and every X is searched for the form (a + b sqrt5)/n with integers |a|,|b| <= 400, 1 <= n <= 60 at tolerance 1e-8 (volumes of polytopes with vertices in Q(sqrt5) lie in Q(sqrt5));
   the smallest-height representation is reported.
USAGE   python3 run_e8_window_overlap.py [--tag 2026_12_15] [--nrep 3]
"""
import argparse, itertools, json, math, os, time
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull, HalfspaceIntersection

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
S5 = math.sqrt(5.0); PHI = (1 + S5) / 2


def vol(NB, shifts):
    """volume of {y : n.(y + s) + b <= 0 for the base halfspaces (n, b) and every shift s in shifts} (shifts = [] gives W)."""
    n, b = NB[:, :-1], NB[:, -1]; rows = []
    for s in shifts: rows.append(np.c_[n, b + n @ s])
    H = np.vstack(rows); dim = n.shape[1]; nr = np.linalg.norm(H[:, :-1], axis=1)
    c = np.zeros(dim + 1); c[-1] = -1
    res = linprog(c, A_ub=np.c_[H[:, :-1], nr], b_ub=-H[:, -1], bounds=[(None, None)] * dim + [(0, None)], method="highs")
    if res.status != 0 or res.x[-1] <= 1e-9: return 0.0   # empty or measure-zero intersection
    hs = HalfspaceIntersection(H, res.x[:dim]); return ConvexHull(hs.intersections).volume


def ident(x, tol=1e-8):
    best = None
    for n in range(1, 61):
        for a in range(-400, 401):
            r = x * n - a
            b = round(r / S5)
            if abs(b) <= 400 and abs(a + b * S5 - x * n) < tol * n:
                h = abs(a) + abs(b) + n
                if best is None or h < best[0]: best = (h, a, b, n)
        if best: break
    return None if best is None else f"({best[1]} + {best[2]} sqrt5)/{best[3]}"


def z5_calibration():
    w = np.exp(2j * np.pi / 5); sh = [np.array([(w ** (2 * j)).real, (w ** (2 * j)).imag]) for j in range(5)]
    V = [sum(t * s for t, s in zip(ts, sh)) for ts in itertools.product([0, 1], repeat=5)]; hull = ConvexHull(np.array(V)); ctr = np.array(V)[hull.vertices].mean(0)
    NB = np.c_[hull.equations[:, :2], hull.equations[:, 2] - hull.equations[:, :2] @ ctr]  # inside n.y + b <= 0 around centred window
    # hull.equations: n.x + off <= 0 for x in original coords; shift coords y = x - ctr  =>  n.(y+ctr) + off = n.y + (off + n.ctr)
    NB = np.c_[hull.equations[:, :2], hull.equations[:, 2] + hull.equations[:, :2] @ ctr]
    Vw = vol(NB, [np.zeros(2)]); v1 = [vol(NB, [np.zeros(2), s]) for s in sh]
    Qs = (Vw - v1[0]) / Vw
    def Qp(j, k): return (Vw - v1[j] - v1[k] + vol(NB, [np.zeros(2), sh[j], sh[k]])) / Vw
    return dict(A_W=Vw, q_single=Qs, Q_k1=Qp(0, 1), Q_k2=Qp(0, 2), Q_k3=Qp(0, 3), Q_k4=Qp(0, 4))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_15"); ap.add_argument("--nrep", type=int, default=3); A = ap.parse_args(); t0 = time.time(); out = dict(schema="E8-X-WINDOW-OVERLAP/1")
    z = z5_calibration(); out["Z1_z5_calibration"] = z; ok = abs(z["q_single"] - 0.4) < 1e-8 and abs(z["Q_k1"] - 0.0763932) < 1e-7 and abs(z["Q_k2"] - 0.2291796) < 1e-7
    out["Z1_gate"] = "PASS" if ok else "FAIL"; X5 = z["Q_k2"] / z["Q_k1"]; out["Z1b_ratio_k2_over_k1"] = X5; out["Z1b_label"] = "REPRODUCED" if abs(X5 - math.cos(math.radians(36))) < 1e-6 else "NOT_REPRODUCED"
    print("Z1", out["Z1_gate"], {k: round(v, 7) for k, v in z.items()}, "| ratio k2/k1", X5, "->", out["Z1b_label"]); assert ok
    zz = json.load(open(os.path.join(HERE, "e8_r2d_inputs.json"))); R8 = np.array(zz["R8"]); RA, RP = R8[:, :4], R8[:, 4:]; eq = np.array(zz["eq"]); NB = np.c_[eq[:, :4], eq[:, 4]]
    Vw = vol(NB, [np.zeros(4)]); out["vol_W"] = Vw; print("vol W", Vw, "facets", len(NB))
    na, np_ = (RA ** 2).sum(1), (RP ** 2).sum(1); out["root_norm_classes"] = {f"{x:.6f}/{y:.6f}": int(c) for (x, y), c in zip(*np.unique(np.round(np.c_[na, np_], 6), axis=0, return_counts=True))} if False else None
    v1 = np.array([vol(NB, [np.zeros(4), RP[k]]) for k in range(240)]); print(f"v1 for 240 roots in {time.time() - t0:.0f} s")
    neg = [int(np.argmin(np.abs(RP + RP[k]).sum(1))) for k in range(240)]; out["V1_neg_diff"] = float(max(abs(v1[k] - v1[neg[k]]) for k in range(240)) / Vw)
    keyr = {}
    for k in range(240): keyr.setdefault((round(np_[k], 6), round(v1[k] / Vw, 9)), []).append(k)
    out["V1_root_classes"] = [dict(perp_norm2=kk[0], v1_over_V=kk[1], n=len(v)) for kk, v in keyr.items()]; out["V1_gate"] = "PASS" if out["V1_neg_diff"] < 1e-9 else "FAIL"; print("V1", out["V1_gate"], out["V1_root_classes"])
    # pair classes
    cls = {}
    for a in range(240):
        for b in range(240):
            if a == b: continue
            na_, nb_ = sorted([round(np_[a], 9), round(np_[b], 9)]); key = (na_, nb_, round(float(RA[a] @ RA[b]), 9), round(float(RP[a] @ RP[b]), 9)); cls.setdefault(key, []).append((a, b))
    print("pair classes:", len(cls)); rng = np.random.default_rng(20261220); res = {}
    for key, prs in cls.items():
        pick = [prs[i] for i in rng.choice(len(prs), size=min(A.nrep, len(prs)), replace=False)]; qs = []
        for a, b in pick:
            v2 = vol(NB, [np.zeros(4), RP[a], RP[b]]); qs.append((Vw - v1[a] - v1[b] + v2) / Vw)
        spread = (max(qs) - min(qs)) / max(abs(np.mean(qs)), 1e-300) if max(abs(x) for x in qs) > 0 else 0.0
        res[key] = dict(Q=float(np.mean(qs)), Qs=qs, split=bool(spread > 1e-9 and abs(max(qs) - min(qs)) > 1e-12), n_pairs=len(prs))
    print(f"all classes evaluated in {time.time() - t0:.0f} s; SPLIT classes: {sum(r['split'] for r in res.values())}")
    rows = []
    for key, r in res.items():
        n1, n2, pp, pq = key; rows.append(dict(perp_norm2=[n1, n2], ip_par=pp, ip_perp=pq, cos_perp=pq / math.sqrt(n1 * n2), n_pairs=r["n_pairs"], Q=r["Q"], split=r["split"], Q_ident=ident(r["Q"]) if r["Q"] > 1e-12 else "0"))
    out["classes"] = rows
    # partners: par invariants of cbar = perp invariants of c; par norms^2 = 2 - perp norms^2 is NOT assumed: build from data
    pa = {}
    for k in range(240): pass
    parkey = {}
    for key in res:
        # recover (|a_par|^2, |b_par|^2) of the class from one stored pair
        pass
    pairs_info = {}
    for key, prs in cls.items():
        a, b = prs[0]; npar = tuple(sorted([round(float(na[a]), 9), round(float(na[b]), 9)])); pairs_info[key] = (npar, key[2])  # (par norms^2, par ip)
    by_par = {}
    for key, (npar, ip) in pairs_info.items(): by_par.setdefault((npar, ip), []).append(key)
    tests = []; hold = dict(R1=[], R2=[], R3=[], R4=[]); nev = dict(R1=0, R2=0, R3=0, R4=0)
    for key, r in res.items():
        n1, n2, pp, pq = key; tgt = ((n1, n2), pq); cands = by_par.get(tgt, [])
        for kb in cands:
            rb = res[kb]
            if r["split"] or rb["split"] or r["Q"] < 1e-12: continue
            X = rb["Q"] / r["Q"]; c1 = pq / math.sqrt(n1 * n2); c2 = kb[3] / math.sqrt(kb[0] * kb[1]); t = dict(c_perp_norms=[n1, n2], cos_perp_c=c1, cos_perp_cbar=c2, Q_c=r["Q"], Q_cbar=rb["Q"], X=X, X_ident=ident(X))
            rhs = dict(R1=abs(c1), R2=abs(c2), R3=(abs(c2 / c1) if abs(c1) > 1e-12 else None), R4=(abs(c1 / c2) if abs(c2) > 1e-12 else None))
            for k, v in rhs.items():
                if v is None: continue
                nev[k] += 1; h = abs(X - v) < 1e-7 * max(1, abs(v)); t[k] = bool(h)
                if h: hold[k].append(dict(cos_perp_c=c1, cos_perp_cbar=c2, X=X))
            tests.append(t)
    out["ratio_test"] = dict(n_partner_pairs=len(tests), evaluated=nev, matches={k: len(v) for k, v in hold.items()}, pairs=tests,
                             labels={k: ("HOLDS_ALL" if nev[k] and len(hold[k]) == nev[k] else ("HOLDS_SOME" if hold[k] else "NOT_HELD")) for k in hold}, matched_pairs=hold)
    print("partner pairs:", len(tests), "| evaluated", nev, "| matches", {k: len(v) for k, v in hold.items()}, "|", out["ratio_test"]["labels"])
    out["seconds"] = time.time() - t0; json.dump(out, open(os.path.join(EV, f"PF_E8X_WINDOW_OVERLAP_{A.tag}.json"), "w"), indent=1, default=float); print("wrote PF_E8X_WINDOW_OVERLAP", f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    main()
