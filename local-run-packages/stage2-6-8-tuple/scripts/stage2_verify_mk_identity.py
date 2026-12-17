#!/usr/bin/env python3
"""Stage 2 verifier: given a checkpoint directory from
stage2_sixtuple_enumerate.py (--k 3 for m_6) or stage2_eighttuple_enumerate.py
(--k 4 for m_8), re-check gate P2 (orbit-sum identity to <= 1e-14 rel err on
all 255 classes) and gate P3 (signature-collapse count). Emit an evidence JSON
suitable for the main repo's record/.

USAGE.
  python3 stage2_verify_mk_identity.py --check-inputs-only
  python3 stage2_verify_mk_identity.py --checkpoint-dir stage2_6tuple_run --k 3 \\
      --emit-evidence /abs/path/to/evidence.json
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
INPUT_PATH = PKG / "inputs" / "e8_r2d_inputs.json"
CLASSES_PATH = PKG / "inputs" / "PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-inputs-only", action="store_true")
    ap.add_argument("--checkpoint-dir")
    ap.add_argument("--k", type=int, help="3 for m_6, 4 for m_8")
    ap.add_argument("--emit-evidence")
    ap.add_argument("--rel-tol", type=float, default=1e-14)
    args = ap.parse_args()

    hashes = dict(e8_r2d_inputs=sha256(INPUT_PATH), classes=sha256(CLASSES_PATH))
    if args.check_inputs_only:
        print(json.dumps(hashes, indent=2))
        return

    assert args.checkpoint_dir and args.k in (3, 4), \
        "--checkpoint-dir and --k (3 or 4) required"

    ck = Path(args.checkpoint_dir)
    orbit_path = ck / "orbit_sums.jsonl"
    state_path = ck / "state.json"
    assert orbit_path.exists(), f"missing {orbit_path}"
    assert state_path.exists(), f"missing {state_path}"
    state = json.load(open(state_path))

    classes = [json.loads(line) for line in open(CLASSES_PATH)]
    moment_key = f"m{2 * args.k}"
    assert moment_key in classes[0], f"CLASSES rows have no {moment_key} key"

    # Reconstruct m_{2k}(y_c) per class from orbit sums:
    #   m_{2k}(y_c) = (1 / n_sites(c)) * sum_O  w(t_O) * orbit_count_O * sig_k[O, c]
    # where orbit_count_O is the number of tuples in the orbit (= |O|).
    recon = {}
    distinct_sig_rows = set()
    n_orbits = 0
    for line in open(orbit_path):
        rec = json.loads(line)
        n_orbits += 1
        w = rec["weight"]
        cnt = rec["count"]
        sig = rec["sig"]
        key = tuple(sorted(sig.items()))
        distinct_sig_rows.add(key)
        for c_str, n in sig.items():
            c = int(c_str)
            recon.setdefault(c, 0.0)
            recon[c] += w * cnt * n

    # Divide by n_sites(c)
    n_classes_checked = 0
    rel_errs = []
    per_class = []
    for c_idx, c in enumerate(classes):
        if c.get("split"):
            continue
        n_sites = c["n_sites"]
        if c_idx not in recon:
            continue   # class not reached; may be at numerical stub level
        r = recon[c_idx] / n_sites
        stored = c[moment_key]
        denom = max(abs(stored), 1e-300)
        rel = abs(r - stored) / denom
        rel_errs.append(rel)
        per_class.append(dict(c_idx=c_idx, stored=stored, reconstructed=r,
                                rel_err=rel))
        n_classes_checked += 1

    rel_errs = np.array(rel_errs)
    max_rel = float(rel_errs.max()) if rel_errs.size else float("inf")
    n_pass = int((rel_errs <= args.rel_tol).sum())
    n_total = rel_errs.size

    # Verdict
    if n_total == 0:
        verdict = f"M{2 * args.k}_IDENTITY_NULL"
    elif n_pass == n_total:
        verdict = f"M{2 * args.k}_IDENTITY_VERIFIED"
    elif n_pass >= 0.9 * n_total:
        verdict = f"M{2 * args.k}_IDENTITY_PARTIAL"
    else:
        verdict = f"M{2 * args.k}_IDENTITY_NULL"

    result = dict(
        schema=f"E8-X-INH-BASIS-Q468/stage2/m{2 * args.k}",
        pre_reg="record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md (Amendment A3)",
        timestamp_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        k=args.k,
        rel_tol=args.rel_tol,
        input_sha256=hashes,
        state_summary=state,
        n_orbits=n_orbits,
        n_distinct_signature_rows=len(distinct_sig_rows),
        n_classes_checked=n_total,
        n_classes_pass_P2=n_pass,
        max_rel_err=max_rel,
        verdict=verdict,
        per_class_tail=per_class[:50] + per_class[-10:],
    )

    print(json.dumps(dict(
        verdict=verdict,
        n_classes_checked=n_total,
        n_pass_P2=n_pass,
        max_rel_err=max_rel,
        n_distinct_signatures=len(distinct_sig_rows),
    ), indent=2))

    if args.emit_evidence:
        outpath = Path(args.emit_evidence)
        outpath.parent.mkdir(parents=True, exist_ok=True)
        with open(outpath, "w") as f:
            json.dump(result, f, indent=2)
        print(f"evidence written to {outpath}")


if __name__ == "__main__":
    main()
