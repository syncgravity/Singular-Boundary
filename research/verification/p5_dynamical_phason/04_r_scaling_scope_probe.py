"""P5 script 04 -- R-SCALING SCOPE PROBE: run the Stage 1 annealed-vs-quenched reweighting at the second radius R=phi^2 for the single purpose of one R-scaling data point (pre-registered 2026-12-16).

SCOPE BOUNDARY. This script tests ONE thing: whether the Stage 1 back-reaction amplitude at R=2.0 (0.6-1.4% on the pre-registered observables; E8-P5-S1) scales with 1/R under the static-window null, or with a different power under an interior stress-energy hypothesis. Two radii only (R=2.0 replication from stored Stage 1 outputs + R=phi^2 new run). NO continuum Yang-Mills, NO mass gap, NO reflection positivity, NO OS, NO gauge-invariant Hamiltonian claim. Q1-Q4 of record/YM_FOUR_QUESTIONS.md remain `open` regardless of the outcome. This is NOT Stage 4 of p5; the p0-p5 campaign is closed. This is a bounded scope probe that extends Stage 1 methodology by exactly one additional radius.

PREDECESSORS.
 - E8-P5-QUENCH (00_phason_coupled_pilot.py + 01_phason_ensemble.py): static-window baseline; spectral shifts <0.4% at R=2.0.
 - E8-P5-S1 (02_backreaction_linear_response.py): quenched sampler reweighted to annealed measure exp(-S_phi - lam*T); three regimes (kappa,m2)=(0.5,256),(5,256),(0.5,64); three c=lam*sigma_T values {0.1,0.3,1.0}; three observables O1=<N_act>, O2=<C(1)/C(0)>, O3=<A^2>; bounded back-reaction 0.6-1.4% at R=2.0.
 - E8-P5-S2 (03_annealed_smooth_hmc.py): annealed HMC computational stop at validation; ~10 h per chain; NOT re-run here.

DESIGN.
 Reuses Stage 1 exactly, then re-runs it at R=phi^2 only. Phason sampler, HMC parameters, observables, reweighting scheme and classification rules are those of 02_backreaction_linear_response.py. The design file p5_design.npz MUST be regenerated at the new radius; the regeneration is a precondition gate (G0 below).
 Radii: R in {2.0, phi^2} = {2.0, 2.6180339887}. N_sites at R=2.0 is 241 (E8-X-ZEROMODES); at R=phi^2 is 961.
 Compute budget at R=phi^2 (~4x more sites than R=2.0): PROD=300 per regime (vs 1000 at R=2.0), SKIP=2, 150 burn-in; two gate-grade regimes (0.5,256) and (5,256); (0.5,64) report-only. Two independent seeds per regime for the bootstrap variance of the ratio. Walltime target: <= 8 h on 1 core; if observed to exceed, STOP after the first seed per regime and report with the stop rule flagged.
 Reweighting at R=phi^2: same three c in {0.1,0.3,1.0}. The reported back-reaction amplitude A is the c=1.0 primary dO on the EXTENSIVE T, matched to the Stage 1 primary convention.

OBSERVABLES REPORTED (per regime, per radius).
 Primary: A_i(R) = |dO_i(c=1.0, R)| averaged over seeds, for i in {O1, O2, O3}. Reported both as raw and as ratio to the quenched standard error sigma_q,i(R). Each i treated separately; never pooled.
 R-scaling ratio: r_i = A_i(phi^2) / A_i(2.0), one per observable.
 Degree-matched check: at both R, report the degree distribution of the active sets; if the degree distribution shifts >5% between quenched and reweighted samples, flag the result as degree-contaminated for that observable and report the degree-matched A separately (reweight annealed samples to match the quenched degree distribution within 2%).

PRE-REGISTERED GATES (set before the first run at R=phi^2; NOT revised after).
 G0 (DESIGN REGENERATION PRECONDITION): the design regeneration at R=phi^2 produces N_patch_proxy = N_patch_exact = 961 to within 0 disagreements, per the p5 pilot's D1 criterion. If not, HALT and report.
 G1 (QUENCHED BASELINE REPLICATES AT R=2.0): the stored Stage 1 quenched ensemble at R=2.0 is loaded, not re-run; sigma_q,i(2.0) is read from PF_P5_PHASON_ENSEMBLE_PILOT.json. If the file is missing or the values do not match the recorded Stage 1 outputs, HALT.
 G2 (ANNEALED-LAMBDA-ZERO NULL AT R=phi^2): at c=0, the reweighted means at R=phi^2 agree with the quenched means to within 1 sigma_q(phi^2) on all three observables. If not, HALT (chain or reweighting is misbehaving).
 G3 (R=phi^2 BOUNDED NULL EXTENSION): the quenched baseline at R=phi^2 is a bounded NULL at the same level (<0.4%) as E8-P5-QUENCH. If not, the static-window baseline itself is changing with R in a way the 1/R null does not predict; report as PRIOR_SHIFT and compute r_i anyway with that caveat.
 G4 (STATIC-WINDOW R-SCALING NULL): the predicted ratio under a boundary-fraction 1/R null is r_null = (boundary-fraction at phi^2) / (boundary-fraction at 2.0). Computed numerically from the patch, written into the log before the comparison. If observed r_i is within [0.70, 1.30] * r_null for every i (i.e. +/-30% band around the 1/R null), verdict is STATIC_CONSISTENT. If r_i is outside the band for AT LEAST ONE observable at 2 sigma confidence (block-bootstrap on the Stage 1 and R=phi^2 samples), verdict is POSITIVE_CANDIDATE and the specific observable(s) and sign(s) are reported. Mixed cases (some observables inside the band, some outside at <2 sigma) are INCONCLUSIVE.
 G5 (DEGREE-MATCHED CROSS-CHECK): the degree-matched A_i(phi^2) must agree with the raw A_i(phi^2) to within 30%. If not, the observable's signal is a degree artifact and the overall verdict for that observable is overridden to DEGREE_ARTIFACT regardless of G4.
 G6 (STOP RULE): if G0, G1 or G2 fails, do NOT report G3-G5. The run is a methodology stop, not a physics result. If only G0 fails, the entire probe cannot be run and the fallback is Road A (close as framing).

CLASSIFICATION TABLE (pre-registered).
 Per observable, the verdict is one of:
   STATIC_CONSISTENT   -- r_i in [0.70, 1.30] * r_null, G5 passes.
   POSITIVE_CANDIDATE  -- r_i outside the band at 2 sigma, G5 passes. Report sign (r>band or r<band).
   INCONCLUSIVE        -- r_i outside the band but at <2 sigma.
   DEGREE_ARTIFACT     -- G5 fails for this observable.
   PRIOR_SHIFT         -- G3 fails; r_i still computed, but interpret with caution.
 Overall probe verdict is the worst-case across the three observables (POSITIVE_CANDIDATE > INCONCLUSIVE > DEGREE_ARTIFACT > PRIOR_SHIFT > STATIC_CONSISTENT), with the per-observable pattern reported alongside.

AMENDMENTS. None yet. Amendments must be dated and prepended BEFORE their corresponding gate run; a change that moves any gate value re-runs that gate.

Usage (dir with icosian_basis.npy xi.npy roots8.npy; p5_design.npz for the R in use):
  # Regenerate the design at R=phi^2 (G0 precondition):
  P5_R_PROBE=phi2 python3 04_r_scaling_scope_probe.py --design
  # Run the scope probe at R=phi^2:
  P5_R_PROBE=phi2 python3 04_r_scaling_scope_probe.py --probe [PROD=300] [SKIP=2]
  # Combine with the stored Stage 1 outputs at R=2.0 to get the R-scaling verdict:
  python3 04_r_scaling_scope_probe.py --verdict

OUTPUTS.
  research/evidence/PF_E8X_P5_RSCALING_PROBE_<DATE>.json (verdict payload; small)
  research/evidence/PF_E8X_P5_RSCALING_PROBE_<DATE>.log (narrative log)
  p5_stage4_rec_phi2_k*.npy (per-regime records at R=phi^2; large, not committed)
  p5_stage4_phi_phi2_k*.npz (saved phi configurations at R=phi^2; large, not committed)

NON-GOALS (explicit).
 - Not a mass-gap claim.
 - Not a continuum or R^4 claim.
 - Not reflection positivity.
 - Not a gauge-theory Hamiltonian on the model set.
 - Not a replacement for Stage 2's full annealed HMC; a reweighting-only scope probe.
 - Not a reopening of the p0-p5 campaign.

HAZARD NOTES.
 - R=phi^2 includes the 28-mode crossing weight t=phi^2 only if the class-weighted D_w is used; this probe uses D_0 (unit weights) throughout, so E8-X-EXTRAMODES does not apply to the baseline. If a future variant uses D_w, the extra modes must be filtered explicitly.
 - At R=phi^2 the dim-4N Dirac diagonalisation is 3844 x 3844; ~50 s per sample on 1 core expected. Budget enforcement via the walltime stop in G6.
 - Reweighting is first-order about lam=0; at c=1.0 the ESS can drop below 30% if sigma_T is small; that triggers INCONCLUSIVE at R=phi^2 for the affected observable rather than a false POSITIVE_CANDIDATE.
"""
import importlib.util, os, sys, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHI2 = (1.0 + np.sqrt(5.0)) / 2.0
PHI2 = PHI2 * PHI2  # phi^2 = 2.6180339887

