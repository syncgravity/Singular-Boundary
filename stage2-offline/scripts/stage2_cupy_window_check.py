#!/usr/bin/env python3
"""CuPy-friendly window-check inner loop for 2I x 2I orbit-reduced 6/8-tuple
enumeration (dev item 2 of the vast.ai setup plan).

PURPOSE.  The dominant cost in stage2_sixtuple_enumerate.py's inner loop is
the per-tuple per-class window check:

    y   = sites[:, None, :] + s[None, :, :]      # (n_sites, cumul, 4)
    ok  = (y @ NW.T + bW).max(axis=-1) <= TOL
    cnt = ok.all(axis=1).sum()

run for each of ~255 classes, for every sum-zero 6-tuple (10^10) or 8-tuple
(10^12).  On a CPU this is the bottleneck.  On a GPU with batched broadcast
it fits into tens of thousands of ops per tuple with full parallelism
across sites, cumulative positions, window facets, and classes.

This script provides a drop-in `GPUWindowChecker` that uses `xp = cupy`
when CuPy is installed and GPU is available, else `xp = numpy`.  Same code
path, so the CPU fallback is a correctness oracle for the GPU path; the
GPU path's throughput advantage is validated separately on the target
Xeon + P40 hardware (not here — this box has no GPU).

PRE-REGISTERED GATES (set BEFORE first run; HALT on fail).
  G1 (identity on single tuple).  For 100 random sum-zero 6-tuples,
     `GPUWindowChecker.check_batch(s_list)[tuple_i, c]` equals the
     reference numpy `sig6_counts_per_class(tup, ...)[c]` for every
     tuple-class pair, EXACTLY (both are integer counts).
  G2 (batch=1 equals batch=N).  For the same 100 tuples, running them
     as a batch of 100 vs 100 batches of 1 gives identical results.
  G3 (cumul=5 vs cumul=7 shape).  The same check works for 6-tuples
     (5 cumulative positions) AND 8-tuples (7 cumulative positions)
     with no code path change.
  G4 (xp-agnostic).  If CuPy is available, running under xp=cupy vs
     xp=numpy gives identical per-class counts.  If CuPy is not
     available, this gate is skipped (reported as SKIP, not FAIL).

CLASSIFICATION.
  WINDOW_CHECK_VALIDATED  G1, G2, G3 pass; G4 PASS or SKIP.
  HALT_*                  any strict gate fails.

USAGE.
  python3 scripts/stage2_cupy_window_check.py --max-x2 20 --n-tuples 100
  python3 scripts/stage2_cupy_window_check.py --benchmark
"""
import argparse, importlib.util, json, os, sys, time
import numpy as np


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Input-file search: stage2-offline package layout vs main-repo scripts/ layout.
_INPUT_CANDS = [os.path.join(ROOT, "inputs", "e8_r2d_inputs.json"),
                os.path.join(HERE, "e8_r2d_inputs.json")]
INPUT_PATH = next((p for p in _INPUT_CANDS if os.path.exists(p)), _INPUT_CANDS[0])
_CLASSES_CANDS = [os.path.join(ROOT, "inputs", "PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl"),
                  os.path.join(HERE, "..", "local-run-packages", "stage2-6-8-tuple",
                               "inputs", "PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl")]
CLASSES_PATH = next((p for p in _CLASSES_CANDS if os.path.exists(p)), _CLASSES_CANDS[0])

# -----------------------------------------------------------------------------
# xp (numpy or cupy) abstraction
# -----------------------------------------------------------------------------

def get_xp(prefer_gpu=True):
    """Return (xp, backend_name).  cupy if available and GPU usable, else numpy."""
    if prefer_gpu:
        try:
            import cupy as cp
            # Probe for a usable device
            try:
                _ = cp.asarray([1.0])
                _ = _ + 1.0
                return cp, "cupy"
            except Exception:
                pass
        except ImportError:
            pass
    return np, "numpy"


# -----------------------------------------------------------------------------
# E8 model-set site enumeration (reused from stage2_sixtuple_enumerate.py)
# -----------------------------------------------------------------------------

