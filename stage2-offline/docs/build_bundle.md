# Rebuilding the offline bundle

If the committed source tree needs to be re-packaged for USB (e.g. a
future revision ships new scripts), here's the recipe to recreate
`wheels/` + `SHA256SUMS.txt` + `stage2-offline.tar.gz`.

Requires: internet access.

```bash
cd stage2-offline

# 1. Download the Python wheels (both 3.8 and 3.10 variants)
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

If Python 3.11 or 3.12 become available, re-run the recipe with those
version tags to add their wheels.

## Why no `pip download` of the whole dependency tree

`--no-deps` is intentional: the shipped set is the minimum needed for
Stage 2 — numpy, scipy, cupy-cuda11x, fastrlock. We don't pull `psutil`,
`pyarrow`, or other transitives because none of the Stage 2 scripts
import them, and every extra wheel is one more thing that can ABI-break
across Python versions.
