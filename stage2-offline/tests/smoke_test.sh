#!/usr/bin/env bash
#
# stage2-offline smoke test.
#
# Validates the shipped scripts end-to-end on a trivially small patch
# (max_x2 = 8, ~241 sites, 3 classes) so you can catch a broken Python
# environment or missing CUDA before launching a multi-day production run.
#
# Takes ~1-2 minutes on CPU, <30 s on GPU.
#
# Exits 0 and prints "SMOKE_TEST_OK" iff every gate passes.

set -u
export PYTHONDONTWRITEBYTECODE=1
STAGE2_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$STAGE2_ROOT"

TMPDIR=${TMPDIR:-/tmp}
SMOKE_WORK=$(mktemp -d "${TMPDIR}/stage2-smoke-XXXXXX")
trap "rm -rf '$SMOKE_WORK'" EXIT

echo "[smoke] stage2-offline smoke test"
echo "[smoke] STAGE2_ROOT = $STAGE2_ROOT"
echo "[smoke] SMOKE_WORK  = $SMOKE_WORK"
echo

# ---------------------------------------------------------------------------
# 0a. Bootstrap script is present and syntactically valid
# ---------------------------------------------------------------------------
echo "[smoke] 0a. bootstrap_python.sh"
if [ ! -x scripts/bootstrap_python.sh ]; then
    echo "[smoke] FAIL: scripts/bootstrap_python.sh missing or not executable"
    exit 1
fi
bash -n scripts/bootstrap_python.sh \
    || { echo "[smoke] FAIL: bootstrap_python.sh syntax error"; exit 1; }
# At least one Python standalone tarball is present
PY_STANDALONE_COUNT=$(ls python-standalone/cpython-*-x86_64-linux.tar.gz 2>/dev/null | wc -l)
if [ "$PY_STANDALONE_COUNT" -lt 1 ]; then
    echo "[smoke] FAIL: no cpython-*-x86_64-linux.tar.gz under python-standalone/"
    exit 1
fi
echo "[smoke] bootstrap present, $PY_STANDALONE_COUNT standalone Python tarball(s) shipped ... PASS"
echo

# ---------------------------------------------------------------------------
# 0b. Python dependencies in the current interpreter
# ---------------------------------------------------------------------------
echo "[smoke] 0b. Python dependency check (current interpreter)"
python3 -c "import numpy, scipy; print('numpy', numpy.__version__, 'scipy', scipy.__version__)" \
    || { echo "[smoke] FAIL: numpy/scipy not importable"; exit 1; }
python3 -c "import cupy; print('cupy', cupy.__version__, 'cuda', cupy.cuda.runtime.runtimeGetVersion()); print('n_gpus =', cupy.cuda.runtime.getDeviceCount())" \
    && HAVE_CUPY=1 || HAVE_CUPY=0
if [ "$HAVE_CUPY" = "0" ]; then
    echo "[smoke] WARN: CuPy not available; gates that require GPU will SKIP"
fi
echo

# ---------------------------------------------------------------------------
# 1. Item 1 — canonical-form orbit reducer
# ---------------------------------------------------------------------------
echo "[smoke] 1. canonical-form orbit reducer (G2, G3, G4, G6)"
python3 scripts/stage2_canonical_form_orbit_reducer.py \
    --gates G2,G3,G4,G6 \
    --perms-cache "$SMOKE_WORK/perms.npy" \
    --out "$SMOKE_WORK/gates_reducer.json" \
    2>&1 | tail -5
STATUS=$(python3 -c "import json; print(json.load(open('$SMOKE_WORK/gates_reducer.json'))['status'])")
if [ "$STATUS" != "CANONICAL_FORM_VALIDATED" ]; then
    echo "[smoke] FAIL: reducer status = $STATUS"; exit 1
fi
echo "[smoke] gate reducer ... PASS"
echo

# ---------------------------------------------------------------------------
# 2. Item 2 — window check
# ---------------------------------------------------------------------------
echo "[smoke] 2. window check (G1, G2, G3)"
python3 scripts/stage2_cupy_window_check.py \
    --max-x2 8 \
    --n-tuples 10 \
    --out "$SMOKE_WORK/gates_window.json" \
    2>&1 | tail -5
STATUS=$(python3 -c "import json; print(json.load(open('$SMOKE_WORK/gates_window.json'))['status'])")
if [ "$STATUS" != "WINDOW_CHECK_VALIDATED" ]; then
    echo "[smoke] FAIL: window status = $STATUS"; exit 1
fi
echo "[smoke] gate window ... PASS"
echo

# ---------------------------------------------------------------------------
# 2b. Shard-ownership correctness (every orbit processed by exactly 1 shard)
# ---------------------------------------------------------------------------
echo "[smoke] 2b. shard-ownership rule"
python3 tests/verify_shard_ownership.py > "$SMOKE_WORK/shard_ownership.log" 2>&1
tail -5 "$SMOKE_WORK/shard_ownership.log"
if ! grep -q "SHARD_OWNERSHIP_OK" "$SMOKE_WORK/shard_ownership.log"; then
    echo "[smoke] FAIL: shard ownership rule violated; m_k would be over-counted."
    exit 1
fi
echo "[smoke] shard ownership ... PASS"
echo

# ---------------------------------------------------------------------------
# 3. Item 3 — orbit shard scheduler (one shard, tiny patch)
# ---------------------------------------------------------------------------
echo "[smoke] 3. orbit shard scheduler (1 shard, max_x2=8, max-batches=2)"
timeout 240 python3 scripts/stage2_orbit_shard_scheduler.py \
    --k 6 \
    --max-x2 8 \
    --checkpoint-dir "$SMOKE_WORK/sched" \
    --shard-list 0 \
    --batch-size 512 \
    --max-batches 2 \
    2>&1 | tail -4 || {
        echo "[smoke] FAIL: shard scheduler timed out or errored"; exit 1;
    }
if [ ! -f "$SMOKE_WORK/sched/shard_000/done.marker" ]; then
    echo "[smoke] FAIL: shard_000/done.marker not written"; exit 1
fi
if [ ! -f "$SMOKE_WORK/sched/shard_000/state.json" ]; then
    echo "[smoke] FAIL: shard_000/state.json not written"; exit 1
fi
if [ ! -f "$SMOKE_WORK/sched/shard_000/mk_accum.jsonl" ]; then
    echo "[smoke] FAIL: shard_000/mk_accum.jsonl not written"; exit 1
fi
echo "[smoke] gate scheduler ... PASS"
echo

# ---------------------------------------------------------------------------
# 4. CuPy G4 gate — already exercised by step 2 if CuPy is installed.
#    Here we just report what the gate said.
# ---------------------------------------------------------------------------
G4=$(python3 -c "
import json
r = json.load(open('$SMOKE_WORK/gates_window.json'))
g = r['results'].get('G4', {})
if g.get('skipped'): print('SKIP (' + g.get('reason', '?') + ')')
elif g.get('pass_') is True: print('PASS')
elif g.get('pass_') is False: print('FAIL')
else: print('UNKNOWN')
" 2>/dev/null || echo UNKNOWN)
echo "[smoke] 4. CuPy G4 (xp-agnostic) ... $G4"
if [ "$HAVE_CUPY" = "1" ] && [ "$G4" != "PASS" ]; then
    echo "[smoke] FAIL: CuPy is present but G4 did not PASS (got $G4)"
    exit 1
fi
echo

echo "[smoke] ALL GATES PASSED (status = SMOKE_TEST_OK)"
