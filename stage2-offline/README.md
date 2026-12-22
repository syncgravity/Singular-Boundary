# stage2-offline

Offline-deployable bundle for the Phase 3B″ Stage 2 identity check
(E8-X-INH-BASIS-Q468 m_6 and m_8 orbit-sum identities) on a dual-P40
server with no internet access.

## Quick start

1. Read `docs/whats_in_scope.md` for the one-page summary.
2. Install the stack for your GPU family:
   - **P40 or V100** (Pascal / Volta): follow `INSTALL.md` — driver 535.288.01,
     CUDA 11.8, wheels from `wheels/`.
   - **K20 or K40** (Kepler): follow `INSTALL_LEGACY.md` instead — driver
     470.256.02, CUDA 11.4, wheels from `wheels/legacy/`.  Reread the
     performance table there first; Kepler may not finish the 8-tuple
     run in the 12-day window.
3. Run `bash tests/smoke_test.sh` — ~30 s on GPU, must print
   `SMOKE_TEST_OK` before you launch anything bigger.
4. Follow `RUNBOOK.md` for the production sequence:
   calibration (~2 h) → 6-tuple production (~1-2 days) → 8-tuple
   production (~3.5-7 days). All of it resumes cleanly across restarts.

Expected total wall-clock for both production runs on 2× P40: ~5-9 days.
Budget: 12 days. Comfortable.

## If something goes wrong

Without internet or me to debug, you have three safety nets:

1. **Smoke test fails** — the Python environment is misconfigured.
   `INSTALL.md` §Troubleshooting has the common fixes
   (Secure Boot blocking the driver, wrong Python version, CuPy not
   finding libcuda). Re-run `tests/smoke_test.sh` after each fix.

2. **Calibration fails to verify (relative error > 1e-14)** — STOP.
   Do not launch production. Rerun calibration with `--n-gpus 1`
   first, to isolate whether the mismatch is dual-GPU or a numeric
   issue. If single-GPU also fails, the venv is wrong (most likely:
   numpy 1.26 vs 2.x ABI mismatch with the shipped CuPy wheel). Redo
   INSTALL.md §3 inside a clean venv.

3. **A production shard crashes** — resumability is automatic. Re-run
   the same `python3 scripts/stage2_production_runner.py ...` command.
   Shards with `done.marker` are skipped; the crashed shard resumes
   from its last batch checkpoint.

## What this doesn't do

- No cross-check against any external library's E8 enumeration
  (the proof's reference is this package's own validator, G5, which
  cross-checked against the 276-orbit ground truth before this
  package was built).
- No automatic upload of results anywhere. Phase E of `RUNBOOK.md`
  tells you how to bundle `stage2_results.tar.gz` for the walk back.
- No retraining of the Clifford weights or any ML. Pure deterministic
  numerics throughout.