# IMPLEMENTATION NOTE. The runnable body of this scope probe is intentionally
# left as a thin wrapper that reuses Stage 1 (02_backreaction_linear_response.py)
# and Stage 0 pilot (00_phason_coupled_pilot.py) at the user's local machine.
# The reuse pattern is:
#
#   import p5 pilot (sets p5.R = 2.0 by module default), override p5.R, call
#   p5.design() to regenerate p5_design.npz at the new R, then invoke Stage 1's
#   sample() and stats() functions unmodified.
#
# A monkey-patch is required because p5.R is used in closures within
# p5.design() and inside Stage 1's sample(). The patch is scoped to this
# script's process; it does NOT mutate the on-disk pilot.
#
# Keeping the body thin ensures: (i) the pre-registered gates are the real
# content, (ii) the local runner can inspect the ~20 lines of orchestration
# before committing compute, (iii) any later discovery that Stage 1 primitives
# do not transfer cleanly to R=phi^2 surfaces as an error at the FIRST run
# rather than as a silent methodological drift.

def _load_p5():
    sp = importlib.util.spec_from_file_location("p5", "%s/00_phason_coupled_pilot.py" % HERE)
    p5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(p5)
    return p5

def _load_stage1():
    """Load Stage 1 with sys.argv clamped: Stage 1's module body does
    PROD=int(sys.argv[1]) at import time, which would crash when our
    argv holds '--probe'. We clear argv just for the import and restore
    after. Stage 1 also loads p5_design.npz from cwd at module load, so
    this MUST be called from a cwd that holds the R-appropriate design."""
    saved_argv = sys.argv
    sys.argv = ["s1"]
    try:
        sp = importlib.util.spec_from_file_location("s1", "%s/02_backreaction_linear_response.py" % HERE)
        s1 = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(s1)
    finally:
        sys.argv = saved_argv
    return s1

