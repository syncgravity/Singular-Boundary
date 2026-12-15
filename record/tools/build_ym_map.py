#!/usr/bin/env python3
"""Generate record/YM_FOUR_QUESTIONS.md from record/ym_map.json and check every cited number.

  python3 record/tools/build_ym_map.py          regenerate (after checking)
  python3 record/tools/build_ym_map.py --check  check the facts and that the output is current

Every fact names a ledger row and, when it carries a number, an evidence file, a Python expression over the loaded JSON `d`, and the expected value.
The check fails if the row does not exist, the file is missing, or the expression does not give the expected value.  It certifies no mathematics.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; REC = ROOT / 'record'


def check(m):
    ids = {r['id'] for r in json.loads((REC / 'ledger.json').read_text(encoding='utf-8'))['rows']}; errs = []; n = 0
    for q in m['questions']:
        for f in q['verified']:
            n += 1
            if f['row'] not in ids: errs.append(f"{q['id']}: unknown row {f['row']}"); continue
            if f['file'] is None: continue
            p = ROOT / f['file']
            if not p.exists(): errs.append(f"{q['id']}: missing file {f['file']}"); continue
            d = json.loads(p.read_text(encoding='utf-8'))
            try: v = eval(f['expr'], {'__builtins__': {}, 'd': d, 'min': min, 'max': max, 'round': round, 'sorted': sorted, 'set': set})
            except Exception as e: errs.append(f"{q['id']}: expr failed {f['expr'][:50]} ({e})"); continue
            if v != f['expect']: errs.append(f"{q['id']}: {f['row']} expected {f['expect']} got {v} for: {f['text'][:60]}")
    return errs, n


def render(m):
    o = [f"# {m['title']}", '', m['intro'], '']
    for q in m['questions']:
        o += [f"## {q['id']}. {q['title']}", '', f"**Requirement.** {q['requirement']}", '', '**Verified in the record.**', '']
        for f in q['verified']:
            src = f"[{f['row']}](LEDGER.md#{f['row'].lower()})" + (f", `{f['file']}`" if f['file'] else '')
            o.append(f"- {f['text']} ({src})")
        o += ['', f"**Not determined.** {q['not_determined']}", '', f"**What a determination needs.** {q['needs']}", '', f"**Status.** {q['status']}", '']
    return '\n'.join(o) + '\n'


def main():
    m = json.loads((REC / 'ym_map.json').read_text(encoding='utf-8')); errs, n = check(m); out = REC / 'YM_FOUR_QUESTIONS.md'; txt = render(m)
    if errs: print('\n'.join(errs)); print(f'{n} facts, {len(errs)} errors'); return 1
    if '--check' in sys.argv:
        if not out.exists() or out.read_text(encoding='utf-8') != txt: print('YM_FOUR_QUESTIONS.md is stale'); return 1
    else: out.write_text(txt, encoding='utf-8')
    print(f'{n} facts checked, 0 errors'); return 0


if __name__ == '__main__':
    sys.exit(main())
