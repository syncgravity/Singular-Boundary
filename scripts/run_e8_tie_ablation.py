#!/usr/bin/env python3
"""E8-X-TIE-ABLATION: what distinguishes classes that share |y|^2 but differ in q4, q6, q8; feature ablation with permutation nulls; sensitivity to the origin class.

DOMAIN.  The 255-class analysis table written by scripts/run_e8_invariant_table.py (research/evidence/PF_E8X_INVARIANTS_<tag>.json: key, exact q4, q6, q8, degree,
Omega, |x|^2, |y|^2, NB1, NB2 and DEPTH features of orbit representatives; the split key is excluded).  Nothing is recomputed from sites.

PRE-REGISTERED DEFINITIONS AND TESTS (fixed before the first run; later changes only as dated amendments).
 Tie groups: classes with equal stored |y|^2 (4 decimals), >= 2 members.  Within-group quantities are deviations from the group mean.
 Features (19): degree, Omega, |x|^2 [BASE]; nb1_mean, nb1_std, nb1_min, nb1_max, nb1_fracdW, nb1_omega [NB1]; nb2_count, nb2_mean, nb2_std, nb2_fracdW, nb2_omega [NB2];
   gap2, ncontact, p12, p60, med [DEPTH].  |y|^2 is constant inside a group and is not a feature here.
 A. Distinguishing high-spread groups.  Per ratio, group spread s_g = (max q - min q)/mean q.  For every feature f the group range r_g(f) = max - min of f in the group.
    Spearman rho(s_g, r_g(f)) over the tie groups, permutation p (20000, seed 20261216).  19 features x 3 ratios = 57 tests; a test is called RESOLVED iff p < 0.05/57
    (Bonferroni).  Also reported: the number of groups with identical (degree, Omega) and with identical Omega (any degree), and the mean spread of the latter versus the rest.
    AMENDMENT 2026-12-15 (before the first completed run; the first attempt stopped on a formatting error because no whole tie group has identical degree and Omega): added A2, the sub-groups of classes
    sharing both |y|^2 and Omega (stored to 6 decimals): their number, how many differ in degree and in |x|^2, and the spread of q inside them.  The 'identical' counts above are kept and are 0.
 B. Within-group regression and ablation.  Target: group-demeaned q (per ratio).  Inputs: group-demeaned, then standardised features.  Ridge 1.0 (fixed).  Leave-one-group-out
    prediction.  W = 1 - SSE / SST on the demeaned target (out of group).  Null: permute the q values inside each group (2000 permutations, seed 20261216); p = (1 + #{W_null >= W}) / 2001.
    Feature sets: ALL; ALL minus each of BASE, NB1, NB2, DEPTH; each of BASE, NB1, NB2, DEPTH alone; ALL minus each single feature (19 runs).  A set is called INFORMATIVE iff p < 0.01 and W > 0.
    No closed form is claimed from any of these.
 C. Origin sensitivity.  The origin class (|y|^2 = 0) is a singleton and cannot enter A or B.  The global out-of-fold fits of run_e8_invariant_table.py (models M5, M6, M7, ridge 1e-3,
    10-fold grouped by |y|^2, seed 20261215) are recomputed with and without the origin row; out-of-fold R^2 and within-tie variance explained are compared.
 D. Residual list.  For the best ablation-B set per ratio (largest W) the five groups with the largest within-group residual range (relative to mean q) are listed with their
    feature ranges, for inspection.
 The script writes research/evidence/PF_E8X_TIE_ABLATION_<tag>.json and prints a log.
USAGE   python3 run_e8_tie_ablation.py [--tag 2026_12_14]
"""
import argparse, importlib.util, json, os, sys, time
import numpy as np
from scipy.stats import rankdata, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
_s = importlib.util.spec_from_file_location("inv", os.path.join(HERE, "run_e8_invariant_table.py")); INV = importlib.util.module_from_spec(_s); _s.loader.exec_module(INV)
BASE = ["degree", "omega", "x2"]; NB1 = INV.FEATS[:6]; NB2 = INV.FEATS[6:11]; DEP = INV.FEATS[11:]; ALL = BASE + NB1 + NB2 + DEP
GROUPS = dict(BASE=BASE, NB1=NB1, NB2=NB2, DEPTH=DEP)
SEED = 20261216


def tie_groups(tab):
    g = {}
    for i, r in enumerate(tab): g.setdefault(r["y2"], []).append(i)
    return [np.array(v) for v in g.values() if len(v) >= 2]


