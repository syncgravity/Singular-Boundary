# stage2-offline — Legacy install for Kepler cards (K20 / K40)

This file is the fallback install path if the only GPUs available are
Tesla **K20**, **K20X**, or **K40** (NVIDIA Kepler, compute capability
sm_35/sm_37). Do **not** use it for P40 or V100 — those cards get the
modern stack in `INSTALL.md`.

## 0. Unpack the Kepler wheels onto the USB

The Kepler wheels ship as a separate tarball (`stage2-offline-kepler-wheels.tar.gz`,
~259 MB) to keep the base bundle under the 500 MB delivery limit.  On
the internet-connected machine where you prepared the USB, verify its
checksum and unpack it ON TOP of the base `stage2-offline/` folder so
`wheels/legacy/` lands inside the bundle:

```bash
cd /path/to/USB/stage2-offline/wheels/
# Replace with the checksum reported alongside the tarball delivery
sha256sum /path/to/stage2-offline-kepler-wheels.tar.gz

tar xzf /path/to/stage2-offline-kepler-wheels.tar.gz
# -> creates ./legacy/ with 8 wheels + its own SHA256SUMS.txt

cd legacy
sha256sum -c SHA256SUMS.txt       # all 8 entries must say "OK"
```

Then re-plug the USB into the server and continue below.

## Why Kepler needs a different stack

- NVIDIA dropped Kepler data-center support after driver branch **470**.
  Driver 535 (used by the P40/V100 path) will not detect a K20 or K40.
- CUDA toolkit **11.4** is the latest version with first-class Kepler
  support. CUDA 11.5+ deprecates sm_35 at compile time; CUDA 12 removed
  it entirely.
- CuPy dropped Kepler in **v13.0** (May 2024). The last CuPy with K20/K40
  support is the **cupy-cuda114 10.6.0** wheel, which bundles the CUDA
  11.4 runtime that matches driver 470.

If you later add a Pascal or Volta card to the same box, uninstall this
stack first and follow `INSTALL.md` — driver 470 does not support P40
or V100 either.

## Expected performance

Kepler is ~3-10× slower than Pascal for this workload. Rough guidance:

| Card | FP32 TFLOPs | VRAM | 8-tuple ETA on 2 cards |
|---|---|---|---|
| Tesla K20 | 3.5 | 5 GB | 20-30 days (**exceeds 12-d budget**) |
| Tesla K40 | 4.3 | 12 GB | 15-25 days (**exceeds 12-d budget**) |
| Tesla P40 (for reference) | 12.0 | 24 GB | 3.5-7 days |
| Tesla V100 (for reference) | 14.0 | 16-32 GB | 3-6 days |

K20's 5 GB VRAM is tight. Reduce the GPU memory budget to 1 GB on the
scheduler and production-runner commands if you see OOM:

```bash
# stage2_orbit_shard_scheduler.py command line, add:
--gpu-mem-budget-mb 1024

# or via stage2_production_runner.py / stage2_calibration_run.py, same flag
```

K40's 12 GB fits the default 4 GB budget comfortably.

The 6-tuple run (~1-2 days on P40) scales the same way; K20/K40 will
need 5-15 days. The 8-tuple run is the one that may not finish in the
offline window.

**If possible, borrow or source a Pascal/Volta card instead.** The
Kepler path is here for last-resort continuity, not production speed.

---

## 1. NVIDIA driver 470.256.02 LTS (download before unplugging)

```
URL:     https://download.nvidia.com/XFree86/Linux-x86_64/470.256.02/NVIDIA-Linux-x86_64-470.256.02.run
SHA256:  d6451862deb695bb0447f3b7cd6268f73e81168c10e2c10597ff3fa01349b1de
Size:    ~286 MB
```

Verify after copying off the USB:

```bash
sha256sum NVIDIA-Linux-x86_64-470.256.02.run
# must match the SHA256 above
```

Install (on the target server, no internet needed):

```bash
sudo systemctl stop display-manager            # if a GUI is running
sudo chmod +x NVIDIA-Linux-x86_64-470.256.02.run
sudo ./NVIDIA-Linux-x86_64-470.256.02.run --silent --dkms
sudo reboot
```

After reboot, confirm the Kepler cards are visible:

```bash
nvidia-smi
# Expect: Driver Version: 470.256.02, your K20/K40 row(s) listed
```

If `nvidia-smi` reports "No devices were found", check for a BIOS
option called "Above 4G Decoding" / "4G Decoding" — some older servers
hide Kepler cards behind this setting.

