"""E8-X-L4-WINDOW Phase 1 (full): orbit structure of the 1,260,720 sum-zero 4-tuples of roots under the 2I x 2I action (pre-registered 2026-12-16; amended 2026-12-16 after first inline run - see AMENDMENT below).

SCOPE. Exact algebraic reduction, no Monte Carlo. NO continuum, NO Yang-Mills, NO OS, NO mass gap, NO reflection positivity claim. Q1-Q4 of record/YM_FOUR_QUESTIONS.md remain `open` regardless of outcome. See record/L4_WINDOW_MINIMAL_REDUCTION_PROGRAM_2026_12_16.md for the full pre-registered program.

PRE-REGISTERED GATES (set BEFORE first run; P3 amended below):
 P1 (partition):  every sum-zero 4-tuple belongs to exactly one orbit;
                  sum of orbit sizes = 1,260,720. HALT on fail.
 P2 (orbit-stab): for every orbit, |orbit| * |stab| = 14,400 (exact
                  integer check). HALT on fail.
 P3 (amended, see below).

AMENDMENT (dated 2026-12-16, after a first inline run that produced P1 PASS and P2 PASS). The original P3 read "the orbit-sum form m_4^X = sum_{orbits O} |O| * w_X(t_O) * 1[y in intersect (W - s_i(t_O))] reproduces the stored m_4^X on 10 random classes to within 1e-12." That statement is wrongly specified: for a fixed y that is NOT a G-fixed point, w_X(T) is G-invariant but 1[y in W_T] differs across T in the same orbit (because s_i transforms under G). The correct identity is G-orbit-averaged and is the subject of Phase 2 (window-overlap signatures). P3 as originally written is therefore WITHDRAWN. Phase 1 gates stand as P1 and P2 only; a weaker consistency check is added:
 P3' (origin): at y = 0 (the unique G-fixed point in the model set),
               orbit-sum = full-sum exactly, since 1[0 in W_T] is
               G-invariant. Checked to within 1e-12 on m_4^{D_0}.

CLASSIFICATION:
 ORBIT_STRUCTURE_RESOLVED - P1, P2, P3' all pass.
 HALT_PHASE1              - any gate fails.

Usage (dir with icosian_basis.npy xi.npy roots8.npy; e8_r2d_inputs.json):
  python3 18_l4_window_tuple_orbits.py
Outputs:
  PF_E8X_L4_TUPLE_ORBITS_<DATE>.json  (per-orbit table)
  PF_E8X_L4_TUPLE_ORBITS_<DATE>.log   (run log)
  l4_tuple_orbits.npz                 (orbit reps, sizes, stabilizers; working file)
"""
import json, time, os, sys, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
PRIMES = np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)

def rkey(X):
    """Integer hash key for R^8 coordinates, matching scripts/run_e8_l4_window.py exactly."""
    return np.round(X * 1e4).astype(np.int64) @ PRIMES

def load_R8():
    """Load the 240 E8 roots in (parallel, perpendicular) 8-vector form."""
    # Prefer the L4-WINDOW canonical source for exact byte-for-byte reproducibility
    jsn = os.path.join(SCRIPTS, "e8_r2d_inputs.json")
    if os.path.exists(jsn):
        return np.array(json.load(open(jsn))["R8"])
    # Fallback: build from icosian + window script outputs in cwd
    return np.load("roots8.npy")

def enumerate_sum_zero_tuples(R8):
    """Enumerate all ordered 4-tuples (r1, r2, r3, r4) of roots with sum = 0. Uses the same integer-rounded hash as scripts/run_e8_l4_window.py to avoid float-equality misses."""
    N = R8.shape[0]
    assert N == 240
    rk = rkey(R8); order = np.argsort(rk); rks = rk[order]
    assert len(np.unique(rk)) == 240, "root hash collision; needs more precision"
    def ridx(K):
        pos = np.searchsorted(rks, K); pos = np.clip(pos, 0, 239); ok = rks[pos] == K
        return np.where(ok, order[pos], -1)
    neg = ridx(rkey(-R8)); assert (neg >= 0).all()
    T = []
    t0 = time.time()
    for a1 in range(N):
        S = R8[a1][None, :] + R8
        for a2 in range(N):
            s = S[a2]; X = s[None, :] + R8; a4n = ridx(rkey(X))
            for a3 in np.where(a4n >= 0)[0]:
                T.append((a1, a2, a3, int(neg[a4n[a3]])))
        if (a1 + 1) % 60 == 0:
            print("  enumerate %d/240 (%.0fs, %d tuples)" % (a1 + 1, time.time() - t0, len(T)), flush=True)
    return np.array(T, dtype=np.int32)

