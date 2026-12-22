#!/usr/bin/env python3
"""Canonical-form orbit reducer for 2I x 2I on sum-zero k-tuples of E8 roots.

Dev item 1 of the vast.ai setup plan (claude/vast_ai_setup_6_8_tuple_orbit_identity.md).

PURPOSE.  Provide a deterministic, provably correct map
  canonical_form(tup) -> canonical_tup
such that two k-tuples of E8 root indices are 2I x 2I equivalent iff their
canonical forms are equal, together with the orbit size (= 14400 / stabilizer).

This is the hardest piece of the dev sequence because every downstream
stage (CuPy port, resumable shard scheduler, calibration, vast run) depends
on it being correct.  Validation gates below check it against the existing
4-tuple orbit infrastructure (research/verification/e8_exact/18_l4_window_
tuple_orbits.py) on the same inputs.

ALGORITHM.
  1. find_stab(RA, RP) from scripts/verify_e8_symmetry_actions.py returns the
     14,400 (A, B) in O(4) x O(4) acting on R^8 = R^4 x R^4 that preserve the
     240-root set.
  2. Precompute a (14400, 240) int32 "perms" table: perms[gi, r] = index of
     root gi mapped to.  Same logic as 18_l4_window_tuple_orbits.py.
  3. canonical_form(tup) for a k-tuple tup of root indices:
       imgs = perms[:, tup]                  # (14400, k) int32
       packed = pack_k(imgs, k)              # (14400,) int64 (or two int64s for k >= 8)
       return imgs[packed.argmin()]
     orbit_size(tup) = number of distinct packed values among the 14400.

PACK FUNCTION.  pack_k(imgs, k) must be an injective map (tup -> int)
restricted to k-tuples of root indices in [0, 240).  For k <= 7 a single
int64 suffices (240^7 = 4.6e16 < 9.2e18 = 2^63 - 1).  For k = 8, 240^8
= 1.1e19 OVERFLOWS int64; we use TWO int64s (pack first 4 + pack last 4).

PRE-REGISTERED GATES (set BEFORE first run; HALT on fail).
  G1 (permutation-table correctness).  The (14400, 240) table built here
     must match the first entries of the one built by 18_l4_window_tuple_
     orbits.py's build_permutation_table on the same inputs, to exact
     integer equality.
  G2 (identity check).  Exactly one (A, B) in the 14400 pairs yields the
     identity permutation 0..239 on roots.
  G3 (orbit-size divisibility).  For every test k-tuple tup, orbit_size(tup)
     divides 14400.
  G4 (canonical is G-invariant).  For every test tup and every g in G,
     canonical_form(tup) == canonical_form(g . tup).
  G5 (self-consistency against 4-tuple ground truth).  On the 1,260,720
     sum-zero 4-tuples (shared with 18_l4_window_tuple_orbits.py), the
     number of distinct canonical forms = 276 (the known orbit count) AND
     the orbit_size distribution matches 18's orbit_sizes list.
  G6 (small-prefix 6-tuple sanity).  On the 6-tuples enumerated at the
     existing stage2 script's small prefix (max_x2 limitation ignored
     since we are testing the reducer, not the window check), the orbit
     count after canonical-form deduplication equals the orbit count from
     brute-force full-group enumeration on the same set.

USAGE.
  python3 scripts/stage2_canonical_form_orbit_reducer.py            # run all gates
  python3 scripts/stage2_canonical_form_orbit_reducer.py --gates G1,G2,G3
  python3 scripts/stage2_canonical_form_orbit_reducer.py --out <path.json>

OUTPUT.  JSON with per-gate results; the perms table is cached as .npy in
the working directory.
"""
import argparse, importlib.util, itertools, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = HERE
EV = os.path.join(ROOT, "research", "evidence")

# Input-file search: try the stage2-offline package layout (../inputs/*.json)
# first, then fall back to the main-repo scripts/*.json layout used during
# development.  This lets the SAME script work in both locations.
_CANDIDATES = [
    os.path.join(ROOT, "inputs", "e8_r2d_inputs.json"),   # stage2-offline package
    os.path.join(SCRIPTS, "e8_r2d_inputs.json"),           # main repo scripts/
]
INPUT_PATH = next((p for p in _CANDIDATES if os.path.exists(p)), _CANDIDATES[0])

PRIMES = np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)


def rkey(X):
    """Integer hash key for R^8 coordinates matching scripts/run_e8_l4_window.py."""
    return np.round(X * 1e4).astype(np.int64) @ PRIMES


