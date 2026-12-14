#!/usr/bin/env python3
"""Make the knowledge graph conceptual: no document-, chapter- or author-level labels.

Rewrites titles, summaries, details, checks, source titles and tags so that nodes name
mathematical objects and constructions, never the document they came from. Renames node ids
that embed a document label. Idempotent; run after add_e8_quasicrystal_line_graph.py.
File names under `asset` keep their on-disk values (provenance pointers, not labels).
"""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RULES=[
 (r'(?i)Source Paper ?\d Remark \d+','Source remark'),
 (r'(?i)Paper ?\d §\d+(\.\d+)?(\s+Eq\.?\s*\S+)?','the source construction'),
 (r'(?i)\bPaper ?3 helical observer','Helical-observer'),
 (r'(?i)\bPaper ?3 harmonic-triad','Harmonic-triad'),
 (r'(?i)\bPaper ?3 kinematic','Kinematic'),
 (r'(?i)\bPaper ?3 projected','Projected'),
 (r'(?i)\bPaper ?1 pentagrid','Pentagrid'),
 (r'(?i)\bPaper ?2/Paper ?4','Source-construction'),
 (r'(?i)\bPaper ?2\W+Paper ?4','Source-construction'),
 (r'(?i)\bPaper ?4\b','source zeta'),
 (r'(?i)\bPapers ?\d(\s*(and|&|,|/)\s*\d)*','the source constructions'),
 (r'(?i)\bPaper ?\d(\W?s)?\b',lambda m:'the source construction'+("'s" if m.group(1) else '')),
 (r'(?i)Introduction(/| and )Chapter 2 §2\.2','introduction and framework section'),
 (r'(?i)\bchapters or authors\b','sources or authors'),
 (r'Original dissertation','Original source program'),
 (r'(?i)\bdissertation\b','source program'),
 (r'(?i)the source construction the source construction','the source construction'),
]
IDMAP={'PF-I3-PAPER2-MOMENT-REPRODUCTION-GATE':'PF-I3-SOURCE-MOMENT-REPRODUCTION-GATE',
 'PF-I3-PAPER2-PAPER4-MODE-COUNT-GATE':'PF-I3-SOURCE-MODE-COUNT-GATE',
 'PF-I3-PAPER2-RMINUS1-NORMALIZATION-EXCLUSION':'PF-I3-SOURCE-RMINUS1-NORMALIZATION-EXCLUSION',
 'PF-I3-PAPER4-ONE-SCALE-CONTROL':'PF-I3-ZETA-ONE-SCALE-CONTROL',
 'PF-I3-PAPER4-RELATIVE-LOGDET-ENDPOINTS':'PF-I3-ZETA-RELATIVE-LOGDET-ENDPOINTS'}
BADTAG=re.compile(r'(?i)^(paper[-_ ]?\d*|dissertation|paper-crosscheck|chapter.*)$')
def fix(s):
    for a,b in RULES: s=re.sub(a,b,s)
    return s
def walk(o,skip=()):
    if isinstance(o,str): return fix(o)
    if isinstance(o,list): return [walk(v,skip) for v in o]
    if isinstance(o,dict): return {k:(v if k in skip else walk(v,skip)) for k,v in o.items()}
    return o
def main():
    p=ROOT/'knowledge-graph.json'; g=json.loads(p.read_text(encoding='utf-8'))
    for n in g['nodes']:
        n['id']=IDMAP.get(n['id'],n['id'])
        for k in list(n):
            if k in ('id','asset'): continue
            n[k]=walk(n[k])
        if 'asset' in n and isinstance(n['asset'],dict) and re.search('(?i)dissertation',n['asset'].get('kind','')):
            n['asset']['kind']='source archive'
        n['tags']=[t for t in n.get('tags',[]) if not BADTAG.match(t)]
    for e in g['edges']:
        IDK=('source','target','from','to','from_id','to_id')
        for k in IDK:
            if k in e: e[k]=IDMAP.get(e[k],e[k])
        for k in e:
            if isinstance(e[k],str) and k not in IDK: e[k]=fix(e[k])
    for k in ('user_facing_labels','pf_program','conceptual_program','ym_proof_interface','dual_open_goals','primary_hypothesis'):
        if k in g: g[k]=walk(g[k])
    p.write_text(json.dumps(g,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'knowledge-graph-data.js').write_text('window.SB_KNOWLEDGE_GRAPH='+json.dumps(g,ensure_ascii=False,separators=(',',':'))+';\n')
    print(len(g['nodes']),len(g['edges']))
if __name__=='__main__': main()
