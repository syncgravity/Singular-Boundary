# stage2-offline — Scope

## What this package delivers

The Phase 3B″ Stage 2 identity check for the Singular-Boundary Yang-Mills
proof on the finite-patch E8 → H₄ ⊕ H₄' model set:

- m₆(ω) reduced-orbit sum identity on the R² ≤ 25.9 patch (12001 sites)
- m₈(ω) reduced-orbit sum identity on the same patch
- Per-class accumulator JSONL, assembled against the stored invariants
  (PF_E8X_INVARIANTS_2026_12_14.json) with the P2 gate at relative
  tolerance 1e-14.

## What's inside

```
stage2-offline/
  INSTALL.md             — NVIDIA driver 535 + CUDA 11.8 + Python venv (P40 / V100)
  INSTALL_LEGACY.md      — NVIDIA driver 470 + CUDA 11.4 + Python venv (K20 / K40)
  RUNBOOK.md             — Phase A..E command sequence (smoke → calib → prod)
  docs/
    whats_in_scope.md    — this file
  inputs/                — pre-registered patch data
    e8_r2d_inputs.json
    PF_E8X_INVARIANTS_2026_12_14.json
    PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl
  scripts/               — six Python modules, no C extensions of our own
    stage2_canonical_form_orbit_reducer.py   (item 1, PR #210)
    stage2_cupy_window_check.py              (item 2, PR #211)
    stage2_orbit_shard_scheduler.py          (item 3, this PR)
    stage2_calibration_run.py                (item 4, this PR)
    stage2_production_runner.py              (full-patch orchestrator)
    verify_e8_symmetry_actions.py            (dependency of item 1)
  tests/
    smoke_test.sh        — end-to-end validator, ~30 s on P40
  wheels/                — offline pip install bundle (P40 / V100 stack)
    numpy 1.26 / 1.24, scipy 1.13 / 1.10, cupy-cuda11x, fastrlock
    (Python 3.8 and 3.10)
  wheels/legacy/         — offline pip install bundle (K20 / K40 stack)
    numpy 1.23.5, scipy 1.9.3, cupy-cuda114 10.6, fastrlock
    (Python 3.8 and 3.10)
```

## What's NOT inside (download before you unplug)

NVIDIA ships these under a license that does not allow redistribution,
so download them yourself:

**For P40 / V100:**
- NVIDIA driver 535.288.01  (~327 MB, URL + SHA256 in INSTALL.md §1)
- CUDA Toolkit 11.8.0       (~4.3 GB, URL + MD5 in INSTALL.md §2)

**For K20 / K40:**
- NVIDIA driver 470.256.02  (~286 MB, URL + SHA256 in INSTALL_LEGACY.md §1)
- CUDA Toolkit 11.4.4       (~4.1 GB, URL + MD5 in INSTALL_LEGACY.md §2)

Everything else is in the folder.

## What's assumed about the target server

- NVIDIA data-center GPUs, one of:
  - **P40** (Pascal sm_61, 24 GB) — primary path
  - **V100** (Volta sm_70, 16 or 32 GB) — drop-in replacement for P40
  - **K40** (Kepler sm_35, 12 GB) — legacy fallback, ~3× slower
  - **K20** / **K20X** (Kepler sm_35, 5-6 GB) — last resort, tight VRAM
- x86_64 Linux, Ubuntu 20.04 or 22.04 preferred
- Python 3.8 or 3.10 (wheels are built for these two only)
- ≥ 32 GB system RAM (we run comfortably in 16 GB; headroom for OS)
- ≥ 50 GB free disk for checkpoint shards (production run)

## Compute budget — how it fits in 12 days

```
Phase        k   max_x2   wall-clock on dual-GPU
                          2× P40   2× V100  2× K40    2× K20
smoke        6      8      ~30 s   ~25 s    ~2 min    ~2 min
calibration  6      9       30 min  25 min   1 h       1-2 h
production   6     25.9    1-2 d    1-2 d    5-10 d    8-15 d
production   8     25.9    3.5-7 d  3-6 d    15-25 d   20-30 d
```

Within the 12-day window:
- **P40 or V100** — both production runs fit comfortably (5-9 days total).
- **K40** — 6-tuple fits; 8-tuple likely overruns.  Consider shipping
  6-tuple results and saving 8-tuple for faster hardware.
- **K20** — only 6-tuple may fit, and tightly.  Not recommended.

Total on 2× P40: ~5-9 days of wall-clock for both production runs. The 12-day budget
is comfortably sufficient.

## What success looks like

Each production run ends with a `VERDICT.md` saying
`PRODUCTION_IDENTITY_VERIFIED` plus the relative error of the reduced-orbit
m_k sum against the stored invariant (target: ≤ 1e-14).

Bring back `stage2_results.tar.gz` (built by Phase E of `RUNBOOK.md`) plus
the per-shard checkpoint tree. Both m_6 and m_8 identities VERIFIED at
patch R² ≤ 25.9 closes out the Stage 2 refinement that was blocking the
Phase 3B″ writeup.
