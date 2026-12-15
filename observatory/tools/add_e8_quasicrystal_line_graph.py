#!/usr/bin/env python3
"""Idempotent overlay (2026-12-10): E8 -> H4 quasicrystalline line (p1-p5, rg_inflation_m2) as graph nodes.
Mirrors record/ledger.json rows E8-PIVOT .. E8-RG-M2. Finite patches / quenched only.
Node detail = summary + the domain stated in the ledger row (if any). Over-claim consistency is enforced by verify_knowledge_graph.py, not by repeated text."""
from pathlib import Path
import json,sys,re
G='research/geometry/'
def src(t,p): return {'title':t,'path':p}
NODES=[
 ('E8-X-GRAV-R2D','E8-X-GRAV-R2D: 257 classes to |x|^2 <= 250; within fixed degree q4, q6, q8 all fall with depth, q4 below the 0.5 floor (MIXED); cross-degree test leans to |y|^2','model','finite','P0','Exact D0 moments on 1,109,761 sites: pooled within-degree rank correlation with Omega -0.42, -0.69, -0.75 (p at the 5e-4 permutation floor); |y|^2 mirror image; partial correlation given |y|^2 and |x|^2 about 0; residual after degree keeps a |y|^2 association inside Omega bins but none with Omega inside |y|^2 bins; verdict MIXED at 3, 4 and 5 classes; count law not converged.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-GRAV-R2E','E8-X-GRAV-R2E: q4, q6, q8 are not functions of |y|^2 alone, nor of (|y|^2, Omega)','result','finite','P0','Exact tie test on the 257-class table: 74 groups of classes with equal |y|^2 all differ in q (spreads up to 16%, 33%, 49%); 18 groups sharing |y|^2 and Omega differ by up to 23%; isotonic R^2 on |y|^2 0.96-0.97, on Omega about 0.95, on degree about 0.92, so no single variable is a clean carrier.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-NSCALE-AUDIT','E8-X-NSCALE-AUDIT: N(R) and N/R^4 audited over 10 blocks; shell densities swing 15.6 to 19.4; the boundary count is lumpy','result','finite','P0','Exact bookkeeping of the enumerated patch to |x|^2 <= 250: N/R^4 is 19.20 to 17.76 and not monotone; the boundary site count is 2400 up to R = 11.2 and then jumps to 48000 because boundary classes are large orbits; 1/R and 1/R^2 corrections do not fit within 1.5%, so no scaling constant is determined.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-INVARIANTS','E8-X-INVARIANTS: neighbour-degree and boundary-depth profiles absorb the Omega trend but leave the equal-|y|^2 splits partly unexplained','result','finite','P0','Orbit-invariant table on 255 classes: profiles raise out-of-fold R^2 of q4, q6, q8 to 0.96-0.97 and remove the within-degree Omega trend, but |y|^2 and |x|^2 already did most of that; they explain 41-63% of the variance inside the 74 equal-|y|^2 groups, leaving residual spreads up to 41% in single groups.',[src('E8-THESIS ledger row','record/LEDGER.md')]), ('E8-X-MTHEORY-LINK','Open (question): any correspondence between this E8 cut-and-project and heterotic / Horava-Witten E8 structures, or an extension beyond rank 8?','result','open','P0','No map in the record between the single E8 cut and project to H4 + H4\' and the E8 x E8 / boundary-wall E8 structures; a real connection needs an explicit identification, an implication for a computed quantity, and a possible difference.',[src('E8-THESIS ledger row','record/LEDGER.md')]),

 ('E8-X-SYMMETRY','E8-X-SYMMETRY: exact block-diagonal symmetry group of order 14,400 with 60 reflections preserves W; reflections exact only through the origin; inflation is a semigroup','result','finite','P0','The stabiliser of the split in the root system has 14,400 elements with det A = det B and leaves W invariant; the swap and separate inversions are not symmetries; bond-midplane reflections map only 13% or 43% of sites to sites; 2.0% of links cross the origin plane, so the standard lattice reflection-positivity condition is not met on the patch; inflation maps the model set into itself but not onto.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-TIE-ABLATION','E8-X-TIE-ABLATION: equal-|y|^2 splits of q are carried jointly by neighbour and boundary-depth profiles; 32-59% unexplained','result','finite','P0','Within the 74 tie groups the cross-validated within-group variance explained is 0.41, 0.58, 0.68 for q4, q6, q8 (null p = 5e-4); no single feature or block carries it, degree, Omega and |x|^2 add nothing once profiles are in, and the origin class distorts only the degenerate gap and contact columns.',[src('E8-THESIS ledger row','record/LEDGER.md')]), ('E8-X-NONCRYST','Exact: 2I has irrational traces on R^4, so no rank-4 lattice is invariant','result','finite','P0','The 120 unit icosians act on R^4 with traces including 2*phi and 2/phi (exact Q(sqrt5)); an invariant rank-4 lattice would force integer traces, so none exists for 2I or 2I x 2I. On R^8 the traces are all integers.',[src('Script','research/verification/e8_exact/23_noncrystallographic.py'),src('Evidence','research/evidence/PF_E8X_NONCRYST_2026_12_13.json')]),

 ('E8-X-ORBIT-SIGNATURES','E8-X-ORBIT-SIGNATURES: exact stabilizer orders and facet-depth signatures add at most 0.04 to the within-group variance of q explained','result','finite','P0','Exact G-invariants of y (stabilizer order, depth spectrum, active-facet geometry) separate the 17 same-|y|^2, same-Omega pairs as distinct orbits but give no gain by the fixed rule; 253 of 255 class keys are single orbits and 2 hold several.',[src('E8-THESIS ledger row','record/LEDGER.md')]), ('E8-X-SCALING-CRITERIA','Open (proposal): what would show that the E8 model has or lacks a scaling limit','result','open','P0','Proposed criteria, not applied: name the scale parameter and the observables, require a rate for existence and a proved obstruction for absence. Finite-patch non-convergence cannot prove absence. Current data: N(R)/R^4 oscillates and depth effects at fixed degree are MIXED.',[src('Ledger row','record/ledger.json')]),
 ('SRC-YM','External claim: committee statement on a proof of Yang-Mills existence (source-asserted, unverified)','result','conditional','P0','October 2026 statement on an OpenAI-generated manuscript: asserts existence of quantum Yang-Mills theory with fermions and a continuum limit; says confinement and the mass gap remain open; says correctness was not yet confirmed. Not a premise of any row. Domain: external claim about standard 4D Yang-Mills.',[src('Source note','record/sources/YM_COMMITTEE_STATEMENT_2026-10.md')]),
 ('E8-X-INFLATION','Exact target: phi-inflation algebra (M1, M2)','model','finite','P0','Integer M1, det 1, M1^2 = M1 + I; numerically checked, no written proof.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-ZEROMODES','Zero modes of D0: equivariant-index lower bound 4; observed exactly 4 (R up to 5.09)','model','finite','P0','Kernel = (1x2)[chirality +] + (2x1)[chirality -] under 2I x 2I at R = 1.236..5.09; lower bound dim ker >= 4 from an equivariant-index count (origin contributes the difference); upper bound observed.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-WINDOW','Window geometry: 720 vertices, 1200 facets, exact vertex norms','model','finite','P0','Window W: 720 vertices (orbits 120 + 600, exact |y|^2 in Q(sqrt5)), 1200 facets in one orbit; stored patches use the exact W; proxy is outer (x1.089); 2400 sites on the boundary at |x|^2 = 15.155.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-FIBINPUT','Fibonacci input: root classes are the G-orbits; class weights keep zero modes','model','finite','P0','Root classes |x|^2 = 1 -+ sqrt5/5 (ratio phi^2) are the two G-orbits; class weights keep the index-protected zero modes; random and coordinate-Sturmian weights do not; the level rule stays author-side.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-SLICE','Z5 slice: E8 = 5-fold A4+A4 glue; window inside W1 x W2','model','finite','P0','E8 = 5-fold glue of A4 + A4 (index 5, 40 + 200 roots); E8 window lies inside W1 x W2 (45.6%); Z5 coupled graphs not rebuilt; model role open.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-EXTRAMODES','Extra zero modes at R = 3.236 (28 = 4 + 24): full G-irrep multiplets at weight phi^2 only','model','finite','P0','dim ker 28 at class weight ratio phi^2 and R = 3.236 only (4 at 13 other weights, 4 at four other radii); extras = complete (2p x 3) and (3 x 2p) multiplets; not index-forced; tuned coincidence, larger symmetry not tested.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-Z5MATCH','Z5 match: W1 = decagon through the edge midpoints of the Z5 hull; E8 vs product graphs; Sturmian rule not G-equivariant','model','finite','P0','L = A4 identification fixes c = sqrt(2/5); W1 has circumradius phi cos 18 deg, rotated 18 deg from the Z5 hull; 200 glue roots = unit weight in one factor + norm-6/5 in the other; E8 mean degree 37-48 vs product 6; A4* Sturmian rule invariant under 0 of 7000 generic elements; D_w kernel stays 4.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-GRAV','E8-X-GRAV: depth is G-invariant; Omega-scaled lengths are not a metric; curvature and heat kernel track degree, not depth','model','finite','P0','Exact window depth Omega (2400 boundary sites); Omega-bar-scaled edge lengths violate the triangle inequality (27% / 64%); unweighted Ollivier-Ricci shows no robust depth dependence after degree control; local heat kernel falls 10% with depth tercile but is flat at equal degree; Lambda-proxy is a proxy only.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-GRAV-R2','E8-X-GRAV-R2: reference N_aN^a profile not reproduced; Euclidean Delaunay/Regge fails (G4, G5); depth, degree and orbit shell collinear','model','finite','P0','Verdict inconclusive: Omega, degree and (|x|^2,|y|^2) shell are almost one label on the patch, so no depth effect at fixed degree is testable; Regge on the exact point set is refuted as a construction (16% flat simplices, seed Spearman 0.007, alpha = 0 identically flat); N_aN^a profile fails the reference shape gate.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-GRAV-R2B','E8-X-GRAV-R2B: exact fixed-degree moments; degree-61 pair is a truncation coincidence; shell effect at degree 68 not attributable to Omega','model','finite','P0','Exact D0 moments from the window rule for 14 G-classes: moments are not functions of degree alone (q4 differs 3.2% at degree 68), but one pair cannot isolate Omega from the shell; no heat-kernel slope effect resolved.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('E8-X-GRAV-R2C','E8-X-GRAV-R2C: multi-shell exact moments, 72 classes to |x|^2 <= 100; within fixed degree q6, q8 fall with depth, q4 does not (MIXED)','model','finite','P0','Exact D0 moments on the infinite model set: 10 true-degree families with >= 3 classes; pooled within-degree rank correlation with Omega -0.22 (q4, p 0.34), -0.60 (q6, p 0.004), -0.70 (q8, p 0.0002); no |x| trend; Omega not separable from |y|^2; verdict MIXED.',[src('E8-THESIS ledger row','record/LEDGER.md')]),
 ('Z8-PRODUCT','Z5 x Z5 product complex: counts, Euler characteristic 1, H_1 = 0','result','finite','P0','Exact finite counts and topology of the product complex; E8 model set is not the product set.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-ZETA','Product and E8 spectral-zeta comparisons','result','finite','P0','No discrimination; suppression weaker on the product; E8 ratios set by degree mismatch.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-WILSON','SU(2) Wilson heatbath on the product complex','result','finite','P0','Modulation acts as an independent-plaquette response; no collective effect, no string tension.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-KS','Kogut-Susskind SU(2) clusters','result','finite','P0','Local energy shifts only; no collective gap result at this size.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-PHOTON','Free-photon isotropy on the product complex','result','finite','P0','Angular shape approaches free Maxwell with patch size; position-confounded arrangement readings withdrawn.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-ARRANGE','Fibonacci arrangement tests','result','finite','P0','No robust arrangement effect; sign depends on null definition.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-TWIST','C5 twist on KS clusters and Wilson heatbath','result','finite','P0','Signed real coupling; no robust arrangement effect.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('Z8-BETASCAN','Bulk-transition scan, radius 2 to 4','result','finite','P0','No 5-sigma hysteresis; susceptibility peak moves with radius; transition region not decided.',[src('P0-Z8 extension note',G+'PF_P0_Z8_NATURAL_EXTENSION_MODEL_2026_12_02.md')]),
 ('E8-PIVOT','Pivot to a non-continuum quasicrystalline foundation (E8 to H4 model set)','model','open','P0',
  'Geometry under test moved from Z5 graphs to the E8 to H4 cut-and-project model set over Z[phi]. Claim limited to: a lattice gauge theory can be defined on this geometry with the Fibonacci coupling as an explicit input.',
  [src('Synthesis p0/p1/p2',G+'PF_SYNTHESIS_P0_P1_P2_2026_12_07.md')]),
 ('E8-P1','p1 chiral Dirac with flux on E8 patches','result','finite','P1','NULL: no chiral or gap signal beyond random nulls; CHI structurally zero for E != 0.',[src('p1 note',G+'PF_P1_CHIRAL_DIRAC_PILOT_2026_12_06.md')]),
 ('E8-P2','p2 zero-field D0: inflation algebra, 4 exact zero modes','result','finite','P1','Exact M1 algebra; 4 exact zero modes; no boundary-specific window response; k(t) not converged.',[src('p0/p1/p2 synthesis',G+'PF_SYNTHESIS_P0_P1_P2_2026_12_07.md')]),
 ('E8-P3','p3 periodic approximants k=1,2','result','finite','P1','INCONCLUSIVE: approximants too coarse (degree-histogram TV 0.92, 0.86); zero modes persist without boundary.',[src('p3 note',G+'PF_P3_PERIODIC_APPROXIMANTS_2026_12_07.md')]),
 ('E8-P4','p4/p4b spectral-zeta benchmark vs the Z5 reference spectra','result','finite','P1','Z5 ratio reproduced; E8 Laplacian ratio rule not met; Fibonacci-weighted hopping NULL.',[src('p4 note',G+'PF_P4_LAPIDUS_ZETA_BENCHMARK_2026_12_07.md')]),
 ('E8-P5-QUENCH','p5 quenched phason ensemble on dW','result','finite','P1','Bounded NULL: no collective flips, shifts under 0.4%.',[src('p5 ensemble note',G+'PF_P5_PHASON_ENSEMBLE_PILOT_2026_12_08.md')]),
 ('E8-P5-S1','p5 Stage 1 reweighting and linear response','result','finite','P1','Triggered by rule, shifts 0.6-1.4%; first-order response only.',[src('p5 stage 1 note',G+'PF_P5_STAGE1_BACKREACTION_2026_12_08.md')]),
 ('E8-P5-S2','p5 Stage 2 annealed smooth HMC: validation stop','result','obstruction','P1','Model/computational stop (V2a fails, 48-70 s per force); not a physics result; p5 closed.',[src('p5 stage 2 note',G+'PF_P5_STAGE2_VALIDATION_STOP_2026_12_09.md')]),
 ('E8-DW-LADDER','dW vs W0 spectral ratio, full ladder (amendment A1)','result','finite','P1','Refuted-Bounded at all three heat times; signal largely degree; N=121 and degree-disjoint radii flagged.',[src('ladder results',G+'PF_QC_DW_LADDER_RESULTS_2026_12_10.md')]),
 ('E8-THESIS','Thesis re-centred on exact cut-and-project properties (user decision 10 Dec)','model','open','P0','No further finite-patch searches for an R^4 continuum limit; focus on exact algebraic and spectral properties. GOAL row unchanged.',[src('ladder results',G+'PF_QC_DW_LADDER_RESULTS_2026_12_10.md')]),
 ('E8-RG-M2','rg_inflation_m2 phi-ladder','result','finite','P1','No observable is a scale-invariance candidate in both series; t-tilde=4 dropped by the KPM gate.',[src('rg_inflation_m2 results (branch record/rg-inflation-m2-run)',G+'PF_RG_INFLATION_M2_RESULTS_2026_12_09.md')]),
]
EDGES=[('E8-X-ORBIT-SIGNATURES','E8-X-TIE-ABLATION','tests-remaining-variance-of'),('E8-X-ORBIT-SIGNATURES','E8-X-SYMMETRY','uses-group-of'),('E8-X-SYMMETRY','E8-X-WINDOW','acts-on'),('E8-X-SYMMETRY','E8-X-INFLATION','relates-to'),('E8-X-TIE-ABLATION','E8-X-INVARIANTS','ablates'),('E8-X-TIE-ABLATION','E8-X-GRAV-R2E','explains-part-of'),('E8-X-INVARIANTS','E8-X-GRAV-R2E','tests-open-question-from'),('E8-X-NSCALE-AUDIT','E8-X-GRAV-R2D','audits-count-law-of'),('E8-X-NSCALE-AUDIT','E8-X-SCALING-CRITERIA','informs'),('E8-X-GRAV-R2E','E8-X-GRAV-R2D','tests-question-from'),('E8-X-GRAV-R2D','E8-X-GRAV-R2C','extends'),('E8-X-MTHEORY-LINK','E8-THESIS','asks-about'),('E8-X-MTHEORY-LINK','E8-X-GRAV-R2D','carries-open-question-from'),('E8-X-NONCRYST','E8-THESIS','supports-retiring-hypercubic-limit'),('E8-X-SCALING-CRITERIA','E8-X-GRAV-R2C','applies-to'),('E8-X-SCALING-CRITERIA','THEOREM','relates-to'),('SRC-YM','THEOREM','source-asserted-existence-only'),('SRC-YM','THEOREM','leaves-open-mass-gap'),('E8-PIVOT','E8-P1','tests-geometry'),('E8-P1','E8-P2','follows'),('E8-P2','E8-P3','removes-boundary-confound'),('E8-P3','E8-P4','follows'),
 ('E8-P2','E8-P5-QUENCH','adds-phason-field'),('E8-P5-QUENCH','E8-P5-S1','back-reaction'),('E8-P5-S1','E8-P5-S2','annealed'),('E8-P2','E8-RG-M2','multi-radius-ladder'),('E8-P5-S2','E8-RG-M2','closed-then-replaced-by'),('E8-RG-M2','E8-DW-LADDER','follows'),('E8-DW-LADDER','E8-THESIS','motivates'),('Z8-PRODUCT','E8-PIVOT','precedes'),('Z8-ZETA','E8-PIVOT','precedes'),('Z8-WILSON','E8-PIVOT','precedes'),('Z8-KS','E8-PIVOT','precedes'),('Z8-PHOTON','E8-PIVOT','precedes'),('Z8-ARRANGE','E8-PIVOT','precedes'),('Z8-TWIST','E8-PIVOT','precedes'),('Z8-BETASCAN','E8-PIVOT','precedes'),('P0','Z8-PRODUCT','extends'),('E8-THESIS','E8-X-INFLATION','requires'),('E8-THESIS','E8-X-ZEROMODES','requires'),('E8-THESIS','E8-X-WINDOW','requires'),('E8-THESIS','E8-X-FIBINPUT','requires'),('E8-X-FIBINPUT','E8-X-EXTRAMODES','follows'),('E8-X-SLICE','E8-X-Z5MATCH','follows'),('E8-X-WINDOW','E8-X-GRAV','follows'),('E8-X-Z5MATCH','E8-X-GRAV','follows'),('E8-X-GRAV','E8-X-GRAV-R2','follows'),('E8-X-GRAV-R2','E8-X-GRAV-R2B','follows'),('E8-X-GRAV-R2B','E8-X-GRAV-R2C','follows'),('E8-X-ZEROMODES','E8-X-EXTRAMODES','follows'),('E8-THESIS','E8-X-SLICE','requires')]
PILLARS=json.loads((Path(__file__).resolve().parents[2]/'record'/'pillars.json').read_text(encoding='utf-8'))
HUBS={q['id']:'PILLAR-'+q['id'] for q in PILLARS}
def pillar_of(nid):
    for q in PILLARS:
        if nid in q['rows']: return q['id']
LEDGER={r['id']:r for r in json.loads((Path(__file__).resolve().parents[2]/'record'/'ledger.json').read_text(encoding='utf-8'))['rows']}
def detail(id,summ):
    r=LEDGER.get(id)
    m=re.search(r'Domain: [^.]*\.',(r['statement']+' '+r['note'])) if r else None
    return summ+(' '+m.group(0) if m else '')
def attach(root):
    p=Path(root)/'knowledge-graph.json'; g=json.loads(p.read_text(encoding='utf-8'))
    RETIRED={'SRC-YM-COMMITTEE'}  # renamed SRC-YM
    g['nodes']=[n for n in g['nodes'] if n['id'] not in RETIRED]
    g['edges']=[e for e in g['edges'] if not (RETIRED & {e.get('from_id'),e.get('to_id')})]
    by={n['id'] for n in g['nodes']}
    for id,title,kind,status,stage,summ,srcs in NODES:
        if id in by:
            for n in g['nodes']:
                if n['id']==id:
                    n['summary']=summ; n['detail']=detail(id,summ); n['title']=title
                    n['checks']=[c for c in n.get('checks',[]) if not c['label'].startswith('Continuum limit')]
            continue
        g['nodes'].append({'id':id,'title':title,'kind':kind,'status':status,'stage':stage,'summary':summ,
          'detail':detail(id,summ),
          'checks':[{'label':'Pre-registered gates recorded in the script docstring','state':'met','note':'See ledger row'}],
          'sources':srcs,'tags':['E8','quasicrystal','finite','2026-12'],'importance':3,'core':False,'route':None})
    # three-pillar organisation: hub nodes, per-node pillar field/tag, chronological arc order, member-of edges
    order=[r for q in PILLARS for r in q['rows']]
    ids0={n['id'] for n in g['nodes']}
    for q in PILLARS:
        hid=HUBS[q['id']]; txt='Pillar '+q['id']+': '+q['title']+'. '+q['blurb']
        hub={'id':hid,'title':'Pillar '+q['id']+' - '+q['title'],'kind':'model','status':'open' if q['id']=='3' else 'finite','stage':'P0','summary':txt,
          'detail':txt,
          'checks':[{'label':'Member rows listed in record/pillars.json','state':'met','note':'One primary pillar per ledger row'}],
          'sources':[src('Record Atlas, pillar view','observatory/record.html')],'tags':['E8','pillar','pillar-'+q['id']],'importance':5,'core':True,'route':None,'pillar':q['id'],'hub':True,'arc':0}
        for i,n in enumerate(g['nodes']):
            if n['id']==hid: g['nodes'][i]=hub; break
        else: g['nodes'].append(hub)
    for n in g['nodes']:
        pid=pillar_of(n['id'])
        if pid and not n.get('hub'):
            n['pillar']=pid; n['arc']=order.index(n['id'])+1
            n['tags']=[t for t in n.get('tags',[]) if not t.startswith('pillar-')]+['pillar-'+pid]
    have={(e['from_id'],e['to_id'],e['kind']) for e in g['edges']}
    ids={n['id'] for n in g['nodes']}
    for n in list(g['nodes']):
        if n.get('pillar') and not n.get('hub'): EDGES.append((n['id'],HUBS[n['pillar']],'member-of'))
    EDGES.extend([(HUBS['1'],HUBS['2'],'degree-and-window-explain'),(HUBS['2'],HUBS['3'],'bounds-what-finite-patches-show'),(HUBS['3'],'THEOREM','leaves-open')])
    for a,b,k in EDGES:
        assert a in ids and b in ids
        if (a,b,k) not in have: g['edges'].append({'from_id':a,'to_id':b,'label':k.replace('-',' '),'kind':k,'status':'tracked'})
    p.write_text(json.dumps(g,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (Path(root)/'knowledge-graph-data.js').write_text('window.SB_KNOWLEDGE_GRAPH='+json.dumps(g,ensure_ascii=False,separators=(',',':'))+';\n')
    return g
if __name__=='__main__':
    g=attach(sys.argv[1] if len(sys.argv)>1 else 'observatory'); print(len(g['nodes']),len(g['edges']))