def logo_W(X, q, tg, lam=1.0, perm_q=None):
    qq = q if perm_q is None else perm_q
    idx = np.concatenate(tg); Xd = np.zeros_like(X); qd = np.zeros_like(qq)
    for g in tg: Xd[g] = X[g] - X[g].mean(0); qd[g] = qq[g] - qq[g].mean()
    mu, sd = Xd[idx].mean(0), Xd[idx].std(0); sd[sd == 0] = 1; Z = (Xd - mu) / sd; pred = np.zeros(len(qq)); sse = sst = 0.0
    for k, g in enumerate(tg):
        tr = np.concatenate([h for j, h in enumerate(tg) if j != k]); M = Z[tr]; co = np.linalg.solve(M.T @ M + lam * np.eye(M.shape[1]), M.T @ qd[tr])
        p = Z[g] @ co; sse += ((qd[g] - p) ** 2).sum(); sst += (qd[g] ** 2).sum()
    return 1 - sse / sst, None


def logo_pred(X, q, tg, lam=1.0):
    idx = np.concatenate(tg); Xd = np.zeros_like(X); qd = np.zeros_like(q)
    for g in tg: Xd[g] = X[g] - X[g].mean(0); qd[g] = q[g] - q[g].mean()
    mu, sd = Xd[idx].mean(0), Xd[idx].std(0); sd[sd == 0] = 1; Z = (Xd - mu) / sd; pred = np.zeros(len(q))
    for k, g in enumerate(tg):
        tr = np.concatenate([h for j, h in enumerate(tg) if j != k]); M = Z[tr]; co = np.linalg.solve(M.T @ M + lam * np.eye(M.shape[1]), M.T @ qd[tr]); pred[g] = Z[g] @ co
    return pred, qd


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--nperm", type=int, default=20000); ap.add_argument("--nnull", type=int, default=2000); A = ap.parse_args(); t0 = time.time()
    J = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json"))); tab = J["table"]; n = len(tab); rng = np.random.default_rng(SEED)
    # restore origin gap2 as stored (already 0 in the table)
    Q = {k: np.array([r[k] for r in tab]) for k in ("q4", "q6", "q8")}; X = np.array([[r[f] for f in ALL] for r in tab], float); tg = tie_groups(tab)
    print("rows", n, "tie groups", len(tg), "rows in groups", sum(len(g) for g in tg)); out = dict(schema="E8-X-TIE-ABLATION/1", tag=A.tag, n_rows=n, n_tie_groups=len(tg), A={}, B={}, C={}, D={})
    # ---- A
    ident = np.array([len(set((round(tab[i]["degree"]), round(tab[i]["omega"], 6)) for i in g)) == 1 for g in tg])
    identO = np.array([len(set(round(tab[i]["omega"], 6) for i in g)) == 1 for g in tg])
    out["A"]["n_groups_identical_degree_omega"] = int(ident.sum()); out["A"]["n_groups_identical_omega"] = int(identO.sum()); res = {}
    for qn, q in Q.items():
        sp = np.array([(q[g].max() - q[g].min()) / q[g].mean() for g in tg]); res[qn] = dict(mean_spread_identical_omega=float(sp[identO].mean()) if identO.any() else None, mean_spread_identical_degree_omega=float(sp[ident].mean()) if ident.any() else None,
                                                                                         mean_spread_rest=float(sp[~ident].mean()), tests={})
        for j, f in enumerate(ALL):
            rg = np.array([X[g, j].max() - X[g, j].min() for g in tg])
            if rg.std() == 0: res[qn]["tests"][f] = dict(rho=None, p=None, resolved=False, note="constant range"); continue
            rho = float(spearmanr(sp, rg)[0]); a = rankdata(sp); b = rankdata(rg); c = 0
            for _ in range(A.nperm): c += abs(np.corrcoef(rng.permutation(a), b)[0, 1]) >= abs(np.corrcoef(a, b)[0, 1]) - 1e-12
            p = (c + 1) / (A.nperm + 1); res[qn]["tests"][f] = dict(rho=rho, p=p, resolved=bool(p < 0.05 / 57))
        top = sorted(((v["rho"], f, v["p"]) for f, v in res[qn]["tests"].items() if v["rho"] is not None), key=lambda t: -abs(t[0]))[:5]
        print(f"A {qn}: groups identical(deg,Omega) {int(ident.sum())}, identical Omega {int(identO.sum())}; mean spread identical-Omega {res[qn]['mean_spread_identical_omega']}; rest {res[qn]['mean_spread_rest']:.3f}; top |rho|:", [(f, round(r, 2), f"{p:.1e}", p < 0.05 / 57) for r, f, p in top])
    out["A"]["ratios"] = res
    sub = {}
    for i, r in enumerate(tab): sub.setdefault((r["y2"], round(r["omega"], 6)), []).append(i)
    sub = [np.array(v) for v in sub.values() if len(v) >= 2]; A2 = dict(n_subgroups=len(sub), degrees_differ=int(sum(len({tab[i]["degree"] for i in g}) > 1 for g in sub)), x2_differ=int(sum(len({tab[i]["x2"] for i in g}) > 1 for g in sub)))
    for qn, q in Q.items():
        sp = np.array([(q[g].max() - q[g].min()) / q[g].mean() for g in sub]); A2[qn] = dict(mean_spread=float(sp.mean()), median_spread=float(np.median(sp)), max_spread=float(sp.max()))
    out["A"]["same_y2_same_omega_subgroups"] = A2; print("A2 subgroups sharing |y|^2 and Omega:", A2)
    # ---- B
    sets = {"ALL": ALL, **{f"ALL-{k}": [f for f in ALL if f not in v] for k, v in GROUPS.items()}, **{f"only-{k}": v for k, v in GROUPS.items()}, **{f"ALL-{f}": [g for g in ALL if g != f] for f in ALL}}
    B = {}
    for qn, q in Q.items():
        B[qn] = {}
        for sn, cols in sets.items():
            ix = [ALL.index(c) for c in cols]; W, _ = logo_W(X[:, ix], q, tg); c = 0; r2 = np.random.default_rng(SEED)
            for _ in range(A.nnull):
                qp = q.copy()
                for g in tg: qp[g] = r2.permutation(q[g])
                Wn, _ = logo_W(X[:, ix], q, tg, perm_q=qp); c += Wn >= W
            p = (c + 1) / (A.nnull + 1); B[qn][sn] = dict(W=float(W), p=p, informative=bool(p < 0.01 and W > 0), n_features=len(cols))
        print(f"B {qn}: ALL W={B[qn]['ALL']['W']:.3f} p={B[qn]['ALL']['p']:.4f} | " + " ".join(f"{k} {B[qn][k]['W']:+.3f}" for k in ("ALL-BASE", "ALL-NB1", "ALL-NB2", "ALL-DEPTH", "only-BASE", "only-NB1", "only-NB2", "only-DEPTH")))
    out["B"] = B
    # ---- C
    keep = np.array([r["y2"] > 0 for r in tab]); C = {}
    sets2 = dict(M5=["degree", "degree2", "omega", "y2", "x2"] + NB1 + NB2, M6=["degree", "degree2", "omega", "y2", "x2"] + NB1 + NB2 + DEP, M7=["degree", "degree2"] + NB1 + NB2 + ["p12", "p60", "med"])
    for r in tab: r["degree2"] = float(r["degree"]) ** 2
    for m, cols in sets2.items():
        C[m] = {}
        for lab, mask in (("with_origin", np.ones(n, bool)), ("without_origin", keep)):
            sub = [r for r, k in zip(tab, mask) if k]; Xm = INV.design(sub, cols); grp = np.array([r["y2"] for r in sub]); C[m][lab] = {}
            for qn in Q:
                q = np.array([r[qn] for r in sub]); p = INV.oof(Xm, q, grp, 20261215); C[m][lab][qn] = dict(oof_R2=INV.r2(q, p), within_tie=INV.within_var_explained(q, p, grp))
        print("C", m, {qn: (round(C[m]["with_origin"][qn]["oof_R2"], 3), round(C[m]["without_origin"][qn]["oof_R2"], 3)) for qn in Q})
    out["C"] = C
    # ---- D
    D = {}
    for qn, q in Q.items():
        best = max((k for k in B[qn] if B[qn][k]["informative"]), key=lambda k: B[qn][k]["W"], default="ALL"); cols = sets[best]; ix = [ALL.index(c) for c in cols]
        pred, qd = logo_pred(X[:, ix], q, tg); rs = []
        for g in tg:
            rr = qd[g] - pred[g]; rs.append((float((rr.max() - rr.min()) / q[g].mean()), [int(i) for i in g], g))
        rs.sort(key=lambda t: -t[0]); lst = []
        for s, idxs, g in rs[:5]:
            lst.append(dict(resid_spread=s, raw_spread=float((q[g].max() - q[g].min()) / q[g].mean()), y2=tab[g[0]]["y2"], members=[dict(x2=tab[i]["x2"], degree=tab[i]["degree"], omega=tab[i]["omega"], q=float(q[i])) for i in g],
                            feature_ranges={f: float(X[g, ALL.index(f)].max() - X[g, ALL.index(f)].min()) for f in ALL}))
        D[qn] = dict(best_set=best, worst_groups=lst)
        print(f"D {qn}: best set {best} W={B[qn][best]['W']:.3f}; worst resid spreads", [round(l["resid_spread"], 3) for l in lst])
    out["D"] = D; out["seconds"] = time.time() - t0
    path = os.path.join(EV, f"PF_E8X_TIE_ABLATION_{A.tag}.json"); open(path, "w").write(json.dumps(out)); print("wrote", path, f"{out['seconds']:.0f} s"); return 0


if __name__ == "__main__":
    sys.exit(main())
