#!/usr/bin/env python3
"""E8-X-GRAV-R2E: is the moment ratio q (q4, q6, q8) a function of |y|^2 alone on the E8 -> H4+H4' model set?

DOMAIN.  The class table of E8-X-GRAV-R2D (one row per 2I x 2I orbit class: |x|^2, |y|^2, Omega, failure-band degree, exact moments m2..m8, ratios
q4 = m4/m2^2, q6 = m6/m2^3, q8 = m8/m2^4).  Only that table is used; nothing is recomputed.

PRE-REGISTERED DEFINITIONS (written before this script was run on the table; changes after a run only as dated amendments in this file).
 Classes: all rows of classes.jsonl.  |y|^2 is taken as stored (rounded to 4 decimals in the class key).
 T1 (exact tie test).  Group classes whose stored |y|^2 values are equal.  A group is a tie group if it has >= 2 classes.  For each tie group and each
   ratio, spread = (max - min) / mean of q.  Moments are exact to about 1e-14, so:
     CONSISTENT_EXACT  iff there are >= 3 tie groups and every spread < 1e-9 for that ratio;
     REFUTED_EXACT     iff any tie group has spread > 1e-6 for that ratio;
     INSUFFICIENT      iff fewer than 3 tie groups; otherwise INCONCLUSIVE (spreads between 1e-9 and 1e-6 in some group, none above 1e-6).
   Tie groups are also split into 'same Omega' (equal stored Omega, different degree or |x|^2) and 'different Omega' and reported separately.
   |y|^2 equality at 4 decimals can merge distinct values closer than 5e-5; the list of tie groups with their members is written out so this can be inspected.
 T2 (smooth-function diagnostic, descriptive).  Pool-adjusted pool-adjacent-violators (isotonic) regression of q on one variable v in {|y|^2, Omega, degree, |x|^2},
   both directions fitted, the direction with the larger R^2 kept; R^2 = 1 - SSR/SST over all classes.  Residual of the |y|^2 fit versus each of the other three
   variables: Spearman rho and permutation p (nperm permutations, seed 20261214).  Isotonic regression is flexible, so R^2 values are compared across
   variables on the same classes and are not a significance test.
 AMENDMENT 2026-12-14 (added after the first run on the R2D table; does not change T1, T2 or the verdict): T1b reports, descriptively, (i) T1 recomputed without
   rows flagged split (a split class is two orbits that D1 could not tell apart), and (ii) classes that share both |y|^2 and Omega (differing in degree or |x|^2): number of such groups
   and min / median / max spread per ratio.
 OVERALL per ratio:  FUNCTION_OF_Y2 iff T1 = CONSISTENT_EXACT;  NOT_A_FUNCTION_OF_Y2 iff T1 = REFUTED_EXACT;  otherwise UNDETERMINED
   (with the T2 R^2 values reported as description only).  No gate is relaxed after a run.
USAGE   python3 run_e8_y2_function_test.py classes.jsonl [--nperm 20000] [--out e8x_y2_function_test.json]
"""
import argparse, json, sys
import numpy as np
from scipy.stats import rankdata, spearmanr

SEED = 20261214


def pav(x, y):
    o = np.argsort(x, kind="stable"); xs = x[o]; ys = y[o]
    # merge ties in x first
    vals, wts, blocks = [], [], []
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]: j += 1
        vals.append(ys[i:j + 1].mean()); wts.append(j - i + 1); blocks.append(list(range(i, j + 1))); i = j + 1
    st_v, st_w, st_b = [], [], []
    for v, w, b in zip(vals, wts, blocks):
        st_v.append(v); st_w.append(w); st_b.append(list(b))
        while len(st_v) > 1 and st_v[-2] > st_v[-1]:
            v2, w2, b2 = st_v.pop(), st_w.pop(), st_b.pop()
            v1, w1, b1 = st_v.pop(), st_w.pop(), st_b.pop()
            st_v.append((v1 * w1 + v2 * w2) / (w1 + w2)); st_w.append(w1 + w2); st_b.append(b1 + b2)
    fit_sorted = np.empty(len(xs))
    for v, b in zip(st_v, st_b): fit_sorted[b] = v
    fit = np.empty(len(xs)); fit[o] = fit_sorted
    return fit


def iso_r2(x, q):
    best = None
    for sign in (1, -1):
        f = sign * pav(x, sign * q) if sign == 1 else -pav(x, -q)
        r2 = 1 - np.sum((q - f) ** 2) / np.sum((q - q.mean()) ** 2)
        if best is None or r2 > best[0]: best = (r2, f, "increasing" if sign == 1 else "decreasing")
    return best


