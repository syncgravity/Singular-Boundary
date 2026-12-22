# stage2-offline — Runbook

The target compute budget is a 12-day window on 2× NVIDIA Tesla P40
(or V100 — same commands, same venv, no code changes). For K20/K40
cards, see the performance table in `INSTALL_LEGACY.md` first — the
8-tuple production run likely overruns the 12-day budget on Kepler.

This runbook assumes the box is installed per `INSTALL.md` (or
`INSTALL_LEGACY.md` for Kepler) and the matching virtualenv is active
(`~/stage2-venv` for P40/V100, `~/stage2-venv-kepler` for K20/K40).

Setup (every new shell session):

```bash
cd /path/to/stage2-offline
source ~/stage2-venv/bin/activate     # use ~/stage2-venv-kepler on K20/K40
export STAGE2_ROOT=$(pwd)
```

The phases run in order. **Phase B (calibration) must verify before you
launch C or D.** If calibration fails, DO NOT launch production.

---

## Phase A — Smoke test (~2 min)

End-to-end validator on a tiny patch. Catches a broken venv, missing
driver, or missing CuPy before you commit to a multi-day run.

```bash
bash tests/smoke_test.sh
```

**What success looks like.** Final line reads
`[smoke] ALL GATES PASSED (status = SMOKE_TEST_OK)`. Earlier in the
output you should see:

- `[smoke] 0b.` reports `numpy ... scipy ... cupy ... n_gpus = 2`.
- `[smoke] 2b. shard-ownership rule ... SHARD_OWNERSHIP_OK`.
- `[smoke] 4. CuPy G4 (xp-agnostic) ... PASS` (NOT `SKIP`).

**If anything FAILs:** fix it before going further. `INSTALL.md
§Troubleshooting` covers driver and CuPy issues. Re-run the smoke
test after each fix.

---

## Phase B — Calibration (~30 min, dual-GPU)

Full pipeline on the 5-class, R² ≤ 9 subpatch. All 240 a₁ shards run
across both GPUs; the P2 gate verifies each class's reduced-orbit m_6
sum matches the stored invariant to relative error ≤ 1e-14.

```bash
mkdir -p runs/calib_k6
python3 scripts/stage2_calibration_run.py \
    --k 6 \
    --max-x2 9 \
    --checkpoint-dir runs/calib_k6 \
    --dual-gpu \
    --out runs/calib_k6/result.json \
    2>&1 | tee runs/calib_k6/run.log
```

**What success looks like.** The script writes two sibling files beside
`--out`:
- `runs/calib_k6/result.json` — the full assembly numbers.
- `runs/calib_k6/result.VERDICT.md` — one-page human-readable verdict,
  must start with `# Stage 2 calibration run — CALIBRATION_IDENTITY_VERIFIED`
  and show "worst rel err" ≤ 1e-14.

Class coverage by max_x2 (from `inputs/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl`):

| max_x2 | classes | role |
|---|---|---|
| 4 | 3 | smoke-test subset |
| 9 | 5 | calibration — exercises the full pipeline fast |
| 16 | 10 | optional deeper calibration (~2-3 h) |
| 25.9 | 14 | production full patch |

**If calibration FAILS:** stop, do NOT launch production.
- Rerun at max_x2=4 to see whether the failure is pipeline-level
  (would fail there too) or class-specific (only fails at max_x2=9).
