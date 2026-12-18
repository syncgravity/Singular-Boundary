#!/usr/bin/env python3
"""Stage 2b: Enumerate sum-zero 8-tuples of E8 roots under 2I x 2I orbits, compute
Clifford 8-tensor weights and 8-window intersection counts sig_8[O, c], and verify
the m_8 orbit-sum identity on all 255 classes.

Pre-registration: Amendment A3 (Step 2 Option 1 Stage 2b) in
record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md.

PRE-CONDITION. Run only after Stage 2a (6-tuple) has verdict M6_IDENTITY_VERIFIED.
If 2a gives NULL or PARTIAL, this script's result adds no information — the ansatz
itself is not holding at the class-moment level.

GATES. Same shape as Stage 2a: P1 (count match), P2 (identity <= 1e-14 rel err on
all classes), P3 (signature-collapse count).

COMPUTE. Much larger than 2a. Sum-zero 8-tuple count ~ 10^11; orbit count ~ 10^8.
Expect workstation-scale (32+ cores, 128 GB RAM), 24-72 hours. For an initial
feasibility test, run with --sample-mode to enumerate only orbits accessible from
a bounded first-two-root prefix.

USAGE.
  python3 stage2_eighttuple_enumerate.py --workers 16 --checkpoint-dir stage2_8tuple_run
  python3 stage2_eighttuple_enumerate.py --workers 4 --checkpoint-dir stage2_8tuple_run \\
      --sample-mode --prefix-pairs 100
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
    R8 = np.array(z["R8"])
    RA = R8[:, :4]; RP = R8[:, 4:]
    eq = np.array(z["eq"])
    NW = eq[:, :4]; bW = eq[:, 4]
    GAM = np.array(z["GAM_real"]) + 1j * np.array(z["GAM_imag"])
    classes = [json.loads(line) for line in open(CLASSES_PATH)]
    return dict(R8=R8, RA=RA, RP=RP, NW=NW, bW=bW, GAM=GAM, classes=classes)


def fingerprint_8(tup_roots, RA, RP):
    """G-invariant fingerprint for an 8-tuple."""
    a_par = RA[list(tup_roots)]
    a_perp = RP[list(tup_roots)]
    g_par = (a_par @ a_par.T).round(10)
    g_perp = (a_perp @ a_perp.T).round(10)
    return (tuple(np.sort(g_par[np.triu_indices(8, 1)]).tolist()),
            tuple(np.sort(g_perp[np.triu_indices(8, 1)]).tolist()))


def clifford_weight_8(tup_roots, RA, GAM):
    v = RA[list(tup_roots)]
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    u = v / norms
    M = np.eye(4, dtype=complex)
    for i in range(8):
        Gi = np.einsum("mij,m->ij", GAM, u[i])
        M = M @ Gi
    return float(np.trace(M).real / 4.0)


def sig8_counts_per_class(tup_roots, RP, NW, bW, class_sites_by_c):
    """sig_8[O, c] = #{y' in class c : y' + s_j in W for j = 1..7}."""
    a_perp = RP[list(tup_roots)]
    s = np.cumsum(a_perp, axis=0)[:7]
    out = {}
    for c, sites in class_sites_by_c.items():
        y = sites + s[None, :, :]
        ok = ((y @ NW.T + bW[None, None, :]).max(axis=-1) <= 1e-12)
        out[c] = int(ok.all(axis=1).sum())
    return out


def enumerate_shard_8(args):
    """One worker's share of (a1, a2) pairs."""
    (prefix_pairs, inputs, pair_sum_table, class_sites_by_c,
     checkpoint_path, time_limit) = args
    R8 = inputs["R8"]; RA = inputs["RA"]; RP = inputs["RP"]
    NW = inputs["NW"]; bW = inputs["bW"]; GAM = inputs["GAM"]
    t0 = time.time()
    orbits_seen = {}
    n_tuples = 0
    for (a1, a2) in prefix_pairs:
        if time_limit and time.time() - t0 > time_limit:
            break
        S12 = R8[a1] + R8[a2]
        for a3 in range(240):
            for a4 in range(240):
                S1234 = S12 + R8[a3] + R8[a4]
                for a5 in range(240):
                    for a6 in range(240):
                        S123456 = S1234 + R8[a5] + R8[a6]
                        target = -S123456
                        k = tuple(np.round(target * 1e4).astype(int))
                        pairs = pair_sum_table.get(k)
                        if not pairs:
                            continue
                        for (a7, a8) in pairs:
                            tup = (a1, a2, a3, a4, a5, a6, a7, a8)
                            n_tuples += 1
                            fp = fingerprint_8(tup, RA, RP)
                            rec = orbits_seen.get(fp)
                            if rec is None:
                                w = clifford_weight_8(tup, RA, GAM)
                                if abs(w) < 1e-14:
                                    orbits_seen[fp] = dict(count=1, canonical=tup, w=0.0,
                                                            sig={})
                                    continue
                                sig = sig8_counts_per_class(tup, RP, NW, bW, class_sites_by_c)
                                orbits_seen[fp] = dict(count=1, canonical=tup, w=w, sig=sig)
                            else:
                                rec["count"] += 1
    with open(checkpoint_path, "wb") as f:
        pickle.dump(dict(orbits=orbits_seen, n_tuples=n_tuples,
                          prefix_pairs=prefix_pairs,
                          seconds=time.time() - t0), f)
    return checkpoint_path


