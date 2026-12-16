"""E8-X-L4-WINDOW Phase 2: window-overlap signatures on the 276 orbit reps (pre-registered 2026-12-16).

SCOPE. Exact algebraic computation of the signature matrix n(O, c) = #{T in O : y_c in W_T}, verification of the orbit-sum m_4 identity, and signature collapse / rank analysis. NO continuum, NO Yang-Mills, NO OS, NO mass gap, NO reflection positivity claim. Q1-Q4 of record/YM_FOUR_QUESTIONS.md remain `open` regardless of outcome. See record/L4_WINDOW_MINIMAL_REDUCTION_PROGRAM_2026_12_16.md for the full pre-registered program.

Depends on Phase 1 output: research/evidence/PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json
     (276 orbit representatives, sizes, stabilizers).

PRE-REGISTERED GATES (set BEFORE first run):
 Q1 (shape, non-neg):  signature matrix is (276, 255) int; all entries in [0, 14400].  HALT on fail.
 Q2 (m_4 identity):    Sum_O w_{D_0}(t_O) * n(O, c) = stored m_4(c) on all 255 classes to within rel err 1e-10.  HALT on fail.
 Q3 (collapse):        group orbits by identical signatures; report n_signatures and collapse ratio.
 Q4 (rank over Q):     compute rank of the signature matrix; report.

CLASSIFICATION:
 SIGNATURE_COMPACT    n_signatures <= 20 and rank <= 10
 SIGNATURE_MODERATE   20 < n_signatures <= 50
 SIGNATURE_LARGE      n_signatures > 50
 HALT_Q*              any gate fails

Usage (dir with icosian_basis.npy xi.npy roots8.npy; e8_r2d_inputs.json; l4_tuple_orbits.npz):
  python3 19_l4_window_orbit_signatures.py [--orbits N | --orbit-range I:J]
    --orbits N        run first N orbits only (smoke test)
    --orbit-range I:J run orbits [I, J); for chunked production runs
  Default: all 276 orbits.
Outputs:
  PF_E8X_L4_ORBIT_SIGNATURES_<DATE>.json  (signature matrix + gate results)
  PF_E8X_L4_ORBIT_SIGNATURES_<DATE>.log

ESTIMATED COMPUTE. ~25 s per orbit rep (mostly the per-site in-W_T check over the 1.1M-site patch). Full 276 orbits ~2 h on 3 cores; a chunked run via --orbit-range allows splitting.
"""
import json, time, os, sys, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
EV = os.path.normpath(os.path.join(HERE, "..", "..", "evidence"))

PRIMES = np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)

def rkey(X):
    return np.round(X * 1e4).astype(np.int64) @ PRIMES

def load_roots_window():
    """Load R8 and window inequalities."""
    jsn = os.path.join(SCRIPTS, "e8_r2d_inputs.json")
    zz = json.load(open(jsn))
    R8 = np.array(zz["R8"])
    eq = np.array(zz["eq"]); NW, bW = eq[:, :4], eq[:, 4]
    return R8, NW, bW

def load_phase1_orbits():
    """Load the 276 orbit reps from Phase 1."""
    p1 = json.load(open(os.path.join(EV, "PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json")))
    reps_packed = p1["orbit_reps"]; sizes = p1["orbit_sizes"]; stabs = p1["orbit_stabs"]
    # Unpack: (rep_int) = a1 * 240^3 + a2 * 240^2 + a3 * 240 + a4
    def unpack(r):
        a1 = r // 240**3
        a2 = (r % 240**3) // 240**2
        a3 = (r % 240**2) // 240
        a4 = r % 240
        return (int(a1), int(a2), int(a3), int(a4))
    reps = np.array([unpack(int(r)) for r in reps_packed], dtype=np.int32)
    assert reps.shape == (276, 4), "expected 276 orbit reps; got %s" % (reps.shape,)
    return reps, np.array(sizes, dtype=np.int32), np.array(stabs, dtype=np.int32)

def build_patch_sites(R8):
    """Build the ~1.1M-site patch.  AMENDED 2026-12-16 after first full run:
    (1) Align by INVARIANTS table order (255 rows), looked up in GRAV_R2D_REPS by the
        (x2, y2, omega, degree) key — not by positional index; GRAV_R2D_REPS has 256 entries.
    (2) For each INVARIANTS class, enumerate sites by applying G to EVERY rep in that class's
        reps list (not just reps[0]), then dedup across the union.  Some classes are unions of
        multiple G-orbits (n_sites with factor 11 or 13, which don't divide |G|=14,400) and
        require both reps to cover all sub-orbits (c=193: 13 sub-orbits, c=245: 11 sub-orbits).
    Returns (Y, C) with class index referring to INVARIANTS table position 0..254."""
    reps_file = json.load(open(os.path.join(EV, "PF_E8X_GRAV_R2D_REPS_2026_12_14.json")))["classes"]
    reps_by_key = {tuple(c["key"]): c for c in reps_file}
    table = json.load(open(os.path.join(EV, "PF_E8X_INVARIANTS_2026_12_14.json")))["table"]

    sp = importlib.util.spec_from_file_location("sym", os.path.join(SCRIPTS, "verify_e8_symmetry_actions.py"))
    sym = importlib.util.module_from_spec(sp); sp.loader.exec_module(sym)
    RA, RP = R8[:, :4], R8[:, 4:]
    _, AB = sym.find_stab(RA, RP)
    B_mats = np.array([B for (_, B) in AB])

    all_sites = []; all_classes = []
    for ci, row in enumerate(table):  # INVARIANTS positional indexing (0..254)
        key = (row["x2"], row["y2"], row["omega"], row["degree"])
        rep_group = reps_by_key[key]
        seen = {}
        for rep in rep_group["reps"]:
            y0 = np.array(rep[4:])
            imgs = (B_mats @ y0)
            keys = tuple(map(tuple, np.round(imgs * 1e6).astype(np.int64)))
            for k, img in zip(keys, imgs):
                if k not in seen:
                    seen[k] = img
        for img in seen.values():
            all_sites.append(img)
            all_classes.append(ci)
    Y = np.array(all_sites)
    C = np.array(all_classes, dtype=np.int32)
    print("  patch: %d sites across %d classes" % (len(Y), int(C.max() + 1)), flush=True)
    return Y, C