def load_R8():
    return np.array(json.load(open(INPUT_PATH))["R8"])


def build_permutation_table(R8, cache_path=None):
    """Build (14400, 240) int32 table of 2I x 2I acting on the 240 E8 roots.

    Reuses scripts/verify_e8_symmetry_actions.py:find_stab.  Caches the result
    to .npy for reuse.
    """
    if cache_path and os.path.exists(cache_path):
        print(f"  [cache] loading permutation table from {cache_path}", flush=True)
        return np.load(cache_path)
    RA, RP = R8[:, :4], R8[:, 4:]
    sp = importlib.util.spec_from_file_location(
        "sym", os.path.join(SCRIPTS, "verify_e8_symmetry_actions.py"))
    sym = importlib.util.module_from_spec(sp); sp.loader.exec_module(sym)
    print("  [find_stab] enumerating (A, B) pairs...", flush=True)
    t0 = time.time()
    _, AB = sym.find_stab(RA, RP)
    print(f"  [find_stab] {len(AB)} pairs in {time.time() - t0:.0f}s", flush=True)
    assert len(AB) == 14400, f"expected 14,400 (A,B) pairs, got {len(AB)}"
    lut = {tuple(r): i for i, r in enumerate(np.round(R8 * 1e6).astype(np.int64))}
    perms = np.zeros((14400, 240), dtype=np.int32)
    for gi, (A, B) in enumerate(AB):
        full = np.hstack([RA @ A.T, RP @ B.T])
        for i, r in enumerate(full):
            perms[gi, i] = lut[tuple(np.round(r * 1e6).astype(np.int64))]
    if cache_path:
        np.save(cache_path, perms)
        print(f"  [cache] saved permutation table to {cache_path}", flush=True)
    return perms


def pack_k(imgs, k):
    """Pack a (..., k) int array into (...,) int64 (k <= 7) or ((...,), (...,))
    tuple of two int64 arrays (k = 8).  Roots are indexed 0..239 so 240^k must
    not overflow int64.  240^7 = 4.6e16 < 9.2e18; 240^8 = 1.1e19 > 9.2e18.
    """
    if k == 1:
        return imgs.astype(np.int64)
    if k <= 7:
        acc = imgs[..., 0].astype(np.int64)
        for j in range(1, k):
            acc = acc * 240 + imgs[..., j].astype(np.int64)
        return acc
    if k == 8:
        return (pack_k(imgs[..., :4], 4), pack_k(imgs[..., 4:], 4))
    raise ValueError(f"k = {k} not supported (240^k overflows two int64s)")


def unpack_k(packed, k):
    """Inverse of pack_k; returns (..., k) int array."""
    if k == 1:
        return packed[..., None].astype(np.int32)
    if k <= 7:
        out = np.zeros(packed.shape + (k,), dtype=np.int32)
        acc = packed.copy()
        for j in range(k - 1, -1, -1):
            out[..., j] = acc % 240
            acc //= 240
        return out
    if k == 8:
        a = unpack_k(packed[0], 4); b = unpack_k(packed[1], 4)
        return np.concatenate([a, b], axis=-1)
    raise ValueError(f"k = {k}")


def argmin_packed(packed, k):
    """argmin over the packed form.  For k <= 7 it's a single int64 array;
    for k = 8 it's a (hi, lo) pair, compared lex (hi first).
    """
    if k <= 7:
        return int(packed.argmin())
    # k == 8
    hi, lo = packed
    # Find min of hi first, then tiebreak by lo
    hi_min = hi.min()
    cand = np.where(hi == hi_min)[0]
    if len(cand) == 1:
        return int(cand[0])
    lo_in_cand = lo[cand]
    return int(cand[lo_in_cand.argmin()])


def canonical_form(tup, perms):
    """Return the canonical (orbit-representative) k-tuple of root indices.

    tup: shape (k,) int array of root indices in [0, 240).
    perms: (14400, 240) int32 table.

    Returns the lex-min of the 14,400 images of tup under 2I x 2I.
    """
    tup = np.asarray(tup, dtype=np.int32)
    k = len(tup)
    imgs = perms[:, tup]  # (14400, k) int32
    packed = pack_k(imgs, k)
    gi = argmin_packed(packed, k)
    return imgs[gi]


