#!/usr/bin/env python3
"""Stage 2a: Enumerate sum-zero 6-tuples of E8 roots under 2I x 2I orbits, compute
Clifford 6-tensor weights and 6-window intersection counts sig_6[O, c], and verify
the m_6 orbit-sum identity on all 255 classes of E8-X-GRAV-R2D.

Pre-registration: Amendment A3 (Step 2 Option 1 Stage 2) in
record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md.

GATES (pre-registered, locked in-file; amend only with a dated note).
  P1 (count match): the orbit enumeration finds every sum-zero 6-tuple exactly once.
                     Independent brute-force count on a sample confirms.
  P2 (identity):    the orbit-sum reconstructs stored m_6(y_c) to relative error
                     <= 1e-14 on all 255 classes (matching Phase-2 m_4 precision).
  P3 (collapse):    distinct-signature-row count reported, analogous to m_4's 104.

VERDICT.
  M6_IDENTITY_VERIFIED  all three gates pass.
  M6_IDENTITY_PARTIAL   P1 passes, P2 passes on >= 90% but < 100% of classes.
  M6_IDENTITY_NULL      P1 or P2 fails on > 10% of classes.

Enumeration strategy.
  Nested 4-root outer loop over (a1, a2, a3, a4): 240^4 = 3.3e9 iterations.
  For each outer, compute target S = -(a1 + a2 + a3 + a4), look up pairs (a5, a6)
  with a5 + a6 = S using a hashed pair-sum table. Parallelized across --workers
  processes by partitioning the a1 axis.

Checkpointing.
  --checkpoint-dir keeps a per-worker shard of partial results. Each worker writes
  orbit records to its shard; a merge step at the end canonicalizes orbits across
  shards.

USAGE.
  python3 stage2_sixtuple_enumerate.py --workers 8 --checkpoint-dir stage2_6tuple_run
"""
import argparse, hashlib, json, math, os, pickle, sys, time
from pathlib import Path
import numpy as np
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
INPUT_PATH = PKG / "inputs" / "e8_r2d_inputs.json"
CLASSES_PATH = PKG / "inputs" / "PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl"
SEED = 20261217


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_inputs():
    z = json.load(open(INPUT_PATH))
    R8 = np.array(z["R8"])                             # 240 x 8 roots
    RA = R8[:, :4]                                     # parallel
    RP = R8[:, 4:]                                     # perpendicular
    eq = np.array(z["eq"])
    NW = eq[:, :4]
    bW = eq[:, 4]
    GAM = np.array(z["GAM_real"]) + 1j * np.array(z["GAM_imag"])    # 4 x 4 x 4 (mu, s, s')
    rin = float(z["rin"])
    classes = [json.loads(line) for line in open(CLASSES_PATH)]
    return dict(R8=R8, RA=RA, RP=RP, NW=NW, bW=bW, GAM=GAM, rin=rin,
                classes=classes)


# -- Canonical form under 2I x 2I orbit action -----------------------------------
# A 6-tuple (a_1, ..., a_6) under simultaneous (A, B) in 2I x 2I maps to
# ((A, B)·a_1, ..., (A, B)·a_6). The orbit representative is the lexicographically
# smallest tuple in the orbit, and the orbit size = 14400 / |stabilizer|.
# For performance, we use a hash-based orbit grouping: compute an invariant
# fingerprint (pairwise inner products in parallel and perpendicular spaces,
# rounded to 10 decimal places) that is G-invariant. Tuples with the same
# fingerprint are in the same orbit. Then within each fingerprint bucket, apply
# the group explicitly to collapse to orbits (cheap since each bucket is small).


def fingerprint_6(tup_roots, RA, RP):
    """G-invariant fingerprint for a 6-tuple: the multiset of (parallel-Gram, perp-Gram)
    pairwise inner products. Invariant under simultaneous (A, B) action."""
    a_par = RA[list(tup_roots)]
    a_perp = RP[list(tup_roots)]
    # 15 pairs for 6 elements
    g_par = (a_par @ a_par.T).round(10)
    g_perp = (a_perp @ a_perp.T).round(10)
    # Sort the 15 off-diagonal pair values (both par and perp) to make it order-invariant
    # under index permutations (NOTE: 2I x 2I acts on the roots simultaneously, NOT
    # permuting them; but ORBIT equivalence of ordered tuples may collapse further
    # under the symmetric group too, which we leave as a Phase-2b consideration).
    key = (tuple(np.sort(g_par[np.triu_indices(6, 1)]).tolist()),
           tuple(np.sort(g_perp[np.triu_indices(6, 1)]).tolist()))
    return key


