"""P5 script 04b -- R-SCALING SCOPE PROBE, AMENDMENT A1: analytic eps rescale (pre-registered 2026-12-16).

AMENDMENT A1 TO 04_r_scaling_scope_probe.py (written BEFORE running 04b).
The original 04 probe ran at R=phi^2 with eps inherited from the R=2.0 Stage 1 ensemble pilot. All three regimes failed the Stage 1 gate_grade band acc in [0.60, 0.95] (observed 0.493, 0.077, 0.233), triggering G6 STOP and producing a REPORT_ONLY verdict (see research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT.md).

The amendment is an analytic step-size rescale, NOT an empirical tune:
    eps(R=phi^2) := eps(R=2.0) * (N(R=2.0) / N(R=phi^2))^(1/4)
                  = eps_stage1 * (241 / 961)^(1/4)
                  = eps_stage1 * 0.70711 (exact, 5 d.p.)
This uses the standard HMC optimal-acceptance scaling law (Beskos, Pillai, Roberts, Sanz-Serna, Stuart, Ann. Appl. Probab. 23 (2013) 2257-2298) for a d-dimensional target: eps ~ d^(-1/4) at the optimal-acceptance value ~0.651. Here d = 4N and the ratio reduces to (N_small / N_large)^(1/4). The exponent is exact only for log-concave Gaussian-like targets; it is a known approximation for the rougher targets we have here. The regime-shape dependence of the exponent is NOT captured by this analytic rescale; if some regime's acc stays out of [0.60, 0.95] after 04b, the next pass is option 3 (per-regime empirical eps tuning), targeted ONLY to the failing regime(s).

SCOPE BOUNDARY (unchanged from 04).
 Tests ONE thing: whether the back-reaction amplitude at R=2.0 scales with 1/R under the static-window null or with a different power under an interior stress-energy hypothesis. NO continuum Yang-Mills, NO mass gap, NO reflection positivity, NO OS, NO gauge-invariant Hamiltonian claim. Q1-Q4 of YM_FOUR_QUESTIONS.md remain `open`. This is NOT Stage 4 of p5. It is a bounded scope probe that extends Stage 1 methodology by exactly one additional radius, now with an analytic eps rescale.

GATES G0-G6 are IDENTICAL to 04. The only parameter change is eps. Thresholds, bands (r_null = 2.0 / phi^2 = 0.7639, +/-30%), classification rules, G6 stop rule (REPORT_ONLY on any gate_grade fail), G5 degree-matched cross-check -- all unchanged.

PREDECESSORS.
 - 04_r_scaling_scope_probe.py (the original pre-reg), run on user's M1 2026-12-16. Verdict: REPORT_ONLY (G6 triggered, 0/3 regimes gate-grade). Evidence: research/evidence/PF_E8X_P5_RSCALING_PROBE_phi2.json and PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2.json.
 - PF_P5_PHASON_ENSEMBLE_PILOT.json (R=2.0 ensemble, source of g and eps).
 - PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json (R=2.0 back-reaction baseline).

WHAT COULD HAPPEN NEXT (pre-registered decision tree).
 A. All three regimes clear gate_grade at R=phi^2 under the rescaled eps:
    - Re-run verdict reducer; emit real STATIC_CONSISTENT / POSITIVE_CANDIDATE / INCONCLUSIVE labels per cell. Overall probe closes with a gate-grade verdict.
 B. Some regimes still fail gate_grade at R=phi^2 after rescale:
    - Those regimes stay REPORT_ONLY.
    - Option 3 (per-regime empirical pilot tune) may follow for just the failing regimes, as a FURTHER amendment (04c), with its own pre-reg before any run.
 C. All three regimes fail:
    - Close p5 R-scaling as REPORT_ONLY with the amendment attempt recorded. Move C remains bounded at Stage 1's 0.6-1.4% and the R-scaling question is bounded-attempted without a gate-grade R=phi^2 point.

Usage (dir with icosian_basis.npy xi.npy roots8.npy cand.npy mask.npy; p5_design.npz for R=phi^2):
  # Verify G0 is still clean at R=phi^2 (safe no-op if p5_design.npz already matches; otherwise regenerates):
  P5_R_PROBE=phi2 python3 04b_r_scaling_probe_eps_rescaled.py --design
  # Run the rescaled probe (writes PF_E8X_P5_RSCALING_PROBE_phi2_A1.json):
  P5_R_PROBE=phi2 python3 04b_r_scaling_probe_eps_rescaled.py --probe [PROD=300] [SKIP=2]
  # Apply the (unchanged) verdict reducer against the new payload:
  python3 04b_r_scaling_probe_eps_rescaled.py --verdict

ESTIMATED COMPUTE. Same patch size as 04 (N=961 at R=phi^2); walltime should be close to 04's observed ~90 min, with modestly higher per-trajectory cost if the smaller eps requires more leapfrog steps. The scripts use the same L=10 leapfrog as Stage 1; eps rescale does NOT change L. Expected walltime: 60-90 min on 3+ cores.
"""
import importlib.util, os, sys, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHI2 = (1.0 + np.sqrt(5.0)) / 2.0; PHI2 = PHI2 * PHI2
N_R2 = 241
N_PHI2 = 961
# Analytic HMC step-size rescale (pre-registered, exact formula):
EPS_SCALE_PHI2 = (float(N_R2) / float(N_PHI2)) ** 0.25  # ~0.70711

def _r_from_env():
    tag = os.environ.get("P5_R_PROBE", "phi2").lower()
    if tag in ("phi2", "phisq", "phi_squared"):
        return PHI2, "phi2", EPS_SCALE_PHI2
    if tag in ("2", "2.0"):
        return 2.0, "r2", 1.0
    raise SystemExit("P5_R_PROBE must be 'phi2' or '2.0' (got %r)" % tag)

