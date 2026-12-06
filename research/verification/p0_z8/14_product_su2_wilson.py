"""P0-Z8M Route 1: SU(2) Wilson plaquette action on the product of two Z5 patches (repository builder, explicit 2-skeleton).
Heatbath (Kennedy-Pendleton / rejection), links as unit quaternions. Couplings: uniform beta, or beta_p proportional to the mean
Sturmian weight (tA=1, tB=phi^-2, level = Z5 index k_j of the link) of the plaquette's four links, normalised to mean 1 over the modulated set,
so that all variants have the same mean coupling. Observables: plaquette averages (pure, mixed), and Wilson loops on disc clusters of n plaquettes.
Run from the repository root:  python3 research/verification/p0_z8/14_product_su2_wilson.py [radius] [sweeps]
This is a lattice gauge theory defined on the geometry; it is not a continuum or mass-gap result."""
import sys, itertools, collections, json, pathlib, time
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"research/verification")); sys.path.insert(0, str(ROOT/"research/verification/p0_z8"))
import verify_p0_coupled_spacetime_two_cells_2026_12_01 as m
exec(open(ROOT/"research/verification/p0_z8/07_product_set_counts.py").read().split("def gf2_rank")[0].split("import verify_p0_coupled_spacetime_two_cells_2026_12_01 as m")[1])
PHI = (1+5**.5)/2
import os
# optional axis-dependent Sturmian phase (a deviation from the source, which uses one sequence for all five axes): level_j -> level_j + SHIFT[j]
SHIFT = [int(x) for x in os.environ['ARR_AXPHASE'].split(',')] if os.environ.get('ARR_AXPHASE') else [0, 0, 0, 0, 0]
def stur(level): return 1.0 if int(np.floor((level+1)/PHI)) != int(np.floor(level/PHI)) else PHI**-2

def build(rad, gamma=None):
    gamma = m.gamma.copy() if gamma is None else gamma
    A = factor(rad, gamma); B = factor(rad, gamma)
    ia = {v:i for i,v in enumerate(A["V"])}; ib = {v:i for i,v in enumerate(B["V"])}
    nA, nB = len(A["V"]), len(B["V"])
    vid = lambda a,b: a*nB+b
    links = []; lid = {}; w = []
    for e,(k,j) in enumerate(A["E"]):
        for b in range(nB):
            lid[("A",e,b)] = len(links); links.append((vid(ia[k],b), vid(ia[m.add(k,j)],b))); w.append(stur(k[j]+SHIFT[j]))
    for e,(k,j) in enumerate(B["E"]):
        for a in range(nA):
            lid[("B",a,e)] = len(links); links.append((vid(a,ib[k]), vid(a,ib[m.add(k,j)]))); w.append(stur(k[j]+SHIFT[j]))
    Aidx = {x:i for i,x in enumerate(A["E"])}; Bidx = {x:i for i,x in enumerate(B["E"])}
    plaq = []; kind = []; pcls = []             # pcls: C5 class of a plaquette = (sum of the integer Z^5 coordinates of its base vertex, both factors for a mixed square) mod 5
    # explicit construction
    def Alink(k,j,b): return lid[("A",Aidx[(k,j)],b)]
    def Blink(a,k,j): return lid[("B",a,Bidx[(k,j)])]
    for (k,j,h) in A["F"]:                      # pure squares in factor A: k -> k+e_j -> k+e_j+e_h -> k+e_h -> k
        for b in range(nB):
            plaq.append([(Alink(k,j,b),+1),(Alink(m.add(k,j),h,b),+1),(Alink(m.add(k,h),j,b),-1),(Alink(k,h,b),-1)]); kind.append(0); pcls.append(sum(k) % 5)
    for (k,j,h) in B["F"]:
        for a in range(nA):
            plaq.append([(Blink(a,k,j),+1),(Blink(a,m.add(k,j),h),+1),(Blink(a,m.add(k,h),j),-1),(Blink(a,k,h),-1)]); kind.append(0); pcls.append(sum(k) % 5)
    for (ka,ja) in A["E"]:                      # mixed squares: A-link x B-link
        for (kb,jb) in B["E"]:
            a0 = ia[ka]; a1 = ia[m.add(ka,ja)]
            plaq.append([(Alink(ka,ja,ib[kb]),+1),(Blink(a1,kb,jb),+1),(Alink(ka,ja,ib[m.add(kb,jb)]),-1),(Blink(a0,kb,jb),-1)]); kind.append(1); pcls.append((sum(ka)+sum(kb)) % 5)
    PA = np.array([np.asarray(k, float) @ m.i9.PAR for k in A["V"]]); PB = np.array([np.asarray(k, float) @ m.i9.PAR for k in B["V"]])
    pos = np.array([np.r_[PA[a], PB[b]] for a in range(nA) for b in range(nB)])      # physical R^4 position of each product vertex (z1 of factor A, z1 of factor B)
    return dict(links=np.array(links), w=np.array(w), plaq=plaq, kind=np.array(kind), nV=nA*nB, pos=pos, pcls=np.array(pcls))

