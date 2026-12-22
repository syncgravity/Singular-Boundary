#!/usr/bin/env python3
"""End-to-end calibration run for Stage 2 orbit-sum identity on a small patch
(dev item 4 of the vast.ai setup plan).

PURPOSE.  Before committing days of GPU time to the full patch, run the
complete pipeline (orbit reducer + Clifford weight + window check +
accumulate + compare to stored m_k) on a bounded patch where the ground
truth is already known from INVARIANTS.  If the small-patch P2 identity
passes, the full-patch run is safe to launch.

PIPELINE.
  1. Build patch sites via BFS to `max_x2`.  Match to INVARIANTS classes
     by (x^2, y^2, omega) key; keep only classes present in the patch.
  2. Build the 14400 x 240 permutation table (dev item 1) and pre-compute
     Clifford matrices G[a] per root.
  3. Build pair-sum table for the inner-loop (a_{k-1}, a_k) lookup.
  4. Shard enumeration by a_1: for each a_1 in the shard list, enumerate
     sum-zero k-tuples, apply canonical form, dedupe, compute Clifford
     weight, compute per-class window counts (dev item 2), accumulate
     m_k[c] += orbit_size * w * count.
  5. Divide accumulator by n_sites(c) to get per-site m_k(y_c).
  6. Compare to stored m_k from INVARIANTS.  P2 gate: rel err <= 1e-14
     on every class present in the patch.

PRE-REGISTERED GATES.
  P1 count.  Total sum-zero k-tuples enumerated = known count for the
     shard list.  For k=6 full enumeration this is 1,260,720 ... no, that
     is 4-tuple.  For 6-tuple no closed-form count; recorded as info.
     For the test bound, run ONE a_1 shard and compare its tuple count
     against an independent brute-force count.
  P2 identity.  Per-class rel err |m_k_measured - m_k_stored| /
     |m_k_stored| <= 1e-14 for every class present in the patch.
  P3 resumability.  Run two configurations: (a) one shard start-to-end;
     (b) same shard restarted mid-way.  Both must produce identical
     mk_accum (deterministic).

USAGE.
  # Calibration with k=6, max_x2=20 (small patch, ~8 classes), single P40:
  python3 stage2_calibration_run.py --k 6 --max-x2 20 \\
      --checkpoint-dir /tmp/calib_6tuple_x2_20 --gpu-id 0

  # With both P40s (shards 0-4 on GPU 0, 5-9 on GPU 1):
  python3 stage2_calibration_run.py --k 6 --max-x2 20 \\
      --checkpoint-dir /tmp/calib_6tuple_x2_20 \\
      --dual-gpu

Outputs:
  PF_STAGE2_CALIBRATION_<K>TUPLE_X2_<N>.json
  PF_STAGE2_CALIBRATION_<K>TUPLE_X2_<N>.log
  PF_STAGE2_CALIBRATION_<K>TUPLE_X2_<N>.VERDICT.md
"""
import argparse, importlib.util, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np


HERE = Path(__file__).resolve().parent
SCHEDULER = HERE / "stage2_orbit_shard_scheduler.py"