def _load_p5():
    sp = importlib.util.spec_from_file_location("p5", "%s/00_phason_coupled_pilot.py" % HERE)
    p5 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p5)
    return p5

def _load_stage1():
    saved_argv = sys.argv; sys.argv = ["s1"]
    try:
        sp = importlib.util.spec_from_file_location("s1", "%s/02_backreaction_linear_response.py" % HERE)
        s1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s1)
    finally:
        sys.argv = saved_argv
    return s1

def regenerate_design(R_new):
    p5 = _load_p5(); p5.R = float(R_new); p5.design()
    if not os.path.exists("p5_design.json"):
        raise SystemExit("G0 FAIL: p5_design.json was not written at R=%.6f." % R_new)
    with open("p5_design.json") as f: meta = json.load(f)
    D1 = meta.get("D1", {}); D2 = meta.get("D2", {})
    disagree = int(D1.get("disagree", -1))
    n_exact = int(D1.get("N_patch_exact", -1))
    n_proxy = int(D1.get("N_patch_proxy", -1))
    grad_err = float(D2.get("rel_err", float("inf")))
    print("G0 at R=%.6f: N_exact=%d N_proxy=%d disagree=%d grad_rel_err=%.2e" % (R_new, n_exact, n_proxy, disagree, grad_err))
    if disagree != 0 or n_exact != n_proxy or n_exact <= 0:
        raise SystemExit("G0 FAIL: disagree=%d N_exact=%d N_proxy=%d -- HALT." % (disagree, n_exact, n_proxy))
    if grad_err > 1e-4:
        raise SystemExit("G0 FAIL: gradient rel_err=%.2e > 1e-4 -- HALT." % grad_err)
    print("G0 PASS at R=%.6f (N=%d, grad_rel_err=%.2e)." % (R_new, n_exact, grad_err))
    return dict(R=float(R_new), N=n_exact, disagree=disagree, grad_rel_err=grad_err)

def run_probe_at_R(R_new, PROD, SKIP, eps_scale):
    """Run Stage 1 sampler at R_new with eps rescaled analytically.
    Patches the eps values in the ev[key] lookup BEFORE sample() is called.
    All other Stage 1 parameters (g, L, kappa/m2 regimes, observables,
    classification thresholds) are unchanged."""
    s1 = _load_stage1()
    s1.R = float(R_new); s1.p5.R = float(R_new)
    s1.PROD = PROD; s1.SKIP = SKIP
    p5 = s1.p5
    if eps_scale != 1.0:
        for key in list(s1.ev.keys()):
            orig_eps = float(s1.ev[key]["eps"])
            s1.ev[key]["eps"] = orig_eps * eps_scale
            print("eps rescale: %s  %.6f -> %.6f  (factor %.5f)" % (key, orig_eps, s1.ev[key]["eps"], eps_scale))
    out = {}; rng = np.random.default_rng(0)
    regimes = ((0.5, 256.0), (5.0, 256.0), (0.5, 64.0))
    for i, (kap, m2) in enumerate(regimes):
        key = "k%s_m%s" % (kap, m2)
        t0 = time.time()
        rec, acc, g, eps = s1.sample(kap, m2, 10 + i)
        Tm, Ts = rec[:, 4].mean(), rec[:, 4].std(ddof=1)
        out[key] = dict(acc=float(acc), g=float(g), eps=float(eps), n=int(len(rec)),
                        T_mean=float(Tm), T_sd=float(Ts),
                        gate_grade=bool(0.60 <= acc <= 0.95),
                        obs_names=["N_act", "C1/C0", "A2"],
                        stats=[s1.stats(rec, c, rng) for c in (0.1, 0.3, 1.0)],
                        stats_int=[s1.stats(rec, c, rng, True) for c in (0.1, 0.3, 1.0)],
                        seconds=float(time.time() - t0),
                        amendment="A1_eps_rescale_%.5f" % eps_scale)
        np.save("p5_stage4b_rec_%s_%s.npy" % (_tag_for(R_new), key), rec)
    return out

def _tag_for(R_new):
    return "phi2" if abs(R_new - PHI2) < 1e-6 else ("r%s" % R_new)

def verdict(payload_phi2_path="PF_E8X_P5_RSCALING_PROBE_phi2_A1.json",
            stage1_path="PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json",
            out_path="PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A1.json"):
    """Same reducer as 04's verdict(), unchanged. Imports the one from 04 so the
    gate values literally cannot drift."""
    sp = importlib.util.spec_from_file_location("p4", "%s/04_r_scaling_scope_probe.py" % HERE)
    p4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p4)
    return p4.verdict(payload_phi2_path, stage1_path, out_path)

if __name__ == "__main__":
    args = sys.argv[1:]
    R_new, tag, eps_scale = _r_from_env()
    if "--design" in args:
        info = regenerate_design(R_new)
        json.dump(info, open("p5_design_%s.json" % tag, "w"), indent=1); sys.exit(0)
    if "--probe" in args:
        pos = [a for a in args if not a.startswith("-")]
        PROD = int(pos[0]) if len(pos) >= 1 else 300
        SKIP = int(pos[1]) if len(pos) >= 2 else 2
        out = run_probe_at_R(R_new, PROD=PROD, SKIP=SKIP, eps_scale=eps_scale)
        payload_path = "PF_E8X_P5_RSCALING_PROBE_%s_A1.json" % tag
        json.dump(out, open(payload_path, "w"), indent=1)
        print("wrote %s" % payload_path); sys.exit(0)
    if "--verdict" in args:
        verdict(); sys.exit(0)
    print(__doc__)
    sys.exit("No action: pass one of --design, --probe, --verdict.")
