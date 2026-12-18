# Stage 2 local-run package — 6-tuple and 8-tuple Track-3 orbit-sum identities

## Status (2026-12-18 revision)

Four fixes have shipped since the initial version. The first two were in the
2026-12-17 revision; the last two are new today.

- **BFS site enumeration** implemented and verified in-cloud (184,321 sites at
  |x|² ≤ 100 exactly matches the main repo's R2D count). No more empty-array
  crash on launch.
- **Clifford 6-tensor weight** vectorized over inner (a_5, a_6) pair batches via
  precomputed γ-matrix products.
- **Per-a1 JSONL progress checkpoint** (NEW 2026-12-18): the 6-tuple shell now
  appends a progress line to `<checkpoint-dir>/shard_NNN_progress.jsonl` after
  each outer-loop a1 iteration completes, carrying `(a1, n_tuples, elapsed,
  m6_accum_snapshot)`. The final `.pkl` is still the authoritative shard
  output, but the JSONL lets you tail progress even if stdout is buffered
  across multiprocessing workers (which was the silent-run-for-5-hours
  failure mode in the previous attempt).
- **8-tuple safety guard** (NEW 2026-12-18): `stage2_eighttuple_enumerate.py`
  now refuses to run without the explicit `--i-know-this-takes-days` flag.
  The 6-tuple and 8-tuple scripts sit side-by-side in the same directory with
  adjacent names; the guard exists so that tabbing through and launching the
  wrong script loses no overnight runs.

The scripts are correct math-wise. But there is still an honest compute-envelope
problem to flag before you run them.

## Compute envelope — the honest problem

The pre-registered Stage 2 ansatz enumerates **sum-zero 6-tuples** of E8 roots
(estimated ~10¹⁰ before orbit reduction). The main repo's successful L4-window
run (Track-3 Phase 2) enumerated 1.26 M sum-zero **4-tuples** in ~22 seconds and
did per-class signature counts in ~70 minutes.

Extrapolating linearly:

- Sum-zero 6-tuple space is ~4,000 × larger than sum-zero 4-tuple space.
- Per-tuple inner work (Clifford weight × per-class window check) is ~1.5 ×
  larger (5-window intersection vs 3-window).

Honest estimate for Stage 2a on an M1 MacBook (8 cores, 8 GB RAM, Python +
numpy):

| scope | expected wall-clock | feasibility |
| :-- | :-- | :-- |
| Full sum-zero 6-tuple enumeration (a_1 ∈ [0, 240)) | **~100–300 hours** | multi-day workstation task |
| `--prefix-a1-stop 30` sample (1/8 of outer loop) | ~12–40 hours | borderline overnight |
| `--prefix-a1-stop 10` sample (4%) | ~4–12 hours | **overnight-reliable** |
| `--prefix-a1-stop 2` sample (< 1%) | ~1–3 hours | quick sanity check |

Full enumeration is a workstation-days task, not a laptop-overnight task.

## What a prefix-sample run actually tells you

With `--prefix-a1-stop N`, you enumerate ALL sum-zero 6-tuples whose first root
`a_1 ∈ [0, N)`. Since the 240 E8 roots are equivalent under the 2I × 2I orbit
action (one orbit of 240), this is a **statistically uniform prefix sample** of
orbit coverage. You get a partial m_6 accumulator per class — not the full m_6.

The partial accumulator cannot pass the absolute gate P2 (which requires the
full sum), but it **can** fail it (if any per-class partial-sum exceeds the
stored m_6, the ansatz is wrong). So a prefix-sample run is a strong
one-sided falsification test for the ansatz structure.

Verdict labels I'm reporting for sample runs:

- `PARTIAL_PREFIX_SAMPLE a1=[0,N) of 240 (absolute P2 not applicable)` — the
  per-class sign and magnitude of the partial accumulator show how well the
  ansatz is tracking.
- `M6_IDENTITY_NULL` — only fires on a full run (a_1 ∈ [0, 240)) when
  reconstruction fails > 10 % of classes at rel err > 1e-14.
- `M6_IDENTITY_VERIFIED` / `PARTIAL` — only on full runs.

## What to actually run overnight

My recommendation:

```bash
# Overnight-reliable: bounded sample, |x|^2 <= 100 patch (72 classes)
python3 scripts/stage2_sixtuple_enumerate.py \
    --workers 8 \
    --checkpoint-dir stage2_6tuple_run \
    --max-x2 100 \
    --prefix-a1-start 0 \
    --prefix-a1-stop 10 \
    --time-limit-sec 36000
```

Expected: ~4–12 h on 8 cores. Produces:
- `state.json` with the PARTIAL_PREFIX_SAMPLE verdict, per-class partial sums,
  and max/min rel err.
- `per_class_m6.jsonl` with stored vs reconstructed m_6 per class.

If the partial sums are all positive and growing proportionally with prefix
coverage (10/240 ≈ 4 % of full) across the 72 classes, the ansatz is working
and a workstation-scale full run is justified. If any class shows a wrong sign
or wildly disproportionate magnitude, the ansatz is failing and we need to
reconsider before investing in the full run.

## Why we can't just speed this up in Python

- `~10¹⁰` operations × `~50 μs` Python overhead = `~5 × 10⁵` seconds = ~140 h
  single-core.
- 8 cores: ~18 h. Marginal for overnight; no headroom for setup, I/O, or
  checkpointing.
- Vectorizing further within numpy caps out because the outer loop is driven
  by hash lookup on dynamic pair sets — not a pure matrix op.

To bring full enumeration into one-overnight range, I'd need a numba/Cython or
C port of the inner loop. If after the prefix sample you want me to do that,
reply and I'll put it together.

## Alternatives I can build if the prefix-sample is informative

If you want other paths, I can do any of:

1. **Numba JIT port of the inner loop.** Likely 20–50 × faster than pure
   Python. Would drop a full run to ~4–8 hours on an 8-core laptop. ~1 day of
   work on my side to produce and test.
2. **Stochastic orbit sampler.** Instead of enumerating all sum-zero 6-tuples,
   sample k random orbits uniformly and extrapolate to m_6. Gives a confidence
   interval, not an exact identity.
3. **Change the gate structure.** Verify identity on the ORIGIN class alone
   (where the walk count IS the m_6 value directly, no per-class counting).
   Overnight-feasible with the current script.
4. **Workstation-scale full run.** If you have access to a 32+ core machine
   (128 GB RAM), the current script will complete there in ~5–10 h with 8-way
   parallelism.

## Files in this package

- `scripts/stage2_sixtuple_enumerate.py` — the 6-tuple accumulator (fixed BFS,
  vectorized Clifford weight). Accepts `--max-x2`, `--prefix-a1-start/stop`.
- `scripts/stage2_eighttuple_enumerate.py` — 8-tuple shell. Per the compute
  envelope above, this is NOT laptop-feasible even in sample mode; run only on
  workstation hardware after 2a converges.
- `scripts/stage2_verify_mk_identity.py` — standalone verifier. Reads orbit
  output and re-checks P2.
- `inputs/e8_r2d_inputs.json` — 240 E8 roots, 1200 window facets, γ-matrices.
- `inputs/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl` — 257 class rows with
  moments; needed for alignment and the P2 target.
- `docs/IMPLEMENTATION_NOTES.md` — the old implementation notes; superseded by
  this README for the compute-envelope discussion.

## Usage

```bash
# One-time: check inputs are frozen
python3 scripts/stage2_verify_mk_identity.py --check-inputs-only

# Overnight sample (recommended; see envelope table above)
python3 scripts/stage2_sixtuple_enumerate.py \
    --workers 8 \
    --checkpoint-dir stage2_6tuple_run \
    --max-x2 100 \
    --prefix-a1-stop 10 \
    --time-limit-sec 36000
```

If the shell complains about running out of memory, drop `--max-x2` to 50 (12
classes, much smaller site arrays).

## While it runs — tail the progress file

Progress now writes to one JSONL per worker, under the checkpoint dir:

```bash
# in another terminal, while the run proceeds
tail -f stage2_6tuple_run/shard_*_progress.jsonl
```

Each line records `(a1, n_tuples, elapsed, m6_accum_snapshot)` as of that
a1 iteration completing. If stdout is buffered and nothing shows up on the
console for an hour, the JSONLs will tell you whether workers are alive
and advancing. If the JSONLs ALSO stop advancing for hours, the workers
are stuck (kill and re-try).

## Pre-flight sanity check (recommended before any overnight run)

Before committing an overnight run, do a bounded dry run at origin-only to
confirm the script loads inputs correctly, builds the site cache without
errors, and the workers actually launch and produce progress lines. **A single
a1 iteration at `--max-x2 0` takes roughly 10-15 minutes on a 4-core laptop**
(the inner Clifford-weight computation runs on all 240^5 tuples regardless of
`max_x2`; the restriction only trims the class-site accumulator, which is a
small fraction of total work). Budget ~20 minutes for this check.

```bash
python3 scripts/stage2_sixtuple_enumerate.py \
    --workers 1 \
    --checkpoint-dir /tmp/stage2_dryrun \
    --max-x2 0 \
    --prefix-a1-stop 1 \
    --time-limit-sec 1500
```

Expect (within the 1500 s limit):
- `[bfs] done: 1 sites in 0s` (origin only).
- `[shard a1=[0,1)] setup done in 0s`.
- `[shard a1=0:1] a1=0 done in NNNs, running total tuples=M` with M on the
  order of 1e8 (every tuple pair for a1=0 was examined).
- `/tmp/stage2_dryrun/shard_000_progress.jsonl` contains one line with
  `"a1": 0` and a non-empty `m6_accum_snapshot`. The origin's `m6_accum_snapshot`
  value should be in the range of ~1e5 to ~1e6 at this prefix depth (a 1/240
  slice of the full origin m_6 = 1,079,376.7).

If this dry run finishes and shows a non-zero origin m6 snapshot, the
overnight-sample run with `--prefix-a1-stop 10` on your real patch should
also start cleanly. If the dry run hangs past 1500 s with no progress line
in the JSONL, the inner loop is stuck (kill, send me the output, we
debug before committing more compute).

### Faster alternative (no compute)

If you'd rather skip the ~20 minute dry run, you can validate the inputs
themselves (E8 roots, γ matrices, window facets) match the main-repo
INVARIANTS by running a direct matrix-power check:

```python
# ~5 seconds, confirms inputs are self-consistent with INVARIANTS
# (not included as a script; see /tmp/claude-notes for the idea)
# Compute m_2(origin), m_4(origin), m_6(origin) via Tr(D_0^k)[origin]
# on the small R<=2 patch and compare to stored values
# (m_2 = 120, m_4 = 10373.7, m_6 = 1079376.7 for origin).
```

This only tests the INPUT ARRAYS (R8, GAM, NW, bW) are consistent with the
main repo's enumeration — it doesn't test the orbit-sum formula or the inner
loop. The full dry-run is the only way to verify those on your hardware.

## What to send back

- `stage2_6tuple_run/state.json`
- `stage2_6tuple_run/per_class_m6.jsonl`
- `stage2_6tuple_run/shard_*_progress.jsonl` (recoverable partial state if the run was interrupted)
- Approximate wall-clock and machine specs
- A note on whether the partial per-class sums look proportional to prefix
  coverage (10/240 ≈ 4 %)

I will pick up from there and decide between (1) numba port, (2) stochastic
sampler, (3) origin-class-only verification, or (4) a workstation-scale run.

## Scope / guardrails (carried forward)

- Pre-continuum: no Yang-Mills existence, continuum limit, OS positivity, or
  mass-gap claim.
- Patch-level / frozen-enumeration invariance; not "permanent".
- Inflation M_2 = M_1² is a global, scale-stepped map; not "local".
- Track-3 features are non-local four-window intersection descriptors; not
  "local".
- Stage 2 outputs are exact algebraic identity tests on the frozen
  E8-X-GRAV-R2D enumeration — not continuum statements.

## Follow-up plan status

- ✅ Step 1 (Option 2) — extra-matrix features (A2)
- ✅ Step 2 Stage 1 (Option 1) — walk-closure polynomial test (A3)
- ✅ Step 3 (Option 3) — rank-2 ceiling verification: refuted (A4)
- ⏳ Step 2 Stage 2 (Option 1) — this package. Prefix sample overnight; full
  run or alternative depending on partial results.
