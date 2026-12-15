#!/usr/bin/env python3
"""Generate LEDGER.md, EVIDENCE.md and observatory/record-data.js from the two JSON sources.

  python3 record/tools/build_record.py          regenerate
  python3 record/tools/build_record.py --check  validate and confirm outputs are current

Validation covers structure and whether cited paths exist. It certifies no mathematics.
Branch sources are checked only if the pinned commit is present in the local clone
(git fetch origin '+refs/heads/*:refs/remotes/origin/*'); otherwise they are counted as unchecked.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / 'record'
REPO_URL = 'https://github.com/syncgravity/Singular-Boundary'
CLASSES = {'theorem': 'Theorem (written proof, not independently reviewed)',
           'finite': 'Finite verified computation', 'conditional': 'Conditional result',
           'obstruction': 'Bounded obstruction', 'open': 'Open', 'simulation': 'Simulation record'}
CHECKS = {'re-derived', 're-run', 'statement-read', 'status-line-read', 'read', 'reported'}
TRACKS = [('gates', 'Appendix A: P0-P5 gates and the Clay goal (archive; every gate OPEN)'), ('geometry', 'Appendix B: Z5 geometry and regulator (archive)'), ('e8-quasicrystal', 'E8 quasicrystalline foundation (non-continuum)'), ('su2-finite-graph', 'Finite-graph SU(2)'),
          ('pf-i16-cumulant', 'PF-I16 path cumulants'), ('pf-i16-dressed', 'PF-I16 dressed and interacting'),
          ('hall', 'Multivalued-pi Hall'), ('incidence-lift', 'Incidence lift L1-L8'),
          ('helical-observer', 'Helical observer'), ('r3-ir', 'R3-IR cubic and strip control'),
          ('sources', 'Dissertation and papers'), ('simulation', 'Simulations')]

# One primary pillar per row; single source of truth shared with observatory/tools/add_e8_quasicrystal_line_graph.py.
PILLARS = [(q['id'], q['title'], q['blurb'], q['rows'])
           for q in json.loads((REC / 'pillars.json').read_text(encoding='utf-8'))]
OVERCLAIM_RE = re.compile(r'\b(prov(?:es|ed)|establish(?:es|ed)|derive[sd]?|solve[sd]?|settle[sd]?)\b[^.;]{0,80}\b(continuum|mass[- ]gap|OS positivity|Clay)', re.I)
NEG_RE = re.compile(r'\b(not|no|never|nor|neither|cannot|unverified|unproved|without)\b[^.;]{0,40}$', re.I)

def overclaims(text):
    return [m.group(0) for m in OVERCLAIM_RE.finditer(text) if not NEG_RE.search(text[max(0, m.start() - 45):m.start()])]

PAPER_RE = re.compile(r'\bPapers?\s*\d|Sharpe')

def url(src):
    ref = src['ref'].split('@')[-1]
    return f"{REPO_URL}/blob/{ref}/{src['path']}"

def md_link(src):
    name = src['path'].rsplit('/', 1)[-1]
    if src['ref'] == 'main':
        return f"[{name}](../{src['path']})"
    branch, sha = src['ref'].split('@')
    return f"[{name}]({url(src)}) (branch `{branch}` @ `{sha[:8]}`)"

def load():
    return (json.loads((REC / 'ledger.json').read_text(encoding='utf-8')),
            json.loads((REC / 'evidence.json').read_text(encoding='utf-8')))

def validate(led, ev):
    errors, unchecked = [], 0
    ids = [r['id'] for r in led['rows']]
    eids = [e['id'] for e in ev['items']]
    for label, seq in (('ledger', ids), ('evidence', eids)):
        errors += [f'duplicate {label} id {i}' for i in set(seq) if seq.count(i) > 1]
    tracks = {t for t, _ in TRACKS}
    errors += [f'pillar {n}: unknown row {x}' for n, _, _, rs in PILLARS for x in rs if x not in ids]
    seen = {}
    errors += [f'GOAL must stay open (is {r["cls"]})' for r in led['rows'] if r['id'] == 'GOAL' and r['cls'] != 'open']
    for n, _, _, rs in PILLARS:
        for x in rs:
            if x in seen: errors.append(f'row {x} in pillar {seen[x]} and pillar {n} (one primary pillar only)')
            seen[x] = n
    for r in led['rows']:
        if (r['track'] == 'e8-quasicrystal' or r['id'] in seen) and r['id'] not in seen:
            errors.append(f"{r['id']}: E8-line row has no pillar")
        if r['id'] in seen or r['track'] == 'e8-quasicrystal':
            if r['cls'] == 'theorem': errors.append(f"{r['id']}: E8-line row classed as theorem")
            for k in ('title', 'statement', 'note'):
                errors += [f"{r['id']}: {k} may over-claim ({x[:50]!r})" for x in overclaims(r.get(k, ''))]
        if r['id'] in seen:
            for k in ('title', 'statement', 'note'):
                if PAPER_RE.search(r.get(k, '')): errors.append(f"{r['id']}: pillar row {k} cites a paper directly")
    for r in led['rows']:
        if r['cls'] not in CLASSES: errors.append(f"{r['id']}: unknown class {r['cls']}")
        if r['check'] not in CHECKS: errors.append(f"{r['id']}: unknown check {r['check']}")
        if r['track'] not in tracks: errors.append(f"{r['id']}: unknown track {r['track']}")
        if not r['sources']: errors.append(f"{r['id']}: no source")
        errors += [f"{r['id']}: unknown reference {x}" for x in r['depends_on'] + r['does_not_imply'] if x not in ids]
        errors += [f"{r['id']}: unknown evidence {x}" for x in r['evidence'] if x not in eids]
    for e in ev['items']:
        if e['status'] not in ev['statuses']: errors.append(f"{e['id']}: unknown status {e['status']}")
    sources = [(r['id'], s) for r in led['rows'] for s in r['sources']]
    sources += [(e['id'], s) for e in ev['items'] for s in e['script'] + e['data']]
    for owner, s in sources:
        if s['ref'] == 'main':
            if not (ROOT / s['path']).exists(): errors.append(f"{owner}: missing {s['path']}")
            continue
        sha = s['ref'].split('@')[1]
        if subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-e', sha + '^{commit}'], capture_output=True).returncode:
            unchecked += 1
        elif subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-e', f"{sha}:{s['path']}"], capture_output=True).returncode:
            errors.append(f"{owner}: {s['path']} not in {sha[:8]}")
    return errors, unchecked

def render(led, ev):
    out = ['<!-- Generated by record/tools/build_record.py from ledger.json. Do not edit. -->', '# Claim ledger', '',
           f"As of {led['as_of']}; base commit `{led['base_commit'][:7]}`. {len(led['rows'])} rows.", '',
           '**No row has been independently reviewed.** "Checked" says what was done for this ledger on 29-30 November: '
           '`re-derived` (argument worked through again), `re-run` (script executed), `statement-read`, `status-line-read`, `read` (source consulted), `reported` (taken from a summary).', '',
           '| Class | Rows |', '|---|---:|']
    out += [f"| {v} | {sum(r['cls'] == k for r in led['rows'])} |" for k, v in CLASSES.items()]
    out += ['', '## Three pillars (E8-THESIS to E8-X-ORBIT-SIGNATURES)', '',
            'The record is organised around three pillars. The pillars say what the E8 quasicrystal does differently from a hypercubic lattice; the Yang-Mills existence and mass-gap statement (GOAL) is open. The P0-P5 gate material is kept in Appendix A and B.', '']
    byid = {r['id']: r for r in led['rows']}
    for n, title, blurb, rs in PILLARS:
        out += [f'### Pillar {n}: {title}', '', blurb, '', '| ID | Class | Title |', '|---|---|---|']
        out += [f"| [{x}](#{x.lower()}) | {byid[x]['cls']} | {byid[x]['title']} |" for x in rs if x in byid]
        out.append('')
    for t, title in TRACKS:
        rows = [r for r in led['rows'] if r['track'] == t]
        out += ['', f'## {title}', '', '| ID | Class | Checked | Title |', '|---|---|---|---|']
        out += [f"| [{r['id']}](#{r['id'].lower()}) | {r['cls']} | {r['check']} | {r['title']} |" for r in rows]
        for r in rows:
            out += ['', f"### {r['id']}", '', f"**{r['title']}** ({CLASSES[r['cls']]}; checked: {r['check']})", '', r['statement'].replace('|', '\\|'), '']
            for key, label in (('depends_on', 'Depends on'), ('does_not_imply', 'Does **not** imply'), ('evidence', 'Evidence')):
                if r[key]:
                    out.append(f"- {label}: " + ', '.join(f"[{x}]({'EVIDENCE.md' if key == 'evidence' else ''}#{x.lower()})" for x in r[key]))
            if r['note']: out.append(f"- Note: {r['note']}")
            out += [f'- Source: {md_link(s)}' for s in r['sources']]
    eout = ['<!-- Generated by record/tools/build_record.py from evidence.json. Do not edit. -->', '# Numerical evidence', '',
            f"As of {ev['as_of']}.", '', '| Status | Meaning |', '|---|---|']
    eout += [f'| `{k}` | {v} |' for k, v in ev['statuses'].items()]
    eout += ['', '| ID | Status | Result |', '|---|---|---|']
    eout += [f"| [{e['id']}](#{e['id'].lower()}) | {e['status']} | {e['what']} |" for e in ev['items']]
    for e in ev['items']:
        eout += ['', f"### {e['id']}", '', e['what'], '', f"- Status: `{e['status']}`", f"- How to re-run or obtain: {e['how']}"]
        eout += [f'- Script: {md_link(s)}' for s in e['script']] + [f'- Data or record: {md_link(s)}' for s in e['data']]
        if e['note']: eout.append(f"- Note: {e['note']}")
    eout += ['', '## Run of every verifier on `main`, 29 November', '',
             '[verifier-runs-main.json](runs/2026-11-29/verifier-runs-main.json) lists all 311 Python files under `research/{verification,scripts,experiments}` and `scripts/` with outcome and run time.', '',
             '| Outcome | Files |', '|---|---:|']
    runs = json.loads((REC / 'runs/2026-11-29/verifier-runs-main.json').read_text())['results']
    for k in sorted({x['outcome'] for x in runs}):
        eout.append(f"| {k} | {sum(x['outcome'] == k for x in runs)} |")
    eout += ['', 'Some files are helpers or builders and not verifiers. Exit 0 means the file ran without error, not that a claim was confirmed.',
             'Every Python step in the theorem-index CI workflow also passes.', '']
    data = {'ledger': led, 'evidence': ev, 'classes': CLASSES, 'tracks': TRACKS, 'pillars': PILLARS, 'repo': REPO_URL}
    js = 'window.SB_RECORD=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n'
    return {REC / 'LEDGER.md': '\n'.join(out) + '\n', REC / 'EVIDENCE.md': '\n'.join(eout),
            ROOT / 'observatory/record-data.js': js}

def main():
    led, ev = load()
    outputs = render(led, ev)
    if '--check' not in sys.argv:
        for path, text in outputs.items():
            path.write_text(text, encoding='utf-8')
    errors, unchecked = validate(led, ev)
    if '--check' in sys.argv:
        errors += [f'stale output {p.relative_to(ROOT)}' for p, t in outputs.items() if not p.exists() or p.read_text(encoding='utf-8') != t]
    for e in errors: print('FAIL', e)
    print(f"{len(led['rows'])} claims, {len(ev['items'])} evidence items, {unchecked} branch pointers not checkable in this clone, {len(errors)} errors")
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()