def load_inputs():
    """Load the 240 E8 roots, 1200 window facets, gamma matrices."""
    z = json.load(open(INPUT_PATH))
    R8 = np.array(z["R8"])
    RA = R8[:, :4]
    RP = R8[:, 4:]
    eq = np.array(z["eq"])
    NW = eq[:, :4]
    bW = eq[:, 4]
    rin = float(z["rin"])
    return dict(R8=R8, RA=RA, RP=RP, NW=NW, bW=bW, rin=rin)


def bfs_sites(RA, NW, bW, max_x2, tol=1e-9):
    """BFS from origin under the window rule to |x|^2 <= max_x2.  Returns
    (n_sites, 4) array of parallel-space coordinates.  Same algorithm as
    stage2_sixtuple_enumerate.py:build_class_sites_dict, trimmed."""
    origin = np.zeros(4)
    all_sites = [origin]
    seen = {tuple(np.round(origin, 10)): 0}
    layer = [origin]
    layer_num = 0
    while layer and layer_num < 100:
        new_layer = []
        for y in layer:
            for a in RA:
                z_site = y + a
                if np.dot(z_site, z_site) > max_x2 + tol:
                    continue
                key = tuple(np.round(z_site, 10))
                if key not in seen:
                    seen[key] = len(seen)
                    new_layer.append(z_site)
                    all_sites.append(z_site)
        layer = new_layer
        layer_num += 1
    return np.array(all_sites)


def build_class_sites_dict(sites_arr, classes, NW, bW, RP, rin, tol=1e-9):
    """Group `sites_arr` (n, 4) parallel-space sites into INVARIANTS classes.
    Returns dict {class_idx: (n_sites_c, 4) float array of perpendicular-space
    coords of sites in that class}.

    For each site, computes (|x|^2, |y_perp|^2, omega=depth/rin), matches to
    a canonical INVARIANTS row, and groups.  Perpendicular-space coord is
    recovered by trying all 240 roots and picking the one whose perp part
    (via the Y = SITE_PERP map) lands inside W with the expected depth.
    """
    # For this script we DO NOT need the full y-perp assignment; we only need
    # per-class site counts and their perpendicular-space positions for the
    # window check `y_perp + s in W`.  For the orbit identity, both are read
    # from the INVARIANTS table (y2 = |y_perp|^2 as class key, but we need
    # actual y_perp values).
    #
    # For validation purposes we use a simplified construction: use the
    # cut-and-project coordinates by loading from the e8_inputs scratch
    # files if available, else reconstruct via the icosian basis.
    raise NotImplementedError("Use build_class_sites_dict_from_r2d_run instead")


def build_minimal_class_sites(RP, max_classes=None):
    """Build a minimal per-class y_perp coordinate set for testing by reading
    the INVARIANTS per-class |y|^2 and using the 240 roots as y_perp
    candidates.  THIS IS FOR TEST CORRECTNESS ONLY (we check that both the
    CPU and GPU paths produce identical results on the SAME y_perp
    positions, not that those positions match any physical class).

    Returns (sites_by_class, n_classes) with `sites_by_class[c]` = (n_c, 4)
    float array of test y_perp positions.
    """
    # Use the 240 perpendicular-space root parts as a pool of y_perp candidates
    # and assign them to synthetic classes of size n_c = 1, 2, 4, 8, 16, 32,
    # 64, 128 (geometric progression) to exercise the broadcasting at
    # different scales.
    sizes = [1, 2, 4, 8, 16, 32, 64, 128]
    if max_classes:
        sizes = sizes[:max_classes]
    sites_by_class = {}
    for ci, n_c in enumerate(sizes):
        # Pick deterministic indices for reproducibility
        rng = np.random.default_rng(seed=20261222 + ci)
        idx = rng.choice(len(RP), size=n_c, replace=True)
        sites_by_class[ci] = RP[idx]
    return sites_by_class