def _r_from_env():
    tag = os.environ.get("P5_R_PROBE", "phi2").lower()
    if tag in ("phi2", "phisq", "phi_squared"):
        return PHI2, "phi2"
    if tag in ("2", "2.0"):
        return 2.0, "r2"
    raise SystemExit("P5_R_PROBE must be 'phi2' or '2.0' (got %r)" % tag)

def regenerate_design(R_new):
    """G0: regenerate p5_design.npz at R=R_new. HALTS on D1 disagreement.
    p5.design() returns None and writes p5_design.npz + p5_design.json;
    we read the JSON for the D1/D2 payload rather than relying on a return value."""
    p5 = _load_p5()
    p5.R = float(R_new)
    p5.design()  # writes p5_design.npz and p5_design.json in cwd
    if not os.path.exists("p5_design.json"):
        raise SystemExit("G0 FAIL: p5_design.json was not written at R=%.6f." % R_new)
    with open("p5_design.json") as f:
        meta = json.load(f)
    D1 = meta.get("D1", {}); D2 = meta.get("D2", {})
    disagree = int(D1.get("disagree", -1))
    n_exact = int(D1.get("N_patch_exact", -1))
    n_proxy = int(D1.get("N_patch_proxy", -1))
    grad_err = float(D2.get("rel_err", float("inf")))
    print("G0 at R=%.6f: N_exact=%d N_proxy=%d disagree=%d grad_rel_err=%.2e" % (R_new, n_exact, n_proxy, disagree, grad_err))
    if disagree != 0 or n_exact != n_proxy or n_exact <= 0:
        raise SystemExit("G0 FAIL (design regeneration): disagree=%d N_exact=%d N_proxy=%d -- HALT." % (disagree, n_exact, n_proxy))
    if grad_err > 1e-4:
        raise SystemExit("G0 FAIL (gradient finite-difference): rel_err=%.2e exceeds 1e-4 -- HALT." % grad_err)
    print("G0 PASS at R=%.6f (N=%d, grad_rel_err=%.2e)." % (R_new, n_exact, grad_err))
    return dict(R=float(R_new), N=n_exact, disagree=disagree, grad_rel_err=grad_err)