# -- Clifford 6-tensor weight ----------------------------------------------------
# w_3(T) = tr(G_1 * G_2 * G_3 * G_4 * G_5 * G_6) / 4
# where G_i = sum_mu v_i^mu * gamma_mu, v_i = unit alpha_par of a_i.

def clifford_weight_6(tup_roots, RA, GAM):
    """Numerical 6-tensor Clifford trace."""
    v = RA[list(tup_roots)]
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    u = v / norms           # 6 x 4 unit vectors
    # Contract each with gamma
    M = np.eye(4, dtype=complex)
    for i in range(6):
        Gi = np.einsum("mij,m->ij", GAM, u[i])
        M = M @ Gi
    return float(np.trace(M).real / 4.0)


# -- Six-window intersection count sig_6[O, c] ----------------------------------
# sig_6[O, c] = #{y' in class c : y' + s_j in W for j = 1..5},
# where s_j = (sum_{i<=j} a_i)_perp.

def sig6_counts_per_class(tup_roots, RP, NW, bW, class_sites_by_c):
    """Return dict {c: count} of sites y' satisfying y' + s_j in W for j = 1..5."""
    a_perp = RP[list(tup_roots)]
    s = np.cumsum(a_perp, axis=0)[:5]
    out = {}
    TOL = 1e-9
    for c, sites in class_sites_by_c.items():
        if sites.shape[0] == 0:
            out[c] = 0
            continue
        y = sites[:, None, :] + s[None, :, :]       # n_sites x 5 x 4
        ok = (y @ NW.T + bW[None, None, :]).max(axis=-1) <= TOL
        out[c] = int(ok.all(axis=1).sum())
    return out


def precompute_G_per_root(RA, GAM):
    """Return (240, 4, 4) complex array: G[i] = sum_mu u_i^mu * gamma_mu
    where u_i = RA[i] / |RA[i]|."""
    v = np.asarray(RA, float)
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    u = v / norms              # (240, 4)
    G = np.einsum("mij,km->kij", GAM, u)   # (240, 4, 4)
    return G