def _imp(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


SCH = _imp("sch", SCHEDULER)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, required=True, choices=[6, 8])
    ap.add_argument("--max-x2", type=float, required=True,
                    help="Patch radius squared (small for calibration: 10-50)")
    ap.add_argument("--checkpoint-dir", type=str, required=True)
    ap.add_argument("--n-shards", type=int, default=None,
                    help="Number of a_1 shards to run (default: run all 240; "
                         "for small calibration try 5-20)")
    ap.add_argument("--gpu-id", type=int, default=-1)
    ap.add_argument("--gpu-mem-budget-mb", type=int, default=None,
                    help="Forwarded to the scheduler.  Lower (e.g. 1024) for "
                         "K20's 5 GB VRAM; default 4096 is right for P40/V100/K40.")
    ap.add_argument("--dual-gpu", action="store_true",
                    help="Spawn two subprocesses, one per GPU, splitting shards")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    out = args.out or f"PF_STAGE2_CALIBRATION_{args.k}TUPLE_X2_{int(args.max_x2)}.json"
    out_log = out.replace(".json", ".log")
    out_verdict = out.replace(".json", ".VERDICT.md")

    log_lines = []
    def P(msg):
        print(msg, flush=True); log_lines.append(msg)

    t_start = time.time()
    P("=" * 72)
    P(f"Stage 2 calibration run: k={args.k}, max_x2={args.max_x2}")
    P("=" * 72)
    P(f"  checkpoint-dir: {args.checkpoint_dir}")
    P(f"  gpu-id: {args.gpu_id}  dual-gpu: {args.dual_gpu}")

    ck = Path(args.checkpoint_dir)
    ck.mkdir(parents=True, exist_ok=True)

    # Decide shard list
    n_shards = args.n_shards if args.n_shards else 20 if args.k == 6 else 5
    shard_list = list(range(n_shards))
    P(f"\n[config] running {len(shard_list)} a_1 shards (0..{n_shards-1})")

    # Phase 1: enumeration
    P(f"\n[phase 1] shard enumeration ({'dual-GPU' if args.dual_gpu else 'single-process'})")
    phase1_start = time.time()
    if args.dual_gpu:
        mid = len(shard_list) // 2
        shards_a = shard_list[:mid]; shards_b = shard_list[mid:]
        shards_a_str = ",".join(str(s) for s in shards_a)
        shards_b_str = ",".join(str(s) for s in shards_b)
        cmd_a = [sys.executable, str(SCHEDULER), "--k", str(args.k),
                 "--max-x2", str(args.max_x2),
                 "--checkpoint-dir", args.checkpoint_dir,
                 "--gpu-id", "0", "--shard-list", shards_a_str]
        cmd_b = [sys.executable, str(SCHEDULER), "--k", str(args.k),
                 "--max-x2", str(args.max_x2),
                 "--checkpoint-dir", args.checkpoint_dir,
                 "--gpu-id", "1", "--shard-list", shards_b_str]
        if args.gpu_mem_budget_mb is not None:
            budget_flag = ["--gpu-mem-budget-mb", str(args.gpu_mem_budget_mb)]
            cmd_a += budget_flag; cmd_b += budget_flag
        P(f"  spawning GPU0: {' '.join(cmd_a)}")
        P(f"  spawning GPU1: {' '.join(cmd_b)}")
        proc_a = subprocess.Popen(cmd_a, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, bufsize=1)
        proc_b = subprocess.Popen(cmd_b, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, bufsize=1)
        # Tail both
        import select, fcntl, os as os_
        for p in (proc_a, proc_b):
            fl = fcntl.fcntl(p.stdout, fcntl.F_GETFL)
            fcntl.fcntl(p.stdout, fcntl.F_SETFL, fl | os_.O_NONBLOCK)
        while proc_a.poll() is None or proc_b.poll() is None:
            r, _, _ = select.select([proc_a.stdout, proc_b.stdout], [], [], 1.0)
            for stream in r:
                tag = "[GPU0]" if stream is proc_a.stdout else "[GPU1]"
                try:
                    data = stream.read()
                    if data:
                        for ln in data.splitlines():
                            P(f"  {tag} {ln}")
                except Exception:
                    pass
        rc_a = proc_a.wait(); rc_b = proc_b.wait()
        if rc_a != 0 or rc_b != 0:
            P(f"  WARNING: subprocess exit codes GPU0={rc_a} GPU1={rc_b}")
    else:
        # Single-process in-line run
        if hasattr(SCH, 'main_with_args'):
            SCH.main_with_args(args.k, args.max_x2, args.checkpoint_dir,
                                args.gpu_id, shard_list)
        else:
            _single_cmd = [sys.executable, str(SCHEDULER), "--k", str(args.k),
                            "--max-x2", str(args.max_x2),
                            "--checkpoint-dir", args.checkpoint_dir,
                            "--gpu-id", str(args.gpu_id),
                            "--shard-list", ",".join(str(s) for s in shard_list)]
            if args.gpu_mem_budget_mb is not None:
                _single_cmd += ["--gpu-mem-budget-mb", str(args.gpu_mem_budget_mb)]
            subprocess.check_call(_single_cmd)
    phase1_sec = time.time() - phase1_start
    P(f"\n[phase 1] enumeration done in {phase1_sec:.0f}s")

    # Phase 2: assembly
    P(f"\n[phase 2] assemble + verify P2 identity")
    assembly_out = str(ck / "assembly.json")
    subprocess.check_call([sys.executable, str(SCHEDULER), "--k", str(args.k),
                            "--max-x2", str(args.max_x2),
                            "--checkpoint-dir", args.checkpoint_dir,
                            "--assemble", "--out", assembly_out])
    assembly = json.load(open(assembly_out))

    P(f"\n[result] shards done: {assembly['shards_done']}")
    P(f"[result] shards incomplete: {len(assembly.get('shards_incomplete', []))}")
    P(f"[result] orbits enumerated: {assembly['n_orbits_total']}")
    P(f"[result] classes in patch: {assembly['n_classes_in_patch']}")
    P(f"[result] worst rel err vs stored m_{args.k}: {assembly['worst_rel_err']:.3e}")
    P(f"[result] P2 identity (rel err <= 1e-14): "
      f"{'PASS' if assembly['gate_P2_pass'] else 'FAIL'}")

    # Emit evidence + verdict
    status = ("CALIBRATION_IDENTITY_VERIFIED" if assembly['gate_P2_pass']
              else "CALIBRATION_IDENTITY_FAILED")
    total_sec = time.time() - t_start

    result = dict(
        schema="E8-X-STAGE2-CALIBRATION/1",
        status=status,
        k=args.k,
        max_x2=args.max_x2,
        n_shards=n_shards,
        dual_gpu=args.dual_gpu,
        phase1_enumeration_sec=round(phase1_sec, 1),
        total_sec=round(total_sec, 1),
        assembly=assembly,
    )
    with open(out, "w") as f:
        json.dump(result, f, indent=1, default=str)
    with open(out_log, "w") as f:
        f.write("\n".join(log_lines) + "\n")

    # Verdict markdown
    v = []
    v.append(f"# Stage 2 calibration run — {status}")
    v.append("")
    v.append(f"**Date:** auto")
    v.append(f"**k:** {args.k}  **max_x2:** {args.max_x2}  **shards:** {n_shards}  "
             f"**dual-GPU:** {args.dual_gpu}")
    v.append("")
    v.append("## Result")
    v.append("")
    v.append(f"- Phase 1 enumeration: {phase1_sec:.0f}s")
    v.append(f"- Shards done: {assembly['shards_done']}  "
             f"incomplete: {len(assembly.get('shards_incomplete', []))}")
    v.append(f"- Orbits enumerated: {assembly['n_orbits_total']}")
    v.append(f"- Classes in patch: {assembly['n_classes_in_patch']}")
    v.append(f"- **Worst rel err vs stored m_{args.k}: {assembly['worst_rel_err']:.3e}**")
    v.append(f"- P2 identity (threshold 1e-14): "
             f"**{'PASS' if assembly['gate_P2_pass'] else 'FAIL'}**")
    v.append("")
    if assembly['gate_P2_pass']:
        v.append("## Interpretation")
        v.append("")
        v.append(f"Stage 2 pipeline is correctness-validated on the k={args.k} orbit-sum "
                 f"identity over a bounded patch (max_x2={args.max_x2}).  Safe to launch "
                 f"the full-patch production run.")
    else:
        v.append("## Interpretation")
        v.append("")
        v.append(f"Calibration FAILED: the small-patch reconstruction does not match "
                 f"stored m_{args.k} to the pre-registered tolerance.  DO NOT launch "
                 f"the full-patch run until the discrepancy is resolved.  Likely causes:")
        v.append(f"- Canonical-form orbit dedup missed orbits (check reducer gate G5)")
        v.append(f"- Window-check numerical precision issue (check dtype/tol)")
        v.append(f"- Pair-sum table missing root sums")
        v.append(f"- Patch BFS incomplete (check INVARIANTS class match)")
    with open(out_verdict, "w") as f:
        f.write("\n".join(v) + "\n")

    P(f"\n[wrote] {out}")
    P(f"[wrote] {out_log}")
    P(f"[wrote] {out_verdict}")
    P(f"[status] {status}")
    P(f"[time] {total_sec:.0f}s total")


if __name__ == "__main__":
    main()
