#!/usr/bin/env bash
# Download every GitHub Actions artifact listed in record/ci-artifacts.csv and check its digest.
# Needs the GitHub CLI, signed in with read access:  gh auth login
# Usage (from the repository root):  bash record/tools/archive_ci_artifacts.sh ~/sb-ci-artifacts
# Safe to re-run: files that already match their digest are skipped.
set -uo pipefail
out="${1:?usage: archive_ci_artifacts.sh OUTPUT_DIR}"
mkdir -p "$out"
python3 - "$out" <<'PY'
import csv, hashlib, os, subprocess, sys
out = sys.argv[1]
ok = bad = 0
def digest(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return 'sha256:' + h.hexdigest()
for r in csv.DictReader(open('record/ci-artifacts.csv', encoding='utf-8')):
    dest = os.path.join(out, f"{r['artifact_id']}__{r['name'][:120]}.zip")
    if not (os.path.exists(dest) and digest(dest) == r['digest']):
        with open(dest, 'wb') as f:
            subprocess.run(['gh', 'api', f"repos/syncgravity/Singular-Boundary/actions/artifacts/{r['artifact_id']}/zip"], stdout=f)
    if digest(dest) == r['digest']:
        ok += 1
    else:
        bad += 1
        print('FAILED', r['artifact_id'], r['name'])
print(f'verified {ok}, failed {bad}')
sys.exit(1 if bad else 0)
PY