# --- quaternions (N,4): q0 + i q.sigma ; 1/2 Tr U = q0
def qmul(a,b):
    a0,a1,a2,a3 = a[...,0],a[...,1],a[...,2],a[...,3]; b0,b1,b2,b3 = b[...,0],b[...,1],b[...,2],b[...,3]
    return np.stack([a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2, a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0],-1)
conj = lambda a: a*np.array([1,-1,-1,-1.0])
def haar(n,rng):
    q = rng.normal(size=(n,4)); return q/np.linalg.norm(q,axis=1,keepdims=True)
def sample_x(alpha, rng):
    """x with density ~ sqrt(1-x^2) exp(alpha x), vectorised; rejection from the Haar density for small alpha, Kennedy-Pendleton for large."""
    x = np.empty(len(alpha)); todo = np.arange(len(alpha))
    while len(todo):
        a = alpha[todo]; n = len(todo); ok = np.zeros(n,bool); xs = np.zeros(n)
        small = a < 2.0
        if small.any():
            q = haar(small.sum(),rng)[:,0]; acc = rng.random(small.sum()) < np.exp(a[small]*(q-1))
            xs[small] = q; ok[small] = acc
        big = ~small
        if big.any():
            ab = a[big]; r = rng.random((4,big.sum()))
            d = -(np.log(r[0])+np.cos(2*np.pi*r[1])**2*np.log(r[2]))/ab
            acc = r[3]**2 <= 1-d/2; xs[big] = 1-d; ok[big] = acc
        x[todo[ok]] = xs[ok]; todo = todo[~ok]
    return x
class Gauge:
    def __init__(s, cx, beta_p, seed=1):
        s.cx = cx; s.rng = np.random.default_rng(seed); s.beta_p = beta_p
        nl = len(cx["links"]); np_ = len(cx["plaq"]); s.nl = nl
        s.PL = np.array([[l for l,_ in p] for p in cx["plaq"]]); s.PS = np.array([[sg for _,sg in p] for p in cx["plaq"]])
        inc = [[] for _ in range(nl)]
        for p in range(np_):
            for pos in range(4): inc[s.PL[p,pos]].append((p,pos))
        s.maxinc = max(map(len,inc)); s.inc_p = -np.ones((nl,s.maxinc),int); s.inc_pos = np.zeros((nl,s.maxinc),int)
        for e,L in enumerate(inc):
            for i,(p,pos) in enumerate(L): s.inc_p[e,i] = p; s.inc_pos[e,i] = pos
        # colour links so that no two links of one colour share a plaquette
        col = -np.ones(nl,int)
        for e in range(nl):
            used = {col[f] for p,_ in inc[e] for f in s.PL[p] if f != e and col[f] >= 0}
            c = 0
            while c in used: c += 1
            col[e] = c
        s.classes = [np.where(col==c)[0] for c in range(col.max()+1)]
        s.U = haar(nl,s.rng)
    def staples(s, links):
        P = s.inc_p[links]; pos = s.inc_pos[links]; valid = P >= 0; Pc = np.where(valid,P,0)
        X = np.tile(np.array([1,0,0,0.0]),(*P.shape,1))
        for step in (1,2,3):
            f = s.PL[Pc,(pos+step)%4]; sg = s.PS[Pc,(pos+step)%4]
            Uf = s.U[f]; Uf = np.where((sg>0)[...,None],Uf,conj(Uf)); X = qmul(X,Uf)
        sgn0 = s.PS[Pc,pos]; X = np.where((sgn0>0)[...,None],X,conj(X))
        wgt = np.where(valid,s.beta_p[Pc],0.0)
        return (X*wgt[...,None]).sum(1)
    def sweep(s):
        for links in s.classes:
            A = s.staples(links); k = np.linalg.norm(A,axis=1); good = k > 1e-12
            nvec = np.where(good[:,None], conj(A)/np.where(good,k,1)[:,None], haar(len(links),s.rng))
            x = np.where(good, sample_x(np.where(good,k,1.0),s.rng), 2*s.rng.random(len(links))-1)
            r = s.rng.normal(size=(len(links),4)); r -= (r*nvec).sum(1,keepdims=True)*nvec; r /= np.linalg.norm(r,axis=1,keepdims=True)
            s.U[links] = x[:,None]*nvec + np.sqrt(np.clip(1-x**2,0,None))[:,None]*r
    def plaq_q(s):
        Q = np.tile(np.array([1,0,0,0.0]),(len(s.PL),1))
        for pos in range(4):
            U = s.U[s.PL[:,pos]]; U = np.where((s.PS[:,pos]>0)[:,None],U,conj(U)); Q = qmul(Q,U)
        return Q
