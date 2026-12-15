#!/usr/bin/env python3
"""E8-X-GALOIS-WALK: one cross-link between the window geometry (translated-window overlap volumes of E8-X-WINDOW-OVERLAP) and the spinor walk geometry (Clifford-weighted closed 4-walks of E8-X-SPINOR-WALK),
through the parallel <-> perpendicular (Galois, sqrt5 -> -sqrt5) swap.

DOMAIN.  The 255-class table of E8-X-INVARIANTS (one stored representative per class), the neighbour rule "y + alpha_perp in W" of E8-X-GRAV-R2D, the gamma matrices of its inputs, and the exact window volumes of
E8-X-WINDOW-OVERLAP.  Nothing about a limit, a gauge action or a gap is tested.  The two objects stay separate: Part A is a walk-side statement, Part B a window-side statement; the bridge between them is the
pair term (degree and degree squared), the only place where window overlap volumes enter the exact m4 formula.

OPERATORS.  Same graph and same gamma matrices as D0, with the link weight changed (variants fixed here, before any run):
   P: block 0.5 i (v.Gamma) with v = alpha_par (un-normalised parallel link vector);   G: the same with v = alpha_perp.   (D0 itself uses v/|v|.)
 m2^X = sum over links |v|^2 and, with the Clifford identity, for every closed 4-walk with link vectors v1..v4 (steps o->a->b->c->o) the weight is
   (1/4) [ (v1.v2)(v3.v4) - (v1.v3)(v2.v4) + (v1.v4)(v2.v3) ],   m4^X = sum of these over ALL closed 4-walks through the origin (backtracks included).
 Every inner product v_i.v_j of parallel parts of E8 roots lies in Q(sqrt5), and the perpendicular inner product is its Galois conjugate (checked in E8-X-WINDOW-OVERLAP: e.g. -1.4472 <-> -0.5528), so the
 weight of every closed walk for G is the Galois conjugate of its weight for P.  Hence m4^P = a + b sqrt5 and m4^G = a - b sqrt5 with a, b rational.

PRE-REGISTERED GATES AND LABELS (fixed before the first run; changes only as dated amendments).
 A1  m4^P and m4^G from the walk formula equal the sparse-matrix value ||H^2 e||^2 to 1e-10 relative on every one of the 255 classes (else Part A is withdrawn).
 A2  a = (m4^P + m4^G)/2 and b = (m4^P - m4^G)/(2 sqrt5) are rational: the smallest D <= 1000 with |D x - round(D x)| < 1e-7 is found for every class and for both a and b.  Label GALOIS_CONJUGATE_SUMS iff this holds
     for all 255 classes; else NOT_IN_Q_SQRT5 with the failing classes listed.  Descriptive: the distribution of the denominators, and of b / a (the irrational fraction of the walk weight).
 B1  Window prediction of the pair term.  With f_alpha = 1 - v1(alpha)/V and Q the overlap fraction of E8-X-WINDOW-OVERLAP:  <d> = sum_alpha (1 - f_alpha),
        <d^2> = <d> + sum over ordered pairs alpha != beta of (1 - f_alpha - f_beta + Q(alpha, beta)),
     summed over the 25 pair classes with their ordered-pair counts.  Patch value: the mean of d and d^2 over the sites of the 255-class table (weights = class site counts).  Label AGREES iff both relative
     differences are below 1.0 percent, else DISAGREES (values reported; the tolerance is not changed afterwards).
 Bridge verdict (fixed): PAIR_LEVEL_BRIDGE iff A1, A2 and B1 all pass.  The four-window overlaps that govern L4 itself (cycle densities) are not computed here; the verdict says nothing about L4 beyond A2.
USAGE   python3 run_e8_galois_walk.py [--tag 2026_12_14] [--out-tag 2026_12_15] [--workers 2]
"""
import argparse, importlib.util, json, math, os, time
from multiprocessing import Pool
import numpy as np
import scipy.sparse as sps

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
R2D = _load("r2d", "run_e8_boundary_hierarchy_r2d.py"); S5 = math.sqrt(5.0); T0 = time.time()


def formula(nd, A, col):
    """(m2, m4) by closed-walk Clifford weights with link vectors = displacement in coordinates col (slice 0:4 parallel, 4:8 perpendicular)."""
    X = nd[:, col]; No = np.where(A[0])[0]; V = lambda i, j: X[j] - X[i]; m2 = sum(float(V(0, a) @ V(0, a)) for a in No); m4 = 0.0
    for a in No:
        v1 = V(0, a)
        for b in np.where(A[a])[0]:
            cs = np.where(A[b] & A[0])[0]
            if len(cs) == 0: continue
            v2 = V(a, b); v3 = X[cs] - X[b]; v4 = X[0] - X[cs]
            m4 += ((v1 @ v2) * (v3 * v4).sum(1) - (v3 @ v1) * (v4 @ v2) + (v4 @ v1) * (v3 @ v2)).sum()
    return m2, m4 / 4.0


def matrix(nd, Ei, Ej, col, GAM):
    n = len(nd); d = nd[Ej][:, col] - nd[Ei][:, col]; blk = 0.5j * np.einsum("kc,cab->kab", d, GAM); ar = np.arange(4)
    rows = np.concatenate([(4 * Ei[:, None, None] + ar[None, :, None] + 0 * ar[None, None, :]).ravel(), (4 * Ej[:, None, None] + ar[None, :, None] + 0 * ar[None, None, :]).ravel()])
    cols = np.concatenate([(4 * Ej[:, None, None] + 0 * ar[None, :, None] + ar[None, None, :]).ravel(), (4 * Ei[:, None, None] + 0 * ar[None, :, None] + ar[None, None, :]).ravel()])
    vals = np.concatenate([blk.ravel(), blk.conj().transpose(0, 2, 1).ravel()]); H = sps.coo_matrix((vals, (rows, cols)), shape=(4 * n, 4 * n)).tocsr(); H.sum_duplicates()
    V0 = np.zeros((4 * n, 4), complex); V0[:4] = np.eye(4); c1 = H @ V0; c2 = H @ c1; return float((np.abs(c1) ** 2).sum()), float((np.abs(c2) ** 2).sum())