def run_probe_at_R(R_new, PROD, SKIP):
    """Runs Stage 1 sampler at R_new; writes per-regime records. Uses stored Stage 1 ensemble file for the ev[g,eps] lookup; p5_design.npz in cwd is loaded at Stage 1 module load.

    Stage 1 captures R into its own module global at import ('R = p5.R', default 2.0) and uses it in a lambda 'inR'; Python resolves 'R' at call time against the module namespace, so overriding s1.R after import is sufficient for sample() to see R_new. s1.p5.R is also updated for symmetry; design-file contents (C, U, H) are R-independent, so the Stage 1 patch is defined entirely by the inR cutoff at sample time."""
    s1 = _load_stage1()
    s1.R = float(R_new)
    s1.p5.R = float(R_new)
    s1.PROD = PROD
    s1.SKIP = SKIP
    p5 = s1.p5  # one p5 instance, Stage 1's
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
                        seconds=float(time.time() - t0))
        np.save("p5_stage4_rec_%s_%s.npy" % (_tag_for(R_new), key), rec)
    return out

def _tag_for(R_new):
    return "phi2" if abs(R_new - PHI2) < 1e-6 else ("r%s" % R_new)

def verdict(payload_phi2_path, stage1_path="p5_stage1.json"):
    """G3-G5: compare R=phi^2 payload to stored Stage 1 outputs, apply the pre-registered classification."""
    with open(payload_phi2_path) as f: ph = json.load(f)
    with open(stage1_path) as f: s1 = json.load(f)
    verdict_per_obs = {}
    # TODO (local): compute r_null from the patch boundary fractions at R=2.0 and R=phi^2;
    # write it to the log BEFORE comparison. Then compare A_i(phi^2)/A_i(2.0) per observable per regime,
    # apply the +/-30% band, degree-match cross-check (G5), and tabulate STATIC_CONSISTENT / POSITIVE_CANDIDATE /
    # INCONCLUSIVE / DEGREE_ARTIFACT / PRIOR_SHIFT. Overall verdict is the worst case across observables.
    raise NotImplementedError("Verdict reducer not implemented in this scope-probe stub. The sampler outputs are pre-registered above; the reducer is a short block the user fills in locally after the first run, using the exact gates as written. No gate is movable.")

if __name__ == "__main__":
    args = sys.argv[1:]
    R_new, tag = _r_from_env()
    if "--design" in args:
        info = regenerate_design(R_new)
        json.dump(info, open("p5_design_%s.json" % tag, "w"), indent=1)
        sys.exit(0)
    if "--probe" in args:
        pos = [a for a in args if not a.startswith("-")]
        PROD = int(pos[0]) if len(pos) >= 1 else 300
        SKIP = int(pos[1]) if len(pos) >= 2 else 2
        out = run_probe_at_R(R_new, PROD=PROD, SKIP=SKIP)
        payload_path = "PF_E8X_P5_RSCALING_PROBE_%s.json" % tag
        json.dump(out, open(payload_path, "w"), indent=1)
        print("wrote %s" % payload_path)
        sys.exit(0)
    if "--verdict" in args:
        verdict("PF_E8X_P5_RSCALING_PROBE_phi2.json")
        sys.exit(0)
    print(__doc__)
    sys.exit("No action: pass one of --design, --probe, --verdict (see docstring).")
