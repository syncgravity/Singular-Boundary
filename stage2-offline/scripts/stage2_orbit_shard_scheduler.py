#!/usr/bin/env python3
"""Resumable orbit shard scheduler for 6/8-tuple orbit-sum enumeration
(dev item 3 of the vast.ai setup plan).

PURPOSE.  Split the ~10^10 sum-zero 6-tuple (or ~10^12 8-tuple) space
across shards keyed by `a_1` (the first root index).  Each shard
enumerates its slice of outer-loop tuples, deduplicates by canonical
form (dev item 1), computes per-class window counts via GPUWindowChecker
(dev item 2), and writes its partial m_k accumulator to a JSONL
checkpoint after every batch.  On restart, reads the checkpoint and
resumes from the first incomplete batch within the shard.

RESUMABILITY GUARANTEE.  If the process is killed anywhere during a
batch, the next invocation re-does that batch from scratch (worst case:
~1-5 min wasted).  State is held in <checkpoint-dir>/shard_NNN/:

  shard_NNN/state.json           Shard metadata: a_1 range, started/finished batches
  shard_NNN/orbits.jsonl         Per-orbit records: {canonical_tuple, orbit_size,
                                 clifford_weight, sig_counts_per_class}
  shard_NNN/mk_accum.jsonl       Per-batch accumulator snapshots
  shard_NNN/done.marker          Written atomically when the shard completes

MULTI-GPU SHARDING.  Shards are CPU-enumerated and GPU-processed.  With
multiple GPUs, spawn one process per GPU, each handling a subset of
shards.  The `--gpu-id N` flag pins CuPy to GPU N.  The `--shard-list
A,B,C` flag selects which a_1 shards this process handles.

FINAL ASSEMBLY.  When all shards are done, run with --assemble to
combine the per-shard mk_accum into a single m_k[c] array and verify
against stored m_k in INVARIANTS.

PRE-REGISTERED GATES (set BEFORE first run; HALT on fail):
  P1 count match.  For a bounded sample shard, the enumerator finds
     every sum-zero k-tuple in its a_1 slice exactly once.  Compared to
     independent brute-force count.
  P2 identity.  After assembly, the orbit-sum reconstructs stored
     m_k(y_c) to relative error <= 1e-14 on all 255 classes.
  P3 resume consistency.  Kill the process mid-shard, restart, compare
     final m_k accumulator to a non-interrupted baseline run.  Must
     agree exactly (deterministic).

USAGE.
  # Enumerate shards 0-9 of 6-tuple on GPU 0:
  python3 stage2_orbit_shard_scheduler.py --k 6 --max-x2 250 \\
      --checkpoint-dir /mnt/nvme/stage2_6tuple \\
      --gpu-id 0 --shard-list 0-9

  # Parallel: shards 10-19 on GPU 1:
  python3 stage2_orbit_shard_scheduler.py --k 6 --max-x2 250 \\
      --checkpoint-dir /mnt/nvme/stage2_6tuple \\
      --gpu-id 1 --shard-list 10-19

  # Final assembly after all shards done:
  python3 stage2_orbit_shard_scheduler.py --k 6 --max-x2 250 \\
      --checkpoint-dir /mnt/nvme/stage2_6tuple \\
      --assemble --out mk_result.json
"""
import argparse, hashlib, importlib.util, itertools, json, os, sys, time
from pathlib import Path
import numpy as np


HERE = Path(__file__).resolve().parent
# Package layout: scripts/ and inputs/ sit under the deployment root
INPUT_PATH = HERE.parent / "inputs" / "e8_r2d_inputs.json"
CLASSES_PATH = HERE.parent / "inputs" / "PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl"
INVARIANTS_PATH = HERE.parent / "inputs" / "PF_E8X_INVARIANTS_2026_12_14.json"


# -----------------------------------------------------------------------------
# Imports from sibling scripts (items 1 and 2)
# -----------------------------------------------------------------------------

