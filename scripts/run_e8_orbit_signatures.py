#!/usr/bin/env python3
"""E8-X-ORBIT-SIGNATURES: exact G-invariant orbit and stabilizer signatures of the perpendicular position y, and their power on the equal-|y|^2 residual of q4, q6, q8.

DOMAIN.  The 255-class analysis table of E8-X-INVARIANTS (representative sites in research/evidence/PF_E8X_GRAV_R2D_REPS_<tag>.json) and the block-diagonal group
Stab = {(A, B)} of E8-X-SYMMETRY (14,400 elements, all preserve W).  Only the model-set neighbour graph and W are used; no gauge action, limit or gap statement is made.

PRE-REGISTERED DEFINITIONS (fixed before the first run; later changes only as dated amendments).
 Stabilizers (exact, tolerance 1e-9): g_y = #{(A,B) in Stab : B y = y};  g_site = #{(A,B) : A x = x and B y = y}.  The orbit of the site has 14400 / g_site members, so
   n_orbits(class) = n_sites(class) * g_site / 14400 must be a positive integer for a one-orbit class (reported for all classes; integer-ness is gate O1; non-integer classes are listed).
 ORB features, all functions of y (hence G-invariant; gate O2: two representatives agree to 1e-9 relative):
   STAB   log2 g_y, log2 g_site.
   SPEC   from the 1200 sorted facet depths t_i(y) = -(n_i . y + b_i): offsets from the minimum t_1 of the mean, standard deviation, skewness, excess kurtosis (over all 1200)
          and of the 10%, 25%, 75%, 90% quantiles.
   ACT    active facets A_c = {i : t_i <= t_1 + c}; for c in {0.05, 0.10, 0.20}: |A_c|.  For c = 0.10 additionally the mean, minimum and maximum of the pairwise inner products of the
          active unit normals (0 if |A_c| < 2) and the rank of the active normal matrix.  Facet normals are normalised before inner products.
 Test (same machinery and fixed settings as E8-X-TIE-ABLATION): group-demeaned q regressed on group-demeaned features (ridge 1, leave-one-group-out) over the 74 equal-|y|^2 groups;
   W = within-group variance explained.  Models: ALL (the 19 TIE-ABLATION features), ALL+ORB, ORB alone, ALL+STAB, ALL+SPEC, ALL+ACT.
   Gain = W(ALL+X) - W(ALL).  Null for the gain: the ORB (or sub-block) rows are permuted across classes (500 permutations, seed 20261217), keeping the columns' joint structure;
   p = (1 + #{gain_null >= gain}) / 501.  Labels per ratio (fixed): EXPLAINED iff W(ALL+ORB) >= 0.9 and p(gain) < 0.01; PARTIAL iff gain >= 0.10 and p < 0.01; else NO_GAIN.
 Also reported: the largest within-group residual spread of the ALL+ORB model per ratio, and the 17 sub-groups sharing |y|^2 and Omega: g_y, g_site and the number of G-orbits
   of each member, and whether their ACT / SPEC signatures differ.
USAGE   python3 run_e8_orbit_signatures.py [--tag 2026_12_14]
"""
import argparse, importlib.util, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); EV = os.path.join(ROOT, "research", "evidence")
def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
SYM = _load("sym", "verify_e8_symmetry_actions.py"); TIE = _load("tie", "run_e8_tie_ablation.py"); R2D = SYM.R2D
ORB = ["log2_gy", "log2_gsite", "sp_mean", "sp_std", "sp_skew", "sp_kurt", "sp_q10", "sp_q25", "sp_q75", "sp_q90",
       "act05", "act10", "act20", "act_ip_mean", "act_ip_min", "act_ip_max", "act_rank"]
STAB, SPEC, ACT = ORB[:2], ORB[2:10], ORB[10:]


