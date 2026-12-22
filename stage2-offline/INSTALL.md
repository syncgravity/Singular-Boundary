# stage2-offline — Install from USB, no internet

Target: a Linux box with NVIDIA Tesla **P40** or **V100** GPUs, x86_64.
Both cards share the exact same install stack — driver 535.288.01,
CUDA 11.8, and the wheels in `wheels/` — because V100 (Volta sm_70)
and P40 (Pascal sm_61) are both supported by driver 535 and CuPy 13.x.
A mixed P40 + V100 configuration works too; CuPy picks each card's
compute capability automatically.

For legacy **Kepler** cards (Tesla **K20** / **K40**), see
`INSTALL_LEGACY.md` — they need a separate stack
(driver 470, CUDA 11.4, CuPy 10) and the wheels in `wheels/legacy/`.

**Nothing in this procedure touches the network.** Everything required is either
in this folder (Python wheels, scripts, inputs) or on the two NVIDIA runfiles
you downloaded before unplugging — see the download URLs in §1.

Tested with Ubuntu 20.04 (Python 3.8) and Ubuntu 22.04 (Python 3.10).
If you run Ubuntu 24.04 or newer, pick Python 3.10 via `conda`/`pyenv`;
numpy 1.26 + CuPy 13.x does not ship manylinux wheels for Python 3.12+.

The install has four steps. Every one is offline once you reach the server.

- 1. NVIDIA driver 535.288.01       (~5 min, requires reboot)
- 2. CUDA Toolkit 11.8              (~10 min)
- 3. Python environment + wheels    (~2 min)
- 4. Verify + smoke test            (~30 s)

---

## 1. NVIDIA driver 535.288.01 (download before unplugging)

Download on an internet-connected machine, verify the SHA256, copy to the USB:

```
URL:     https://download.nvidia.com/XFree86/Linux-x86_64/535.288.01/NVIDIA-Linux-x86_64-535.288.01.run
SHA256:  f20c32fd6ecd1f705c6df2797c0c084253ecf7ff48f2c347f82a39619882ece1
Size:    ~327 MB
```

Verify after copying off the USB:

```bash
sha256sum NVIDIA-Linux-x86_64-535.288.01.run
# must match the SHA256 above
```

Install (on the target server, no internet needed):

```bash
sudo systemctl stop display-manager            # if a GUI is running
sudo chmod +x NVIDIA-Linux-x86_64-535.288.01.run
sudo ./NVIDIA-Linux-x86_64-535.288.01.run --silent --dkms
sudo reboot
```

After reboot, confirm both P40s are visible:

```bash
nvidia-smi
# Expect: Driver Version: 535.288.01, two Tesla P40 rows, each ~24 GB
```

Driver 535 is the current LTS branch; it supports every CUDA 11.x and 12.x
toolkit on Pascal (P40, sm_61) and newer. We pin to CUDA 11.8 below only
because the CuPy wheel we ship (`cupy-cuda11x`) is built against it.

## 2. CUDA Toolkit 11.8 (download before unplugging)

```
URL:     https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_520.61.05_linux.run
MD5:     d6cf26349e5a4104b8683e26b717fa22
Size:    ~4.3 GB
```

(NVIDIA publishes MD5, not SHA256, for CUDA runfiles.)

Verify after copying off the USB:

```bash
md5sum cuda_11.8.0_520.61.05_linux.run
# must match the MD5 above
```

Install the toolkit ONLY — the runfile also bundles driver 520.61.05, which we
do not install because driver 535 (step 1) is newer and supports the P40:

```bash
sudo sh cuda_11.8.0_520.61.05_linux.run --silent --toolkit --override
```

Append to `/etc/profile.d/cuda.sh` (create it if missing):

```sh
export CUDA_HOME=/usr/local/cuda-11.8
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
```

Then `source /etc/profile.d/cuda.sh` (or log out and back in). Verify:

```bash
nvcc --version      # should print "Cuda compilation tools, release 11.8"
```

## 3. Python environment + wheels (all offline, from this folder)

Everything in this step is on the USB — no `pip install` reaches the network.
You have two paths:

**3a. Automatic (recommended)** — one command handles everything:

```bash
cd /path/to/stage2-offline
bash scripts/bootstrap_python.sh
# Picks the system's /usr/bin/python3.10 or 3.8 if present; otherwise
# unpacks the shipped standalone CPython from python-standalone/ to
# ~/stage2-python-standalone/, creates ~/stage2-venv, and pip-installs
# numpy, scipy, cupy-cuda11x, fastrlock from ./wheels/.
# Prints "BOOTSTRAP_OK <python_bin> <venv>" on success.
```

The shipped standalone CPython (41 MB for 3.10, 26 MB for 3.8) is the
reason you can do this without a working system Python. It's a complete
self-contained Python distribution from the `python-build-standalone`
project — no system packages to install, no `apt`/`yum` network calls.

**3b. Manual** — if you want to use a specific Python yourself:

```bash
# Check Python version — must be 3.8 or 3.10
python3 --version

# Create a virtualenv
python3 -m venv ~/stage2-venv
source ~/stage2-venv/bin/activate

# Install from the local wheels/ directory — no internet, no index
pip install --no-index --find-links=./wheels numpy scipy cupy-cuda11x fastrlock
```

Either way, the wheels folder holds both Python 3.8 and 3.10 variants of
every dependency; `pip` auto-picks the right one for your interpreter.

Confirm CuPy sees both GPUs:

```bash
source ~/stage2-venv/bin/activate
python3 -c "import cupy; cupy.show_config(); print('n_gpus =', cupy.cuda.runtime.getDeviceCount())"
# Expect: cuDNN runtime OK, CUDA Runtime Version: 11080, n_gpus = 2
```

## 4. Verify + smoke test (offline)

From this folder:

```bash
bash tests/smoke_test.sh
```

Expect `[smoke] ALL GATES PASSED (status = SMOKE_TEST_OK)` in under 2 minutes.

If smoke_test passes, you are ready to run the calibration and production jobs
in `RUNBOOK.md`.

---

## Troubleshooting (all offline)

### Driver doesn't load after reboot (`nvidia-smi` shows "No devices found")

1. `dmesg | grep -i nvidia` — look for DKMS build failures. Fix the kernel
   headers (`sudo apt install linux-headers-$(uname -r)` — needs network, so
   pre-install on the USB `.deb` if you expect this) and reinstall the driver.
2. Secure Boot sometimes blocks the module signature. Disable Secure Boot in
   BIOS, or sign the module with your MOK.
3. If you see `NVRM: GPU 0000:XX:00: RmInitAdapter failed`, the GPU is seated
   wrong or has a power issue. Not a software problem.

### CUDA 11.8 `nvcc` works but CuPy complains about libcuda

Driver 535 ships `libcuda.so.535.288.01` under `/usr/lib/x86_64-linux-gnu/`;
CuPy finds it through the dynamic loader. If you see `cannot open
libcuda.so.1`, run `sudo ldconfig` and retry.

### `pip install` complains "no matching distribution found for cupy-cuda11x"

Your Python is probably 3.9, 3.11, 3.12, or 3.13. The wheels directory
only carries 3.8 and 3.10 builds (manylinux2014). Install Python 3.10
through your distro or `pyenv`, then redo step 3 inside that interpreter.
