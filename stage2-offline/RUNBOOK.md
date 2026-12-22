# stage2-offline — Runbook

The target compute budget is a 12-day window on 2× NVIDIA Tesla P40
(or V100 — same commands, same venv, no code changes).
For K20/K40 cards, see the performance table in `INSTALL_LEGACY.md`
first — the 8-tuple production run likely overruns the 12-day budget
on Kepler.

This runbook assumes the box is installed per `INSTALL.md`
(or `INSTALL_LEGACY.md` for Kepler) and the matching virtualenv is active
(`~/stage2-venv` for P40/V100, `~/stage2-venv-kepler` for K20/K40).

Everything below is offline. Every command runs from the stage2-offline
root directory (the folder this file lives in).

```bash
cd /path/to/stage2-offline
source ~/stage2-venv/bin/activate
export STAGE2_ROOT=$(pwd)
```

---

## Phase A — Smoke test (~2 min)

Validates the whole stack end-to-end on a tiny patch. If this fails, STOP
and fix it before launching anything larger.

```bash
bash tests/smoke_test.sh
```

Expected tail output:

```
[smoke] gate G1 ... PASS
[smoke] gate G2 ... PASS
...
[smoke] ALL GATES PASSED (status = SMOKE_TEST_OK)
```

Any `FAIL` or `SKIP (cupy not installed)` means your Python env is broken
(step 3 of INSTALL.md). Fix before continuing.

## Phase B — Calibration (~30 min, dual-GPU in parallel)

End-to-end orbit enumeration + Clifford weight + window check on a small
subpatch (R² ≤ 9, 5 classes, all 240 a₁ shards), running both GPUs in
parallel, with the P2 gate verifying that the reduced-orbit sum reproduces
the stored m_6 moment to relative error ≤ 1e-14 for every class that has
sites in the subpatch.

```bash
python3 scripts/stage2_calibration_run.py \
  --k 6 \
  --max-x2 9 \
  --checkpoint-dir runs/calib_k6 \
  --dual-gpu \
  --out runs/calib_k6/VERDICT.md 2>&1 | tee runs/calib_k6/run.log
```

Class coverage by max_x2 (from `inputs/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl`):

| max_x2 | classes | role |
|---|---|---|
| 4 | 3  | smoke-test subset |
| 9 | 5  | calibration — exercises the full pipeline fast |
| 16 | 10 | optional deeper calibration (~2-3 h) |
| 25.9 | 14 | production full patch |

If calibration at max_x2=9 verifies, skip max_x2=16 and go straight to
production. If it fails, rerun at max_x2=4 first to isolate whether the
issue is pipeline-level or class-specific.

Expected verdict: `CALIBRATION_IDENTITY_VERIFIED`.

If it reports `CALIBRATION_IDENTITY_FAILED`, DO NOT proceed to production
until the discrepancy is understood. The most common cause is a Python 3.8
vs 3.10 numpy ABI mismatch; redo INSTALL.md step 3 inside a clean venv.

## Phase C — 6-tuple production (~1-2 days, dual-GPU)

Full-patch (R² ≤ 25.9, the 12001-site E8-X-WINDOW) 6-tuple orbit sum with
per-shard checkpoints.

```bash
nohup python3 scripts/stage2_production_runner.py \
  --k 6 \
  --max-x2 25.9 \
  --n-gpus 2 \
  --checkpoint-dir runs/prod_k6 \
  --out runs/prod_k6/VERDICT.md \
  > runs/prod_k6/runner.log 2>&1 &

echo "PID=$!" > runs/prod_k6/runner.pid
```

Monitor without disturbing the run:

```bash
# per-GPU progress (which shards each GPU is on, elapsed time)
tail -f runs/prod_k6/gpu_0.log runs/prod_k6/gpu_1.log

# shards completed vs total
ls runs/prod_k6/shard_*/done.marker 2>/dev/null | wc -l
ls -d runs/prod_k6/shard_*/ 2>/dev/null | wc -l

# runner-level status
tail -f runs/prod_k6/runner.log
```

Resume after any interruption (reboot, kill, OOM) is automatic — just
re-run the same `nohup ... &` command; shards already marked `done.marker`
are skipped, and the one in progress resumes from its last batch
checkpoint.

Expected verdict: `PRODUCTION_IDENTITY_VERIFIED` with m_6 matching the
stored invariant to ≤ 1e-14 relative error.

## Phase D — 8-tuple production (~3.5-7 days, dual-GPU)

Same as Phase C with `--k 8`. The enumeration is roughly 240× larger than
6-tuple (one extra a_1 outer loop over 240 roots × the same inner work).

```bash
nohup python3 scripts/stage2_production_runner.py \
  --k 8 \
  --max-x2 25.9 \
  --n-gpus 2 \
  --checkpoint-dir runs/prod_k8 \
  --out runs/prod_k8/VERDICT.md \
  > runs/prod_k8/runner.log 2>&1 &

echo "PID=$!" > runs/prod_k8/runner.pid
```

Same monitoring commands as Phase C.

Expected verdict: `PRODUCTION_IDENTITY_VERIFIED` with m_8 matching the
stored invariant to ≤ 1e-14 relative error.

## Phase E — Collect results

When both Phase C and D report VERIFIED, bundle the artifacts you need
to show the team:

```bash
mkdir -p runs/_RESULTS
cp runs/calib_k6/VERDICT.md  runs/_RESULTS/VERDICT_k6_calib.md
cp runs/prod_k6/VERDICT.md   runs/_RESULTS/VERDICT_k6_prod.md
cp runs/prod_k8/VERDICT.md   runs/_RESULTS/VERDICT_k8_prod.md
cp runs/prod_k6/runner.log   runs/_RESULTS/
cp runs/prod_k8/runner.log   runs/_RESULTS/

# per-class accumulators (tiny, ~kB)
cp runs/prod_k6/mk_assembled.jsonl runs/_RESULTS/mk6_assembled.jsonl
cp runs/prod_k8/mk_assembled.jsonl runs/_RESULTS/mk8_assembled.jsonl

tar czf stage2_results.tar.gz -C runs _RESULTS
```

The resulting `stage2_results.tar.gz` is what you bring back online.

---

## Running order summary

If everything behaves, the sequence is:

```
smoke_test.sh      (2 min, laptop-fast)
calibration_run    (≈2 h / GPU)
production k=6     (≈1-2 days)
production k=8     (≈3.5-7 days)
```

12-day budget is comfortably sufficient for both 6- and 8-tuple runs on
2× P40.

## Known gotchas when offline

- **Clock drift.** If the box has no NTP, Python timestamps in the per-shard
  JSONL will be off. The scheduler uses time deltas (not wall time) for
  resumability, so this does not hurt correctness; only your "ETA" readings
  will look odd.
- **OOM on very long shards.** If a shard crashes with OOM, inspect its
  `shard_NNN/state.json` for `last_batch`. Re-run the production command;
  that shard resumes from the last completed batch.
- **GPU hang.** `nvidia-smi` reports Xid errors or a `volatile_gpu_util` of
  100% for > 30 min with no new log lines. `sudo nvidia-smi --gpu-reset -i N`
  (replace N with the hung GPU id), then re-run. Resumability picks up.
- **Thermal throttling on a hot summer day.** P40s run hot (250 W each);
  if `nvidia-smi` shows core temp > 85 °C, throughput drops ~20 %.
  Nothing wrong, the run just takes longer.