def clusters(cx, G, nmax, per_n, rng):
    """disc clusters of n plaquettes (grown through shared links) whose boundary is one simple cycle"""
    PL = G.PL; edges_of = [set(map(int,PL[p])) for p in range(len(PL))]
    byl = collections.defaultdict(list)
    for p in range(len(PL)):
        for e in PL[p]: byl[int(e)].append(p)
    out = {n:[] for n in range(1,nmax+1)}; tries = 0
    seeds = rng.permutation(len(PL))
    for s0 in seeds:
        for n in range(1,nmax+1):
            if len(out[n]) >= per_n: continue
            cl = [int(s0)]
            while len(cl) < n:
                nb = list({q for p in cl for e in PL[p] for q in byl[int(e)] if q not in cl}); 
                if not nb: break
                cl.append(int(rng.choice(nb)))
            if len(cl) < n: continue
            bd = collections.Counter(int(e) for p in cl for e in PL[p]); bd = [e for e,c in bd.items() if c == 1]
            vs = collections.defaultdict(list)
            for e in bd:
                a,b = cx["links"][e]; vs[a].append((e,b)); vs[b].append((e,a))
            if not bd or any(len(v) != 2 for v in vs.values()): continue
            start = bd[0]; a0,b0 = cx["links"][start]; seq = [(start,+1)]; cur = b0; prev = start
            while cur != a0:
                (e1,n1),(e2,n2) = vs[cur]; e,nx = (e1,n1) if e1 != prev else (e2,n2)
                a,b = cx["links"][e]; seq.append((e, +1 if a == cur else -1)); prev = e; cur = nx
                if len(seq) > len(bd): break
            if len(seq) != len(bd): continue
            out[n].append(seq)
    return out
def wilson(G, seq):
    Q = np.array([1,0,0,0.0])
    for e,sg in seq: Q = qmul(Q, G.U[e] if sg>0 else conj(G.U[e]))
    return Q[0]
def run(rad, sweeps, betas, seed=1):
    cx = build(rad); nl = len(cx["links"]); kind = cx["kind"]
    w = cx["w"]; cp = np.array([w[[l for l,_ in p]].mean() for p in cx["plaq"]])
    def coupling(variant, b):
        c = np.ones(len(cp)); sel = {"uniform":np.zeros(len(cp),bool),"fib_all":np.ones(len(cp),bool),"fib_pure":kind==0,"fib_mixed":kind==1}[variant]
        if sel.any(): c[sel] = cp[sel]/cp[sel].mean()
        return b*c
    print(f"radius {rad}: vertices {cx['nV']}, links {nl}, plaquettes {len(cx['plaq'])} (pure {(kind==0).sum()}, mixed {(kind==1).sum()})", flush=True)
    res = {}; rng = np.random.default_rng(seed+99)
    G0 = Gauge(cx, np.ones(len(cp)), seed); cl = clusters(cx, G0, 5, 120, rng); print("clusters:", {n:len(v) for n,v in cl.items()}, "colours", len(G0.classes), "max plaquettes per link", G0.maxinc, flush=True)
    for b in betas:
        for variant in ("uniform","fib_all","fib_pure","fib_mixed"):
            G = Gauge(cx, coupling(variant,b), seed)
            for _ in range(sweeps//3): G.sweep()
            P = []; W = {n:[] for n in cl}
            for t in range(sweeps):
                G.sweep()
                if t % 2 == 0:
                    q = G.plaq_q()[:,0]; P.append((q[kind==0].mean(), q[kind==1].mean()))
                    for n,seqs in cl.items(): W[n].append(np.mean([wilson(G,sq) for sq in seqs]) if seqs else np.nan)
            P = np.array(P); res[f"{variant}_beta{b}"] = dict(plaq_pure=float(P[:,0].mean()), plaq_mixed=float(P[:,1].mean()), plaq_pure_err=float(P[:,0].std()/np.sqrt(len(P))), plaq_mixed_err=float(P[:,1].std()/np.sqrt(len(P))),
                wilson={n:float(np.mean(v)) for n,v in W.items()}, wilson_err={n:float(np.std(v)/np.sqrt(len(v))) for n,v in W.items()})
            r = res[f"{variant}_beta{b}"]; print(f"beta {b} {variant:9s} <P> pure {r['plaq_pure']:.4f} mixed {r['plaq_mixed']:.4f}  W(n=1..5) "+" ".join(f"{r['wilson'][n]:.4f}" for n in sorted(W)), flush=True)
    return res
if __name__ == "__main__":
    rad = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0; sweeps = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    t0 = time.time(); r = run(rad, sweeps, (0.5,1.0,1.5,2.0)); print("seconds", round(time.time()-t0))
    json.dump(r, open(f"gauge_radius{rad}.json","w"), indent=1)
