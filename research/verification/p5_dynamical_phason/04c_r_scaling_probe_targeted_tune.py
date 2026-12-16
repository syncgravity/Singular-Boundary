"""P5 script 04c -- R-SCALING SCOPE PROBE, AMENDMENT A2: targeted empirical pilot tune on the two regimes that stayed REPORT_ONLY under Amendment A1 (pre-registered 2026-12-16).

AMENDMENT A2 TO 04_r_scaling_scope_probe.py AND 04b_r_scaling_probe_eps_rescaled.py (written BEFORE any 04c run).

Context. 04b (Amendment A1) applied an analytic eps rescale by (N_R=2.0 / N_R=phi^2)^(1/4) = 0.70766. Outcome:
  k0.5_m256.0  acc 0.600  PASS   (kept; A1 result stands unchanged)
  k5.0_m256.0  acc 0.157  FAIL   (target of 04c)
  k0.5_m64.0   acc 0.367  FAIL   (target of 04c)
See research/evidence/PF_E8X_P5_RSCALING_PROBE_phi2_A1.json and the verdict markdown for the A1 state.

The analytic rescale assumed the HMC-optimal eps scales with the dimension only, with a shape-independent exponent 1/4. That holds for log-concave Gaussian-like targets; the two failing regimes have different target shapes (kappa=5 vs kappa=0.5; m^2=64 vs 256) and need an empirical adjustment.

SCOPE OF 04c (strict).
 1. Runs ONLY on k5.0_m256.0 and k0.5_m64.0. Does NOT touch k0.5_m256.0; its A1 result stands and is read verbatim by the verdict reducer.
 2. Does an empirical pilot tune (50 trajectories per probe eps, max 4 probes per regime) targeting acc in [0.65, 0.85] (narrower than the gate band [0.60, 0.95] for a safety margin).
 3. Runs PROD=300 production at the chosen eps for each regime that the pilot locked in band.
 4. If a regime's pilot does not land in [0.65, 0.85] within 4 probes, that regime stays REPORT_ONLY (no production run); the overall probe for that regime closes as 'TUNE_FAILED'.
 5. All other Stage 1 methodology (observables, SKIP, burn-in, classification rules, r_null, +/-30% band, 2-sigma threshold) is IDENTICAL to 04 and 04b.

PILOT TUNE RULE (pre-registered, deterministic).
 For each targeted regime:
   eps_0 = the A1-rescaled eps as stored in PF_E8X_P5_RSCALING_PROBE_phi2_A1.json, step `eps` field.
   acc_0 = the A1 observed acc on that regime (0.157 or 0.367).
   For probe i = 1, 2, 3, 4:
     If i == 1:
       eps_i = eps_{i-1} * (max(acc_{i-1}, 0.05) / 0.651)**(1/2)
       (HMC inverse-scaling heuristic; log-concave approximation; floor on acc_0 to avoid eps collapse on near-zero acceptance)
     If i >= 2:
       eps_i = eps_{i-1} * (acc_{i-1} / 0.75)**(1/2)
       (center-targeting adjustment; 0.75 is the center of [0.65, 0.85])
     Run 50 HMC trajectories at eps_i, measure acc_i.
     If 0.65 <= acc_i <= 0.85: STOP, use eps_i for production.
     Else continue.
   If no probe lands in band after 4 iterations: REPORT_ONLY for this regime, no production run.

GATES G0-G6 are IDENTICAL to 04 and 04b. Only the eps changes per regime, and only after the pilot locks it. Thresholds, bands (r_null = 2.0 / phi^2 = 0.7639, +/-30%), classification rules, G6 stop rule -- all unchanged.

PREDECESSORS.
 - 04 (REPORT_ONLY; 0/3 gate-grade at R=phi^2). PF_E8X_P5_RSCALING_PROBE_phi2.json.
 - 04b / A1 (REPORT_ONLY overall; 1/3 gate-grade; k0.5_m256.0 PASS). PF_E8X_P5_RSCALING_PROBE_phi2_A1.json and PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A1.json.
 - A1 verdict reading: on the one gate-grade regime, intensive C1/C0 is POSITIVE_CANDIDATE below the static-window band (2.76 sigma). Move C remains bounded, possibly decaying faster than 1/R.

DECISION TREE FOR 04c OUTCOME (pre-registered).
 D. 2/2 targeted regimes gate-grade: COMBINED verdict is 3/3 gate-grade across the three regimes. Overall probe closes with full gate-grade verdict. Promote per-cell labels (STATIC_CONSISTENT / POSITIVE_CANDIDATE / INCONCLUSIVE) across all three.
 E. 1/2 targeted regimes gate-grade: 2/3 total gate-grade. Overall REPORT_ONLY by G6 stays, but the per-cell verdicts for the 2 gate-grade regimes are defensible.
 F. 0/2 targeted regimes gate-grade: 1/3 total unchanged from A1. Close p5 R-scaling with the A1 verdict standing and A2 recording the pilot attempt.

Usage (dir with icosian_basis.npy xi.npy roots8.npy cand.npy mask.npy; p5_design.npz for R=phi^2; PF_E8X_P5_RSCALING_PROBE_phi2_A1.json; PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json):
  # Run the pilot tune + production on the two failing regimes:
  P5_R_PROBE=phi2 python3 04c_r_scaling_probe_targeted_tune.py --probe [PROD=300] [SKIP=2]
  # Apply the (unchanged) verdict reducer; merges A1 (k0.5_m256.0) with A2 (k5 and k=0.5,m=64):
  python3 04c_r_scaling_probe_targeted_tune.py --verdict

ESTIMATED COMPUTE.
 Pilot: 4 probes x 50 trajectories x (~1.3 s/traj at R=phi^2) = ~260 s per regime, 2 regimes = ~9 min.
 Production: 300 trajectories + 150 burn-in + 150 measurements x (~9.5 s/meas) per regime = ~32 min per regime, 2 regimes = ~65 min.
 Total: ~75 min on your M1.
"""
import importlib.util, os, sys, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHI2 = (1.0 + np.sqrt(5.0)) / 2.0; PHI2 = PHI2 * PHI2
HMC_OPT_ACC = 0.651       # Beskos et al. optimal HMC acceptance
TARGET_ACC_LO = 0.65
TARGET_ACC_HI = 0.85
TARGET_ACC_CTR = 0.75
PILOT_TRAJ = 50
PILOT_MAX_ITER = 4
TARGETED = ("k5.0_m256.0", "k0.5_m64.0")    # 04c scope: these only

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