def build_small_patch_class_sites(RA, RP, NW, bW, rin, max_x2, inv_table):
    """Build per-class y_perp arrays for a small patch, matching sites to
    INVARIANTS classes by (|x|^2, |y|^2, omega) key.

    Uses the same BFS as stage2_sixtuple_enumerate.py but tracks (x, y)
    coordinates jointly via the parallel-perp root decomposition: each
    neighbor is x + alpha_par in x-space, y + alpha_perp in y-space.
    """
    origin_x = np.zeros(4); origin_y = np.zeros(4)
    all_x = [origin_x]; all_y = [origin_y]
    seen = {tuple(np.round(origin_x, 10)): 0}
    layer = [(origin_x, origin_y)]
    layer_num = 0
    tol = 1e-9
    while layer and layer_num < 100:
        new_layer = []
        for xy in layer:
            x, y = xy
            for ra, rp in zip(RA, RP):
                xnew = x + ra; ynew = y + rp
                if np.dot(xnew, xnew) > max_x2 + tol:
                    continue
                # Window check: ynew must be in W
                if (ynew @ NW.T + bW).max() > tol:
                    continue
                key = tuple(np.round(xnew, 10))
                if key not in seen:
                    seen[key] = len(seen)
                    new_layer.append((xnew, ynew))
                    all_x.append(xnew); all_y.append(ynew)
        layer = new_layer
        layer_num += 1

    X = np.array(all_x); Y = np.array(all_y)
    # Compute depth omega = min dist to window facets / rin
    depth = np.clip(((-Y @ NW.T - bW).min(axis=1)), 0, None) / rin
    x2 = np.round((X ** 2).sum(axis=1), 4)
    y2 = np.round((Y ** 2).sum(axis=1), 4)
    om = np.round(depth, 6)

    # Match each site to its INVARIANTS class by (x2, y2, omega) key
    cls_by_key = {}
    for ci, r in enumerate(inv_table):
        key = (round(r["x2"], 4), round(r["y2"], 4), round(r["omega"], 6))
        cls_by_key.setdefault(key, []).append(ci)
    sites_by_class = {}
    for i in range(len(X)):
        key = (float(x2[i]), float(y2[i]), float(om[i]))
        matches = cls_by_key.get(key, [])
        if matches:
            c = matches[0]
            sites_by_class.setdefault(c, []).append(Y[i])
    return {c: np.array(v) for c, v in sites_by_class.items()}


# -----------------------------------------------------------------------------
# Reference (numpy) window check (from stage2_sixtuple_enumerate.py)
# -----------------------------------------------------------------------------

def sig_counts_per_class_ref(s_vec, RP, NW, bW, sites_by_class, tol=1e-9):
    """Reference implementation.  s_vec is (cumul, 4) perpendicular-space
    partial-sum array.  Returns {class_idx: int count} of sites y' in class c
    satisfying y' + s_j in W for every j.

    Matches stage2_sixtuple_enumerate.py:sig6_counts_per_class, generalized
    to any cumul.
    """
    out = {}
    for c, sites in sites_by_class.items():
        if len(sites) == 0:
            out[c] = 0
            continue
        y = sites[:, None, :] + s_vec[None, :, :]       # (n_sites, cumul, 4)
        ok = (y @ NW.T + bW[None, None, :]).max(axis=-1) <= tol
        out[c] = int(ok.all(axis=1).sum())
    return out


# -----------------------------------------------------------------------------
# GPUWindowChecker: xp-agnostic batched window check
# -----------------------------------------------------------------------------

