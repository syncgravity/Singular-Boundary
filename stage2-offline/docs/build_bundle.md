# Rebuilding the offline bundle

If the committed source tree needs to be re-packaged for USB (e.g. a
future revision ships new scripts), here's the recipe to recreate
`wheels/`, `wheels/legacy/`, `python-standalone/`, `SHA256SUMS.txt`,
and `stage2-offline.tar.gz`.

Requires: internet access.

```bash
cd stage2-offline

# 0. Standalone CPython builds (so bootstrap_python.sh works even when
#    the target server has no system Python).  ~67 MB total.
mkdir -p python-standalone
rm -f python-standalone/*.tar.gz

# Python 3.10.18 from release 20250918 (last python-build-standalone
# release that still ships a 3.10 artifact)
curl -L -o python-standalone/cpython-3.10.18-x86_64-linux.tar.gz \
    "https://github.com/astral-sh/python-build-standalone/releases/download/20250918/cpython-3.10.18%2B20250918-x86_64-unknown-linux-gnu-install_only.tar.gz"
# SHA256: a6b9950cee5467d3a0a35473b3e848377912616668968627ba2254e5da4a1d1e

# Python 3.8.19 from release 20240415 (last release with any 3.8 artifact)
curl -L -o python-standalone/cpython-3.8.19-x86_64-linux.tar.gz \
    "https://github.com/astral-sh/python-build-standalone/releases/download/20240415/cpython-3.8.19%2B20240415-x86_64-unknown-linux-gnu-install_only.tar.gz"
# SHA256: b33feb5ce0d7f9c4aca8621a9d231dfd9d2f6e26eccb56b63f07041ff573d5a5

sha256sum python-standalone/*.tar.gz

# 1. Modern stack (P40 / V100) — driver 535 + CUDA 11.8 + CuPy 13.x
mkdir -p wheels
rm -f wheels/*.whl

# Python 3.10 (Ubuntu 22.04)
pip download --dest wheels \
    --python-version 3.10 --platform manylinux2014_x86_64 \
    --only-binary=:all: --no-deps \
    "numpy==1.26.4" "scipy==1.13.1" cupy-cuda11x fastrlock

# Python 3.8 (Ubuntu 20.04) fallback
pip download --dest wheels \
    --python-version 3.8 --platform manylinux2014_x86_64 \
    --only-binary=:all: --no-deps \
    "numpy==1.24.4" "scipy==1.10.1" cupy-cuda11x fastrlock

# 1b. Legacy stack (K20 / K40) — driver 470 + CUDA 11.4 + CuPy 10.x
mkdir -p wheels/legacy
rm -f wheels/legacy/*.whl

for pyver in 3.8 3.10; do
    pip download --dest wheels/legacy \
        --python-version $pyver --platform manylinux1_x86_64 \
        --only-binary=:all: --no-deps \
        "cupy-cuda114==10.6.0"
    pip download --dest wheels/legacy \
        --python-version $pyver --platform manylinux2014_x86_64 \
        --only-binary=:all: --no-deps \
        "numpy==1.23.5" "scipy==1.9.3" fastrlock
done

# 2. Build SHA256SUMS.txt for USB integrity verification
find . -type f ! -name 'SHA256SUMS.txt' -exec sha256sum {} + \
    | sort -k2 > SHA256SUMS.txt

# 3. Tarball for USB transfer
cd ..
tar czf stage2-offline.tar.gz stage2-offline/
sha256sum stage2-offline.tar.gz

# 4. Unpack on the target machine
#    (after driver + CUDA install per INSTALL.md §1,§2)
tar xzf stage2-offline.tar.gz
cd stage2-offline
sha256sum -c SHA256SUMS.txt       # all files must say "OK"
bash tests/smoke_test.sh
```

## Why these specific wheel versions

**Modern stack (`wheels/`, for P40 / V100):**

- `numpy==1.26.4` + `scipy==1.13.1` for Python 3.10: the last numpy 1.x
  release, chosen for ABI stability with CuPy 13.x. CuPy 13.x technically
  supports numpy 2.x, but the 1.26 pin has bitten fewer edge cases in
  practice.
- `numpy==1.24.4` + `scipy==1.10.1` for Python 3.8: the last versions
  built against the cp38 ABI; CuPy 12.3 is the last CuPy branch to
  publish cp38 manylinux2014 wheels.
- `cupy-cuda11x` picks 13.6.0 (cp310) or 12.3.0 (cp38) based on the
  interpreter at install time. Both are compiled against CUDA 11.x,
  matching the 11.8 toolkit from `INSTALL.md §2`.
- `fastrlock` is CuPy's only pure-C dependency; pip auto-resolves the
  right manylinux tag.

**Legacy stack (`wheels/legacy/`, for K20 / K40):**

- `cupy-cuda114==10.6.0`: the last CuPy minor version to fully support
  Kepler sm_35, and the pre-unified per-CUDA-version wheel built against
  the CUDA 11.4 runtime that driver 470 ships.  CuPy 13.x dropped
  Kepler; CuPy 11.x / 12.x could technically work but were built against
  CUDA 11.6+ runtimes and so need driver 520+ — not available for
  Kepler.
- `numpy==1.23.5` + `scipy==1.9.3`: the newest numpy/scipy versions
  inside CuPy 10.x's declared compatibility range (numpy ≥1.18,
  scipy ≥1.4) that still ship cp38 and cp310 wheels.

If Python 3.11 or 3.12 become available, re-run the recipe with those
version tags to add their wheels.

## Why no `pip download` of the whole dependency tree

`--no-deps` is intentional: the shipped set is the minimum needed for
Stage 2 — numpy, scipy, cupy-cuda11x, fastrlock. We don't pull `psutil`,
`pyarrow`, or other transitives because none of the Stage 2 scripts
import them, and every extra wheel is one more thing that can ABI-break
across Python versions.