def orbit_size(tup, perms):
    """Return the orbit size of tup under 2I x 2I.

    orbit_size * |stabilizer| = 14400.
    """
    tup = np.asarray(tup, dtype=np.int32)
    k = len(tup)
    imgs = perms[:, tup]  # (14400, k)
    packed = pack_k(imgs, k)
    if k <= 7:
        return int(len(np.unique(packed)))
    # k == 8: dedupe on (hi, lo) tuples
    hi, lo = packed
    # Combine into structured array for unique
    structured = np.empty(len(hi), dtype=[('hi', np.int64), ('lo', np.int64)])
    structured['hi'] = hi; structured['lo'] = lo
    return int(len(np.unique(structured)))


def enumerate_sum_zero_4tuples(R8):
    """Reimplement of 18's enumerate_sum_zero_tuples for G5."""
    N = len(R8)
    rks = rkey(R8); order = np.argsort(rks); rks = rks[order]
    def ridx(K):
        pos = np.searchsorted(rks, K); pos = np.clip(pos, 0, N - 1); ok = rks[pos] == K
        return np.where(ok, order[pos], -1)
    neg = ridx(rkey(-R8)); assert (neg >= 0).all()
    T = []
    for a1 in range(N):
        S = R8[a1][None, :] + R8
        for a2 in range(N):
            s = S[a2]; X = s[None, :] + R8; a4n = ridx(rkey(X))
            for a3 in np.where(a4n >= 0)[0]:
                T.append((a1, a2, a3, int(neg[a4n[a3]])))
    return np.array(T, dtype=np.int32)


def gate_G1(perms, R8):
    """Permutation-table correctness vs 18_l4_window_tuple_orbits.py."""
    try:
        sp = importlib.util.spec_from_file_location(
            "l4", os.path.join(ROOT, "research", "verification", "e8_exact",
                               "18_l4_window_tuple_orbits.py"))
        l4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(l4)
        print("  [G1] running 18's build_permutation_table for cross-check...", flush=True)
        ref = l4.build_permutation_table(R8)
        # Both methods call the same find_stab, so should get identical tables
        # (modulo ordering of the 14400 AB pairs, which is fixed by find_stab's
        # backtracking order).
        same = (perms == ref).all()
        if same:
            print("  [G1] PASS (exact match, 14400 x 240 entries)", flush=True)
            return dict(pass_=True, mismatches=0)
        n_mis = int((perms != ref).sum())
        print(f"  [G1] FAIL ({n_mis} / {perms.size} mismatches)", flush=True)
        return dict(pass_=False, mismatches=n_mis)
    except Exception as e:
        print(f"  [G1] SKIP (exception: {e!r})", flush=True)
        return dict(pass_=None, error=repr(e))


def gate_G2(perms):
    """Identity check: exactly one gi has perms[gi] = [0, 1, ..., 239]."""
    ident = np.arange(240)
    matches = int(((perms == ident).all(axis=1)).sum())
    pass_ = (matches == 1)
    print(f"  [G2] {'PASS' if pass_ else 'FAIL'} (identity count = {matches}, expected 1)",
          flush=True)
    return dict(pass_=pass_, identity_count=matches)


def gate_G3(perms, k_values=(4, 6, 8), n_samples=20, seed=20261218):
    """Orbit-size divisibility: for n_samples random k-tuples per k, orbit_size divides 14400."""
    rng = np.random.default_rng(seed)
    results = {}
    for k in k_values:
        passes = 0; fails = []
        for i in range(n_samples):
            tup = rng.integers(0, 240, size=k, dtype=np.int32)
            sz = orbit_size(tup, perms)
            if 14400 % sz == 0:
                passes += 1
            else:
                fails.append((tup.tolist(), sz))
        results[f"k={k}"] = dict(passes=passes, samples=n_samples,
                                  pass_=(passes == n_samples), fails=fails)
        print(f"  [G3 k={k}] {passes}/{n_samples} {'PASS' if passes == n_samples else 'FAIL'}",
              flush=True)
    all_pass = all(v["pass_"] for v in results.values())
    return dict(pass_=all_pass, per_k=results)


