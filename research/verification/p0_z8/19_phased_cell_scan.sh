#!/bin/bash
# Phased cell-size scan for the free-photon fib vs local-null test (radius 8).
# Run from the repo root:  bash research/verification/p0_z8/19_phased_cell_scan.sh
# Measured cost on an M1 (from the 4 Dec logs): ~8 min per variant, 4 variants per cell,
# so ~30 min per cell, ~1.5-2 h for the default three cells. Each cell is saved as it finishes,
# so you can stop at any point; cells already present are skipped.
set -e
S=research/verification/p0_z8/18_free_photon_isotropy.py
CELLS=${CELLS:-"3.0 2.0 4.0"}   # 3.0 first: it must reproduce 0.989/0.978/0.983
for c in $CELLS; do
  out=free_photon_r8.0_ph_cell$c.json
  [ -f "$out" ] && { echo "skip $c (exists)"; continue; }
  ARR_AXPHASE=0,3,11,17,29 ARR_ONLYA=1 ARR_SRCMAX=2.5 ARR_LOCAL=$c python3 $S 8.0 520
  mv free_photon_r8.0.json "$out"
done
python3 - <<'PY'
import json,glob
for f in sorted(glob.glob("free_photon_r8.0_ph_cell*.json")):
    d=json.load(open(f)); print("===",f)
    for b,v in d["A_fib0"].items():
        ls=0.5*(d["A_linkshuf0"][b]["a"]+d["A_linkshuf1"][b]["a"])
        print(f"  R {b:8s} <R>={v['Rmean']:.2f} fib/null={v['a']/ls:.4f}")
PY