def task(a):
    i, rep = a; rep = np.asarray(rep, float); GAM = R2D.load_inputs()["GAM"]; nd, Ei, Ej = R2D.ball(rep[:4], rep[4:], 2); n = len(nd)
    A = np.zeros((n, n), bool); A[Ei, Ej] = 1; A[Ej, Ei] = 1; out = dict(i=i)
    for nm, col in (("P", slice(0, 4)), ("G", slice(4, 8))):
        f2, f4 = formula(nd, A, col); h2, h4 = matrix(nd, Ei, Ej, col, GAM); out[nm] = dict(m2=f2, m4=f4, rel2=abs(f2 - h2) / h2, rel4=abs(f4 - h4) / h4)
    return out


def ratden(x, Dmax=1000, tol=1e-7):
    for D in range(1, Dmax + 1):
        if abs(D * x - round(D * x)) < tol: return D
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--out-tag", default="2026_12_15"); ap.add_argument("--workers", type=int, default=2); A = ap.parse_args()
    reps = {tuple(c["key"]): c for c in json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]}
    tab = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json")))["table"]; out = dict(schema="E8-X-GALOIS-WALK/1", n_rows=len(tab))
    jobs = [(i, reps[(r["x2"], r["y2"], r["omega"], r["degree"])]["reps"][0]) for i, r in enumerate(tab)]
    with Pool(A.workers) as P: res = P.map(task, jobs, chunksize=2)
    print(f"walk formulas for {len(res)} classes in {time.time() - T0:.0f} s")
    e = max(max(r[k]["rel2"], r[k]["rel4"]) for r in res for k in "PG"); out["A1_max_rel_err"] = e; out["A1"] = "PASS" if e < 1e-10 else "FAIL"; print("A1", out["A1"], e)
    aa = np.array([(r["P"]["m4"] + r["G"]["m4"]) / 2 for r in res]); bb = np.array([(r["P"]["m4"] - r["G"]["m4"]) / (2 * S5) for r in res])
    Da = [ratden(x) for x in aa]; Db = [ratden(x) for x in bb]; bad = [i for i in range(len(res)) if Da[i] is None or Db[i] is None]
    out["A2_rational_part_denominators"] = {str(k): int(v) for k, v in zip(*np.unique([d for d in Da if d], return_counts=True))}; out["A2_irrational_part_denominators"] = {str(k): int(v) for k, v in zip(*np.unique([d for d in Db if d], return_counts=True))}
    out["A2_failing_classes"] = [[tab[i]["x2"], tab[i]["degree"]] for i in bad]; out["A2"] = "GALOIS_CONJUGATE_SUMS" if not bad else "NOT_IN_Q_SQRT5"
    ratio = bb * S5 / aa; out["b_sqrt5_over_a"] = dict(min=float(ratio.min()), max=float(ratio.max()), mean=float(ratio.mean()), std=float(ratio.std()))
    q4 = np.array([r["q4"] for r in tab]); out["corr_ratio_vs_q4"] = float(np.corrcoef(ratio, q4)[0, 1]); print("A2", out["A2"], "denominators a:", out["A2_rational_part_denominators"], "b:", out["A2_irrational_part_denominators"], "| b*sqrt5/a", out["b_sqrt5_over_a"])
    W = json.load(open(os.path.join(EV, "PF_E8X_WINDOW_OVERLAP_2026_12_15.json"))); V1 = {round(c["perp_norm2"], 6): (c["v1_over_V"], c["n"]) for c in W["V1_root_classes"]}
    d_win = sum(n * v for v, n in V1.values()); d2_win = d_win
    for c in W["classes"]:
        n1, n2 = c["perp_norm2"]; fa = 1 - V1[round(n1, 6)][0]; fb = 1 - V1[round(n2, 6)][0]; d2_win += c["n_pairs"] * (1 - fa - fb + c["Q"])
    w = np.array([r.get("n_sites", r.get("count", 0)) for r in tab], float); d = np.array([r["degree"] for r in tab], float); d_pat = float((w * d).sum() / w.sum()); d2_pat = float((w * d * d).sum() / w.sum())
    rd, rd2 = abs(d_win - d_pat) / d_pat, abs(d2_win - d2_pat) / d2_pat; out["B1"] = dict(d_window=d_win, d_patch=d_pat, rel_d=rd, d2_window=d2_win, d2_patch=d2_pat, rel_d2=rd2, patch_sites=float(w.sum()), label="AGREES" if (rd < 0.01 and rd2 < 0.01) else "DISAGREES")
    print("B1", out["B1"]); out["bridge_verdict"] = "PAIR_LEVEL_BRIDGE" if (out["A1"] == "PASS" and out["A2"] == "GALOIS_CONJUGATE_SUMS" and out["B1"]["label"] == "AGREES") else "NOT_ESTABLISHED"; print("verdict", out["bridge_verdict"])
    out["per_class"] = [dict(x2=tab[i]["x2"], degree=tab[i]["degree"], mP=res[i]["P"]["m4"], mG=res[i]["G"]["m4"], a=float(aa[i]), b=float(bb[i]), Da=Da[i], Db=Db[i]) for i in range(len(res))]
    out["seconds"] = time.time() - T0; json.dump(out, open(os.path.join(EV, f"PF_E8X_GALOIS_WALK_{A.out_tag}.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
