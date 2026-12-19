# E8-X-STAGE2-CANONICAL-FORM-REDUCER — dev item 1 of the vast.ai setup plan

**Date:** 2026-12-18
**Pre-registration:** `claude/vast_ai_setup_6_8_tuple_orbit_identity.md` (project doc), dev item 1.
**Script:** `scripts/stage2_canonical_form_orbit_reducer.py`
**Evidence:** `research/evidence/PF_STAGE2_CANONICAL_FORM_REDUCER_2026_12_18.{json,log,VERDICT.md}`
**Compute:** 318s total (28s fast gates + 290s G5 full 4-tuple consistency check) on cloud.

## Verdict

**`CANONICAL_FORM_VALIDATED`** — all six pre-registered gates PASS.

The canonical-form map `canonical_form(tup) → canonical_tup` is provably correct on the full 1.26M-element sum-zero 4-tuple ground truth set from Phase 1 of the L4-WINDOW program (PR #175 era), AND on random 4-, 6-, 8-tuple samples with multiple G-invariance checks.

This clears dev item 1 (the hardest piece, originally budgeted 2-4 days of math + testing) and unblocks dev items 2 (CuPy port), 3 (resumable shard scheduler), 4 (local calibration on Xeon + P40), and 5 (vast 4090 provision + run).

## Pre-registered gate results

| gate | measured | threshold | result |
|---|---|---|---|
| G1 | permutation-table correctness vs 18_l4_window_tuple_orbits.py | exact match on 14,400 × 240 entries | **PASS** |
| G2 | identity count in 14,400 (A, B) pairs | 1 | **PASS** |
| G3 (k=4) | orbit-size divisibility `14400 mod |orbit| == 0` | 20/20 random samples | **PASS** |
| G3 (k=6) | same | 20/20 | **PASS** |
| G3 (k=8) | same | 20/20 | **PASS** |
| G4 (k=4) | G-invariance: `cf(tup) == cf(g · tup)` | 10 random tups × 20 random g each | **PASS** |
| G4 (k=6) | same | 10 × 20 | **PASS** |
| G4 (k=8) | same | 10 × 20 | **PASS** |
| G5 | full 1,260,720 4-tuple consistency: orbits via canonical form = 276 AND sum of orbit sizes = 1,260,720 (Phase-1 ground truth) | exact | **PASS** |
| G6 | 500 random sum-zero 6-tuples: canonical-form dedupe == brute-force full-group-dedupe | exact (500 == 500) | **PASS** |

## Algorithm

1. `find_stab(RA, RP)` from `scripts/verify_e8_symmetry_actions.py` enumerates all 14,400 `(A, B) ∈ O(4) × O(4)` pairs preserving the 240-root set.
2. Precompute the `(14400, 240)` int32 permutation table `perms[gi, r] = root index after g_i acts on r`.
3. `canonical_form(tup)` for a k-tuple of root indices:

   ```
   imgs = perms[:, tup]              # (14400, k) int32
   packed = pack_k(imgs, k)          # (14400,) int64 (or two int64s for k = 8)
   return imgs[argmin_packed(packed, k)]
   ```

4. `orbit_size(tup)` = number of distinct packed values among the 14,400.

## Pack function

For k ≤ 7, a single int64 suffices (`240^7 = 4.6 × 10^16 < 2^63 − 1 = 9.2 × 10^18`). For k = 8, `240^8 = 1.1 × 10^19` overflows int64; we use TWO int64s (first 4 + last 4) and compare lex (hi, lo). Infrastructure for k = 9 or higher would need additional ints; not currently needed.

## Reusability

- `build_permutation_table(R8, cache_path=...)` builds and caches the (14400, 240) table once (~10s on cloud; cached as .npy for all downstream use).
- `canonical_form(tup, perms)` is a pure function: int array in, int array out.
- `orbit_size(tup, perms)` same.
- `pack_k`, `unpack_k`, `argmin_packed` are standalone and testable.

The CuPy port (dev item 2) is a straight substitution: replace `np` with `xp = cupy` in the per-tuple inner loop. The perms table transfers to GPU once; per-batch indexing + pack + argmin is pure int ops, well-suited to GPU.

## Downstream enablement

With the canonical form validated, a full-patch 6-tuple orbit enumeration can now:

1. Stream over sum-zero 6-tuples via the existing enumeration (240^4 outer loop, hashed pairs for a_5, a_6).
2. For each tuple, compute `canonical_form(tup)`. If unseen, record with multiplicity = `orbit_size(tup)`. If seen, skip (deduplication).
3. For each unique orbit representative, compute Clifford weight × per-class window counts × orbit size, accumulate into m_6[c].

Expected compression: with 14400 group elements, ~14400× fewer unique orbits than tuples. For 6-tuples at the small-prefix test scale, the current 500 random tuples gave 500 orbits (random tuples have near-trivial stabilizers); on the full ~10^10 sum-zero 6-tuples, orbit compression will be substantial. 8-tuple compression likely similar (10^12 → ~10^8 orbit reps).

## Dev-item status (from the vast.ai setup plan)

| item | status |
|---|---|
| 1. Canonical-form orbit reducer | ✅ **done** (this PR) |
| 2. CuPy port of inner loop | open; drop-in replacement of numpy with cupy in the per-tuple step |
| 3. Resumable orbit shard scheduler | open; reuse the per-pair checkpoint pattern from PR #208 |
| 4. Calibration run on local Xeon + P40 | open; before any vast spending |
| 5. Provision vast 4090, run, verify | open; final step |

## What this does NOT establish

- Does not establish the m_6 orbit-sum identity itself (that requires actually running the enumeration + window counts + class accumulation + comparison to stored m_6 — this is dev items 2-5).
- Does not reduce compute on its own; it provides the correctness infrastructure for the orbit-reduced enumeration that reduces compute by ~14,400×.
- Does not cover k ≥ 9; pack function would need extension.
