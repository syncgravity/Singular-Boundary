"""H_1(factor; F2) of the Z5 patch (vertices, +e_j links, unit-square 2-cells of the P0-2CELL record) for growing radius.
Kunneth over F2: H_1(A x B) = H_1(A) (x) H_0(B) + H_0(A) (x) H_1(B), so the product has H_1 = 0 iff both factors are connected with H_1 = 0.
(The product's two-cells include mixed squares; H_1 depends only on the 2-skeleton.) Run from the repository root."""
import sys, pathlib, time, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT/"research/verification/p0_z8"))
exec(open(ROOT/"research/verification/p0_z8/07_product_set_counts.py").read().split("def product_counts")[0].replace("ROOT = pathlib.Path(__file__).resolve().parents[3]","ROOT = pathlib.Path('"+str(ROOT)+"')"))
for rad in [float(x) for x in sys.argv[1:]] or [3.0,4.0,5.0,6.0,8.0]:
    t=time.time(); A = factor(rad, m.gamma.copy()); V=A["V"]; idx={v:i for i,v in enumerate(V)}
    par=list(range(len(V)))
    def find(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for k,j in A["E"]: par[find(idx[k])]=find(idx[m.add(k,j)])
    comps=len({find(i) for i in range(len(V))})
    eid={e:i for i,e in enumerate(A["E"])}
    rows=[sum(1<<eid[x] for x in [(k,j),(m.add(k,h),j),(k,h),(m.add(k,j),h)]) for k,j,h in A["F"]]
    r=gf2_rank(rows); cyc=len(A["E"])-len(V)+comps
    print(f"radius {rad}: vertices {len(V)}, links {len(A['E'])}, faces {len(A['F'])}, components {comps}, cycle-space dim {cyc}, GF(2) rank of faces {r}, H1 dim {cyc-r}, product H1 = {'0' if comps==1 and cyc==r else 'nonzero'} ({time.time()-t:.0f}s)", flush=True)