def compute_signature(orbit_reps, R8, NW, bW, Y, C, n_classes=255, chunk_size=20000):
    """Compute n(O, c) for each orbit O and class c.  For each orbit rep t_O:
      compute (s_1, s_2, s_3)_perp; test each site in Y for y + s_i in W (i=1,2,3);
      count per class."""
    RP = R8[:, 4:]
    N_sites = len(Y); N_orbits = len(orbit_reps)
    sig = np.zeros((N_orbits, n_classes), dtype=np.int64)
    t0 = time.time()
    for oi, (a1, a2, a3, a4) in enumerate(orbit_reps):
        s1 = RP[a1]; s2 = s1 + RP[a2]; s3 = s2 + RP[a3]
        # Chunked site testing
        ok = np.ones(N_sites, dtype=bool)
        for s in (s1, s2, s3):
            ys = Y + s
            for i in range(0, N_sites, chunk_size):
                j = min(i + chunk_size, N_sites)
                ok[i:j] &= ((ys[i:j] @ NW.T + bW) <= 1e-9).all(axis=1)
        # Accumulate per class
        for ci in range(n_classes):
            mask = (C == ci) & ok
            sig[oi, ci] = int(mask.sum())
        if (oi + 1) % 10 == 0:
            print("  signature: %d/%d orbits (%.0fs)" % (oi + 1, N_orbits, time.time() - t0), flush=True)
    return sig

def clifford_weight(t_O, R8, variant="D0"):
    """Compute w_X(t_O) for the Clifford weight.
       variant: 'D0' unit-parallel; 'P' parallel-full; 'G' perp-full."""
    a1, a2, a3, a4 = t_O
    if variant == "D0":
        v = [R8[a, :4] / np.linalg.norm(R8[a, :4]) for a in (a1, a2, a3, a4)]
    elif variant == "P":
        v = [R8[a, :4] for a in (a1, a2, a3, a4)]
    elif variant == "G":
        v = [R8[a, 4:] for a in (a1, a2, a3, a4)]
    else:
        raise ValueError("unknown variant: %s" % variant)
    v1, v2, v3, v4 = v
    return 0.25 * ((v1 @ v2) * (v3 @ v4) - (v1 @ v3) * (v2 @ v4) + (v1 @ v4) * (v2 @ v3))

def verify_m4_identity(sig, orbit_reps, orbit_sizes, R8, variant="D0"):
    """Q2: verify Sum_O w_X(t_O) * (orbit_size / class_size) * sig[O, c]
           = stored m_4(c)  for each class c."""
    reps = json.load(open(os.path.join(EV, "PF_E8X_INVARIANTS_2026_12_14.json")))
    class_table = reps["table"]
    if variant == "D0":
        stored_m4 = np.array([c["m4"] for c in class_table[:255]])
    else:
        print("  (variant %s not verified against stored m_4; needs L4-WINDOW per-class P/G values which are not in INVARIANTS.table)" % variant)
        return None
    weights = np.array([clifford_weight(tuple(t), R8, variant) for t in orbit_reps])
    class_sizes = np.array([c["n_sites"] for c in class_table[:255]])
    # orbit-sum identity: m_4(c) = (1 / class_size(c)) * Sum_O w_X(t_O) * |O| * (# tuples in O at y_c)
    # Here sig[O, c] is already # tuples in O at y_c (sum over orbit members counting duplicates
    # via the class-size factor), BUT wait: our sig is # sites in class c that fall in W_{t_O}.
    # Relationship: n(O, c) = (|stab(y_c)| / |stab(t_O)|) * sig[O, c]
    # So m_4(c) = Sum_O w_X(t_O) * (|stab(y_c)| / |stab(t_O)|) * sig[O, c]
    #           = Sum_O w_X(t_O) * (|O| / class_size(c)) * sig[O, c]
    orbit_sizes_arr = np.array(orbit_sizes)
    predicted = np.zeros(255)
    for ci in range(255):
        predicted[ci] = (weights * orbit_sizes_arr * sig[:, ci]).sum() / class_sizes[ci]
    rel_err = np.abs(predicted - stored_m4) / (np.abs(stored_m4) + 1e-20)
    max_rel = float(rel_err.max())
    print("  Q2 (m_4 identity, D_0): max rel err = %.3e" % max_rel)
    return dict(max_rel=max_rel, pass_q2=bool(max_rel < 1e-10), stored_m4=stored_m4.tolist(), predicted=predicted.tolist())

