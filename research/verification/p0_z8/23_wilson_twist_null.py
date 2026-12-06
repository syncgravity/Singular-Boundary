"""C5 twist on the SU(2) Wilson heatbath of the Z5 x Z5 product complex, with same-kind shuffled nulls (reuses scripts 14 and 17).

Coupling of plaquette p:  beta_p = beta * base_p * f_p,  base_p = 1 (uniform) or the mean Sturmian weight of its four links normalised to mean 1 within each kind (fib),
f_p = cos(2 pi k_p / 5) on the twisted set (k_p = `pcls`, my rule, defined in script 14) and 1 elsewhere. A U(1) phase on an SU(2) plaquette is exactly this signed real coupling (script 22).
The heatbath handles beta_p < 0 unchanged (checked: single plaquette at beta = +-0.7, +-2 against the exact I_2/I_1).
Mean of cos over the five classes is 0 and mean |cos| is 0.647: the twisted model is strongly sign-disordered, so thermalisation is checked (hot and cold starts).

Variants (twist type tw in {all, pure, mixed}; the base is the same in every variant, so the weights sit on the same plaquettes):
  twist     f_p as defined above
  gshuf     f_p permuted among the twisted plaquettes of the same kind over the whole patch (NSHUF seeds); base_p stays on its plaquette
  cshuf     f_p permuted within spatial cells (CELL, physical 4D units) separately per kind: removes any spatial gradient of pcls but keeps it locally (NSHUF seeds)
  sorted    POSITIVE CONTROL: the same multiset of f_p per kind ordered by graph distance from the patch centre
  untwisted f_p = 1 (reference)
Observables (sources: the interior sample of script 17, MARGIN = 3; ring averages at graph distance d; jackknife over NBLOCK blocks):
  C(d)   connected <x_p x_q>,  x = 1/2 Tr U_p;   Cs(d) the same for y = sign(beta_p) x (so a frustration pattern does not average out);   C2(d) the same for x^2
  E_mag  mean of y over the interior sample;   q_P  Edwards-Anderson plaquette overlap, mean over the sample of the cross-block product xbar_b xbar_b' (unbiased by noise)
  thermalisation: hot (Haar) and cold (identity) starts; their E_mag must agree within 3 sigma, and the first-half and second-half E_mag are printed.
PRE-REGISTERED RULE (written before any run). For each (base, twist type, observable O in {C, Cs, C2}), z = (twist - null mean)/sqrt(err_twist^2 + err_null^2), err_null from jackknife and seed spread.
  ARRANGEMENT EFFECT for O:   |z| >= 3 at two distances d >= 3 with one sign (or |z| >= 5 at one) against BOTH nulls (gshuf and cshuf), at two or more values of beta,
                              AND the positive control (sorted vs gshuf) is detected at some d >= 3 for O, AND hot and cold starts agree.
  For E_mag and q_P:          |z| >= 3 against both nulls at two or more values of beta, same conditions.
  NO EFFECT for O:            no such hit, the positive control is detected, and the 3-sigma sensitivity at some d >= 3 is 30% or better.
  Otherwise INCONCLUSIVE. d = 1, 2 are reported but never decisive.
Usage (repository root):  python3 research/verification/p0_z8/23_wilson_twist_null.py run RADIUS SWEEPS BETA [BETA ...]     env: TW_BASE (uniform,fib), TW_TYPES (all,pure,mixed), TW_CELL (2.0), TW_NSHUF (5), ARR_NSRC, ARR_DMAX, ARR_AXPHASE, TW_PROCS (2)
          python3 research/verification/p0_z8/23_wilson_twist_null.py summary twist_r<RADIUS>.json
"""
import sys, os, json, time, pathlib, importlib.util, collections, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
def _load(name, fname):
    s = importlib.util.spec_from_file_location(name, str(HERE/fname)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
g = _load("g14", "14_product_su2_wilson.py"); A17 = _load("a17", "17_arrangement_test.py")
DMAX, NBLOCK = A17.DMAX, A17.NBLOCK
BASES = os.environ.get("TW_BASE", "uniform,fib").split(","); TYPES = os.environ.get("TW_TYPES", "all,pure,mixed").split(",")
CELL = float(os.environ.get("TW_CELL", 2.0)); CELLS = [float(x) for x in os.environ.get("TW_CELLS", os.environ.get("TW_CELL", "2.0")).split(",")]; NSHUF = int(os.environ.get("TW_NSHUF", 5)); PROCS = int(os.environ.get("TW_PROCS", 2))
OBS = ("C", "Cs", "C2")

def base_weights(cx, base):
    kind = cx["kind"]; c = np.ones(len(kind))
    if base == "fib":
        w = cx["w"]; cp = np.array([w[[l for l, _ in p]].mean() for p in cx["plaq"]])
        for k in (0, 1): sel = kind == k; c[sel] = cp[sel]/cp[sel].mean()
    return c

def cell_key(cx, cell):
    pos = cx["pos"]; first = np.array([cx["links"][p[0][0]][0] for p in cx["plaq"]])
    return [tuple(np.floor(pos[v]/cell).astype(int)) for v in first]

def factors(cx, geo, typ, variant, seed, cell=CELL):
    kind = cx["kind"]; f = np.cos(2*np.pi*cx["pcls"]/5.0); sel = {"all": np.ones(len(kind), bool), "pure": kind == 0, "mixed": kind == 1}[typ]
    out = np.ones(len(kind)); out[sel] = f[sel]
    if variant == "untwisted": return np.ones(len(kind))
    rng = np.random.default_rng(5000+seed)
    if variant == "gshuf":
        for k in (0, 1):
            idx = np.where(sel & (kind == k))[0]; out[idx] = out[rng.permutation(idx)]
    elif variant == "cshuf":
        keys = cell_key(cx, cell); groups = collections.defaultdict(list)
        for p in np.where(sel)[0]: groups[(keys[p], int(kind[p]))].append(p)
        for idx in groups.values():
            idx = np.array(idx); out[idx] = out[rng.permutation(idx)]
    elif variant == "sorted":
        for k in (0, 1):
            idx = np.where(sel & (kind == k))[0]; vals = np.sort(out[idx]); order = np.argsort(geo["dcen_p"][idx], kind="stable"); res = np.empty(len(idx)); res[order] = vals; out[idx] = res
    return out

def task(args):
    cx, geo, base, typ, variant, beta, seed, sweeps, start, cell = args
    f = factors(cx, geo, typ, variant, seed, cell); bp = beta*base_weights(cx, base)*f
    G = g.Gauge(cx, bp, seed+11)
    if start == "cold": G.U[:] = np.array([1, 0, 0, 0.0])
    for _ in range(max(100, sweeps//5)): G.sweep()
    src = geo["src"]; sgn = np.where(bp >= 0, 1.0, -1.0); nsrc = len(src); ns = len(range(0, sweeps, 2)); blk = lambda i: min(i*NBLOCK//ns, NBLOCK-1)
    Sx = np.zeros((3, NBLOCK, nsrc)); Sy = np.zeros((3, NBLOCK, DMAX, nsrc)); Sxy = np.zeros_like(Sy); cnt = np.zeros(NBLOCK)
    Sp = np.zeros((NBLOCK, nsrc)); Em = np.zeros(NBLOCK); i = 0; mean_x = []
    for t in range(sweeps):
        G.sweep()
        if t % 2 == 0:
            x = G.plaq_q()[:, 0]; k = blk(i); i += 1; cnt[k] += 1; mean_x.append(x.mean())
            for o, v in enumerate((x, sgn*x, x*x)):
                vs = v[src]; y = np.stack([geo["T"][d] @ v for d in range(1, DMAX+1)])
                Sx[o, k] += vs; Sy[o, k] += y; Sxy[o, k] += vs*y
            Sp[k] += x[src]; Em[k] += (sgn*x)[src].mean()
    def corr(keep):
        n_ = cnt[keep].sum(); out = []
        for o in range(3):
            mx = Sx[o][keep].sum(0)/n_; my = Sy[o][keep].sum(0)/n_; mxy = Sxy[o][keep].sum(0)/n_; out.append((mxy-mx*my).mean(1))
        return np.array(out)
    def scal(keep):
        n_ = cnt[keep].sum(); e = Em[keep].sum()/n_
        xb = Sp[keep]/cnt[keep][:, None]; b = len(xb); cross = (xb.sum(0)**2 - (xb**2).sum(0))/(b*(b-1)); return e, float(cross.mean())
    allb = np.arange(NBLOCK); full = corr(allb); jk = np.array([corr(np.delete(allb, b_)) for b_ in range(NBLOCK)])
    err = np.sqrt((NBLOCK-1)/NBLOCK*((jk-jk.mean(0))**2).sum(0)); e0, q0 = scal(allb); js = np.array([scal(np.delete(allb, b_)) for b_ in range(NBLOCK)])
    es = np.sqrt((NBLOCK-1)/NBLOCK*((js-js.mean(0))**2).sum(0)); h = NBLOCK//2
    return dict(base=base, typ=typ, variant=variant, cell=cell, beta=beta, seed=seed, start=start, mean_plaq=float(np.mean(mean_x)), C=full.tolist(), err=err.tolist(), E_mag=float(e0), E_err=float(es[0]),
                q_P=float(q0), q_err=float(es[1]), E_first=float(Em[:h].sum()/cnt[:h].sum()), E_second=float(Em[h:].sum()/cnt[h:].sum()), samples=int(cnt.sum()))

def run(radius, sweeps, betas):
    cx = g.build(radius); geo = A17.geometry(cx)
    first = np.array([cx["links"][p[0][0]][0] for p in cx["plaq"]]); PL = np.array([[l for l, _ in p] for p in cx["plaq"]])
    geo["dcen_p"] = geo["dcen"]
    print(f"radius {radius}: {geo['n']} plaquettes, interior {geo['n_interior']}, sources {len(geo['src'])}", flush=True)
    kind = cx["kind"]; f = np.cos(2*np.pi*cx["pcls"]/5); sh = np.digitize(geo["dcen"], [3, 6, 9, 12, 15])
    print("diagnostic, mean(cos) / mean|cos| by distance shell from the centre, pure | mixed:", flush=True)
    for s_ in range(sh.max()+1):
        row = []
        for k in (0, 1):
            m = (sh == s_) & (kind == k)
            row.append("n/a" if m.sum() == 0 else f"{f[m].mean():+.3f}/{np.abs(f[m]).mean():.3f} (n {m.sum()})")
        print(f"   shell {s_}: {row[0]} | {row[1]}", flush=True)
    jobs = []
    for b in betas:
        for base in BASES:
            jobs.append((cx, geo, base, "none", "untwisted", b, 0, sweeps, "hot", CELL))
            for typ in TYPES:
                jobs += [(cx, geo, base, typ, "twist", b, 0, sweeps, "hot", CELL), (cx, geo, base, typ, "twist", b, 0, sweeps, "cold", CELL), (cx, geo, base, typ, "sorted", b, 0, sweeps, "hot", CELL)]
                jobs += [(cx, geo, base, typ, "gshuf", b, s, sweeps, "hot", CELL) for s in range(NSHUF)]
                jobs += [(cx, geo, base, typ, "cshuf", b, s, sweeps, "hot", c) for c in CELLS for s in range(NSHUF)]
    jobs = [(a[0], a[1], a[2], ("all" if a[3] == "none" else a[3])) + a[4:] for a in jobs]
    print(len(jobs), "jobs", flush=True); out = []; t0 = time.time(); ctx = mp.get_context("fork")
    with ctx.Pool(PROCS) as pool:
        for r in pool.imap_unordered(task, jobs):
            out.append(r); json.dump(dict(radius=radius, sweeps=sweeps, plaquettes=geo["n"], sources=len(geo["src"]), dmax=DMAX, cell=CELL, runs=out), open(f"twist_r{radius}.json", "w"), indent=1)
            print(f"  done {len(out)}/{len(jobs)} {r['base']} {r['typ']} {r['variant']}{'@'+str(r['cell']) if r['variant']=='cshuf' else ''} beta {r['beta']} {r['start']} seed {r['seed']}  <x> {r['mean_plaq']:.4f} E_mag {r['E_mag']:.4f}  ({time.time()-t0:.0f}s)", flush=True)

def zscore(a, b, ea, eb): return (a-b)/np.sqrt(ea**2+eb**2)
def summary(path):
    res = json.load(open(path)); R = res["runs"]; key = lambda r: (r["base"], r["typ"], r["beta"])
    for base, typ, beta in sorted({key(r) for r in R if r["variant"] != "untwisted"}):
        sub = [r for r in R if key(r) == (base, typ, beta)]
        tw = [r for r in sub if r["variant"] == "twist" and r["start"] == "hot"]; cold = [r for r in sub if r["variant"] == "twist" and r["start"] == "cold"]; so = [r for r in sub if r["variant"] == "sorted"]
        if not tw or not cold or not so: continue
        tw, cold, so = tw[0], cold[0], so[0]; print(f"\n== base {base}  twist {typ}  beta {beta}   (hot E_mag {tw['E_mag']:.4f} +- {tw['E_err']:.4f}, cold {cold['E_mag']:.4f} +- {cold['E_err']:.4f}, "
              f"hot first/second half {tw['E_first']:.4f}/{tw['E_second']:.4f}; hot-cold z {zscore(tw['E_mag'], cold['E_mag'], tw['E_err'], cold['E_err']):+.1f})")
        nulls = {}
        for nm in ["gshuf"] + [f"cshuf@{c}" for c in sorted({r["cell"] for r in sub if r["variant"] == "cshuf"})]:
            L = [r for r in sub if (r["variant"] == nm if nm == "gshuf" else (r["variant"] == "cshuf" and r["cell"] == float(nm.split("@")[1])))]
            if not L: continue
            C = np.array([r["C"] for r in L]); e = np.array([r["err"] for r in L]); ns = len(L)
            mean = C.mean(0); err = np.sqrt((e**2).mean(0)/ns + C.var(0, ddof=1)/ns) if ns > 1 else e[0]
            En = np.array([r["E_mag"] for r in L]); qn = np.array([r["q_P"] for r in L]); ee = np.array([r["E_err"] for r in L]); qe = np.array([r["q_err"] for r in L])
            nulls[nm] = dict(mean=mean, err=err, E=(En.mean(), np.sqrt((ee**2).mean()/ns + En.var(ddof=1)/ns)), q=(qn.mean(), np.sqrt((qe**2).mean()/ns + qn.var(ddof=1)/ns)))
        Ct, et, Cs_, es_ = np.array(tw["C"]), np.array(tw["err"]), np.array(so["C"]), np.array(so["err"])
        for nm, nl in nulls.items():
            for o, oname in enumerate(("C", "Cs", "C2")):
                z = zscore(Ct[o], nl["mean"][o], et[o], nl["err"][o]); zp = zscore(Cs_[o], nl["mean"][o], es_[o], nl["err"][o])
                sens = 3*np.sqrt(et[o]**2+nl["err"][o]**2)/np.abs(nl["mean"][o])
                print(f"   {oname:2s} vs {nm}: z twist " + " ".join(f"{v:7.2f}" for v in z) + "   | z sorted(+) " + " ".join(f"{v:7.2f}" for v in zp) + "   | 3sigma sens " + " ".join(f"{v:6.2f}" for v in sens))
            print(f"   E_mag vs {nm}: twist {tw['E_mag']:.4f} null {nl['E'][0]:.4f}  z {zscore(tw['E_mag'], nl['E'][0], tw['E_err'], nl['E'][1]):+.2f}   |  q_P twist {tw['q_P']:.5f} null {nl['q'][0]:.5f}  z {zscore(tw['q_P'], nl['q'][0], tw['q_err'], nl['q'][1]):+.2f}")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run": run(float(sys.argv[2]), int(sys.argv[3]), [float(x) for x in sys.argv[4:]])
    elif cmd == "summary": summary(sys.argv[2])