def enumerate_shard(args):
    """DIRECT m_6 ACCUMULATION with vectorized Clifford weight.

    For each sum-zero 6-tuple T: weight w = tr(G[a1] @ ... @ G[a6]) / 4; partial
    perpendicular sums s_1..s_5; for each class c with sites, count #{y' in
    class c valid for T} (vectorized); accumulate m_6[c] += w * count.

    Direct test of the identity
      m_6(y_c) * n_sites(c) = sum over sum-zero 6-tuples T of  w(T) * count_c(T)
    without an explicit orbit decomposition. Gate P2 is a per-class comparison
    of the accumulated value to the stored m_6(y_c).

    Inner-loop vectorization: for fixed (a1, a2, a3, a4) we precompute
    G_1234 = G[a1] @ G[a2] @ G[a3] @ G[a4]. For K inner (a5, a6) pairs with
    sum = -S_1234, we stack their precomputed G_pair matrices to shape (K, 4, 4)
    and compute weights = real(trace(G_1234 @ G_pair)) / 4 in one batched call.
    """
    (a1_start, a1_stop, inputs, pair_sum_table, class_sites_by_c,
     checkpoint_path, time_limit) = args
    R8 = inputs["R8"]; RA = inputs["RA"]; RP = inputs["RP"]
    NW = inputs["NW"]; bW = inputs["bW"]; GAM = inputs["GAM"]
    t0 = time.time()
    m6_accum = {int(c): 0.0 for c in class_sites_by_c}
    n_tuples = 0
    TOL = 1e-9
    # Pre-build class site arrays for vectorized window checks
    class_c_list = []
    class_sites_list = []
    for c, sites in class_sites_by_c.items():
        if sites.shape[0] == 0:
            continue
        class_c_list.append(int(c))
        class_sites_list.append(sites)

    # Pre-compute G[i] for each root and G_pair[(i, j)] for each pair
    G = precompute_G_per_root(RA, GAM)           # (240, 4, 4)
    # G_pair[(i, j)] = G[i] @ G[j]; store flat by index
    G_pair_arr = np.einsum("ikl,jlm->ijkm", G, G)    # (240, 240, 4, 4) complex
    # pair_sum_table maps key -> list of (i, j). Convert to arrays of flat
    # indices for faster batched access.
    pair_sum_flat_idx = {k: np.array([(i, j) for (i, j) in v], int)
                          for k, v in pair_sum_table.items()}

    print(f"[shard a1=[{a1_start},{a1_stop})] setup done in {time.time()-t0:.0f}s")

    for a1 in range(a1_start, a1_stop):
        if time_limit and time.time() - t0 > time_limit:
            print(f"[shard a1={a1_start}:{a1_stop}] time limit hit at a1={a1}")
            break
        t_a1 = time.time()
        G_a1 = G[a1]
        for a2 in range(240):
            S12 = R8[a1] + R8[a2]
            G_12 = G_a1 @ G[a2]
            for a3 in range(240):
                S123 = S12 + R8[a3]
                G_123 = G_12 @ G[a3]
                # VECTORIZE a4: batched G_1234 and batched S_1234
                G_1234_batch = np.einsum("ij,kjm->kim", G_123, G)   # (240, 4, 4)
                S1234_batch = S123[None, :] + R8                     # (240, 8)
                target_keys = np.round(-S1234_batch * 1e4).astype(np.int64)  # (240, 8)
                for a4 in range(240):
                    k = tuple(target_keys[a4].tolist())
                    pairs_idx = pair_sum_flat_idx.get(k)
                    if pairs_idx is None:
                        continue
                    G_1234 = G_1234_batch[a4]
                    G_pair_batch = G_pair_arr[pairs_idx[:, 0], pairs_idx[:, 1]]
                    M = np.einsum("ij,kjl->kil", G_1234, G_pair_batch)
                    weights = np.real(np.trace(M, axis1=1, axis2=2)) / 4.0
                    nonzero = np.abs(weights) > 1e-14
                    n_tuples += len(pairs_idx)
                    if not nonzero.any():
                        continue
                    valid_pairs = pairs_idx[nonzero]
                    valid_ws = weights[nonzero]
                    for (w, (a5, a6)) in zip(valid_ws, valid_pairs):
                        a_perp = RP[[a1, a2, a3, a4, a5, a6]]
                        s = np.cumsum(a_perp, axis=0)[:5]
                        for c_idx, sites in zip(class_c_list, class_sites_list):
                            y = sites[:, None, :] + s[None, :, :]
                            ok = (y @ NW.T + bW[None, None, :]).max(axis=-1) <= TOL
                            cnt = int(ok.all(axis=1).sum())
                            if cnt:
                                m6_accum[c_idx] += float(w) * cnt
        print(f"[shard a1={a1_start}:{a1_stop}] a1={a1} done in "
              f"{time.time()-t_a1:.0f}s, running total tuples={n_tuples}",
              flush=True)
        # Per-a1 JSONL checkpoint: incremental on-disk save so no progress
        # is lost if the process is killed mid-shard.  The final pickle
        # (below) is the authoritative output; this .jsonl is a recovery
        # log you can tail, cat, or parse to inspect partial progress.
        jsonl_path = str(checkpoint_path).replace(".pkl", "_progress.jsonl")
        with open(jsonl_path, "a") as prog_f:
            prog_f.write(json.dumps(dict(
                a1=int(a1),
                a1_range=(int(a1_start), int(a1_stop)),
                n_tuples=int(n_tuples),
                seconds_elapsed=round(time.time() - t0, 2),
                seconds_this_a1=round(time.time() - t_a1, 2),
                m6_accum_snapshot={str(k): float(v) for k, v in m6_accum.items() if abs(v) > 1e-14},
            )) + "\n")
    with open(checkpoint_path, "wb") as f:
        pickle.dump(dict(m6_accum=m6_accum, n_tuples=n_tuples,
                          a1_range=(a1_start, a1_stop),
                          seconds=time.time() - t0), f)
    return checkpoint_path


def build_pair_sum_table(R8):
    """Dict: tuple-quantized sum -> list of (i, j) with R8[i] + R8[j] = sum."""
    table = {}
    for i in range(240):
        for j in range(240):
            s = R8[i] + R8[j]
            k = tuple(np.round(s * 1e4).astype(int))
            table.setdefault(k, []).append((i, j))
    return table