def main():
    args = sys.argv[1:]
    orbit_range = None
    if "--orbits" in args:
        n = int(args[args.index("--orbits") + 1])
        orbit_range = (0, n)
    elif "--orbit-range" in args:
        rng = args[args.index("--orbit-range") + 1]; i, j = rng.split(":")
        orbit_range = (int(i), int(j))
    t0 = time.time(); log = []
    def P(msg):
        print(msg, flush=True); log.append(msg)
    P("=" * 72); P("E8-X-L4-WINDOW Phase 2: orbit signatures and m_4 identity"); P("=" * 72)
    P("\n[1/4] loading inputs ...")
    R8, NW, bW = load_roots_window()
    orbit_reps, orbit_sizes, orbit_stabs = load_phase1_orbits()
    if orbit_range is not None:
        i, j = orbit_range
        orbit_reps = orbit_reps[i:j]
        orbit_sizes = orbit_sizes[i:j]
        orbit_stabs = orbit_stabs[i:j]
        P("  orbit range: [%d, %d) (%d orbits)" % (i, j, len(orbit_reps)))
    else:
        P("  orbit range: full (276 orbits)")

    P("\n[2/4] building patch (1.1M sites) ..."); Y, C = build_patch_sites(R8)

    P("\n[3/4] computing signature matrix ..."); sig = compute_signature(orbit_reps, R8, NW, bW, Y, C)
    P("  signature shape: %s" % (sig.shape,))
    P("  min, max entries: %d, %d" % (int(sig.min()), int(sig.max())))

    # Q1
    q1 = bool((sig >= 0).all() and (sig <= 14400).all())
    P("  Q1 (shape, non-neg): %s" % ("PASS" if q1 else "FAIL"))
    if not q1:
        P("HALT: Q1 failed"); _write(dict(status="HALT_Q1", q1=False), log, t0); sys.exit(1)

    # Q3 (collapse)
    sig_tuples = [tuple(row) for row in sig.tolist()]
    sig_dedup = {}
    for oi, s in enumerate(sig_tuples):
        sig_dedup.setdefault(s, []).append(oi)
    n_signatures = len(sig_dedup)
    collapse_ratio = round(len(orbit_reps) / n_signatures, 3)
    P("\n[4/4] Q3 collapse: %d distinct signatures (orbits/signatures = %s)" % (n_signatures, collapse_ratio))

    # Q4 rank
    try:
        rank = int(np.linalg.matrix_rank(sig.astype(np.float64)))
        P("  Q4 rank over R (via numpy): %d" % rank)
    except Exception as e:
        rank = None; P("  Q4 rank: FAILED (%s)" % e)

    # Q2 (only meaningful if we have the full 276 orbits)
    q2 = None
    if orbit_range is None or (orbit_range[0] == 0 and orbit_range[1] == 276):
        P("\nQ2 m_4 identity check ..."); q2 = verify_m4_identity(sig, orbit_reps, orbit_sizes, R8, variant="D0")
    else:
        P("\n(Q2 skipped on partial orbit range; run on full 276 orbits for Q2.)")

    # Classification
    if q1 and (q2 is None or q2.get("pass_q2")):
        if n_signatures <= 20 and (rank is not None and rank <= 10):
            status = "SIGNATURE_COMPACT"
        elif n_signatures <= 50:
            status = "SIGNATURE_MODERATE"
        else:
            status = "SIGNATURE_LARGE"
    elif q2 is not None and not q2.get("pass_q2"):
        status = "HALT_Q2"
    else:
        status = "INDETERMINATE"
    P("\nSTATUS: %s" % status)

    out = dict(
        schema="E8-X-L4-ORBIT-SIGNATURES/phase2/1",
        status=status,
        n_orbits_run=int(len(orbit_reps)),
        orbit_range=list(orbit_range) if orbit_range else [0, 276],
        n_signatures=int(n_signatures),
        collapse_ratio=collapse_ratio,
        rank_over_R=rank,
        q1=q1, q2=q2,
        signature_matrix=sig.tolist(),
        seconds=round(time.time() - t0, 2),
    )
    _write(out, log, t0)

def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    tag = "" if out.get("orbit_range", [0, 276]) == [0, 276] else "_r%d_%d" % (out["orbit_range"][0], out["orbit_range"][1])
    jp = "PF_E8X_L4_ORBIT_SIGNATURES_%s%s.json" % (date, tag)
    lp = "PF_E8X_L4_ORBIT_SIGNATURES_%s%s.log" % (date, tag)
    with open(jp, "w") as f: json.dump(out, f, indent=1)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print("wrote %s and %s" % (jp, lp))

if __name__ == "__main__":
    main()