class GPUWindowChecker:
    """Batched window check for orbit-reduced 6/8-tuple enumeration.

    One instance holds the GPU-resident site positions (per class), window
    normals and offsets.  `check_batch(s_batch)` takes a batch of s arrays
    and returns per-class counts.

    Memory layout.  Classes have very different sizes (1 .. 2400+ sites).
    We store per-class arrays (list of GPU-resident arrays) and loop over
    classes inside check_batch.  For each class c:

        y   = sites_c[None, None, :, :] + s_batch[:, :, None, :]   # (B, C, n_c, 4)
        ok  = (y @ NW.T + bW).max(axis=-1) <= TOL                   # (B, C, n_c)
        cnt = ok.all(axis=1).sum(axis=-1)                           # (B,) int

    where B = batch size, C = cumul positions (5 for 6-tuples, 7 for
    8-tuples), n_c = sites in class c.

    Peak memory per class: 16 * B * C * n_c bytes.  For B=4096, C=7,
    n_c=2400: 16*4096*7*2400 = 1.1 GB.  Fits on a 24 GB GPU.  For larger
    classes or batches, chunk B.
    """

    def __init__(self, sites_by_class, NW, bW, tol=1e-9, prefer_gpu=True,
                 dtype=np.float64):
        """dtype: np.float32 saves 2x memory on GPU but boundary sites with
        gaps near zero can cross the tol=1e-9 threshold due to float32's
        ~1e-7 relative precision.  Use float64 for correctness-first;
        float32 only if you also loosen tol to ~1e-5.
        """
        self.xp, self.backend = get_xp(prefer_gpu=prefer_gpu)
        self.tol = tol
        self.dtype = dtype
        # Move static data to device
        self.NW_T = self.xp.asarray(NW.T, dtype=dtype)              # (4, n_facets)
        self.bW = self.xp.asarray(bW, dtype=dtype)                   # (n_facets,)
        self.classes = sorted(sites_by_class.keys())
        self.sites_per_class = {
            c: self.xp.asarray(np.asarray(sites_by_class[c]).reshape(-1, 4), dtype=dtype)
            for c in self.classes
        }
        self.n_classes = len(self.classes)
        # Pre-compute per-class site counts for convenience
        self.sizes = {c: int(self.sites_per_class[c].shape[0]) for c in self.classes}

    def check_batch(self, s_batch, chunk_B=None, mem_budget_mb=None):
        """s_batch: (B, C, 4) numpy array of perpendicular-space partial-sum
        vectors.  Returns a (B, n_classes) int32 numpy array of per-class
        counts, in the order `self.classes`.

        Memory strategy.  The intermediate tensor `gaps` has shape
        `(b, C, n_c, n_facets)` with n_facets ~ 1200 and n_c up to a few
        thousand.  Peak memory = `itemsize * b * C * max(n_c) * n_facets`
        bytes (itemsize = 4 for float32, 8 for float64).  We default
        `mem_budget_mb` to 512 MB on CPU and 4096 MB on GPU, and chunk `b`
        to keep peak under budget.  Pass explicit `chunk_B` to override.
        """
        xp = self.xp
        s_batch = np.asarray(s_batch, dtype=self.dtype)
        B, C, D = s_batch.shape
        assert D == 4, f"expected s_batch last dim 4, got {D}"
        s_gpu = xp.asarray(s_batch)
        counts = np.zeros((B, self.n_classes), dtype=np.int32)

        # Pick chunk_B based on memory budget and peak per-class tensor size
        n_facets = int(self.NW_T.shape[1])
        max_nc = max(self.sizes.values()) if self.sizes else 1
        itemsize = 8 if self.dtype == np.float64 else 4
        if chunk_B is None:
            if mem_budget_mb is None:
                mem_budget_mb = 4096 if self.backend == "cupy" else 512
            # Peak per-chunk per-class: itemsize * b * C * max_nc * n_facets bytes
            denom = float(itemsize) * C * max_nc * n_facets
            chunk_B = max(1, int((mem_budget_mb * 1024 * 1024) / denom))
            chunk_B = min(chunk_B, B)

        chunks = [(i, min(i + chunk_B, B)) for i in range(0, B, chunk_B)]

        for start, stop in chunks:
            s_chunk = s_gpu[start:stop]      # (b, C, 4)
            b = stop - start
            for ci, c in enumerate(self.classes):
                sites_c = self.sites_per_class[c]       # (n_c, 4)
                n_c = int(sites_c.shape[0])
                # y = sites_c[None, None, :, :] + s_chunk[:, :, None, :]
                # Shape: (b, C, n_c, 4)
                y = sites_c[None, None, :, :] + s_chunk[:, :, None, :]
                # Window check: (y @ NW.T + bW).max(axis=-1) <= tol
                # (b, C, n_c, n_facets) -> max over facets -> (b, C, n_c)
                gaps = y @ self.NW_T + self.bW[None, None, None, :]
                ok = gaps.max(axis=-1) <= self.tol       # (b, C, n_c)
                # Count sites that are valid for ALL cumul positions
                cnt_per_tuple = ok.all(axis=1).sum(axis=-1)   # (b,)
                # Move back to host
                if hasattr(cnt_per_tuple, "get"):
                    counts[start:stop, ci] = cnt_per_tuple.get()
                else:
                    counts[start:stop, ci] = np.asarray(cnt_per_tuple)
                # Explicit cleanup for CPU path to release memory between classes
                del y, gaps, ok
        return counts


