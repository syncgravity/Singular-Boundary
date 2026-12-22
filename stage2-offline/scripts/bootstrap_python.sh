#!/usr/bin/env bash
#
# bootstrap_python.sh — offline Python interpreter + venv bootstrap
#
# Decides which Python to use and creates the stage2 virtualenv, all offline.
#
# Priority:
#   1. System Python at /usr/bin/python3.10, else /usr/bin/python3.8
#   2. Shipped standalone: python-standalone/cpython-3.10.18-x86_64-linux.tar.gz
#   3. Shipped standalone: python-standalone/cpython-3.8.19-x86_64-linux.tar.gz
#
# Writes the virtualenv to the path in $1 (default: ~/stage2-venv).
# Installs numpy, scipy, cupy-cuda11x, fastrlock from ./wheels/ (or
# $2=./wheels/legacy for Kepler).
#
# Exits 0 and prints "BOOTSTRAP_OK <python_bin> <venv>".

set -u
STAGE2_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$STAGE2_ROOT"

VENV_PATH="${1:-$HOME/stage2-venv}"
WHEELS_DIR="${2:-$STAGE2_ROOT/wheels}"

echo "[bootstrap] STAGE2_ROOT = $STAGE2_ROOT"
echo "[bootstrap] venv path   = $VENV_PATH"
echo "[bootstrap] wheels dir  = $WHEELS_DIR"
echo

# ---------------------------------------------------------------------------
# 1. Pick a Python — system first, shipped standalone second.
# ---------------------------------------------------------------------------
PYTHON_BIN=""
PYTHON_SOURCE=""

for candidate in /usr/bin/python3.10 /usr/local/bin/python3.10 \
                 /usr/bin/python3.8  /usr/local/bin/python3.8; do
    if [ -x "$candidate" ]; then
        PYTHON_BIN="$candidate"
        PYTHON_SOURCE="system"
        echo "[bootstrap] found system Python at $PYTHON_BIN"
        break
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo "[bootstrap] no system Python 3.8 or 3.10 found; falling back to shipped standalone"
    STANDALONE_DIR="$STAGE2_ROOT/python-standalone"
    INSTALL_ROOT="$HOME/stage2-python-standalone"
    mkdir -p "$INSTALL_ROOT"
    # Prefer 3.10 (newer, matches main stack)
    for tarball in cpython-3.10.18-x86_64-linux.tar.gz \
                   cpython-3.8.19-x86_64-linux.tar.gz; do
        if [ -f "$STANDALONE_DIR/$tarball" ]; then
            echo "[bootstrap] extracting $tarball to $INSTALL_ROOT/"
            # The tarball contains a single top-level "python/" folder;
            # rename it to its version-tagged directory so both can coexist.
            dir_name="${tarball%.tar.gz}"
            rm -rf "$INSTALL_ROOT/$dir_name"
            tar xzf "$STANDALONE_DIR/$tarball" -C "$INSTALL_ROOT"
            mv "$INSTALL_ROOT/python" "$INSTALL_ROOT/$dir_name"
            PYTHON_BIN="$INSTALL_ROOT/$dir_name/bin/python3"
            PYTHON_SOURCE="standalone ($tarball)"
            echo "[bootstrap] standalone Python ready at $PYTHON_BIN"
            break
        fi
    done
fi

if [ -z "$PYTHON_BIN" ]; then
    echo "[bootstrap] FAIL: no Python 3.8/3.10 anywhere (system or shipped)" >&2
    exit 1
fi

"$PYTHON_BIN" --version
echo "[bootstrap] source = $PYTHON_SOURCE"
echo

# ---------------------------------------------------------------------------
# 2. Create virtualenv
# ---------------------------------------------------------------------------
if [ -d "$VENV_PATH" ] && [ -x "$VENV_PATH/bin/python3" ]; then
    echo "[bootstrap] venv $VENV_PATH already exists; reusing"
else
    echo "[bootstrap] creating venv at $VENV_PATH"
    "$PYTHON_BIN" -m venv "$VENV_PATH"
fi

# shellcheck disable=SC1090
. "$VENV_PATH/bin/activate"

# ---------------------------------------------------------------------------
# 3. Offline pip install from the right wheels directory
# ---------------------------------------------------------------------------
if [ ! -d "$WHEELS_DIR" ]; then
    echo "[bootstrap] FAIL: wheels dir $WHEELS_DIR not found" >&2
    exit 1
fi

# Legacy stack = cupy-cuda114; modern stack = cupy-cuda11x
if ls "$WHEELS_DIR"/cupy_cuda114-* >/dev/null 2>&1; then
    CUPY_PKG="cupy-cuda114"
else
    CUPY_PKG="cupy-cuda11x"
fi
echo "[bootstrap] installing $CUPY_PKG + numpy + scipy + fastrlock from $WHEELS_DIR"

pip install --no-index --find-links="$WHEELS_DIR" --quiet \
    numpy scipy "$CUPY_PKG" fastrlock \
    || { echo "[bootstrap] FAIL: pip install failed"; exit 1; }

# ---------------------------------------------------------------------------
# 4. Report
# ---------------------------------------------------------------------------
pip list 2>/dev/null | grep -iE "^(numpy|scipy|cupy|fastrlock) " | awk '{printf "  %s\n",$0}'
echo
echo "BOOTSTRAP_OK $PYTHON_BIN $VENV_PATH"