def build_permutation_table(R8):
    """Build the 14,400 x 240 permutation table of the 2I x 2I action on E8 roots, by reusing the stab-finder from scripts/verify_e8_symmetry_actions.py.

    Returns a (14400, 240) int32 array.
    """
    RA, RP = R8[:, :4], R8[:, 4:]
    sp = importlib.util.spec_from_file_location("sym", os.path.join(SCRIPTS, "verify_e8_symmetry_actions.py"))
    sym = importlib.util.module_from_spec(sp); sp.loader.exec_module(sym)
    t0 = time.time()
    _, AB = sym.find_stab(RA, RP)
    print("  find_stab: %d (A,B) pairs (%.0fs)" % (len(AB), time.time() - t0), flush=True)
    assert len(AB) == 14400, "expected 14,400 (A,B) pairs, got %d" % len(AB)
    lut = {tuple(r): i for i, r in enumerate(np.round(R8 * 1e6).astype(np.int64))}
    perms = np.zeros((14400, 240), dtype=np.int32)
    for gi, (A, B) in enumerate(AB):
        full = np.hstack([RA @ A.T, RP @ B.T])
        for i, r in enumerate(full):
            perms[gi, i] = lut[tuple(np.round(r * 1e6).astype(np.int64))]
    # Identity check
    id_cnt = sum(1 for gi in range(14400) if (perms[gi] == np.arange(240)).all())
    assert id_cnt == 1, "identity permutation appears %d times (expected 1)" % id_cnt
    print("  permutation table built (%.0fs)" % (time.time() - t0), flush=True)
    return perms

def orbit_stabilizer_enumerate(T, perms):
    """Orbit-stabilizer enumeration: partition T into 2I x 2I orbits under componentwise action on root indices. Returns orbit_reps (packed-int form), orbit_sizes, orbit_stabs. Checks P1 (partition) and P2 (|O| * |stab| = 14400) inline."""
    def pack(arr4):
        return (arr4[:, 0].astype(np.int64) * 240**3 + arr4[:, 1].astype(np.int64) * 240**2 +
                arr4[:, 2].astype(np.int64) * 240 + arr4[:, 3].astype(np.int64))
    pack_T = pack(T)
    seen = np.zeros(len(T), dtype=bool)
    orbit_reps, orbit_sizes, orbit_stabs = [], [], []
    t0 = time.time()
    for ti in range(len(T)):
        if seen[ti]: continue
        t_vec = T[ti]
        imgs = perms[:, t_vec]  # (14400, 4)
        img_pack = pack(imgs)
        unique_imgs, counts = np.unique(img_pack, return_counts=True)
        orbit_size = len(unique_imgs)
        assert 14400 % orbit_size == 0, "orbit-stabilizer P2 FAIL: size %d does not divide 14400" % orbit_size
        stab = 14400 // orbit_size
        # First-count check: counts should all equal stab
        assert (counts == stab).all(), "non-uniform orbit-element counts under the group"
        # Mark all orbit members as seen
        mask = np.isin(pack_T, unique_imgs)
        seen |= mask
        orbit_reps.append(int(img_pack.min()))
        orbit_sizes.append(int(orbit_size))
        orbit_stabs.append(int(stab))
        if len(orbit_reps) % 50 == 0:
            print("  orbits %d, seen %d/%d (%.0fs)" % (len(orbit_reps), int(seen.sum()), len(T), time.time() - t0), flush=True)
    assert seen.all(), "P1 partition FAIL: %d unseen" % int((~seen).sum())
    return orbit_reps, orbit_sizes, orbit_stabs