def perm_p(a, b, nperm, rng):
    ra, rb = rankdata(a), rankdata(b)
    obs = spearmanr(ra, rb)[0]; cnt = 0
    for _ in range(nperm):
        if abs(np.corrcoef(ra, rng.permutation(rb))[0, 1]) >= abs(obs) - 1e-15: cnt += 1
    return float(obs), (cnt + 1) / (nperm + 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("classes"); ap.add_argument("--nperm", type=int, default=20000); ap.add_argument("--out", default="e8x_y2_function_test.json")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.classes) if l.strip()]
    y2 = np.array([r["y2"] for r in rows]); om = np.array([r["omega"] for r in rows]); dg = np.array([r["degree"] for r in rows], float); x2 = np.array([r["x2"] for r in rows])
    out = dict(domain="E8-X-GRAV-R2E: q as a function of |y|^2 on the E8 model set (class table of E8-X-GRAV-R2D)", n_classes=len(rows), n_split=sum(1 for r in rows if r.get("split")), nperm=a.nperm, seed=SEED)
    rng = np.random.default_rng(SEED)
    groups = {}
    for i, r in enumerate(rows): groups.setdefault(round(r["y2"], 4), []).append(i)
    ties = {k: v for k, v in groups.items() if len(v) >= 2}
    out["T1"] = {}
    out["tie_groups"] = [dict(y2=k, members=[dict(x2=rows[i]["x2"], omega=rows[i]["omega"], degree=rows[i]["degree"], q4=rows[i]["q4"], q6=rows[i]["q6"], q8=rows[i]["q8"], sub=rows[i].get("sub"), split=rows[i].get("split")) for i in v]) for k, v in sorted(ties.items())]
    verdict = {}
    for qn in ("q4", "q6", "q8"):
        sp = []
        for k, v in ties.items():
            vals = np.array([rows[i][qn] for i in v]); sp.append(dict(y2=k, n=len(v), spread=float((vals.max() - vals.min()) / vals.mean()),
                same_omega=bool(len({round(rows[i]["omega"], 6) for i in v}) == 1)))
        mx = max([s["spread"] for s in sp], default=0.0)
        if len(sp) < 3: t1 = "INSUFFICIENT"
        elif mx > 1e-6: t1 = "REFUTED_EXACT"
        elif mx < 1e-9: t1 = "CONSISTENT_EXACT"
        else: t1 = "INCONCLUSIVE"
        out["T1"][qn] = dict(verdict=t1, n_tie_groups=len(sp), n_same_omega=sum(s["same_omega"] for s in sp), n_diff_omega=sum(not s["same_omega"] for s in sp),
            max_spread=mx, max_spread_same_omega=max([s["spread"] for s in sp if s["same_omega"]], default=None), max_spread_diff_omega=max([s["spread"] for s in sp if not s["same_omega"]], default=None),
            n_groups_spread_gt_1e6=sum(s["spread"] > 1e-6 for s in sp), n_groups_spread_lt_1e9=sum(s["spread"] < 1e-9 for s in sp))
        verdict[qn] = {"CONSISTENT_EXACT": "FUNCTION_OF_Y2", "REFUTED_EXACT": "NOT_A_FUNCTION_OF_Y2"}.get(t1, "UNDETERMINED")
    ns = [r for r in rows if not r.get("split")]; gn = {}
    for r in ns: gn.setdefault(round(r["y2"], 4), []).append(r)
    gyo = {}
    for r in rows: gyo.setdefault((round(r["y2"], 4), round(r["omega"], 6)), []).append(r)
    out["T1b"] = {}
    for qn in ("q4", "q6", "q8"):
        def spreads(gr):
            return [float((max(x[qn] for x in v) - min(x[qn] for x in v)) / np.mean([x[qn] for x in v])) for v in gr.values() if len(v) >= 2]
        s1, s2 = spreads(gn), spreads(gyo)
        out["T1b"][qn] = dict(no_split_groups=len(s1), no_split_min_spread=min(s1), no_split_n_gt_1e6=sum(x > 1e-6 for x in s1),
            same_y2_and_omega_groups=len(s2), same_y2_and_omega_min=min(s2), same_y2_and_omega_median=float(np.median(s2)), same_y2_and_omega_max=max(s2), same_y2_and_omega_n_gt_1e6=sum(x > 1e-6 for x in s2))
    out["T2"] = {}
    for qn in ("q4", "q6", "q8"):
        q = np.array([r[qn] for r in rows]); t = {}
        for vn, v in (("y2", y2), ("omega", om), ("degree", dg), ("x2", x2)):
            r2, f, d = iso_r2(v, q); t["R2_" + vn] = float(r2); t["dir_" + vn] = d
            if vn == "y2": res = q - f
        for vn, v in (("omega", om), ("degree", dg), ("x2", x2)):
            rho, p = perm_p(res, v, a.nperm, rng); t["resid_y2_vs_" + vn] = dict(rho=rho, p=p)
        out["T2"][qn] = t
    out["overall"] = verdict
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps(dict(overall=verdict, T1={k: {x: y for x, y in v.items()} for k, v in out["T1"].items()}), indent=1))
    print(json.dumps(out["T2"], indent=1))


if __name__ == "__main__":
    main()