def _pilot_measure_acc(s1, kap, m2, eps, n_traj, seed):
    """Short HMC chain at (kap, m2, eps) just to measure acceptance; no observables saved."""
    M = s1.Model(s1.C, s1.U, s1.H, kap, m2)
    rng = np.random.default_rng(seed)
    phi = rng.normal(size=(M.N, 4)) / np.sqrt(m2)
    # short burn-in to allow leapfrog to settle (shorter than production's 150)
    for _ in range(20): phi, _ = M.hmc(phi, eps, 10, rng)
    acc = 0
    for _ in range(n_traj):
        phi, a = M.hmc(phi, eps, 10, rng); acc += a
    return acc / n_traj

def pilot_tune(regime, a1_payload):
    """Deterministic pilot tune per the pre-reg rule. Returns (eps_locked or None, log list)."""
    s1 = _load_stage1(); s1.R = PHI2; s1.p5.R = PHI2
    kap_s, m2_s = regime.split("_")
    kap = float(kap_s[1:]); m2 = float(m2_s[1:])
    eps_cur = float(a1_payload[regime]["eps"])
    acc_cur = float(a1_payload[regime]["acc"])
    log = [dict(iter=0, eps=eps_cur, acc=acc_cur, note="A1 observed")]
    print("[pilot %s] iter 0 (A1): eps=%.6f acc=%.3f" % (regime, eps_cur, acc_cur), flush=True)
    seed_base = {"k5.0_m256.0": 200, "k0.5_m64.0": 300}[regime]
    for i in range(1, PILOT_MAX_ITER + 1):
        if i == 1:
            factor = (max(acc_cur, 0.05) / HMC_OPT_ACC) ** 0.5
        else:
            factor = (acc_cur / TARGET_ACC_CTR) ** 0.5
        eps_new = eps_cur * factor
        t0 = time.time()
        acc_new = _pilot_measure_acc(s1, kap, m2, eps_new, PILOT_TRAJ, seed=seed_base + i)
        dt = time.time() - t0
        log.append(dict(iter=i, eps=eps_new, acc=acc_new, factor=factor, dt=dt))
        print("[pilot %s] iter %d: eps=%.6f -> acc=%.3f (%.0fs)" % (regime, i, eps_new, acc_new, dt), flush=True)
        if TARGET_ACC_LO <= acc_new <= TARGET_ACC_HI:
            log[-1]["locked"] = True
            print("[pilot %s] LOCKED at eps=%.6f acc=%.3f" % (regime, eps_new, acc_new), flush=True)
            return eps_new, log
        eps_cur = eps_new; acc_cur = acc_new
    print("[pilot %s] TUNE_FAILED after %d iterations; last acc=%.3f" % (regime, PILOT_MAX_ITER, acc_cur), flush=True)
    return None, log