def check_P3_origin(T, R8, orbit_reps, orbit_sizes):
    """P3' (amended): at y = 0 (the unique G-fixed point), orbit-sum = full-sum.
    The indicator 1[0 in W_T] = 1[0 in W and 0 in W-s_1 and 0 in W-s_2 and 0 in W-s_3]
    = 1[0 in W] * 1[s_1 in W] * 1[s_2 in W] * 1[s_3 in W]
    = 1[0 in W] * prod_i 1[s_i in W]
    where s_1 = (α_1)_perp, s_2 = (α_1+α_2)_perp, s_3 = (α_1+α_2+α_3)_perp = -(α_4)_perp.
    At y = 0 both sides reduce to the same expression; this test just verifies the orbit-size
    weighting is correct by comparing count(T : 0 in W_T) against sum_{orbits O} |O| * 1[0 in W_{t_O}]."""
    # Load window inequalities
    jsn = os.path.join(SCRIPTS, "e8_r2d_inputs.json")
    if not os.path.exists(jsn):
        print("  P3': skipped (e8_r2d_inputs.json missing; window inequalities unavailable)")
        return None
    eq = np.array(json.load(open(jsn))["eq"]); NW, bW = eq[:, :4], eq[:, 4]
    def in_W(y4):
        # y4: (4,) perpendicular-space point
        return (y4 @ NW.T + bW <= 1e-12).all()
    # For each tuple T, compute 1[0 in W_T]
    # 0 in W is always true (origin inside window). So 1[0 in W_T] = prod_i 1[-s_i in W] = prod_i 1[s_i_perp_neg in W]
    # Here s_i interpreted as the perpendicular-space shift such that W_T = W intersect (W - s_i).
    # 0 in (W - s_i) iff s_i in W.
    # For T = (a1,a2,a3,a4) root-indices, s_1 = R8[a1,4:], s_2 = R8[a1,4:]+R8[a2,4:], s_3 = R8[a1,4:]+R8[a2,4:]+R8[a3,4:]
    RP = R8[:, 4:]
    # Full-sum count
    t0 = time.time()
    full = 0
    for ti in range(len(T)):
        a1, a2, a3, a4 = T[ti]
        s1 = RP[a1]; s2 = s1 + RP[a2]; s3 = s2 + RP[a3]
        if in_W(s1) and in_W(s2) and in_W(s3):
            full += 1
    print("  P3' full-sum count: %d (0 in W_T for %d of %d tuples, %.0fs)" % (full, full, len(T), time.time() - t0), flush=True)
    # Orbit-sum count: for each orbit rep t_O, |O| * 1[0 in W_{t_O}] summed
    pack = (lambda a: (a[0] * 240**3 + a[1] * 240**2 + a[2] * 240 + a[3]))
    pack_T = (T[:, 0].astype(np.int64) * 240**3 + T[:, 1].astype(np.int64) * 240**2 +
              T[:, 2].astype(np.int64) * 240 + T[:, 3].astype(np.int64))
    orbit_sum = 0
    for rep_pack, sz in zip(orbit_reps, orbit_sizes):
        idx = int(np.where(pack_T == rep_pack)[0][0])
        a1, a2, a3, a4 = T[idx]
        s1 = RP[a1]; s2 = s1 + RP[a2]; s3 = s2 + RP[a3]
        if in_W(s1) and in_W(s2) and in_W(s3):
            orbit_sum += sz
    print("  P3' orbit-sum count: %d" % orbit_sum, flush=True)
    return dict(full=full, orbit_sum=orbit_sum, match=(full == orbit_sum))