# -----------------------------------------------------------------------------
# Pre-registered gates
# -----------------------------------------------------------------------------

def sample_sum_zero_tuples(R8, k, n, seed):
    """Rejection-sample n sum-zero k-tuples of root indices."""
    PRIMES = np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)
    rks = np.round(R8 * 1e4).astype(np.int64) @ PRIMES
    order = np.argsort(rks); rks_sorted = rks[order]
    def ridx(K):
        pos = np.searchsorted(rks_sorted, K); pos = np.clip(pos, 0, len(R8) - 1)
        ok = rks_sorted[pos] == K
        return np.where(ok, order[pos], -1)
    rng = np.random.default_rng(seed)
    tuples = []
    attempts = 0
    N = len(R8)
    while len(tuples) < n and attempts < n * 200:
        attempts += 1
        a = rng.integers(0, N, size=k - 1, dtype=np.int64)
        s = R8[a].sum(axis=0)
        ak_key = np.round(-s * 1e4).astype(np.int64) @ PRIMES
        ak = int(ridx(np.array([ak_key]))[0])
        if ak >= 0:
            tuples.append(tuple(int(x) for x in a) + (ak,))
    return np.array(tuples, dtype=np.int32), attempts


def gate_G1(sites_by_class, inputs, k, n_tuples, seed):
    """Reference vs GPUWindowChecker on single tuples (batch=1)."""
    R8, RP, NW, bW = inputs["R8"], inputs["RP"], inputs["NW"], inputs["bW"]
    cumul = k - 1
    print(f"  [G1] sampling {n_tuples} sum-zero {k}-tuples...", flush=True)
    tuples, attempts = sample_sum_zero_tuples(R8, k, n_tuples, seed)
    print(f"  [G1] got {len(tuples)} tuples from {attempts} attempts", flush=True)

    # Build s arrays for each tuple: (n_tuples, cumul, 4)
    s_all = np.cumsum(RP[tuples], axis=1)[:, :cumul, :].astype(np.float32)
    print(f"  [G1] s_all shape {s_all.shape}", flush=True)

    # Reference per-tuple counts
    t0 = time.time()
    ref_counts = []
    for i in range(len(tuples)):
        ref = sig_counts_per_class_ref(s_all[i], RP, NW, bW, sites_by_class)
        ref_counts.append([ref.get(c, 0) for c in sorted(sites_by_class.keys())])
    ref_counts = np.array(ref_counts, dtype=np.int32)
    t_ref = time.time() - t0
    print(f"  [G1] reference (numpy per-tuple) {t_ref:.2f}s, shape {ref_counts.shape}", flush=True)

    # GPUWindowChecker batch=1
    checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
    print(f"  [G1] GPUWindowChecker backend = {checker.backend}", flush=True)
    t0 = time.time()
    gpu_counts = checker.check_batch(s_all)
    t_gpu = time.time() - t0
    print(f"  [G1] GPUWindowChecker batched {t_gpu:.2f}s, shape {gpu_counts.shape}", flush=True)

    match = (ref_counts == gpu_counts).all()
    n_mismatch = int((ref_counts != gpu_counts).sum())
    print(f"  [G1] {'PASS' if match else 'FAIL'} ({n_mismatch} mismatches out of {ref_counts.size})",
          flush=True)
    return dict(pass_=bool(match), n_tuples=len(tuples), n_mismatch=n_mismatch,
                ref_time_sec=round(t_ref, 2), gpu_time_sec=round(t_gpu, 2),
                backend=checker.backend)