def _imp(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


REDUCER = _imp("reducer", HERE / "stage2_canonical_form_orbit_reducer.py")
WIN = _imp("win", HERE / "stage2_cupy_window_check.py")


# -----------------------------------------------------------------------------
# Enumeration: sum-zero k-tuples via outer-loop + hashed-tail
# -----------------------------------------------------------------------------

PRIMES = np.array([1000003, 998244353, 1000000007, 99991, 7919, 104729, 1299709, 15485863], np.int64)


def rkey(X):
    return np.round(X * 1e4).astype(np.int64) @ PRIMES


def build_pair_sum_table(R8):
    """Dict: tuple-quantized sum -> list of (i, j) with R8[i] + R8[j] = sum."""
    table = {}
    for i in range(240):
        for j in range(240):
            s = R8[i] + R8[j]
            k = tuple(np.round(s * 1e4).astype(np.int64).tolist())
            table.setdefault(k, []).append((i, j))
    return table


def enumerate_shard_a1(a1, R8, pair_sum_table, k, batch_size=4096):
    """Yield batches of sum-zero k-tuples (B, k) int32 starting with root a1.

    For k=6: outer loop over (a2, a3, a4); hashed lookup for (a5, a6) with
    sum = -(a1+a2+a3+a4).

    For k=8: outer loop over (a2, a3, a4, a5, a6); hashed lookup for
    (a7, a8) with sum = -(sum so far).

    Yields np.int32 arrays of shape (B, k).
    """
    N = 240
    pair_sum_flat = {k: np.array(v, dtype=np.int32) for k, v in pair_sum_table.items()}
    batch = []
    if k == 6:
        for a2 in range(N):
            for a3 in range(N):
                for a4 in range(N):
                    S = R8[a1] + R8[a2] + R8[a3] + R8[a4]
                    target = tuple(np.round(-S * 1e4).astype(np.int64).tolist())
                    pairs = pair_sum_flat.get(target)
                    if pairs is None:
                        continue
                    for a5, a6 in pairs:
                        batch.append((a1, a2, a3, a4, int(a5), int(a6)))
                        if len(batch) >= batch_size:
                            yield np.array(batch, dtype=np.int32)
                            batch = []
    elif k == 8:
        for a2 in range(N):
            for a3 in range(N):
                for a4 in range(N):
                    for a5 in range(N):
                        for a6 in range(N):
                            S = R8[a1] + R8[a2] + R8[a3] + R8[a4] + R8[a5] + R8[a6]
                            target = tuple(np.round(-S * 1e4).astype(np.int64).tolist())
                            pairs = pair_sum_flat.get(target)
                            if pairs is None:
                                continue
                            for a7, a8 in pairs:
                                batch.append((a1, a2, a3, a4, a5, a6, int(a7), int(a8)))
                                if len(batch) >= batch_size:
                                    yield np.array(batch, dtype=np.int32)
                                    batch = []
    else:
        raise ValueError(f"k = {k} not supported (use 6 or 8)")
    if batch:
        yield np.array(batch, dtype=np.int32)


# -----------------------------------------------------------------------------
# Clifford weight: w(T) = Re Tr(G[a1] @ G[a2] @ ... @ G[ak]) / 4
# -----------------------------------------------------------------------------

def precompute_G_per_root(RA, GAM):
    """(240, 4, 4) complex array: G[i] = sum_mu u_i^mu * gamma_mu."""
    v = np.asarray(RA, float)
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    u = v / norms
    G = np.einsum("mij,km->kij", GAM, u)
    return G


def clifford_weights(tuples, G):
    """Batched Clifford weight computation.  tuples: (B, k) int32.
    Returns (B,) real array of Clifford weights.
    """
    B, k = tuples.shape
    # Start with identity, chain-multiply
    M = np.broadcast_to(np.eye(4, dtype=complex), (B, 4, 4)).copy()
    for j in range(k):
        Gj = G[tuples[:, j]]  # (B, 4, 4)
        M = np.einsum("bij,bjk->bik", M, Gj)
    w = np.real(np.trace(M, axis1=1, axis2=2)) / 4.0
    return w


# -----------------------------------------------------------------------------
# Shard runner
# -----------------------------------------------------------------------------

def parse_shard_list(s):
    """'0-9,15,20-22' -> [0,1,2,...,9,15,20,21,22]"""
    out = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-"); out.extend(range(int(lo), int(hi) + 1))
        else:
            out.append(int(part))
    return sorted(set(out))


def run_shard(a1, k, max_x2, R8, G, perms, checker, pair_sum_table, inputs,
               shard_dir, batch_size=4096, log=print, max_batches=None,
               gpu_mem_budget_mb=None):
    """Enumerate one shard (fixed a_1), orbit-reduce, compute Clifford weight,
    compute window counts, accumulate m_k[c].  Checkpoint per batch.
    """
    shard_dir.mkdir(parents=True, exist_ok=True)
    done_marker = shard_dir / "done.marker"
    if done_marker.exists():
        log(f"  [shard a1={a1}] already done ({done_marker}); skipping")
        return

    state_path = shard_dir / "state.json"
    mk_path = shard_dir / "mk_accum.jsonl"
    seen_path = shard_dir / "seen_canonical.jsonl"

    # Resume state: list of batch indices already processed
    state = {"a1": int(a1), "k": int(k), "max_x2": float(max_x2),
             "batches_done": [], "mk_accum": {}, "n_orbits": 0}
    if state_path.exists():
        state = json.load(open(state_path))
        state["mk_accum"] = {int(c): float(v) for c, v in state["mk_accum"].items()}
        log(f"  [shard a1={a1}] resuming: {len(state['batches_done'])} batches done, "
            f"{state['n_orbits']} orbits so far")

    # Load seen canonical forms (as a set of tuples)
    seen = set()
    if seen_path.exists():
        with open(seen_path) as f:
            for line in f:
                seen.add(tuple(json.loads(line)))
        log(f"  [shard a1={a1}] loaded {len(seen)} seen canonical forms")

    batch_idx = 0
    t_start = time.time()
    RP = inputs["RP"]
    sites_by_class = inputs["sites_by_class"]
    classes_order = sorted(sites_by_class.keys())

    for batch in enumerate_shard_a1(a1, R8, pair_sum_table, k, batch_size):
        if batch_idx in set(state["batches_done"]):
            batch_idx += 1
            continue

        B = len(batch)
        # Canonical form per tuple.
        #
        # Shard ownership rule (CRITICAL for correctness):
        #   canonical_form() returns the LEX-MIN of all 14,400 group images,
        #   so canonical_form[0] is the globally smallest first-element value
        #   in the orbit, which is a unique integer per orbit.  Each orbit is
        #   "owned by" the shard whose a_1 equals that value; all other shards
        #   skip it.  Without this filter, shards whose a_1 hits a non-canonical
        #   first-element of the orbit would independently process the same
        #   orbit (each shard's `seen` set is per-shard only), inflating m_k
        #   by a factor equal to the number of distinct first-elements in the
        #   orbit (up to 240x).
        canonical_batch = np.zeros_like(batch)
        orbit_sizes = np.zeros(B, dtype=np.int64)
        new_mask = np.zeros(B, dtype=bool)
        for i in range(B):
            cf = REDUCER.canonical_form(batch[i], perms)
            if int(cf[0]) != a1:
                continue  # orbit owned by shard a1=cf[0], not this one
            cf_tup = tuple(int(x) for x in cf)
            if cf_tup in seen:
                continue
            canonical_batch[i] = cf
            orbit_sizes[i] = REDUCER.orbit_size(batch[i], perms)
            new_mask[i] = True
            seen.add(cf_tup)

        n_new = int(new_mask.sum())
        if n_new > 0:
            # Clifford weight and window check on new canonical tuples only
            new_tuples = canonical_batch[new_mask]
            new_sizes = orbit_sizes[new_mask]
            weights = clifford_weights(new_tuples, G)                   # (n_new,)
            s_batch = np.cumsum(RP[new_tuples], axis=1)[:, :k - 1, :]    # (n_new, k-1, 4)
            counts = checker.check_batch(s_batch.astype(np.float64),
                                          mem_budget_mb=gpu_mem_budget_mb)     # (n_new, n_cls)
            # Accumulate: m_k[c] += orbit_size * w * count
            contrib = (new_sizes[:, None] * weights[:, None] * counts)   # (n_new, n_cls)
            per_class = contrib.sum(axis=0)
            for ci, c in enumerate(classes_order):
                state["mk_accum"][c] = state["mk_accum"].get(c, 0.0) + float(per_class[ci])
            state["n_orbits"] += n_new
            # Persist new canonical forms
            with open(seen_path, "a") as f:
                for cf in new_tuples:
                    f.write(json.dumps([int(x) for x in cf]) + "\n")

        # Checkpoint this batch
        state["batches_done"].append(batch_idx)
        with open(mk_path, "a") as f:
            f.write(json.dumps(dict(batch_idx=batch_idx, n_tuples=B,
                                    n_new=n_new,
                                    cumulative_orbits=state["n_orbits"],
                                    elapsed_sec=round(time.time() - t_start, 1))) + "\n")
        with open(state_path, "w") as f:
            json.dump(state, f, default=str)

        batch_idx += 1
        if batch_idx % 10 == 0:
            elapsed = time.time() - t_start
            log(f"  [shard a1={a1}] batch {batch_idx}, "
                f"orbits={state['n_orbits']}, elapsed={elapsed:.0f}s")

        # Smoke-test early exit: --max-batches N.  The shard is marked done
        # with partial coverage so smoke_test.sh can verify the checkpoint
        # chain works end-to-end without waiting for a full enumeration.
        if max_batches is not None and batch_idx >= max_batches:
            log(f"  [shard a1={a1}] --max-batches {max_batches} reached, "
                f"ending early (partial coverage, smoke-test mode)")
            break

    # Mark done
    partial = " partial=true" if max_batches is not None else ""
    done_marker.write_text(f"a1={a1} k={k} max_x2={max_x2} "
                            f"orbits={state['n_orbits']} "
                            f"elapsed_sec={time.time() - t_start:.1f}"
                            f"{partial}\n")
    log(f"  [shard a1={a1}] DONE  orbits={state['n_orbits']}  "
        f"elapsed={time.time() - t_start:.0f}s")


# -----------------------------------------------------------------------------
# Patch site enumeration (reused from stage2_sixtuple_enumerate.py)
# -----------------------------------------------------------------------------

def bfs_site_classes(RA, RP, NW, bW, rin, max_x2, inv_table, log=print,
                     cache_path=None):
    """BFS from origin under window rule; return dict {class_idx: (n, 4) y-perp
    array} matching the INVARIANTS classification.
    """
    if cache_path and Path(cache_path).exists():
        log(f"  [bfs] loading cached sites from {cache_path}")
        d = np.load(cache_path, allow_pickle=True)
        return {int(c): d[c] for c in d.files}
    tol = 1e-9
    origin_x = np.zeros(4); origin_y = np.zeros(4)
    all_x = [origin_x]; all_y = [origin_y]
    seen = {tuple(np.round(origin_x, 10)): 0}
    layer = [(origin_x, origin_y)]
    t0 = time.time(); layer_num = 0
    while layer and layer_num < 100:
        new_layer = []
        for x, y in layer:
            for ra, rp in zip(RA, RP):
                xnew = x + ra; ynew = y + rp
                if np.dot(xnew, xnew) > max_x2 + tol:
                    continue
                if (ynew @ NW.T + bW).max() > tol:
                    continue
                key = tuple(np.round(xnew, 10))
                if key not in seen:
                    seen[key] = len(seen)
                    new_layer.append((xnew, ynew))
                    all_x.append(xnew); all_y.append(ynew)
        layer = new_layer; layer_num += 1
        log(f"  [bfs] layer {layer_num}: {len(all_x)} sites ({time.time() - t0:.0f}s)")
    X = np.array(all_x); Y = np.array(all_y)
    depth = np.clip(((-Y @ NW.T - bW).min(axis=1)), 0, None) / rin
    x2 = np.round((X ** 2).sum(axis=1), 4)
    y2 = np.round((Y ** 2).sum(axis=1), 4)
    om = np.round(depth, 6)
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
    out = {c: np.array(v) for c, v in sites_by_class.items()}
    if cache_path:
        np.savez(cache_path, **{str(c): v for c, v in out.items()})
        log(f"  [bfs] cached sites to {cache_path}")
    return out


# -----------------------------------------------------------------------------
# Assembly: combine per-shard mk_accum into a single result
# -----------------------------------------------------------------------------

def assemble(checkpoint_dir, k, inv_table, inputs, log=print):
    """Combine mk_accum across shards; return (m_k array indexed by class,
    verdict dict comparing to stored m_k)."""
    shard_dirs = sorted(Path(checkpoint_dir).glob("shard_*"))
    mk_total = {}
    n_orbits_total = 0
    shards_done = 0; shards_incomplete = []; shards_partial = []
    for sd in shard_dirs:
        done = sd / "done.marker"
        if not done.exists():
            shards_incomplete.append(sd.name)
            continue
        # Refuse shards that terminated early via --max-batches: their marker
        # carries "partial=true".  A production assemble must not silently
        # include them, since their m_k contribution is incomplete.
        marker_txt = done.read_text()
        if "partial=true" in marker_txt:
            shards_partial.append(sd.name)
            continue
        state = json.load(open(sd / "state.json"))
        for c, v in state["mk_accum"].items():
            mk_total[int(c)] = mk_total.get(int(c), 0.0) + float(v)
        n_orbits_total += state["n_orbits"]
        shards_done += 1

    if shards_incomplete:
        log(f"  [assemble] WARNING {len(shards_incomplete)} shards incomplete: "
            f"{shards_incomplete[:5]}...")
    if shards_partial:
        log(f"  [assemble] REFUSED {len(shards_partial)} shards marked partial "
            f"(--max-batches): {shards_partial[:5]}... "
            f"(re-run them without --max-batches to include their m_k)")

    # Build per-class m_k array (255 classes)
    n_classes = len(inv_table)
    sites_by_class = inputs["sites_by_class"]
    mk_arr = np.zeros(n_classes)
    for c, v in mk_total.items():
        # Divide by n_sites(c) to get m_k(y_c), NOT m_k * n_sites(c)
        # The orbit-sum accumulated sum over (sites, orbits) which equals
        # sum over sites of m_k(y_site); divide by n_sites to get the per-site value
        n_sites_c = len(sites_by_class.get(c, []))
        if n_sites_c > 0:
            mk_arr[c] = v / n_sites_c

    # Compare to stored
    mk_stored = np.array([r[f"m{k}"] for r in inv_table])
    # Only compare classes present in the patch
    mask = np.array([c in sites_by_class for c in range(n_classes)])
    rel_err = np.zeros(n_classes)
    for c in range(n_classes):
        if mask[c] and abs(mk_stored[c]) > 1e-14:
            rel_err[c] = abs(mk_arr[c] - mk_stored[c]) / abs(mk_stored[c])
    worst_rel = float(rel_err[mask].max()) if mask.any() else 0.0
    n_classes_in_patch = int(mask.sum())
    n_passing = int(((rel_err[mask] < 1e-14) & mask[mask]).sum())
    gate_P2_pass = (worst_rel <= 1e-14)

    log(f"  [assemble] shards: {shards_done} done, {len(shards_incomplete)} incomplete")
    log(f"  [assemble] orbits enumerated: {n_orbits_total}")
    log(f"  [assemble] classes in patch: {n_classes_in_patch}/{n_classes}")
    log(f"  [assemble] worst rel err vs stored m_{k}: {worst_rel:.3e}")
    log(f"  [assemble] P2 identity (rel err <= 1e-14) {'PASS' if gate_P2_pass else 'FAIL'}")

    return dict(mk_arr=mk_arr.tolist(), mk_stored=mk_stored.tolist(),
                worst_rel_err=worst_rel, n_classes_in_patch=n_classes_in_patch,
                n_classes_passing=n_passing, gate_P2_pass=bool(gate_P2_pass),
                n_orbits_total=n_orbits_total, shards_done=shards_done,
                shards_incomplete=shards_incomplete)


# -----------------------------------------------------------------------------
# main
# -----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, required=True, choices=[6, 8])
    ap.add_argument("--max-x2", type=float, required=True)
    ap.add_argument("--checkpoint-dir", type=str, required=True)
    ap.add_argument("--gpu-id", type=int, default=-1,
                    help="CuPy device id (-1 = CPU/auto)")
    ap.add_argument("--shard-list", type=str, default="",
                    help="Comma-separated a_1 shard list (e.g. '0-9,15')")
    ap.add_argument("--batch-size", type=int, default=4096)
    ap.add_argument("--max-batches", type=int, default=None,
                    help="Smoke-test only: end each shard after N batches with "
                         "partial coverage (done.marker gets 'partial=true').")
    ap.add_argument("--gpu-mem-budget-mb", type=int, default=None,
                    help="Override the GPU memory budget passed to "
                         "GPUWindowChecker.check_batch. Default: 4096 on GPU, "
                         "512 on CPU. Lower (e.g. 1024) for K20's 5 GB VRAM.")
    ap.add_argument("--assemble", action="store_true",
                    help="Instead of running shards, assemble completed ones")
    ap.add_argument("--out", type=str, default="mk_result.json")
    args = ap.parse_args()

    # Ensure checkpoint-dir exists before any cache writes
    Path(args.checkpoint_dir).mkdir(parents=True, exist_ok=True)

    # Load inputs
    print(f"[setup] loading inputs from {INPUT_PATH}", flush=True)
    z = json.load(open(INPUT_PATH))
    R8 = np.array(z["R8"]); RA = R8[:, :4]; RP = R8[:, 4:]
    eq = np.array(z["eq"]); NW = eq[:, :4]; bW = eq[:, 4]
    GAM = np.array(z["GAM_real"]) + 1j * np.array(z["GAM_imag"])
    rin = float(z["rin"])
    inv = json.load(open(INVARIANTS_PATH))["table"]

    # Pre-load reducer, window checker, Clifford weights
    print(f"[setup] building permutation table (14400 x 240)...", flush=True)
    perms = REDUCER.build_permutation_table(R8,
        cache_path=str(Path(args.checkpoint_dir) / "perms_14400x240.npy"))
    print(f"[setup] building pair-sum table...", flush=True)
    pair_sum_table = build_pair_sum_table(R8)
    print(f"[setup] precomputing per-root Clifford matrices...", flush=True)
    G_per_root = precompute_G_per_root(RA, GAM)

    # Patch BFS
    print(f"[setup] enumerating patch sites (max_x2={args.max_x2})...", flush=True)
    sites_by_class = bfs_site_classes(RA, RP, NW, bW, rin, args.max_x2, inv,
        cache_path=str(Path(args.checkpoint_dir) / f"sites_max_x2_{int(args.max_x2)}.npz"))
    print(f"[setup] classes on patch: {len(sites_by_class)}", flush=True)

    inputs_pack = dict(R8=R8, RA=RA, RP=RP, NW=NW, bW=bW, rin=rin,
                       GAM=GAM, G_per_root=G_per_root,
                       sites_by_class=sites_by_class)

    # Assembly mode: collect per-shard results and verify P2
    if args.assemble:
        result = assemble(args.checkpoint_dir, args.k, inv, inputs_pack)
        with open(args.out, "w") as f:
            json.dump(result, f, indent=1, default=str)
        print(f"[assemble] wrote {args.out}")
        return

    # Shard enumeration mode
    shards = parse_shard_list(args.shard_list) if args.shard_list else list(range(240))
    print(f"[run] shards: {len(shards)} (a_1 in {shards[:5]}...{shards[-5:] if len(shards)>5 else ''})",
          flush=True)

    # Pin CuPy device if requested
    if args.gpu_id >= 0:
        try:
            import cupy
            cupy.cuda.Device(args.gpu_id).use()
            print(f"[run] pinned to CuPy device {args.gpu_id}", flush=True)
        except ImportError:
            print(f"[run] WARNING: --gpu-id {args.gpu_id} requested but cupy not available; "
                  "falling back to CPU", flush=True)
        except Exception as e:
            print(f"[run] WARNING: device pin failed ({e!r}); continuing", flush=True)

    # Build the GPU window checker once
    checker = WIN.GPUWindowChecker(sites_by_class, NW, bW, prefer_gpu=True)
    print(f"[run] GPUWindowChecker backend = {checker.backend}", flush=True)

    # Run each shard
    ck = Path(args.checkpoint_dir)
    for a1 in shards:
        shard_dir = ck / f"shard_{a1:03d}"
        run_shard(a1, args.k, args.max_x2, R8, G_per_root, perms, checker,
                   pair_sum_table, inputs_pack, shard_dir,
                   batch_size=args.batch_size,
                   max_batches=args.max_batches,
                   gpu_mem_budget_mb=args.gpu_mem_budget_mb)


if __name__ == "__main__":
    main()