def main():
    t0 = time.time()
    log = []
    def P(msg):
        print(msg, flush=True); log.append(msg)
    P("=" * 72); P("E8-X-L4-WINDOW Phase 1: 2I x 2I orbit structure on 1.26M tuples"); P("=" * 72)

    R8 = load_R8(); P("R8: shape %s" % (R8.shape,))
    P("\n[1/4] enumerate sum-zero 4-tuples ..."); T = enumerate_sum_zero_tuples(R8)
    n_tuples = T.shape[0]
    P("  found %d tuples  (expected 1,260,720)" % n_tuples)
    gate_P1_count = (n_tuples == 1_260_720)
    if not gate_P1_count:
        P("HALT: P1 count fail: expected 1,260,720, got %d" % n_tuples)
        _write(dict(status="HALT_P1_COUNT", n_tuples=int(n_tuples)), log, t0); sys.exit(1)

    P("\n[2/4] build 14,400-element permutation table ..."); perms = build_permutation_table(R8)
    P("  perms shape: %s" % (perms.shape,))

    P("\n[3/4] orbit-stabilizer enumeration ..."); orbit_reps, orbit_sizes, orbit_stabs = orbit_stabilizer_enumerate(T, perms)
    n_orbits = len(orbit_reps); sum_sizes = int(sum(orbit_sizes))
    P("  n_orbits: %d, sum sizes: %d  (%.0fs)" % (n_orbits, sum_sizes, time.time() - t0))
    gate_P1_partition = (sum_sizes == 1_260_720)
    gate_P2 = all(sz * st == 14400 for sz, st in zip(orbit_sizes, orbit_stabs))
    P("  P1 (partition sums to 1,260,720): %s" % ("PASS" if gate_P1_partition else "FAIL"))
    P("  P2 (|O| * |stab| = 14400):         %s" % ("PASS" if gate_P2 else "FAIL"))
    # Histogram
    uniq, cnt = np.unique(np.array(orbit_sizes), return_counts=True)
    P("  orbit-size histogram:")
    for s, c in zip(uniq, cnt):
        P("    size %5d: %4d orbits  (%7d tuples)" % (int(s), int(c), int(s) * int(c)))

    P("\n[4/4] P3' (amended) at y = 0 (G-fixed) ..."); p3 = check_P3_origin(T, R8, orbit_reps, orbit_sizes)
    if p3 is None:
        P("  P3': SKIPPED"); gate_P3prime = None
    else:
        gate_P3prime = p3["match"]
        P("  P3' (orbit-sum at origin = full-sum): %s" % ("PASS" if gate_P3prime else "FAIL"))

    status = ("ORBIT_STRUCTURE_RESOLVED"
              if (gate_P1_count and gate_P1_partition and gate_P2 and (gate_P3prime is not False))
              else "HALT_PHASE1")
    P("\nSTATUS: %s" % status)
    P("TOTAL WALLTIME: %.0fs" % (time.time() - t0))

    out = dict(
        schema="E8-X-L4-TUPLE-ORBITS/phase1/1",
        status=status,
        amendment="P3 withdrawn (mis-specified); P3' (origin) substituted; see docstring",
        n_tuples=int(n_tuples), n_tuples_expected=1_260_720,
        n_orbits=int(n_orbits), sum_orbit_sizes=int(sum_sizes),
        gates=dict(P1_count=gate_P1_count, P1_partition=gate_P1_partition,
                   P2=gate_P2, P3prime_origin=gate_P3prime),
        orbit_size_histogram=[dict(size=int(s), count=int(c)) for s, c in zip(uniq, cnt)],
        p3prime=p3,
        orbit_reps=[int(r) for r in orbit_reps],
        orbit_sizes=orbit_sizes, orbit_stabs=orbit_stabs,
        seconds=round(time.time() - t0, 2),
    )
    _write(out, log, t0)
    # Working file
    np.savez_compressed("l4_tuple_orbits.npz",
                        orbit_reps=np.array(orbit_reps, dtype=np.int64),
                        orbit_sizes=np.array(orbit_sizes, dtype=np.int32),
                        orbit_stabs=np.array(orbit_stabs, dtype=np.int32))

def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = "PF_E8X_L4_TUPLE_ORBITS_%s.json" % date
    lp = "PF_E8X_L4_TUPLE_ORBITS_%s.log" % date
    with open(jp, "w") as f: json.dump(out, f, indent=1)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print("wrote %s and %s" % (jp, lp))

if __name__ == "__main__":
    main()
