"""Arrangement test: does the Fibonacci ARRANGEMENT of plaquette couplings matter, beyond their distribution?

Question. In scripts 12 to 16 the modulated couplings changed local observables as an independent-plaquette response predicts. If the aperiodic order
carries any collective content, then at the same coupling distribution a Fibonacci arrangement must differ from a random arrangement of the same couplings.

Design (SU(2) Wilson heatbath on the Z5 x Z5 product complex, script 14):
  uniform   all plaquettes beta
  fib       beta_p = beta * c_p, c_p = mean Sturmian weight of the plaquette's four links, normalised to mean 1 within pure and within mixed squares
  linkshuf  the same multiset of LINK weights permuted at random (several seeds), plaquette couplings built from them in the same way: same distribution of
            link weights, same short-range correlation between neighbouring plaquettes that follows from sharing links, but no Sturmian order along the lattice
            (a plaquette-level shuffle would also remove the link-sharing correlation, which any link-derived coupling has; the first trial at radius 4 showed that
            a 30% difference at d = 1 comes from that, so it is not evidence of order)
  sorted    POSITIVE CONTROL: the fib multiset of c_p ordered by graph distance from the centre (a smooth large-scale arrangement); the test must detect sorted vs linkshuf
Observable: connected plaquette-plaquette correlator C(d) = <x_p x_q>_c, x = 1/2 Tr U_p, q at plaquette-graph distance d from p (plaquettes adjacent when they
share a link), sources in the interior (at least MARGIN steps from the patch edge: plaquettes containing a link that lies in few plaquettes, the lowest 4% of links by plaquette count). Error bars: jackknife over measurement blocks; shuffle scatter included.
Pre-registered rule (printed by `summary`). Neighbouring plaquettes share links, so a Fibonacci arrangement correlates neighbouring couplings more than random link
weights do; a difference at d = 1, 2 is expected and is not evidence of order. The decision uses d >= 3 only:
  LONG-RANGE ARRANGEMENT EFFECT  if fib differs from linkshuf by |z| >= 3 at two distances d >= 3 with one sign (or |z| >= 5 at one) AND the positive control
                                 (sorted vs linkshuf) is detected at some d >= 3;
  NO LONG-RANGE EFFECT           if no d >= 3 reaches |z| >= 3, the positive control is detected, and the 3-sigma sensitivity at some d >= 3 is 30% or better;
  INCONCLUSIVE                   otherwise (more sweeps, or ARR_NSRC larger).

Usage (repository root, numpy and scipy only; environment variables ARR_NSRC = number of source plaquettes, ARR_DMAX = largest distance):
  python3 research/verification/p0_z8/17_arrangement_test.py run RADIUS SWEEPS [BETA ...]     # writes arrangement_r<RADIUS>.json in the current directory after every finished run
Recommended: radius 4 pilot  ARR_NSRC=5000 ARR_DMAX=5 ... run 4.0 2000 2.0   (about 4 minutes; inconclusive by design)
             decisive run    ARR_NSRC=20000 ARR_DMAX=4 ... run 8.0 3000 2.0  (about 2.5 hours on 3 cores, about 3 GB)
  python3 research/verification/p0_z8/17_arrangement_test.py summary arrangement_r3.0.json arrangement_r8.0.json
"""
import sys, json, time, pathlib, collections, importlib.util, multiprocessing as mp
import numpy as np, scipy.sparse as sp
ROOT = pathlib.Path(__file__).resolve().parents[3]
_s = importlib.util.spec_from_file_location("g14", str(ROOT/"research/verification/p0_z8/14_product_su2_wilson.py")); g = importlib.util.module_from_spec(_s); _s.loader.exec_module(g)
import os
DMAX = int(os.environ.get('ARR_DMAX', 5)); MARGIN = 3; NSRC = int(os.environ.get('ARR_NSRC', 600)); NSHUF = 3; NBLOCK = 10

def geometry(cx, seed=0):
    PL = np.array([[l for l, _ in p] for p in cx["plaq"]]); n = len(PL)
    byl = collections.defaultdict(list)
    for p in range(n):
        for l in PL[p]: byl[int(l)].append(p)
    rows = []; cols = []
    for l, ps in byl.items():
        for a in ps:
            for b in ps:
                if a != b: rows.append(a); cols.append(b)
    A = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)); A.data[:] = 1
    cnt = np.array([len(byl[l]) for l in range(len(cx["links"]))]); thr = min(t for t in range(1, 20) if (cnt <= t).mean() >= 0.04)
    boundary = [p for p in range(n) if any(len(byl[int(l)]) <= thr for l in PL[p])]
    def bfs(srcs, dmax=None):
        dist = -np.ones(n, int); front = np.array(srcs); dist[front] = 0; d = 0
        while len(front) and (dmax is None or d < dmax):
            nb = np.unique(A[front].indices); nb = nb[dist[nb] < 0]; d += 1; dist[nb] = d; front = nb
        return dist
    dbd = bfs(boundary)
    rng = np.random.default_rng(seed); interior = np.where(dbd >= MARGIN)[0]
    src = np.sort(rng.choice(interior, size=min(NSRC, len(interior)), replace=False))
    T = [None] + [[] for _ in range(DMAX)]
    for c0 in range(0, len(src), 2000):
        ch = src[c0:c0+2000]; E = sp.csr_matrix((np.ones(len(ch)), (np.arange(len(ch)), ch)), shape=(len(ch), n)); visited = E.copy(); front = E
        for dd in range(1, DMAX+1):
            nxt = front @ A; nxt.data[:] = 1; nxt = nxt - nxt.multiply(visited); nxt.eliminate_zeros(); nxt = sp.csr_matrix(nxt)
            cnt = np.asarray(nxt.sum(1)).ravel(); cnt[cnt == 0] = 1
            T[dd].append(sp.diags(1.0/cnt) @ nxt); visited = visited + nxt; front = nxt
    T = [None] + [sp.vstack(T[dd]).tocsr() for dd in range(1, DMAX+1)]
    centre = int(np.argmax(dbd)); dcen = bfs([centre])
    return dict(n=n, src=src, T=T, dcen=dcen, n_interior=len(interior), max_dist_boundary=int(dbd.max()))