def gate_G2(sites_by_class, inputs, k, n_tuples, seed):
    """batch=1 equals batch=N self-consistency."""
    R8, RP, NW, bW = inputs["R8"], inputs["RP"], inputs["NW"], inputs["bW"]
    cumul = k - 1
    tuples, _ = sample_sum_zero_tuples(R8, k, n_tuples, seed)
    s_all = np.cumsum(RP[tuples], axis=1)[:, :cumul, :].astype(np.float32)
    checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
    batched = checker.check_batch(s_all)
    one_by_one = np.vstack([checker.check_batch(s_all[i:i+1]) for i in range(len(tuples))])
    match = (batched == one_by_one).all()
    print(f"  [G2] {'PASS' if match else 'FAIL'} (batch={len(tuples)} vs 1x{len(tuples)})",
          flush=True)
    return dict(pass_=bool(match), n_tuples=len(tuples))


def gate_G3(sites_by_class, inputs, n_tuples, seed):
    """Same check works for 6-tuples (cumul=5) AND 8-tuples (cumul=7)."""
    R8, RP, NW, bW = inputs["R8"], inputs["RP"], inputs["NW"], inputs["bW"]
    checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
    results = {}
    for k in (6, 8):
        cumul = k - 1
        print(f"  [G3 k={k}] sampling {n_tuples} sum-zero {k}-tuples...", flush=True)
        tuples, attempts = sample_sum_zero_tuples(R8, k, n_tuples, seed + k)
        if len(tuples) == 0:
            results[f"k={k}"] = dict(pass_=False, reason="no tuples sampled",
                                      attempts=attempts)
            continue
        s_all = np.cumsum(RP[tuples], axis=1)[:, :cumul, :].astype(np.float32)
        gpu_counts = checker.check_batch(s_all)
        # Spot-check against ref on first few
        n_check = min(5, len(tuples))
        match = True
        for i in range(n_check):
            ref = sig_counts_per_class_ref(s_all[i], RP, NW, bW, sites_by_class)
            ref_row = np.array([ref.get(c, 0) for c in sorted(sites_by_class.keys())])
            if not (ref_row == gpu_counts[i]).all():
                match = False; break
        print(f"  [G3 k={k}] {'PASS' if match else 'FAIL'} (checked {n_check}/{len(tuples)} spot)",
              flush=True)
        results[f"k={k}"] = dict(pass_=bool(match), n_tuples=len(tuples),
                                  cumul=cumul, spot_checked=n_check)
    all_pass = all(v["pass_"] for v in results.values())
    return dict(pass_=all_pass, per_k=results)


def gate_G4(sites_by_class, inputs, k, n_tuples, seed):
    """xp=numpy and xp=cupy give identical counts (if cupy available)."""
    R8, RP, NW, bW = inputs["R8"], inputs["RP"], inputs["NW"], inputs["bW"]
    cumul = k - 1
    tuples, _ = sample_sum_zero_tuples(R8, k, n_tuples, seed)
    s_all = np.cumsum(RP[tuples], axis=1)[:, :cumul, :].astype(np.float32)
    numpy_checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=False)
    try:
        import cupy
        gpu_checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
        if gpu_checker.backend != "cupy":
            print(f"  [G4] SKIP (backend requested gpu but got {gpu_checker.backend})",
                  flush=True)
            return dict(pass_=None, skipped=True, reason="cupy import succeeded but backend != cupy")
        numpy_counts = numpy_checker.check_batch(s_all)
        gpu_counts = gpu_checker.check_batch(s_all)
        match = (numpy_counts == gpu_counts).all()
        print(f"  [G4] {'PASS' if match else 'FAIL'} (numpy vs cupy, {len(tuples)} tuples)",
              flush=True)
        return dict(pass_=bool(match), n_tuples=len(tuples))
    except ImportError:
        print(f"  [G4] SKIP (cupy not installed on this box)", flush=True)
        return dict(pass_=None, skipped=True, reason="cupy not installed")