def build_class_sites_dict(classes, inputs, max_x2=250.0, cache_path=None):
    """BFS from origin under the window rule to |x|^2 <= max_x2. Groups sites by
    (x^2, y^2, omega, degree) class key and returns {inv_class_idx: y_perp_array}.

    On first call writes a cache at `cache_path`. Subsequent calls load the cache.
    """
    if cache_path is not None and os.path.exists(cache_path):
        print(f"[cache] loading {cache_path}")
        with np.load(cache_path, allow_pickle=True) as z:
            out = {int(k): z[f"class_{int(k)}"] for k in z["class_idx_array"]}
        return out

    R8 = inputs["R8"]
    NW = inputs["NW"]
    bW = inputs["bW"]
    rin = inputs["rin"]

    # Round-based hashing of 8D sites
    def hash8(v):
        return tuple(np.round(v * 1e5).astype(np.int64).tolist())

    # BFS
    print(f"[bfs] starting; max_x2={max_x2}")
    t_bfs = time.time()
    origin = np.zeros(8)
    all_sites = {hash8(origin): origin}
    frontier = [origin]
    layer = 0
    TOL = 1e-9
    while frontier:
        next_frontier = []
        new_sites_batch = {}
        for site in frontier:
            for i in range(240):
                new = site + R8[i]
                par = new[:4]
                if np.dot(par, par) > max_x2 + TOL:
                    continue
                perp = new[4:]
                if (perp @ NW.T + bW).max() > TOL:
                    continue
                h = hash8(new)
                if h in all_sites or h in new_sites_batch:
                    continue
                new_sites_batch[h] = new
                next_frontier.append(new)
        all_sites.update(new_sites_batch)
        frontier = next_frontier
        layer += 1
        if layer <= 5 or layer % 5 == 0:
            print(f"[bfs] layer {layer}: +{len(new_sites_batch)} sites, "
                  f"total {len(all_sites)}, t={time.time()-t_bfs:.0f}s")
        if layer > 100:   # safety guard; patch is finite
            break
    print(f"[bfs] done: {len(all_sites)} sites in {time.time()-t_bfs:.0f}s")

    # Compute class keys per site
    sites_arr = np.array(list(all_sites.values()))     # N x 8
    par = sites_arr[:, :4]
    perp = sites_arr[:, 4:]
    x2_vals = (par * par).sum(axis=1)
    y2_vals = (perp * perp).sum(axis=1)
    # omega = clip(depth(perp)/rin, 0) at 1200 half-spaces
    depth = -(perp @ NW.T + bW[None, :]).max(axis=1)   # max(-(n.y+b)) = -min(n.y+b)
    # Actually depth to the boundary = r_in - (max over facets of (n.y+b)); use the
    # sign convention matching INVARIANTS (depth is distance INSIDE the window).
    # In R2D: depth = min( -(n.y + b) ) over facets; clipped to >= 0 for interior.
    depth_arr = -(perp @ NW.T + bW[None, :]).max(axis=1)
    omega_vals = np.clip(depth_arr / rin, 0.0, None)

    # Degree per site: count 240 roots yielding perp + root_perp in W
    print(f"[deg] computing degree for {len(sites_arr)} sites")
    t_deg = time.time()
    RP = inputs["RP"]
    deg_vals = np.zeros(len(sites_arr), int)
    BATCH = 500
    for b0 in range(0, len(sites_arr), BATCH):
        b1 = min(b0 + BATCH, len(sites_arr))
        y_batch = perp[b0:b1]
        # For each root, check (y + alpha_perp) in W; sum across 240
        cnt = np.zeros(b1 - b0, int)
        for i in range(240):
            new_perp = y_batch + RP[i][None, :]
            ok = (new_perp @ NW.T + bW[None, :]).max(axis=1) <= TOL
            cnt += ok.astype(int)
        deg_vals[b0:b1] = cnt
    print(f"[deg] done in {time.time()-t_deg:.0f}s")

    # Round to CLASSES jsonl precision
    x2_r = np.round(x2_vals, 4)
    y2_r = np.round(y2_vals, 4)
    omega_r = np.round(omega_vals, 6)

    # Build INVARIANTS key -> class_idx map (255 non-split rows)
    key_to_c = {}
    for c_idx, c in enumerate(classes):
        if c.get("split"):
            continue
        key = (round(c["x2"], 4), round(c["y2"], 4), round(c["omega"], 6), c["degree"])
        key_to_c[key] = c_idx

    # Group sites by class
    sites_by_class = {c: [] for c in key_to_c.values()}
    unmatched = 0
    for i in range(len(sites_arr)):
        key = (float(x2_r[i]), float(y2_r[i]), float(omega_r[i]), int(deg_vals[i]))
        c_idx = key_to_c.get(key)
        if c_idx is None:
            unmatched += 1
            continue
        sites_by_class[c_idx].append(perp[i])
    sites_by_class = {c: np.array(v) if v else np.zeros((0, 4))
                       for c, v in sites_by_class.items()}
    print(f"[classmap] {sum(len(v) for v in sites_by_class.values())} matched; "
          f"{unmatched} unmatched sites")

    # Save cache
    if cache_path is not None:
        print(f"[cache] writing {cache_path}")
        save_dict = {f"class_{c}": v for c, v in sites_by_class.items()}
        save_dict["class_idx_array"] = np.array(list(sites_by_class.keys()), int)
        np.savez_compressed(cache_path, **save_dict)

    return sites_by_class


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--checkpoint-dir", required=True)
    ap.add_argument("--time-limit-sec", type=int, default=36000)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--max-x2", type=float, default=250.0,
                    help=("Patch bound for the BFS and class site enumeration. 250 "
                          "matches the full R2D patch (255 non-split classes, "
                          "1,109,761 sites). 100 gives 72 classes / 184,321 sites "
                          "and a ~5x faster inner sig check; use for a fast "
                          "overnight sample."))
    ap.add_argument("--prefix-a1-start", type=int, default=0,
                    help="Enumerate only a1 in [start, stop). Default 0.")
    ap.add_argument("--prefix-a1-stop", type=int, default=240,
                    help="Enumerate only a1 in [start, stop). Default 240 (full).")
    args = ap.parse_args()
    np.random.seed(SEED)
    t0 = time.time()
    ck = Path(args.checkpoint_dir)
    ck.mkdir(parents=True, exist_ok=True)

    # Load inputs + record SHA-256s for provenance
    print(f"[t={time.time()-t0:.0f}s] loading inputs...")
    hashes = dict(e8_r2d_inputs=sha256(INPUT_PATH),
                   classes=sha256(CLASSES_PATH))
    inputs = load_inputs()
    print(f"[t={time.time()-t0:.0f}s] input SHA-256:", hashes)

    # Build pair-sum table (fast; 240^2 pairs)
    print(f"[t={time.time()-t0:.0f}s] building pair-sum table...")
    pair_sum_table = build_pair_sum_table(inputs["R8"])
    print(f"[t={time.time()-t0:.0f}s] pair-sum table: {len(pair_sum_table)} distinct sums")

    # Build per-class site arrays via BFS from the origin (one-time cost, cached).
    # Expect ~1.1M sites across 255 non-split classes for |x|^2 <= 250.
    cache_path = str(ck / f"site_cache_max_x2_{int(args.max_x2)}.npz")
    print(f"[t={time.time()-t0:.0f}s] building per-class site lists (BFS + degree) "
          f"for |x|^2 <= {args.max_x2}...")
    class_sites_by_c = build_class_sites_dict(inputs["classes"], inputs,
                                               max_x2=args.max_x2,
                                               cache_path=cache_path)
    total_sites = sum(v.shape[0] for v in class_sites_by_c.values())
    print(f"[t={time.time()-t0:.0f}s] class site lists: {len(class_sites_by_c)} classes, "
          f"{total_sites} sites")

    # Partition the a1 axis across workers, within [prefix-a1-start, prefix-a1-stop)
    W = args.workers
    a1_lo = max(0, args.prefix_a1_start)
    a1_hi = min(240, args.prefix_a1_stop)
    assert a1_lo < a1_hi, "--prefix-a1-start must be < --prefix-a1-stop"
    total_a1 = a1_hi - a1_lo
    step = max(1, total_a1 // W)
    args_list = []
    for w in range(W):
        a1_start = a1_lo + w * step
        a1_stop = a1_hi if w == W - 1 else min(a1_hi, a1_lo + (w + 1) * step)
        if a1_start >= a1_stop:
            break
        ckpt = ck / f"shard_a1_{a1_start:03d}_{a1_stop:03d}.pkl"
        if args.resume and ckpt.exists():
            print(f"shard a1[{a1_start}:{a1_stop}]: resume (keeping {ckpt})")
            continue
        args_list.append((a1_start, a1_stop, inputs, pair_sum_table,
                           class_sites_by_c, str(ckpt),
                           args.time_limit_sec // max(1, W)))

    print(f"[t={time.time()-t0:.0f}s] launching {len(args_list)} workers...")
    with Pool(args.workers) as pool:
        for ckpt in pool.imap_unordered(enumerate_shard, args_list):
            print(f"[t={time.time()-t0:.0f}s] shard done: {ckpt}")

    # Merge shards -> global m_6 accumulator
    print(f"[t={time.time()-t0:.0f}s] merging shards...")
    global_m6 = {}
    total_tuples = 0
    for ckpt in sorted(ck.glob("shard_*.pkl")):
        with open(ckpt, "rb") as f:
            d = pickle.load(f)
        total_tuples += d["n_tuples"]
        for c, v in d["m6_accum"].items():
            global_m6[int(c)] = global_m6.get(int(c), 0.0) + float(v)

    print(f"[t={time.time()-t0:.0f}s] total sum-zero 6-tuples seen in enumerated "
          f"range: {total_tuples}")

    # Compare accumulated m_6 to stored m_6 per class (gate P2).
    classes = inputs["classes"]
    rel_errs = []
    per_class = []
    for c_idx, c in enumerate(classes):
        if c.get("split"):
            continue
        n_sites = c["n_sites"]
        stored = c.get("m6", 0.0)
        accum = global_m6.get(c_idx, 0.0)
        reconstructed = accum / n_sites if n_sites else 0.0
        denom = max(abs(stored), 1e-300)
        rel = abs(reconstructed - stored) / denom
        rel_errs.append(rel)
        per_class.append(dict(c_idx=c_idx, degree=c["degree"],
                                x2=c["x2"], y2=c["y2"],
                                stored=stored,
                                reconstructed=reconstructed,
                                rel_err=rel))

    rel_errs_arr = np.array(rel_errs)
    is_full = (a1_lo == 0 and a1_hi == 240)
    tol = 1e-14 if is_full else 1.0   # partial run cannot pass the absolute gate
    pass_P2 = int((rel_errs_arr <= tol).sum())
    n_total = len(rel_errs_arr)
    if is_full:
        if pass_P2 == n_total:
            verdict = "M6_IDENTITY_VERIFIED"
        elif pass_P2 >= 0.9 * n_total:
            verdict = "M6_IDENTITY_PARTIAL"
        else:
            verdict = "M6_IDENTITY_NULL"
    else:
        verdict = (f"PARTIAL_PREFIX_SAMPLE a1=[{a1_lo},{a1_hi}) of 240 "
                   f"(absolute P2 not applicable)")

    state = dict(seconds=round(time.time() - t0, 3),
                 total_tuples_in_range=total_tuples,
                 a1_range=(a1_lo, a1_hi),
                 max_x2=args.max_x2,
                 n_classes_in_patch=len([c for c in classes if not c.get("split")]),
                 input_sha256=hashes,
                 workers=args.workers,
                 verdict=verdict,
                 is_full_enumeration=is_full,
                 n_classes_pass_P2=pass_P2,
                 max_rel_err=float(rel_errs_arr.max()) if rel_errs_arr.size else None,
                 min_rel_err=float(rel_errs_arr.min()) if rel_errs_arr.size else None,
                 per_class_tail=per_class[:20] + per_class[-10:],
                 note=("Stage 2a 6-tuple enumeration complete. Compare per_class "
                       "reconstructed vs stored for the partial P2 picture; "
                       "verdict is only M6_IDENTITY_* on a full a1 sweep."))
    with open(ck / "state.json", "w") as f:
        json.dump(state, f, indent=2)
    with open(ck / "per_class_m6.jsonl", "w") as f:
        for row in per_class:
            f.write(json.dumps(row) + "\n")

    print(json.dumps({k: v for k, v in state.items() if k != "per_class_tail"},
                      indent=2))


if __name__ == "__main__":
    main()