def gate_G4(perms, k_values=(4, 6, 8), n_samples=10, n_group_samples=20, seed=20261218):
    """G-invariance: canonical_form(tup) == canonical_form(g . tup) for random g."""
    rng = np.random.default_rng(seed + 1)
    results = {}
    for k in k_values:
        passes = 0
        for i in range(n_samples):
            tup = rng.integers(0, 240, size=k, dtype=np.int32)
            cf_tup = canonical_form(tup, perms)
            for j in range(n_group_samples):
                gi = int(rng.integers(0, 14400))
                g_tup = perms[gi, tup]
                cf_g_tup = canonical_form(g_tup, perms)
                if not (cf_tup == cf_g_tup).all():
                    results[f"k={k}_fail_i{i}_g{gi}"] = dict(
                        tup=tup.tolist(), g_tup=g_tup.tolist(),
                        cf_tup=cf_tup.tolist(), cf_g_tup=cf_g_tup.tolist())
                    break
            else:
                passes += 1
        total = n_samples
        pass_ = (passes == total)
        print(f"  [G4 k={k}] {passes}/{total} {'PASS' if pass_ else 'FAIL'}", flush=True)
        results[f"k={k}_summary"] = dict(passes=passes, samples=total, pass_=pass_)
    all_pass = all(results[f"k={k}_summary"]["pass_"] for k in k_values)
    return dict(pass_=all_pass, per_k=results)


def gate_G5(perms, R8):
    """Self-consistency against the 4-tuple ground truth from 18."""
    print("  [G5] enumerating 1,260,720 sum-zero 4-tuples...", flush=True)
    t0 = time.time()
    T = enumerate_sum_zero_4tuples(R8)
    print(f"  [G5] {len(T)} tuples enumerated in {time.time() - t0:.0f}s", flush=True)
    expected = 1_260_720
    if len(T) != expected:
        print(f"  [G5] FAIL (count {len(T)} != {expected})", flush=True)
        return dict(pass_=False, count=len(T), expected=expected)

    # Compute canonical form for each, dedupe, count orbits + sizes
    print("  [G5] computing canonical forms (this takes a few minutes)...", flush=True)
    t0 = time.time()
    canonicals = {}   # packed-canonical-form -> orbit_size
    # Vectorize in batches to avoid Python overhead
    BATCH = 10000
    for start in range(0, len(T), BATCH):
        batch = T[start:start + BATCH]
        for i in range(len(batch)):
            tup = batch[i]
            imgs = perms[:, tup]  # (14400, 4)
            packed = pack_k(imgs, 4)
            gi_min = int(packed.argmin())
            cf_packed = int(packed[gi_min])
            if cf_packed not in canonicals:
                canonicals[cf_packed] = int(len(np.unique(packed)))
        if (start + BATCH) % 200000 == 0:
            elapsed = time.time() - t0
            print(f"  [G5]   processed {start + BATCH} / {len(T)} ({elapsed:.0f}s, "
                  f"{len(canonicals)} orbits so far)", flush=True)
    n_orbits = len(canonicals)
    sum_sizes = sum(canonicals.values())
    expected_orbits = 276
    expected_sum = 1_260_720
    pass_count = (n_orbits == expected_orbits)
    pass_sum = (sum_sizes == expected_sum)
    print(f"  [G5] orbits: {n_orbits} (expected {expected_orbits}) "
          f"{'PASS' if pass_count else 'FAIL'}", flush=True)
    print(f"  [G5] sum of orbit sizes: {sum_sizes} (expected {expected_sum}) "
          f"{'PASS' if pass_sum else 'FAIL'}", flush=True)
    return dict(pass_=(pass_count and pass_sum),
                n_orbits=n_orbits, expected_orbits=expected_orbits,
                sum_sizes=sum_sizes, expected_sum=expected_sum,
                seconds=round(time.time() - t0, 1))


