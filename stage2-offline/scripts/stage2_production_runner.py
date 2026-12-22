#!/usr/bin/env python3
"""Full-patch production runner for Stage 2 6/8-tuple orbit-sum identity.

Thin wrapper around stage2_orbit_shard_scheduler.py that:
  1. Spawns one scheduler per GPU for the full 240 a_1 shards
  2. Monitors progress, writes periodic summary to stdout
  3. On completion, runs --assemble and emits final verdict

USAGE (2x P40 setup, full patch 6-tuple):
  python3 stage2_production_runner.py --k 6 --max-x2 250 \\
      --checkpoint-dir /mnt/nvme/stage2_6tuple \\
      --n-gpus 2

USAGE (2x P40 setup, full patch 8-tuple):
  python3 stage2_production_runner.py --k 8 --max-x2 250 \\
      --checkpoint-dir /mnt/nvme/stage2_8tuple \\
      --n-gpus 2

The runner is safe to kill and restart.  All state is on disk in the
checkpoint dir; a restart will skip completed shards and resume partial
shards from their last-written batch.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCHEDULER = HERE / "stage2_orbit_shard_scheduler.py"


def split_shards(total, n_gpus):
    """Split [0, total) evenly across n_gpus; return list of (gpu_id, shards)."""
    per = total // n_gpus
    extra = total % n_gpus
    assignments = []
    start = 0
    for g in range(n_gpus):
        stop = start + per + (1 if g < extra else 0)
        assignments.append((g, list(range(start, stop))))
        start = stop
    return assignments


def shard_range_str(shards):
    """Compact '0-9,15,20-22' representation."""
    if not shards: return ""
    out = []; i = 0
    while i < len(shards):
        j = i
        while j + 1 < len(shards) and shards[j + 1] == shards[j] + 1:
            j += 1
        out.append(f"{shards[i]}-{shards[j]}" if j > i else str(shards[i]))
        i = j + 1
    return ",".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, required=True, choices=[6, 8])
    ap.add_argument("--max-x2", type=float, required=True)
    ap.add_argument("--checkpoint-dir", type=str, required=True)
    ap.add_argument("--n-gpus", type=int, default=2,
                    help="Number of GPUs to use (shard round-robin)")
    ap.add_argument("--batch-size", type=int, default=4096)
    ap.add_argument("--gpu-mem-budget-mb", type=int, default=None,
                    help="Forwarded to the scheduler.  Lower (e.g. 1024) for "
                         "K20's 5 GB VRAM; default 4096 is right for P40/V100/K40.")
    ap.add_argument("--n-shards", type=int, default=240,
                    help="Enumerate only first N a_1 shards (debug; default 240 = full)")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    out = args.out or f"PF_STAGE2_PRODUCTION_{args.k}TUPLE_X2_{int(args.max_x2)}.json"
    out_verdict = out.replace(".json", ".VERDICT.md")

    ck = Path(args.checkpoint_dir); ck.mkdir(parents=True, exist_ok=True)
    assignments = split_shards(args.n_shards, args.n_gpus)
    print(f"[config] k={args.k}, max_x2={args.max_x2}, n_gpus={args.n_gpus}, "
          f"n_shards={args.n_shards}", flush=True)
    for g, sh in assignments:
        print(f"  GPU {g}: {len(sh)} shards ({shard_range_str(sh)})", flush=True)

    t_start = time.time()
    procs = []
    for gpu_id, shards in assignments:
        shards_str = shard_range_str(shards)
        cmd = [sys.executable, str(SCHEDULER),
               "--k", str(args.k),
               "--max-x2", str(args.max_x2),
               "--checkpoint-dir", args.checkpoint_dir,
               "--gpu-id", str(gpu_id),
               "--shard-list", shards_str,
               "--batch-size", str(args.batch_size)]
        if args.gpu_mem_budget_mb is not None:
            cmd += ["--gpu-mem-budget-mb", str(args.gpu_mem_budget_mb)]
        log_path = ck / f"gpu_{gpu_id}.log"
        print(f"[spawn GPU{gpu_id}] -> {log_path}", flush=True)
        p = subprocess.Popen(cmd, stdout=open(log_path, "ab"), stderr=subprocess.STDOUT)
        procs.append((gpu_id, p, log_path))

    # Monitor
    try:
        while True:
            all_done = True
            for gpu_id, p, log_path in procs:
                if p.poll() is None:
                    all_done = False
            # Progress check: count done markers per shard
            done = sum(1 for sd in ck.glob("shard_*") if (sd / "done.marker").exists())
            elapsed = time.time() - t_start
            print(f"[progress] elapsed={elapsed:.0f}s  shards_done={done}/{args.n_shards}",
                  flush=True)
            if all_done:
                break
            time.sleep(60)
    except KeyboardInterrupt:
        print(f"[interrupt] killing subprocesses...", flush=True)
        for _, p, _ in procs:
            p.terminate()
        for _, p, _ in procs:
            p.wait(timeout=30)
        raise

    # All GPUs finished - check exit codes
    for gpu_id, p, log_path in procs:
        rc = p.wait()
        print(f"[GPU{gpu_id}] exit code {rc}, log at {log_path}", flush=True)

    # Final assembly
    assembly_out = str(ck / "assembly.json")
    print(f"[assemble] running final assembly...", flush=True)
    subprocess.check_call([sys.executable, str(SCHEDULER),
                            "--k", str(args.k),
                            "--max-x2", str(args.max_x2),
                            "--checkpoint-dir", args.checkpoint_dir,
                            "--assemble", "--out", assembly_out])
    assembly = json.load(open(assembly_out))

    status = ("PRODUCTION_IDENTITY_VERIFIED" if assembly['gate_P2_pass']
              else "PRODUCTION_IDENTITY_FAILED")
    total_sec = time.time() - t_start

    result = dict(
        schema="E8-X-STAGE2-PRODUCTION/1",
        status=status,
        k=args.k,
        max_x2=args.max_x2,
        n_gpus=args.n_gpus,
        n_shards=args.n_shards,
        total_sec=round(total_sec, 1),
        assembly=assembly,
    )
    with open(out, "w") as f:
        json.dump(result, f, indent=1, default=str)

    # Verdict
    v = []
    v.append(f"# Stage 2 production run — {status}")
    v.append("")
    v.append(f"**k:** {args.k}  **max_x2:** {args.max_x2}  **n_gpus:** {args.n_gpus}  "
             f"**n_shards:** {args.n_shards}")
    v.append(f"**total time:** {total_sec/3600:.1f} hours")
    v.append("")
    v.append("## Result")
    v.append("")
    v.append(f"- Shards done: {assembly['shards_done']}  "
             f"incomplete: {len(assembly.get('shards_incomplete', []))}")
    v.append(f"- Orbits enumerated: {assembly['n_orbits_total']}")
    v.append(f"- Classes in patch: {assembly['n_classes_in_patch']}")
    v.append(f"- **Worst rel err vs stored m_{args.k}: {assembly['worst_rel_err']:.3e}**")
    v.append(f"- P2 identity: **{'PASS' if assembly['gate_P2_pass'] else 'FAIL'}** "
             f"(threshold 1e-14)")
    v.append("")
    if assembly['gate_P2_pass']:
        v.append("## Interpretation")
        v.append("")
        v.append(f"m_{args.k} orbit-sum identity holds on the full patch to machine "
                 f"precision.  This is the structural theorem the vast.ai setup plan "
                 f"identified as the m_{args.k}/sig_{args.k} closure for the Loewner "
                 f"1/Λ^{2*args.k - 4} coefficient.")
    else:
        v.append("## Interpretation")
        v.append("")
        v.append(f"FAILED.  Review per-class rel err in the assembly JSON.")
    with open(out_verdict, "w") as f:
        f.write("\n".join(v) + "\n")

    print(f"\n[wrote] {out}")
    print(f"[wrote] {out_verdict}")
    print(f"[status] {status}")
    print(f"[time] {total_sec/3600:.1f} hours total")


if __name__ == "__main__":
    main()