- Check `runs/calib_k6/run.log` for any `[assemble] REFUSED` lines —
  those mean a shard marked `partial=true` was in the checkpoint dir
  (shouldn't happen unless you reused a smoke-test dir).
- Most common pipeline cause: numpy ABI mismatch with CuPy. Redo
  `INSTALL.md §3` inside a clean venv.

---

## Phase C — 6-tuple production (~1-2 days, dual-GPU)

Full-patch (R² ≤ 25.9, 12 001 sites, 14 classes) 6-tuple orbit sum.
All 240 a₁ shards; round-robin across both GPUs; per-shard checkpoints
mean you can kill and restart at any time without losing progress.

```bash
mkdir -p runs/prod_k6

nohup python3 scripts/stage2_production_runner.py \
    --k 6 \
    --max-x2 25.9 \
    --n-gpus 2 \
    --checkpoint-dir runs/prod_k6 \
    --out runs/prod_k6/result.json \
    > runs/prod_k6/runner.log 2>&1 &

echo $! > runs/prod_k6/runner.pid
echo "runner PID: $(cat runs/prod_k6/runner.pid)"
```

The runner writes two sibling files beside `--out` when it finishes:
`runs/prod_k6/result.json` and `runs/prod_k6/result.VERDICT.md`.

**On Kepler (K20 only)**, add `--gpu-mem-budget-mb 1024` to that
command so the window-check tensor fits K20's 5 GB VRAM.

### Monitoring without disturbing the run

```bash
# per-GPU progress (which shards each GPU is on, elapsed seconds)
tail -f runs/prod_k6/gpu_0.log runs/prod_k6/gpu_1.log

# shards completed vs total (expect 240 when done)
ls runs/prod_k6/shard_*/done.marker 2>/dev/null | wc -l
ls -d runs/prod_k6/shard_*/ 2>/dev/null | wc -l

# runner-level status / final assemble output
tail -f runs/prod_k6/runner.log
```

### Resuming after an interruption

Reboot, OOM kill, `kill -9` — any reason. Just re-run the SAME
`nohup ... &` command above. Shards with `done.marker` are skipped;
the shard that was in flight resumes from its last batch checkpoint.
You'll see `[shard aN=XXX] resuming: N batches done, M orbits so far`
in that shard's gpu_N.log.

**What success looks like.** `runs/prod_k6/result.VERDICT.md` starts
with `# Stage 2 production run — PRODUCTION_IDENTITY_VERIFIED` and
shows "worst rel err" ≤ 1e-14 across the classes present in the patch.
(Boundary classes near max_x2=25.9 may have finite-patch deficits
> 1e-14; `result.json` reports per-class errors so interior vs
boundary is explicit.)

---

## Phase D — 8-tuple production (~3.5-7 days, dual-GPU)

Same geometry as Phase C, now with 8-tuples. Enumeration scales as
roughly 240× the 6-tuple cost (one extra outer loop over a₆). Per-class
window-check memory is also larger (7 cumulative positions vs. 5),
but still fits P40 default budget.

```bash
mkdir -p runs/prod_k8

nohup python3 scripts/stage2_production_runner.py \
    --k 8 \
    --max-x2 25.9 \
    --n-gpus 2 \
    --checkpoint-dir runs/prod_k8 \
    --out runs/prod_k8/result.json \
    > runs/prod_k8/runner.log 2>&1 &

echo $! > runs/prod_k8/runner.pid
echo "runner PID: $(cat runs/prod_k8/runner.pid)"
```

Same monitoring and resume commands as Phase C (replace `prod_k6`
with `prod_k8`).

**What success looks like.** `runs/prod_k8/result.VERDICT.md` starts
with `# Stage 2 production run — PRODUCTION_IDENTITY_VERIFIED` and
shows "worst rel err" ≤ 1e-14 on interior classes.

---

## Phase E — Collect results (deliverables)

When BOTH Phase C and Phase D report `_IDENTITY_VERIFIED`, bundle what
you bring back online:

```bash
mkdir -p runs/_RESULTS

# Verdicts — the headline files, one per phase
cp runs/calib_k6/result.VERDICT.md   runs/_RESULTS/VERDICT_k6_calib.md
cp runs/prod_k6/result.VERDICT.md    runs/_RESULTS/VERDICT_k6_prod.md
cp runs/prod_k8/result.VERDICT.md    runs/_RESULTS/VERDICT_k8_prod.md

# Full JSON results with per-class rel errors
cp runs/calib_k6/result.json  runs/_RESULTS/result_k6_calib.json
cp runs/prod_k6/result.json   runs/_RESULTS/result_k6_prod.json
cp runs/prod_k8/result.json   runs/_RESULTS/result_k8_prod.json

# Full runner logs — for debugging if any phase was near the edge
cp runs/calib_k6/run.log      runs/_RESULTS/
cp runs/prod_k6/runner.log    runs/_RESULTS/
cp runs/prod_k8/runner.log    runs/_RESULTS/

# Per-GPU detailed logs from production
cp runs/prod_k6/gpu_0.log runs/prod_k6/gpu_1.log runs/_RESULTS/prod_k6_gpu_logs/ 2>/dev/null || \
    (mkdir -p runs/_RESULTS/prod_k6_gpu_logs && cp runs/prod_k6/gpu_*.log runs/_RESULTS/prod_k6_gpu_logs/)
cp runs/prod_k8/gpu_0.log runs/prod_k8/gpu_1.log runs/_RESULTS/prod_k8_gpu_logs/ 2>/dev/null || \
    (mkdir -p runs/_RESULTS/prod_k8_gpu_logs && cp runs/prod_k8/gpu_*.log runs/_RESULTS/prod_k8_gpu_logs/)

# Assembled per-class m_k arrays — the actual numeric payload
cp runs/prod_k6/assembly.json  runs/_RESULTS/mk6_assembled.json
cp runs/prod_k8/assembly.json  runs/_RESULTS/mk8_assembled.json

# Final tarball — this is what you bring back
tar czf stage2_results.tar.gz -C runs _RESULTS
sha256sum stage2_results.tar.gz
```

### What each result file carries

| File | What's in it | Why it matters |
|---|---|---|
| `VERDICT_k6_calib.md` | pass/fail + per-class rel err at R²≤9 | Proof the pipeline matches stored m_6 to 1e-14 on interior classes |
| `VERDICT_k6_prod.md` | pass/fail + per-class rel err at R²≤25.9, k=6 | The 6-tuple identity result (headline) |
| `VERDICT_k8_prod.md` | pass/fail + per-class rel err at R²≤25.9, k=8 | The 8-tuple identity result (headline) |
| `mk6_assembled.json` | per-class numeric m_6 values | Raw numbers, for any re-analysis |
| `mk8_assembled.json` | per-class numeric m_8 values | Raw numbers, for any re-analysis |
| `runner.log`, `gpu_*.log` | full job log, per-GPU timing | For debugging if any class fails or you want to publish wall-clock figures |

**Headline for the writeup:** "The 2I×2I orbit sum for m_6 and m_8 at
R² ≤ 25.9 on the E8→H₄⊕H₄' model set matches the stored Loewner-form
invariants to relative error ≤ 1e-14 on all interior classes."

Boundary classes (|x|² near 25.9) will show finite-patch deficits
larger than 1e-14; the VERDICT files break out per-class errors so
boundary vs interior is explicit.

---

## Quick reference — the full sequence in one place

```bash
cd /path/to/stage2-offline && source ~/stage2-venv/bin/activate

# A. Smoke test (~2 min, mandatory)
bash tests/smoke_test.sh

# B. Calibration (~30 min, mandatory - do not launch C/D if this fails)
mkdir -p runs/calib_k6
python3 scripts/stage2_calibration_run.py --k 6 --max-x2 9 \
    --checkpoint-dir runs/calib_k6 --dual-gpu \
    --out runs/calib_k6/result.json 2>&1 | tee runs/calib_k6/run.log

# C. 6-tuple production (~1-2 days)
mkdir -p runs/prod_k6
nohup python3 scripts/stage2_production_runner.py --k 6 --max-x2 25.9 \
    --n-gpus 2 --checkpoint-dir runs/prod_k6 \
    --out runs/prod_k6/result.json > runs/prod_k6/runner.log 2>&1 &
echo $! > runs/prod_k6/runner.pid

# D. 8-tuple production (~3.5-7 days) — WAIT for C to finish before
#    launching D, since both use both GPUs.
mkdir -p runs/prod_k8
nohup python3 scripts/stage2_production_runner.py --k 8 --max-x2 25.9 \
    --n-gpus 2 --checkpoint-dir runs/prod_k8 \
    --out runs/prod_k8/result.json > runs/prod_k8/runner.log 2>&1 &
echo $! > runs/prod_k8/runner.pid

# E. Collect results when both C and D are done
# (see Phase E above)
```

## Known gotchas when offline

- **Clock drift.** If the box has no NTP, Python timestamps in the
  per-shard JSONL will be off. The scheduler uses time deltas (not
  wall time) for resumability, so this does not hurt correctness; only
  your "ETA" readings look odd.
- **OOM on a very long shard.** If a shard crashes with OOM,
  `shard_NNN/state.json` has `last_batch`. Re-run the production
  command; that shard resumes from the last completed batch.
- **GPU hang.** If `nvidia-smi` reports Xid errors or
  `volatile_gpu_util` of 100 % for > 30 min with no new log lines,
  `sudo nvidia-smi --gpu-reset -i N` (N = hung GPU id), then re-run.
  Resumability picks up.
- **Thermal throttling on a hot day.** P40s run hot (250 W each);
  if `nvidia-smi` shows core temp > 85 °C, throughput drops ~20 %.
  Not wrong, just slower.
- **Partial shard marker.** If you ran the smoke test into the same
  checkpoint directory (don't do this), the assemble step will
  REFUSE partial shards with an explicit log line and the P2 gate
  will fail. Delete `runs/prod_k6/shard_NNN/` for any partial shard
  before relaunching.