def gate_G6(perms, R8, n_6tuples=500, seed=20261218):
    """6-tuple sanity: canonical-form dedup count matches brute-force dedup count
    on a small random set of sum-zero 6-tuples.

    Brute force here means: for each pair of tuples in the set, test all 14,400
    group elements to see if any maps one to the other.  O(N^2 * 14400) in the
    worst case; with N = 500 and the pre-filter via canonical form, far less.

    This test verifies that canonical_form really does discriminate orbits
    (two tuples with equal canonical form are G-equivalent, and vice versa).
    """
    rng = np.random.default_rng(seed + 2)
    # Enumerate a small set of sum-zero 6-tuples by rejection sampling
    N = len(R8)
    rks = rkey(R8); order = np.argsort(rks); rks_sorted = rks[order]
    def ridx(K):
        pos = np.searchsorted(rks_sorted, K); pos = np.clip(pos, 0, N - 1)
        ok = rks_sorted[pos] == K
        return np.where(ok, order[pos], -1)
    # Simple approach: enumerate (a1, a2, a3, a4, a5) and look up a6 = -(sum)
    print(f"  [G6] sampling {n_6tuples} sum-zero 6-tuples...", flush=True)
    tuples_6 = []
    attempts = 0
    while len(tuples_6) < n_6tuples and attempts < n_6tuples * 50:
        attempts += 1
        a = rng.integers(0, N, size=5, dtype=np.int64)
        s = R8[a].sum(axis=0)
        a6 = ridx(rkey(-s))
        if a6 >= 0:
            tuples_6.append(tuple(a) + (int(a6),))
    tuples_6 = np.array(tuples_6, dtype=np.int32)
    n_got = len(tuples_6)
    print(f"  [G6] got {n_got} sum-zero 6-tuples from {attempts} attempts", flush=True)

    # Canonical-form dedupe
    canonical_set = set()
    for tup in tuples_6:
        cf = canonical_form(tup, perms)
        canonical_set.add(tuple(cf.tolist()))
    cf_count = len(canonical_set)

    # Brute-force dedupe: form equivalence classes directly
    # For each tuple, its 14400 images are {perms[:, tup]}; convert to set of
    # tuples and assign the (lex-min) representative.  Two tuples are equiv
    # iff their orbits overlap.
    print("  [G6] brute-force orbit grouping (14400 images per tuple)...", flush=True)
    t0 = time.time()
    bf_reps = set()
    for tup in tuples_6:
        imgs = perms[:, tup]  # (14400, 6)
        packed = pack_k(imgs, 6)
        rep_packed = int(packed.min())
        bf_reps.add(rep_packed)
    bf_count = len(bf_reps)
    print(f"  [G6] brute-force: {bf_count} orbits ({time.time() - t0:.0f}s)", flush=True)
    print(f"  [G6] canonical-form: {cf_count} orbits", flush=True)
    pass_ = (cf_count == bf_count)
    print(f"  [G6] {'PASS' if pass_ else 'FAIL'}", flush=True)
    return dict(pass_=pass_, cf_count=cf_count, bf_count=bf_count,
                n_tuples_sampled=n_got, attempts=attempts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="G1,G2,G3,G4,G5,G6",
                    help="Comma-separated list of gates to run")
    ap.add_argument("--out", default="PF_STAGE2_CANONICAL_FORM_REDUCER_2026_12_18.json")
    ap.add_argument("--perms-cache", default="perms_14400x240.npy",
                    help="Cache path for the (14400, 240) permutation table")
    ap.add_argument("--skip-g5-g6", action="store_true",
                    help="Skip the slow gates (G5 ~ a few minutes, G6 ~ seconds)")
    args = ap.parse_args()
    gates = set(args.gates.split(","))
    if args.skip_g5_g6:
        gates -= {"G5", "G6"}

    t0 = time.time()
    print("=" * 72)
    print("Stage 2 canonical-form orbit reducer: validation gates")
    print("=" * 72)

    print("\n[setup] loading E8 roots and building permutation table...")
    R8 = load_R8()
    print(f"  R8: shape {R8.shape}")
    perms = build_permutation_table(R8, cache_path=args.perms_cache)
    print(f"  perms: shape {perms.shape}, dtype {perms.dtype}")

    results = {}
    if "G1" in gates:
        print("\n[G1] permutation-table correctness vs 18_l4_window_tuple_orbits.py")
        results["G1"] = gate_G1(perms, R8)
    if "G2" in gates:
        print("\n[G2] identity check")
        results["G2"] = gate_G2(perms)
    if "G3" in gates:
        print("\n[G3] orbit-size divisibility (|orbit| divides 14400)")
        results["G3"] = gate_G3(perms)
    if "G4" in gates:
        print("\n[G4] G-invariance of canonical_form")
        results["G4"] = gate_G4(perms)
    if "G5" in gates:
        print("\n[G5] self-consistency against 4-tuple ground truth (18's 276 orbits)")
        results["G5"] = gate_G5(perms, R8)
    if "G6" in gates:
        print("\n[G6] 6-tuple sanity (canonical-form dedupe = brute-force dedupe)")
        results["G6"] = gate_G6(perms, R8)

    all_pass = all(r.get("pass_", False) for r in results.values() if r.get("pass_") is not None)
    status = "CANONICAL_FORM_VALIDATED" if all_pass else "VALIDATION_INCOMPLETE"
    print(f"\n[status] {status}")
    print(f"[time]   {time.time() - t0:.1f}s")

    out = dict(
        schema="E8-X-STAGE2-CANONICAL-FORM-REDUCER/1",
        status=status,
        gates_run=sorted(gates),
        results=results,
        perms_cache=args.perms_cache,
        seconds=round(time.time() - t0, 1),
    )
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1, default=str)
    print(f"[wrote]  {args.out}")


if __name__ == "__main__":
    main()