## 2. CUDA Toolkit 11.4.4 (download before unplugging)

```
URL:     https://developer.download.nvidia.com/compute/cuda/11.4.4/local_installers/cuda_11.4.4_470.82.01_linux.run
MD5:     21e66ea7ea4f0e39f752a7f6269614ab
Size:    ~4.1 GB
```

Verify:

```bash
md5sum cuda_11.4.4_470.82.01_linux.run
# must match the MD5 above
```

Install the toolkit ONLY — the runfile bundles driver 470.82.01 which
is older than the 470.256.02 LTS you installed in step 1:

```bash
sudo sh cuda_11.4.4_470.82.01_linux.run --silent --toolkit --override
```

Append to `/etc/profile.d/cuda.sh` (create it if missing):

```sh
export CUDA_HOME=/usr/local/cuda-11.4
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
```

Source it, then:

```bash
nvcc --version      # should print "Cuda compilation tools, release 11.4"
```

## 3. Python environment + legacy wheels (all offline)

The bootstrap helper handles both the modern and legacy stacks — pass
the legacy wheels directory as its second argument:

```bash
cd /path/to/stage2-offline
bash scripts/bootstrap_python.sh "$HOME/stage2-venv-kepler" ./wheels/legacy
# Picks system Python 3.8/3.10 if present, else uses the shipped
# standalone CPython in python-standalone/. Installs numpy 1.23.5,
# scipy 1.9.3, cupy-cuda114 10.6.0, and fastrlock from wheels/legacy/.
```

Or do it manually:

```bash
python3 --version              # must be 3.8 or 3.10

python3 -m venv ~/stage2-venv-kepler
source ~/stage2-venv-kepler/bin/activate

# Install from wheels/legacy/ -- NOT wheels/ -- no internet, no index
pip install --no-index --find-links=./wheels/legacy \
    numpy scipy cupy-cuda114 fastrlock
```

Note the wheel package name is `cupy-cuda114` (per-CUDA-version naming
from the CuPy 10.x era), **not** `cupy-cuda11x`.

Confirm CuPy sees the Kepler card(s):

```bash
python3 -c "import cupy; cupy.show_config(); print('n_gpus =', cupy.cuda.runtime.getDeviceCount())"
# Expect: CUDA Runtime Version: 11040, your K20/K40 count
```

If CuPy complains `cudaErrorInvalidDevice` on first use, run:

```bash
python3 -c "import cupy; a = cupy.zeros(100); print(a.sum())"
# This triggers JIT compilation of the Kepler PTX kernels; it may take
# ~1-2 min on first run and is cached under ~/.cupy/kernel_cache/.
```

## 4. Verify + smoke test (offline)

```bash
bash tests/smoke_test.sh
```

The smoke test runs the same gates for the Kepler stack as for the
P40/V100 stack. On K20/K40 expect ~2-3× longer than on Pascal, so
~1-2 minutes total.

If the smoke test passes, proceed to `RUNBOOK.md` — but reread the
expected-performance table above and plan accordingly. The 8-tuple
production run on Kepler is likely to overrun the 12-day budget;
consider running only the 6-tuple production and saving 8-tuple for
when faster hardware is available.

---

## Troubleshooting (all offline)

### `pip install` fails with "No matching distribution for cupy-cuda114"

Your Python is probably 3.9, 3.11, 3.12, or 3.13. `wheels/legacy/`
only carries 3.8 and 3.10 builds. Install Python 3.10 through your
distro, then redo step 3 inside that interpreter.

### `nvidia-smi` shows the card but CuPy says "no CUDA-capable device"

Driver 470's DKMS module might not have loaded. Check:

```bash
lsmod | grep nvidia
dmesg | grep -i nvidia | tail
```

If the module failed to load, your kernel is likely too new (driver
470 was last validated against Linux 5.15.x). Use an Ubuntu 20.04 or
RHEL 8.6 kernel.

### CUDA 11.4 complains about GCC version at `nvcc` time

CUDA 11.4 was validated against GCC ≤ 10. On Ubuntu 22.04 with GCC 11:

```bash
sudo apt install gcc-9 g++-9       # needs offline .deb from USB
sudo update-alternatives --install /usr/bin/gcc gcc /usr/bin/gcc-9 60
```

Only matters if you compile your own CUDA sources. The shipped
Python scripts don't invoke `nvcc`.