def couplings(cx, geo, variant, beta, seed):
    w = cx["w"]; kind = cx["kind"]
    if variant == "linkshuf": w = np.random.default_rng(1000+seed).permutation(w)     # same link-weight multiset, Sturmian order destroyed, link sharing kept
    cp = np.array([w[[l for l, _ in p]].mean() for p in cx["plaq"]])
    c = np.ones(len(cp))
    for k in (0, 1):
        sel = np.where(kind == k)[0]; v = cp[sel]/cp[sel].mean()
        if variant == "uniform": v = np.ones_like(v)
        elif variant == "sorted": v = np.sort(v)[np.argsort(np.argsort(geo["dcen"][sel], kind="stable"), kind="stable")]
        c[sel] = v
    return beta*c

def task(args):
    cx, geo, variant, beta, seed, sweeps = args
    G = g.Gauge(cx, couplings(cx, geo, variant, beta, seed), seed+1)
    for _ in range(max(100, sweeps//5)): G.sweep()
    src = geo["src"]; ns = len(range(0, sweeps, 2)); blk = lambda i: min(i*NBLOCK//ns, NBLOCK-1)
    Sx = np.zeros((NBLOCK, len(src))); Sy = np.zeros((NBLOCK, DMAX, len(src))); Sxy = np.zeros((NBLOCK, DMAX, len(src))); cnt = np.zeros(NBLOCK); mean_x = []
    i = 0
    for t in range(sweeps):
        G.sweep()
        if t % 2 == 0:
            x = G.plaq_q()[:, 0]; xs = x[src]; y = np.stack([geo["T"][d] @ x for d in range(1, DMAX+1)]); k = blk(i); i += 1
            Sx[k] += xs; Sy[k] += y; Sxy[k] += xs*y; cnt[k] += 1; mean_x.append(x.mean())
    def corr(keep):
        n_ = cnt[keep].sum(); mx = Sx[keep].sum(0)/n_; my = Sy[keep].sum(0)/n_; mxy = Sxy[keep].sum(0)/n_
        return (mxy - mx*my).mean(1)
    allb = np.arange(NBLOCK); full = corr(allb); jk = np.array([corr(np.delete(allb, b_)) for b_ in range(NBLOCK)])
    err = np.sqrt((NBLOCK-1)/NBLOCK*((jk-jk.mean(0))**2).sum(0)); ns = int(cnt.sum())
    return dict(variant=variant, beta=beta, seed=seed, mean_plaq=float(np.mean(mean_x)), C=full.tolist(), err=err.tolist(), samples=ns)

def run(radius, sweeps, betas):
    cx = g.build(radius); geo = geometry(cx)
    print(f"radius {radius}: {geo['n']} plaquettes, {len(cx['links'])} links, interior {geo['n_interior']}, sources {len(geo['src'])}, max distance to boundary {geo['max_dist_boundary']}", flush=True)
    jobs = []
    for b in betas:
        jobs += [(cx, geo, "uniform", b, 0, sweeps), (cx, geo, "fib", b, 0, sweeps), (cx, geo, "sorted", b, 0, sweeps)] + [(cx, geo, "linkshuf", b, s, sweeps) for s in range(NSHUF)]
    t0 = time.time(); ctx = mp.get_context("fork"); out = []
    with ctx.Pool(3) as pool:
        for r in pool.imap_unordered(task, jobs):
            out.append(r); json.dump(dict(radius=radius, sweeps=sweeps, plaquettes=geo["n"], sources=len(geo["src"]), dmax=DMAX, runs=out), open(f"arrangement_r{radius}.json", "w"), indent=1); print(f"  done {r['variant']:7s} beta {r['beta']} seed {r['seed']}  <x> {r['mean_plaq']:.4f}  C(1..{DMAX}) " + " ".join(f"{c:.2e}" for c in r["C"]) + f"   [{time.time()-t0:.0f}s]", flush=True)

def analyse(res):
    rep = {}
    for b in sorted({r["beta"] for r in res["runs"]}):
        R = [r for r in res["runs"] if r["beta"] == b]; get = lambda v: [r for r in R if r["variant"] == v]
        shuf = get("linkshuf"); Cs = np.array([r["C"] for r in shuf]); es = np.array([r["err"] for r in shuf])
        mean_s = Cs.mean(0); err_s = np.sqrt((es**2).mean(0)/len(shuf) + Cs.var(0, ddof=1)/len(shuf))
        z = {}
        for v in ("fib", "sorted", "uniform"):
            r = get(v)[0]; C = np.array(r["C"]); e = np.array(r["err"]); z[v] = ((C-mean_s)/np.sqrt(e**2+err_s**2)).tolist()
            z[v+"_rel"] = ((C-mean_s)/np.abs(mean_s)).tolist()
        sens = (3*np.sqrt(np.array(get("fib")[0]["err"])**2+err_s**2)/np.abs(mean_s)).tolist()
        rep[b] = dict(C_shuf=mean_s.tolist(), z=z, sensitivity_3sigma_rel=sens, mean_plaq={v: get(v)[0]["mean_plaq"] for v in ("uniform", "fib", "sorted")}|{"linkshuf": float(np.mean([r["mean_plaq"] for r in shuf]))})
    return rep

def verdict(rep):
    """Short range (d = 1, 2) and long range (d >= 3) are judged separately. Sorted vs linkshuf at d >= 3 is the power check."""
    out = {}
    for b, r in rep.items():
        zs = np.array(r["z"]["sorted"]); zf = np.array(r["z"]["fib"])
        power_long = bool((np.abs(zs[2:]) >= 3).any()); short = [(i+1, float(z)) for i, z in enumerate(zf[:2]) if abs(z) >= 3]
        hits = [(i+3, float(z)) for i, z in enumerate(zf[2:]) if abs(z) >= 3]
        same = len(hits) >= 2 and len({np.sign(z) for _, z in hits}) == 1; strong = any(abs(z) >= 5 for _, z in hits)
        if not power_long: v = "LONG RANGE INCONCLUSIVE: the positive control (sorted vs linkshuf) is not detected at d >= 3; increase sweeps or ARR_NSRC"
        elif same or strong: v = "LONG-RANGE DIFFERENCE (d >= 3): fib differs from linkshuf. CAUTION: a nearest-neighbour correlation of couplings compounds with d (see the per-step ratios and the Gaussian test, script 18), so this alone does not show order beyond neighbours"
        elif not hits and not (np.array(r["sensitivity_3sigma_rel"][2:]) <= 0.30).any(): v = "LONG RANGE INCONCLUSIVE: no |z| >= 3 at d >= 3 but the 3-sigma sensitivity there is above 30%; increase sweeps or ARR_NSRC"
        elif not hits: v = "NO LONG-RANGE EFFECT (d >= 3) with the positive control detected: the Fibonacci arrangement acts only through short-range coupling correlations"
        else: v = "LONG RANGE INCONCLUSIVE: a single |z| between 3 and 5 at d >= 3"
        out[b] = dict(power_positive_control_long_range=power_long, short_range_hits=short, long_range_hits=hits, verdict=v)
    return out

def summary(files):
    for f in files:
        res = json.load(open(f)); rep = analyse(res); ver = verdict(rep)
        print(f"\n== {f}: radius {res['radius']}, {res['plaquettes']} plaquettes, {res['sweeps']} sweeps, {res['sources']} sources")
        for b in rep:
            r = rep[b]; print(f" beta {b}: mean plaquette  " + "  ".join(f"{k} {v:.4f}" for k, v in r["mean_plaq"].items()))
            print("   C_linkshuf(d)      ", " ".join(f"{c:9.2e}" for c in r["C_shuf"]))
            print("   z fib vs linkshuf   ", " ".join(f"{z:9.2f}" for z in r["z"]["fib"]))
            print("   z sorted vs linkshuf(+)", " ".join(f"{z:9.2f}" for z in r["z"]["sorted"]))
            print("   3-sigma sensitivity ", " ".join(f"{s:9.2f}" for s in r["sensitivity_3sigma_rel"]), "(relative to C_shuf)")
            for v in ("fib", "sorted"):
                pass
            print("   fib relative diff   ", " ".join(f"{z:9.3f}" for z in r["z"]["fib_rel"]))
            print("   verdict:", ver[b]["verdict"])
    if len(files) == 2:
        a, b = [json.load(open(f)) for f in files]; ra, rb = analyse(a), analyse(b)
        print("\nScaling between the two radii (relative fib-vs-linkshuf difference by distance); an inflation-covariant effect would repeat:")
        for beta in ra:
            if beta in rb: print(f" beta {beta}: r={a['radius']}", np.round(ra[beta]["z"]["fib_rel"], 3), "  r=" + str(b["radius"]), np.round(rb[beta]["z"]["fib_rel"], 3))

if __name__ == "__main__":
    if sys.argv[1] == "run": run(float(sys.argv[2]), int(sys.argv[3]), [float(x) for x in sys.argv[4:]] or [2.0])
    else: summary(sys.argv[2:])