def build_pair_sum_table(R8):
    table = {}
    for i in range(240):
        for j in range(240):
            s = R8[i] + R8[j]
            k = tuple(np.round(s * 1e4).astype(int))
            table.setdefault(k, []).append((i, j))
    return table


def build_class_sites_dict(classes, inputs):
    """STUB: fill from BFS cache (see stage2_sixtuple_enumerate.py note)."""
    return {}


def main():
    ap = argparse.ArgumentParser(
        description="Stage 2b: 8-tuple orbit-sum enumeration. "
                    "COMPUTE SCALE IS WORKSTATION-DAYS even in sample mode. "
                    "REQUIRES --i-know-this-takes-days to actually run."
    )
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--checkpoint-dir", required=True)
    ap.add_argument("--time-limit-sec", type=int, default=86400)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--sample-mode", action="store_true",
                    help="Enumerate only a bounded subset of (a1, a2) prefixes.")
    ap.add_argument("--prefix-pairs", type=int, default=None,
                    help="In sample mode, how many (a1, a2) prefix pairs to cover.")
    ap.add_argument("--i-know-this-takes-days", action="store_true",
                    help="REQUIRED safety flag.  The 8-tuple enumeration is "
                         "~10^3x larger than the 6-tuple one and is a "
                         "workstation-days task even in sample mode.  Pass "
                         "this flag to confirm you intended to run this "
                         "script and NOT the 6-tuple script, which is in the "
                         "same directory with an adjacent name.")
    args = ap.parse_args()

    # Safety guard: refuse to run without the explicit acknowledgment flag.
    # This exists because the 6-tuple and 8-tuple scripts have adjacent names
    # in the same directory; previous attempts accidentally launched this one
    # thinking it was the 6-tuple shell, losing an overnight run before the
    # user realised the mistake.
    if not args.i_know_this_takes_days:
        print("ERROR: Stage 2b (8-tuple enumeration) is a workstation-days task.",
              file=sys.stderr)
        print("Even in sample mode, expect 24-72 hours on 16+ cores.",
              file=sys.stderr)
        print("If you MEANT to run the 6-tuple shell instead, use:",
              file=sys.stderr)
        print("    stage2_sixtuple_enumerate.py", file=sys.stderr)
        print("To proceed with the 8-tuple run anyway, re-invoke with",
              file=sys.stderr)
        print("    --i-know-this-takes-days", file=sys.stderr)
        sys.exit(2)
    np.random.seed(SEED)
    t0 = time.time()
    ck = Path(args.checkpoint_dir)
    ck.mkdir(parents=True, exist_ok=True)

    hashes = dict(e8_r2d_inputs=sha256(INPUT_PATH),
                   classes=sha256(CLASSES_PATH))
    inputs = load_inputs()

    pair_sum_table = build_pair_sum_table(inputs["R8"])
    class_sites_by_c = build_class_sites_dict(inputs["classes"], inputs)

    # Prefix-pair assignment to workers
    all_prefix_pairs = [(a1, a2) for a1 in range(240) for a2 in range(240)]
    if args.sample_mode:
        if args.prefix_pairs is None:
            args.prefix_pairs = 256
        np.random.seed(SEED)
        idx = np.random.choice(len(all_prefix_pairs), args.prefix_pairs, replace=False)
        all_prefix_pairs = [all_prefix_pairs[i] for i in idx]
    W = args.workers
    chunk = max(1, len(all_prefix_pairs) // W)
    shard_assignments = [all_prefix_pairs[i:i + chunk] for i in range(0, len(all_prefix_pairs), chunk)]
    shard_assignments = shard_assignments[:W]

    args_list = []
    for w, prefix_pairs in enumerate(shard_assignments):
        ckpt = ck / f"shard_{w:03d}.pkl"
        if args.resume and ckpt.exists():
            continue
        args_list.append((prefix_pairs, inputs, pair_sum_table,
                           class_sites_by_c, str(ckpt),
                           args.time_limit_sec // max(1, W)))

    with Pool(args.workers) as pool:
        for ckpt in pool.imap_unordered(enumerate_shard_8, args_list):
            print(f"[t={time.time()-t0:.0f}s] shard done: {ckpt}")

    # Merge shards and write orbit_sums.jsonl
    global_orbits = {}
    total_tuples = 0
    for ckpt in sorted(ck.glob("shard_*.pkl")):
        with open(ckpt, "rb") as f:
            d = pickle.load(f)
        total_tuples += d["n_tuples"]
        for fp, rec in d["orbits"].items():
            g = global_orbits.get(fp)
            if g is None:
                global_orbits[fp] = rec
            else:
                g["count"] += rec["count"]
                for c, n in rec["sig"].items():
                    g["sig"][c] = g["sig"].get(c, 0) + n

    with open(ck / "orbit_sums.jsonl", "w") as f:
        for fp, rec in global_orbits.items():
            row = dict(canonical=list(rec["canonical"]), count=rec["count"],
                        weight=rec["w"],
                        sig={int(c): int(n) for c, n in rec["sig"].items()})
            f.write(json.dumps(row) + "\n")

    state = dict(seconds=round(time.time() - t0, 3),
                 total_tuples=total_tuples,
                 n_orbits=len(global_orbits),
                 input_sha256=hashes,
                 workers=args.workers,
                 sample_mode=args.sample_mode,
                 note=("Stage 2b 8-tuple enumeration complete. Run "
                       "stage2_verify_mk_identity.py --k 4 to check P2."))
    with open(ck / "state.json", "w") as f:
        json.dump(state, f, indent=2)
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()