def run_regime_production(s1, regime, eps_locked, PROD, SKIP):
    kap_s, m2_s = regime.split("_")
    kap = float(kap_s[1:]); m2 = float(m2_s[1:])
    # Override the ev entry so Stage 1's sample() uses the locked eps
    s1.ev[regime]["eps"] = float(eps_locked)
    s1.PROD = PROD; s1.SKIP = SKIP
    seed_map = {"k5.0_m256.0": 11, "k0.5_m64.0": 12}
    t0 = time.time()
    rec, acc, g, eps = s1.sample(kap, m2, seed_map[regime])
    rng = np.random.default_rng(0)
    out = dict(acc=float(acc), g=float(g), eps=float(eps), n=int(len(rec)),
               T_mean=float(rec[:,4].mean()), T_sd=float(rec[:,4].std(ddof=1)),
               gate_grade=bool(0.60 <= acc <= 0.95),
               obs_names=["N_act", "C1/C0", "A2"],
               stats=[s1.stats(rec, c, rng) for c in (0.1, 0.3, 1.0)],
               stats_int=[s1.stats(rec, c, rng, True) for c in (0.1, 0.3, 1.0)],
               seconds=float(time.time() - t0),
               amendment="A2_tuned_eps")
    np.save("p5_stage4c_rec_phi2_%s.npy" % regime, rec)
    return out

def run_probe_targeted(PROD, SKIP):
    a1_path = "PF_E8X_P5_RSCALING_PROBE_phi2_A1.json"
    if not os.path.exists(a1_path):
        raise SystemExit("A2 requires A1 payload %s in cwd." % a1_path)
    a1 = json.load(open(a1_path))
    s1 = _load_stage1(); s1.R = PHI2; s1.p5.R = PHI2
    out = {}; tune_log = {}
    for regime in TARGETED:
        print("\n==== 04c pilot + production for %s ====" % regime, flush=True)
        eps_locked, log = pilot_tune(regime, a1)
        tune_log[regime] = log
        if eps_locked is None:
            out[regime] = dict(amendment="A2_tune_failed", pilot_log=log,
                               gate_grade=False, verdict_status="TUNE_FAILED")
            continue
        r = run_regime_production(s1, regime, eps_locked, PROD, SKIP)
        r["pilot_log"] = log
        out[regime] = r
    return out, tune_log

def verdict(a2_path="PF_E8X_P5_RSCALING_PROBE_phi2_A2.json",
            a1_path="PF_E8X_P5_RSCALING_PROBE_phi2_A1.json",
            stage1_path="PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json",
            out_path="PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A2.json"):
    """Merge A1 (k0.5_m256.0 only) with A2 (k5.0_m256.0 and k0.5_m64.0) and apply the unchanged 04 reducer."""
    a1 = json.load(open(a1_path)); a2 = json.load(open(a2_path))
    merged = {"k0.5_m256.0": a1["k0.5_m256.0"]}
    for k in TARGETED:
        if k in a2 and a2[k].get("verdict_status") != "TUNE_FAILED":
            merged[k] = a2[k]
        else:
            # Keep A1's REPORT_ONLY entry so the reducer still has data to show
            merged[k] = a1[k]; merged[k]["_a2_status"] = a2[k].get("verdict_status", "MISSING") if k in a2 else "MISSING"
    merged_path = "PF_E8X_P5_RSCALING_PROBE_phi2_merged.json"
    json.dump(merged, open(merged_path, "w"), indent=1)
    sp = importlib.util.spec_from_file_location("p4", "%s/04_r_scaling_scope_probe.py" % HERE)
    p4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p4)
    return p4.verdict(merged_path, stage1_path, out_path)

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--probe" in args:
        pos = [a for a in args if not a.startswith("-")]
        PROD = int(pos[0]) if len(pos) >= 1 else 300
        SKIP = int(pos[1]) if len(pos) >= 2 else 2
        out, tune_log = run_probe_targeted(PROD=PROD, SKIP=SKIP)
        payload_path = "PF_E8X_P5_RSCALING_PROBE_phi2_A2.json"
        json.dump(out, open(payload_path, "w"), indent=1)
        json.dump(tune_log, open("PF_E8X_P5_RSCALING_PROBE_phi2_A2_pilot.json", "w"), indent=1)
        print("wrote %s and pilot log" % payload_path); sys.exit(0)
    if "--verdict" in args:
        verdict(); sys.exit(0)
    print(__doc__)
    sys.exit("No action: pass one of --probe, --verdict.")