def signature(rep, stab, nrm, bb):
    rep = np.asarray(rep, float); x, y = rep[:4], rep[4:]; gy = gs = 0
    for A, B in stab:
        if np.abs(B @ y - y).max() < 1e-9:
            gy += 1
            if np.abs(A @ x - x).max() < 1e-9: gs += 1
    t = np.sort(-(y @ nrm.T + bb)); o = t - t[0]; m, s = o.mean(), o.std()
    f = dict(log2_gy=np.log2(gy), log2_gsite=np.log2(gs), sp_mean=m, sp_std=s, sp_skew=float(np.mean(((o - m) / s) ** 3)) if s > 0 else 0.0,
             sp_kurt=float(np.mean(((o - m) / s) ** 4) - 3) if s > 0 else 0.0, **{f"sp_q{q}": float(np.quantile(o, q / 100)) for q in (10, 25, 75, 90)})
    nu = nrm / np.linalg.norm(nrm, axis=1)[:, None]; tt = -(y @ nrm.T + bb)
    for c, k in ((0.05, "act05"), (0.10, "act10"), (0.20, "act20")): f[k] = float((tt <= tt.min() + c).sum())
    idx = np.where(tt <= tt.min() + 0.10)[0]; N = nu[idx]
    if len(idx) >= 2:
        G = N @ N.T; iu = np.triu_indices(len(idx), 1); ip = G[iu]; f.update(act_ip_mean=float(ip.mean()), act_ip_min=float(ip.min()), act_ip_max=float(ip.max()))
    else: f.update(act_ip_mean=0.0, act_ip_min=0.0, act_ip_max=0.0)
    f["act_rank"] = float(np.linalg.matrix_rank(N, tol=1e-9)); return f, gy, gs


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--nnull", type=int, default=500); A = ap.parse_args(); t0 = time.time()
    D = R2D.load_inputs(); nrm, bb = D["nrm"], D["bb"]; _, stab = SYM.find_stab(D["RA"], D["RP"]); print("Stab order", len(stab))
    reps = {tuple(c["key"]): c for c in json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_REPS_{A.tag}.json")))["classes"]}
    J = json.load(open(os.path.join(EV, f"PF_E8X_INVARIANTS_{A.tag}.json"))); tab = J["table"]; out = dict(schema="E8-X-ORBIT-SIGNATURES/1", tag=A.tag, n_rows=len(tab))
    o1 = []; o2 = []; norb = []
    for r in tab:
        c = reps[(r["x2"], r["y2"], r["omega"], r["degree"])]; f0, gy, gs = signature(c["reps"][0], stab, nrm, bb); r.update(f0); r["g_y"] = gy; r["g_site"] = gs
        no = c["count"] * gs / 14400.0; r["n_orbits"] = no; norb.append(no)
        if abs(no - round(no)) > 1e-9 or round(no) < 1: o1.append([r["x2"], r["y2"], r["degree"], no])
        if len(c["reps"]) > 1:
            f1, gy1, gs1 = signature(c["reps"][1], stab, nrm, bb)
            bad = [k for k in f0 if abs(f0[k] - f1[k]) > 1e-9 * max(1.0, abs(f0[k]))]
            if bad or gy != gy1 or gs != gs1: o2.append([r["x2"], r["y2"], r["degree"], bad])
    out["O1_noninteger_orbit_counts"] = o1; out["O2_invariance_failures"] = o2; nor = np.array(norb); print("O1 non-integer / <1:", len(o1), o1[:5], "| O2 failures:", len(o2), o2[:5])
    out["orbit_count_distribution"] = {str(int(round(v))): int(((np.abs(nor - v) < 1e-9)).sum()) for v in sorted(set(np.round(nor)))}; print("orbits per class key:", out["orbit_count_distribution"])
    gs_d = {}; gy_d = {}
    for r in tab: gs_d[r["g_site"]] = gs_d.get(r["g_site"], 0) + 1; gy_d[r["g_y"]] = gy_d.get(r["g_y"], 0) + 1
    out["g_site_distribution"] = gs_d; out["g_y_distribution"] = gy_d; print("g_site distribution", gs_d, "| g_y distribution", gy_d)
    ALL = TIE.ALL; Q = {k: np.array([r[k] for r in tab]) for k in ("q4", "q6", "q8")}; tg = TIE.tie_groups(tab); X0 = np.array([[r[f] for f in ALL] for r in tab], float)
    XO = np.array([[r[f] for f in ORB] for r in tab], float); rng = np.random.default_rng(20261217); T = {}
    blocks = dict(ORB=list(range(len(ORB))), STAB=[ORB.index(f) for f in STAB], SPEC=[ORB.index(f) for f in SPEC], ACT=[ORB.index(f) for f in ACT])
    for qn, q in Q.items():
        W_all = TIE.logo_W(X0, q, tg)[0]; W_orb_only = TIE.logo_W(XO, q, tg)[0]; T[qn] = dict(W_ALL=float(W_all), W_ORB_only=float(W_orb_only), blocks={})
        for b, ix in blocks.items():
            W = TIE.logo_W(np.c_[X0, XO[:, ix]], q, tg)[0]; gain = W - W_all; c = 0
            for _ in range(A.nnull):
                P = XO[rng.permutation(len(XO))][:, ix]; c += (TIE.logo_W(np.c_[X0, P], q, tg)[0] - W_all) >= gain
            p = (c + 1) / (A.nnull + 1); T[qn]["blocks"][b] = dict(W=float(W), gain=float(gain), p_gain=p)
        wo = T[qn]["blocks"]["ORB"]; T[qn]["label"] = "EXPLAINED" if (wo["W"] >= 0.9 and wo["p_gain"] < 0.01) else ("PARTIAL" if (wo["gain"] >= 0.10 and wo["p_gain"] < 0.01) else "NO_GAIN")
        pred, qd = TIE.logo_pred(np.c_[X0, XO], q, tg); sp = [float(((qd[g] - pred[g]).max() - (qd[g] - pred[g]).min()) / q[g].mean()) for g in tg]; T[qn]["max_resid_spread_ALL+ORB"] = max(sp)
        print(f"{qn}: W ALL {W_all:.3f} | ORB alone {W_orb_only:.3f} | " + " | ".join(f"+{b} {v['W']:.3f} (gain {v['gain']:+.3f}, p {v['p_gain']:.3f})" for b, v in T[qn]["blocks"].items()) + f" -> {T[qn]['label']}; max resid spread {T[qn]['max_resid_spread_ALL+ORB']:.3f}")
    out["tests"] = T
    sub = {}
    for i, r in enumerate(tab): sub.setdefault((r["y2"], round(r["omega"], 6)), []).append(i)
    sub = [v for v in sub.values() if len(v) >= 2]; S = []
    for g in sub:
        S.append(dict(y2=tab[g[0]]["y2"], omega=tab[g[0]]["omega"], members=[dict(degree=tab[i]["degree"], x2=tab[i]["x2"], g_y=tab[i]["g_y"], g_site=tab[i]["g_site"], n_orbits=tab[i]["n_orbits"], act05=tab[i]["act05"], act10=tab[i]["act10"], q4=tab[i]["q4"]) for i in g],
                      spec_differs=bool(max(abs(tab[g[0]][f] - tab[g[1]][f]) for f in SPEC) > 1e-6), act_differs=bool(max(abs(tab[g[0]][f] - tab[g[1]][f]) for f in ACT) > 1e-6), gy_differs=bool(tab[g[0]]["g_y"] != tab[g[1]]["g_y"])))
    out["same_y2_same_omega_subgroups"] = dict(n=len(S), spec_differs=int(sum(s["spec_differs"] for s in S)), act_differs=int(sum(s["act_differs"] for s in S)), gy_differs=int(sum(s["gy_differs"] for s in S)), detail=S)
    print("17-subgroup check:", {k: out["same_y2_same_omega_subgroups"][k] for k in ("n", "spec_differs", "act_differs", "gy_differs")})
    out["seconds"] = time.time() - t0; path = os.path.join(EV, f"PF_E8X_ORBIT_SIGNATURES_{A.tag}.json"); open(path, "w").write(json.dumps(out)); print("wrote", path, f"{out['seconds']:.0f} s"); return 0


if __name__ == "__main__":
    sys.exit(main())
