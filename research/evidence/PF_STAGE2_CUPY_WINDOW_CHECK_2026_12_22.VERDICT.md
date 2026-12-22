# E8-X-STAGE2-CUPY-WINDOW-CHECK — dev item 2 of the vast.ai setup plan

**Date:** 2026-12-22
**Pre-registration:** `claude/vast_ai_setup_6_8_tuple_orbit_identity.md` (project doc), dev item 2.
**Script:** `scripts/stage2_cupy_window_check.py`
**Evidence:** `research/evidence/PF_STAGE2_CUPY_WINDOW_CHECK_2026_12_22.{json,log,VERDICT.md}`
**Compute:** 98s on cloud (CPU-only box; GPU execution is left for Spencer's Xeon + P40 and vast 4090 since this box has no GPU).

## Verdict

**`WINDOW_CHECK_VALIDATED`** — all three strict gates PASS. G4 (numpy ↔ cupy consistency) SKIPS on this box because CuPy is not installed; it will run on hardware that has it.

The `GPUWindowChecker` class is correctness-validated against the existing per-tuple `sig_counts_per_class` reference from `stage2_sixtuple_enumerate.py`. Same computation, batched and GPU-ready.

## Pre-registered gate results

| gate | check | result |
|---|---|---|
| G1 | 50 random sum-zero 6-tuples: `check_batch` counts equal reference `sig_counts_per_class` counts, exactly (integer) | **PASS** (0 mismatches out of 600) |
| G2 | batched (50 tuples at once) equals one-by-one (50 batches of 1) | **PASS** |
| G3 | same code path works for 6-tuples (cumul=5) AND 8-tuples (cumul=7) | **PASS** for both |
| G4 | numpy and cupy give identical counts (if cupy available) | **SKIP** (cupy not installed on this box) |

## Correctness fix caught during gate G1

First run with `float32` default produced 89 mismatches in 600. Diagnosis: sites with `gaps` near zero straddle the `tol=1e-9` threshold under float32's ~1e-7 relative precision. Fixed by defaulting `dtype=np.float64` throughout. For GPU runs that want float32 throughput, users can set `tol` to ~1e-5 and `dtype=np.float32`; the code path is identical.

## Algorithm

`GPUWindowChecker.check_batch(s_batch)`:

```python
# Per-batch chunk, per-class loop:
y    = sites_c[None, None, :, :] + s_chunk[:, :, None, :]   # (b, C, n_c, 4)
gaps = y @ NW_T + bW[None, None, None, :]                    # (b, C, n_c, n_facets)
ok   = gaps.max(axis=-1) <= tol                              # (b, C, n_c)
cnt  = ok.all(axis=1).sum(axis=-1)                           # (b,)
```

Memory strategy: the peak intermediate `gaps` has shape `(b, C, max(n_c), n_facets)`. We chunk `b` to fit a memory budget (defaults: 512 MB for CPU, 4 GB for GPU; user-overridable). For `b=1, C=7, max(n_c)=2400, n_facets=1200, float64 → 161 MB peak per class`.

## Why the CPU timing isn't impressive (and that's fine)

On this CPU, the batched checker took 14.45s for 50 tuples — slightly slower than the per-tuple numpy reference (10.41s). Reason: numpy BLAS already vectorizes the inner `y @ NW.T` matmul efficiently; the extra batch dimension doesn't buy much on CPU and adds overhead.

**The point is the GPU path.** On a P40 (12 TFLOPs FP32) or 4090 (82 TFLOPs FP32), the same batched kernel parallelizes across (b, C, n_c, n_facets) → ~10^10 ops/kernel absorbed in milliseconds. Expected speedup over per-tuple CPU: 50-500× depending on batch size and the memory-bound inner matmul throughput. This is characterized on-target, not here.

## Reusability

- `GPUWindowChecker(sites_by_class, NW, bW, dtype=..., prefer_gpu=...)` holds all static data on the chosen device.
- `check_batch(s_batch)` is a pure function: numpy array in, numpy array out. Backend chosen automatically from `prefer_gpu`.
- `get_xp(prefer_gpu=True)` returns `(cupy, "cupy")` or `(numpy, "numpy")`.
- Works for any cumul (6-tuple → C=5, 8-tuple → C=7; also k = 4, 5, ... if needed).

## Dev-item status (from the vast.ai setup plan)

| # | item | status |
|---|---|---|
| 1 | Canonical-form orbit reducer | ✅ done (PR #210) |
| 2 | CuPy port of window-check inner loop | ✅ **done (this PR)** |
| 3 | Resumable orbit shard scheduler | open; reuse PR #208's per-pair JSONL pattern |
| 4 | Local calibration on Xeon + P40 server | open; before any vast spending — now unblocked by items 1+2 |
| 5 | Provision vast 4090, run, verify | open |

Item 3 (shard scheduler) is the last code work before item 4 (calibration on Xeon + P40) can run end-to-end. Item 4 is where the first real small-patch 6-tuple orbit-sum identity check against stored `m_6` lands on your hardware.

## What this does NOT establish

- Does not establish GPU throughput (no GPU on this box; that's on-hardware validation).
- Does not establish the m_6 identity (that's end-to-end integration + patch-scale enumeration, items 3-5).
- Does not integrate with the canonical-form reducer from PR #210 (that's item 3's job).