# -----------------------------------------------------------------------------
# main
# -----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-x2", type=float, default=20.0,
                    help="Patch radius squared for the test site set")
    ap.add_argument("--n-tuples", type=int, default=100,
                    help="Number of random sum-zero tuples per gate")
    ap.add_argument("--k", type=int, default=6,
                    help="Tuple size for G1/G2/G4 (G3 always does 6 and 8)")
    ap.add_argument("--seed", type=int, default=20261222)
    ap.add_argument("--out", default="PF_STAGE2_CUPY_WINDOW_CHECK_2026_12_22.json")
    ap.add_argument("--benchmark", action="store_true",
                    help="Also time the check at different batch sizes")
    args = ap.parse_args()

    t0 = time.time()
    print("=" * 72)
    print("Stage 2 CuPy window check: validation gates")
    print("=" * 72)
    xp, backend = get_xp(prefer_gpu=True)
    print(f"\n  backend = {backend}")

    print(f"\n[setup] loading E8 roots and building small-patch class sites...")
    inputs = load_inputs()
    _INV_CANDS = [os.path.join(ROOT, "inputs", "PF_E8X_INVARIANTS_2026_12_14.json"),
                  os.path.join(ROOT, "research", "evidence",
                               "PF_E8X_INVARIANTS_2026_12_14.json")]
    inv_path = next((p for p in _INV_CANDS if os.path.exists(p)), _INV_CANDS[0])
    inv = json.load(open(inv_path))
    inv_table = inv["table"]
    sites_by_class = build_small_patch_class_sites(
        inputs["RA"], inputs["RP"], inputs["NW"], inputs["bW"], inputs["rin"],
        max_x2=args.max_x2, inv_table=inv_table)
    print(f"  patch classes: {len(sites_by_class)}")
    sizes = sorted([len(v) for v in sites_by_class.values()])
    print(f"  class sizes (min/median/max): {sizes[0]} / {sizes[len(sizes)//2]} / {sizes[-1]}")

    results = {}
    print(f"\n[G1] identity on single tuples (k={args.k})")
    results["G1"] = gate_G1(sites_by_class, inputs, args.k, args.n_tuples, args.seed)
    print(f"\n[G2] batch=1 equals batch=N (k={args.k})")
    results["G2"] = gate_G2(sites_by_class, inputs, args.k, args.n_tuples, args.seed)
    print(f"\n[G3] cumul=5 vs cumul=7 shape (k=6 and k=8)")
    results["G3"] = gate_G3(sites_by_class, inputs, args.n_tuples, args.seed)
    print(f"\n[G4] xp-agnostic (numpy vs cupy, if available)")
    results["G4"] = gate_G4(sites_by_class, inputs, args.k, args.n_tuples, args.seed)

    strict_gates = ["G1", "G2", "G3"]
    all_strict_pass = all(results[g].get("pass_") is True for g in strict_gates)
    status = "WINDOW_CHECK_VALIDATED" if all_strict_pass else "HALT"
    print(f"\n[status] {status}")

    if args.benchmark:
        print(f"\n[benchmark] throughput at different batch sizes (backend={backend})")
        R8, RP, NW, bW = inputs["R8"], inputs["RP"], inputs["NW"], inputs["bW"]
        tuples, _ = sample_sum_zero_tuples(R8, args.k, 4096, args.seed + 999)
        checker = GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
        cumul = args.k - 1
        s_all = np.cumsum(RP[tuples], axis=1)[:, :cumul, :].astype(np.float32)
        bench = {}
        for B in [1, 32, 128, 512, 2048, 4096]:
            if B > len(tuples): continue
            t0 = time.time()
            _ = checker.check_batch(s_all[:B])
            dt = time.time() - t0
            tp = B / dt if dt > 0 else float('inf')
            print(f"  [bench] batch={B:4d}  time={dt*1000:7.1f}ms  throughput={tp:7.1f} tup/s",
                  flush=True)
            bench[f"batch_{B}"] = dict(seconds=dt, throughput_tup_per_s=tp)
        results["benchmark"] = dict(backend=backend, per_batch=bench)

    out = dict(
        schema="E8-X-STAGE2-CUPY-WINDOW-CHECK/1",
        status=status,
        backend=backend,
        max_x2=args.max_x2,
        n_tuples=args.n_tuples,
        k=args.k,
        patch=dict(n_classes=len(sites_by_class),
                    class_sizes_min_median_max=[sizes[0], sizes[len(sizes)//2], sizes[-1]]),
        results=results,
        seconds=round(time.time() - t0, 1),
    )
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1, default=str)
    print(f"\n[wrote] {args.out}")
    print(f"[time]  {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
