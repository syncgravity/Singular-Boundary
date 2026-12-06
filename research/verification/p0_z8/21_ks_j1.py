"""Kogut-Susskind SU(2) on clusters of the product complex in the gauge-invariant basis with j in {0, 1/2, 1} on every link (up to 30 states per link for j <= 3/2).
Extension of script 20 (which has j <= 1/2): each link now carries doubled spin d in {0, 1, 2}; the invariant basis at a vertex is the set of singlets in the
product of the end representations; Tr U_p changes the spin of each of its 4 links by +-1/2 (0<->1/2, 1/2<->1; 1 -> 3/2 is truncated away).
Matrix elements come from the same truncated link operators (Peter-Weyl basis on the binary icosahedral group, an 11-design) used in script 16.

Usage (repository root):
  python3 research/verification/p0_z8/21_ks_j1.py validate          # j<=1/2 agrees with 20; j<=1 agrees with a full-space calculation on 1 plaquette and plaquette+chord
  python3 research/verification/p0_z8/21_ks_j1.py plan [n] [Lmax]   # gauge-invariant dimension of candidate clusters (builds nothing)
  python3 research/verification/p0_z8/21_ks_j1.py run  [n] [Lmax]   # spectra, uniform / fib_all / fib_pure / fib_mixed / shuffled null, j<=1/2 and j<=1 side by side
Environment: KS_MAXDIM (default 150000), KS_INVG2 (list of 1/g^2, default 0.4,0.8,1.2,1.6,2.0,2.5).
"""
import sys, os, itertools, json, time, math, importlib.util, pathlib
from functools import lru_cache
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import eigsh
HERE = pathlib.Path(__file__).resolve().parent
def _load(name, fname):
    s = importlib.util.spec_from_file_location(name, str(HERE/fname)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
K = _load("ks16", "16_ks_hamiltonian_cluster.py"); K20 = _load("ks20", "20_ks_reduced_basis.py")
ein = K20.ein; sig = K.sig; Dall = K.Dall

# ---------- link algebra for doubled spin d = 0..3 (j = d/2) ----------
def symbasis(d):
    """isometry (2^d x (d+1)) onto the symmetric subspace of d spin-1/2, ordered m = +d/2 ... -d/2."""
    V = np.zeros((2**d, d+1), complex)
    for bits in itertools.product((0, 1), repeat=d):          # bit 0 = up
        idx = int("".join(map(str, bits)), 2) if d else 0; k = d - sum(bits)    # k = number of ups
        V[idx, d-k] = 1/np.sqrt(float(math.comb(d, k)))
    return V
def kron_n(M, n):
    out = np.eye(1, dtype=complex)
    for _ in range(n): out = np.kron(out, M)
    return out
DMAX = 3; VS = {d: symbasis(d) for d in range(DMAX+1)}
DIMS = {d: d+1 for d in range(DMAX+1)}
START = {0: 0}; 
for d in range(1, DMAX+1): START[d] = START[d-1] + DIMS[d-1]**2
NS = {jm: START[jm] + DIMS[jm]**2 for jm in range(DMAX+1)}          # states per link when j <= jm/2
NTOT = NS[DMAX]
Dd = {d: (np.array([VS[d].conj().T @ kron_n(D, d) @ VS[d] for D in Dall]) if d else np.ones((120, 1, 1), complex)) for d in range(DMAX+1)}
def spin_ops(d):
    if d == 0: return [np.zeros((1, 1), complex)]*3
    out = []
    for s_ in sig:
        T = sum(np.kron(np.kron(kron_n(np.eye(2), i), s_/2), kron_n(np.eye(2), d-i-1)) for i in range(d)); out.append(VS[d].conj().T @ T @ VS[d])
    return out
J = {d: spin_ops(d) for d in range(DMAX+1)}
GEN = {'T': {d: J[d] for d in J}, 'H': {d: [-(g.T) for g in J[d]] for d in J}}
Fv = np.zeros((120, NTOT), complex)
for d in range(DMAX+1):
    for m in range(DIMS[d]):
        for n in range(DIMS[d]): Fv[:, START[d]+DIMS[d]*m+n] = np.sqrt(d+1)*Dd[d][:, m, n]
assert np.allclose(Fv.conj().T @ Fv/120, np.eye(NTOT), atol=1e-9)               # orthonormal Peter-Weyl basis
Mop = {(a, b): (Fv.conj().T*Dall[:, a, b]) @ Fv/120 for a in range(2) for b in range(2)}
CAS = np.concatenate([np.full(DIMS[d]**2, d*(d+2)/4) for d in range(DMAX+1)])

@lru_cache(maxsize=None)
def nsinglet(cnt):
    """number of singlets in the product of ends with doubled spins 1..DMAX, cnt[i] ends of doubled spin i+1."""
    d = {0: 1}
    for sp_, c in zip(range(1, DMAX+1), cnt):
        for _ in range(c):
            n = {}
            for j, m in d.items():
                for x in range(abs(j-sp_), j+sp_+1, 2): n[x] = n.get(x, 0)+m
            d = n
    return d.get(0, 0)
def counts(spins): return tuple(sum(1 for x in spins if x == d) for d in range(1, DMAX+1))

@lru_cache(maxsize=None)
def inv_basis(key):
    """key = tuple of (doubled spin, 'T'/'H') per end. Orthonormal singlet basis, shape (n, dim_1, dim_2, ...)."""
    dims = [DIMS[d] for d, _ in key]; tot = int(np.prod(dims)) if dims else 1
    if tot > 6000: raise ValueError(f"vertex space too large ({tot})")
    Hs = np.zeros((tot, tot), complex)
    for a in range(3):
        T = np.zeros((tot, tot), complex)
        for i, (d, t) in enumerate(key):
            T += np.kron(np.kron(np.eye(int(np.prod(dims[:i])) if i else 1), GEN[t][d][a]), np.eye(int(np.prod(dims[i+1:])) if i+1 < len(dims) else 1))
        Hs += T.conj().T @ T
    w, v = np.linalg.eigh(Hs); nul = v[:, w < 1e-9]
    assert nul.shape[1] == nsinglet(counts([d for d, _ in key])), (key, nul.shape[1])
    return nul.T.reshape((-1,)+tuple(dims))

def ein_chain(pairs, out):
    """Contract connected operands pairwise, always taking the pair whose result is smallest (never an outer product, never the whole ring first)."""
    items = [(op, list(sub)) for op, sub in pairs]; outset = set(out)
    dimof = {}
    for op, sub in items:
        for x, d in zip(sub, op.shape): dimof[x] = d
    while len(items) > 1:
        best = None
        for i in range(len(items)):
            for j in range(i+1, len(items)):
                si, sj = set(items[i][1]), set(items[j][1])
                if not (si & sj): continue
                rest = set(out)
                for q, (_, sub) in enumerate(items):
                    if q != i and q != j: rest |= set(sub)
                keep = [x for x in dict.fromkeys(items[i][1]+items[j][1]) if x in rest]
                size = int(np.prod([dimof[x] for x in keep])) if keep else 1
                if best is None or size < best[0]: best = (size, i, j, keep)
        if best is None: best = (0, 0, 1, [x for x in dict.fromkeys(items[0][1]+items[1][1])])
        _, i, j, keep = best
        res = ein([(items[i][0], items[i][1]), (items[j][0], items[j][1])], keep)
        items = [it for q, it in enumerate(items) if q not in (i, j)] + [(res, keep)]
    op, sub = items[0]
    return ein([(op, sub)], out)

class Reduced1:
    def __init__(s, links, plaqs, jmax2=2):
        s.links, s.plaqs, s.jmax2 = links, plaqs, jmax2; s.L = len(links)
        s.verts = sorted({x for l in links for x in l}); s.V = len(s.verts); s.vi = {v: i for i, v in enumerate(s.verts)}
        s.vlinks = [[l for l, (t, h) in enumerate(links) if v in (t, h)] for v in s.verts]
        order = sorted(range(s.L), key=lambda l: (min(s.vi[x] for x in links[l]), l)); s.order = order
        last = {}
        for pos, l in enumerate(order):
            for x in links[l]: last[x] = pos
        s.done_at = [[] for _ in order]
        for x, pos in last.items(): s.done_at[pos].append(x)
    def vdim(s, cfg, vi):
        vl = s.vlinks[vi]; return nsinglet(counts([cfg[q] for q in vl]))
    def configs(s, collect=True):
        spin = {}; out = []; cnt = [0]
        def rec(pos, w):
            if pos == s.L:
                cnt[0] += w
                if collect: out.append(tuple(spin[l] for l in range(s.L)))
                return
            l = s.order[pos]
            for j in range(s.jmax2+1):
                spin[l] = j; ww = 1
                for x in s.done_at[pos]:
                    vl = s.vlinks[s.vi[x]]; ww *= nsinglet(counts([spin[q] for q in vl]))
                    if ww == 0: break
                if ww: rec(pos+1, w*ww)
            spin.pop(l, None)
        rec(0, 1); return out, cnt[0]
    def dimension(s): return s.configs(collect=False)[1]
    def ends(s, cfg, v):
        e = []
        for l in s.vlinks[s.vi[v]]:
            t, h = s.links[l]
            if t == v: e.append((l, 'T'))
            if h == v: e.append((l, 'H'))
        return sorted(e)
    def build_basis(s):
        cf, _ = s.configs(); s.cf = cf; s.sec = {c: i for i, c in enumerate(cf)}
        s.dims = [np.array([s.vdim(c, vi) for vi in range(s.V)]) for c in cf]
        s.off = np.concatenate([[0], np.cumsum([int(d.prod()) for d in s.dims])]).astype(int); s.D = int(s.off[-1])
        s.diag_cas = np.concatenate([np.full(int(d.prod()), sum(0.25*x*(x+2) for x in c)) for c, d in zip(cf, s.dims)])   # doubled spin x: j(j+1) = x(x+2)/4
    def key(s, cfg, v): return tuple((cfg[l], t) for l, t in s.ends(cfg, v))
    @lru_cache(maxsize=None)
    def Zt(s, sg, d, d2):
        z = np.zeros((2, 2, DIMS[d2], DIMS[d2], DIMS[d], DIMS[d]), complex)
        for i in range(2):
            for j in range(2):
                M = Mop[(i, j)] if sg > 0 else Mop[(j, i)].conj().T
                for m2 in range(DIMS[d2]):
                    for n2 in range(DIMS[d2]):
                        for m in range(DIMS[d]):
                            for n in range(DIMS[d]):
                                z[i, j, m2, n2, m, n] = M[START[d2]+DIMS[d2]*m2+n2, START[d]+DIMS[d]*m+n]
        return z
    def plaq_op(s, p):
        plaq = s.plaqs[p]; pl = [l for l, _ in plaq]; sg = [g for _, g in plaq]
        pv = sorted({x for l in pl for x in s.links[l]}); assert len(pv) == 4
        others = [v for v in s.verts if v not in pv]; plpos = {l: k for k, l in enumerate(pl)}
        rows, cols, vals = [], [], []
        for a, cfg in enumerate(s.cf):
            dS = s.dims[a]
            opts = [[x for x in (cfg[l]-1, cfg[l]+1) if 0 <= x <= s.jmax2] for l in pl]
            for new in itertools.product(*opts):
                c2 = list(cfg)
                for l, x in zip(pl, new): c2[l] = x
                c2 = tuple(c2); b = s.sec.get(c2)
                if b is None: continue
                dS2 = s.dims[b]; ops = []; subs = []; ids = [('i', k) for k in range(4)]
                for k in range(4):
                    ops.append(s.Zt(sg[k], cfg[pl[k]], c2[pl[k]]))
                    subs.append([ids[k], ids[(k+1) % 4], ('b', k, 'T'), ('b', k, 'H'), ('k', k, 'T'), ('k', k, 'H')])
                for vn, v in enumerate(pv):
                    ke, be = s.ends(cfg, v), s.ends(c2, v)
                    Bk = inv_basis(tuple((cfg[l], t) for l, t in ke)); Bb = inv_basis(tuple((c2[l], t) for l, t in be))
                    lab = lambda e, tag: (tag, plpos[e[0]], e[1]) if e[0] in plpos else ('s', e[0], e[1])
                    ks = [lab(e, 'k') for e in ke]; bs = [lab(e, 'b') for e in be]
                    plegs = sorted({x for x in ks+bs if x[0] != 's'})
                    ops.append(ein([(np.conj(Bb), [('B', vn)]+bs), (Bk, [('A', vn)]+ks)], [('B', vn), ('A', vn)]+plegs)); subs.append([('B', vn), ('A', vn)]+plegs)
                outsub = [x for vn in range(4) for x in (('B', vn), ('A', vn))]
                amp = ein_chain(list(zip(ops, subs)), outsub)
                amp = amp.transpose(0, 2, 4, 6, 1, 3, 5, 7)
                nb, nk = int(np.prod([dS2[s.vi[v]] for v in pv])), int(np.prod([dS[s.vi[v]] for v in pv]))
                amp = amp.reshape(nb, nk); ib, ik = np.nonzero(np.abs(amp) > 1e-12)
                if len(ib) == 0: continue
                pbg = np.indices([dS2[s.vi[v]] for v in pv]).reshape(4, -1).T; pkg = np.indices([dS[s.vi[v]] for v in pv]).reshape(4, -1).T
                og = np.indices([dS[s.vi[v]] for v in others]).reshape(len(others), -1).T if others else np.zeros((1, 0), int); n_o = og.shape[0]
                Xr = np.zeros((len(ib), n_o, s.V), int); Xc = np.zeros_like(Xr)
                for q, v in enumerate(pv): Xr[:, :, s.vi[v]] = pbg[ib, q][:, None]; Xc[:, :, s.vi[v]] = pkg[ik, q][:, None]
                for q, v in enumerate(others): Xr[:, :, s.vi[v]] = og[:, q][None, :]; Xc[:, :, s.vi[v]] = og[:, q][None, :]
                rows.append(s.off[b] + np.ravel_multi_index(Xr.reshape(-1, s.V).T, tuple(dS2)))
                cols.append(s.off[a] + np.ravel_multi_index(Xc.reshape(-1, s.V).T, tuple(dS)))
                vals.append(np.repeat(amp[ib, ik], n_o))
        if not rows: return sp.csr_matrix((s.D, s.D), dtype=complex)
        return sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(s.D, s.D)).tocsr()
    def prepare(s): s.build_basis(); s.T = [s.plaq_op(p) for p in range(len(s.plaqs))]
    def hamiltonian(s, g2, w, theta=None):
        """theta (optional, one angle per plaquette): magnetic term w (2 - (e^{i theta} T + e^{-i theta} T^dagger)/2)."""
        H = sp.diags((g2/2)*s.diag_cas).astype(complex).tocsr(); I = sp.identity(s.D, format="csr", dtype=complex)
        th = [0.0]*len(s.T) if theta is None else theta
        for wp, T, t in zip(w, s.T, th): H = H + (wp/g2)*(2*I - 0.5*(np.exp(1j*t)*T + np.exp(-1j*t)*T.conj().T))
        return H.tocsr()
    def spectrum(s, g2, w, k=4, theta=None):
        H = s.hamiltonian(g2, w, theta)
        if s.D <= 600: return np.sort(np.linalg.eigvalsh(H.toarray()))[:k]
        return np.sort(eigsh(H, k=k, which="SA", return_eigenvectors=False))

# ---------- brute-force full space (validation) ----------
def full_space(links, plaqs, g2, w, jmax2, k=4, lam=30.0, theta=None):
    """Brute force on the whole 14^L (or 5^L) space, matrix-free: operators act on one tensor axis at a time."""
    from scipy.sparse.linalg import LinearOperator
    ns = NS[jmax2]; L = len(links); dim = ns**L
    Mo = {kk: np.where(np.abs(v[:ns, :ns]) < 1e-12, 0, v[:ns, :ns]) for kk, v in Mop.items()}
    def ax(M, l, X): return np.moveaxis(np.tensordot(M, X, axes=([1], [l])), 0, l)
    def gen(d, a, t):
        Jm = GEN[t][d][a]; G = np.zeros((NTOT, NTOT), complex); st, dd = START[d], DIMS[d]
        G[st:st+dd*dd, st:st+dd*dd] = np.kron(Jm, np.eye(dd)) if t == 'T' else np.kron(np.eye(dd), Jm)
        return G[:ns, :ns]
    Gv = []
    for v in sorted({x for l in links for x in l}):
        for a in range(3):
            parts = []
            for l, (t, h) in enumerate(links):
                if t == v: parts.append((l, sum(gen(d, a, 'T') for d in range(jmax2+1))))
                if h == v: parts.append((l, sum(gen(d, a, 'H') for d in range(jmax2+1))))
            Gv.append(parts)
    cas = np.diag(CAS[:ns]).astype(complex)
    def Tp(p, X):
        tot = np.zeros_like(X)
        for ids in itertools.product(range(2), repeat=4):
            a, b, c, d = ids; Y = X
            for (l, sg), (i, j) in zip(p, [(a, b), (b, c), (c, d), (d, a)]): Y = ax(Mo[(i, j)] if sg > 0 else Mo[(j, i)].conj().T, l, Y)
            tot = tot + Y
        return tot
    def Gap(parts, X): return sum(ax(M, l, X) for l, M in parts)
    def mv(x):
        X = x.reshape((ns,)*L).astype(complex); Y = np.zeros_like(X)
        for l in range(L): Y += (g2/2)*ax(cas, l, X)
        for wp, p, t in zip(w, plaqs, theta if theta is not None else [0.0]*len(plaqs)):
            Y += (wp/g2)*(2*X - 0.5*(np.exp(1j*t)*Tp(p, X) + np.exp(-1j*t)*_Tdag(p, X)))
        for parts in Gv: Y += lam*Gap(parts, Gap(parts, X))
        return Y.reshape(-1)
    def _Tdag(p, X):
        tot = np.zeros_like(X)
        for ids in itertools.product(range(2), repeat=4):
            a, b, c, d = ids; Y = X
            for (l, sg), (i, j) in zip(p, [(a, b), (b, c), (c, d), (d, a)]): Y = ax((Mo[(i, j)] if sg > 0 else Mo[(j, i)].conj().T).conj().T, l, Y)
            tot = tot + Y
        return tot
    H = LinearOperator((dim, dim), matvec=mv, dtype=complex)
    vals, vecs = eigsh(H, k=k, which="SA"); o = np.argsort(vals); vals, vecs = vals[o], vecs[:, o]
    gl = []
    for i in range(k):
        X = vecs[:, i].reshape((ns,)*L); gl.append(float(np.real(sum(np.vdot(X, Gap(parts, Gap(parts, X))) for parts in Gv))))
    return vals, gl

def validate():
    ok = True
    one = ([(0, 1), (1, 2), (3, 2), (0, 3)], [[(0, 1), (1, 1), (2, -1), (3, -1)]])
    chord = ([(0, 1), (1, 2), (3, 2), (0, 3), (0, 2)], [[(0, 1), (1, 1), (2, -1), (3, -1)]])
    for name, (lk, pq) in (("single plaquette", one), ("plaquette with a chord", chord)):
        for jmax2 in (1, 2):
            R = Reduced1(lk, pq, jmax2); R.prepare(); nlev = min(3, R.D)
            for g2 in (1.0, 2.5):
                a = R.spectrum(g2, [1.0], k=nlev); b, gl = full_space(lk, pq, g2, [1.0], jmax2, k=nlev)
                print(f"  {name}, j<={'1/2' if jmax2 == 1 else '1'}: D={R.D} g2={g2}: reduced {np.round(a,6)}  full space {np.round(b,6)}  Gauss^2 {np.round(gl,4)}  diff {np.abs(a-b).max():.1e}", flush=True)
                ok &= np.abs(a-b).max() < 1e-6 and max(abs(x) for x in gl) < 1e-5
    cx, cp, kind, cl = K.clusters_from_product(3.0, n_two=1, n_three=0); ps, C = cl[0]
    R1 = Reduced1(C.links, C.plaqs, 1); R1.prepare(); R0 = K20.Reduced(C.links, C.plaqs); R0.prepare()
    a, b = R1.spectrum(2.0, [1.0, 1.7], k=4), R0.spectrum(2.0, [1.0, 1.7], k=4)
    print(f"  two plaquettes, j<=1/2 here vs script 20: diff {np.abs(a-b).max():.1e}"); ok &= np.abs(a-b).max() < 1e-9
    print("VALIDATION", "PASSED" if ok else "FAILED")

JMS = [int(x) for x in os.environ.get("KS_JMAX2", "1,2").split(",")]     # doubled spin cut-offs to run (1 = j<=1/2, 2 = j<=1, 3 = j<=3/2)
G2LIST = [1.0/float(x) for x in os.environ.get("KS_INVG2", "0.4,0.8,1.2,1.6,2.0,2.5").split(",")]
def candidates(n, Lmax, count=6):
    cx, cp, kind, cl = K20.candidates(n, Lmax, count=count)
    return cx, cp, kind, [(ps, Reduced1(R.links, R.plaqs, 2)) for ps, R in cl]
def plan(n, Lmax):
    cx, cp, kind, cl = candidates(n, Lmax)
    print(f"{len(cl)} clusters of {n} plaquettes, L <= {Lmax}; gauge-invariant dimension at j<=1/2 and j<=1")
    for ps, R in cl:
        R.jmax2 = 1; d1 = R.dimension(); R.jmax2 = 2; d2 = R.dimension()
        print(f"  plaquettes {ps} L={R.L} V={R.V}: D(j<=1/2)={d1}  D(j<=1)={d2}  ~{d2*200*(n+2)/1e6:.0f} MB")
def run(n, Lmax):
    maxdim = int(os.environ.get("KS_MAXDIM", 150000)); cx, cp, kind, cl = candidates(n, Lmax); res = []
    for ps, R in cl:
        R.jmax2 = max(JMS); D2 = R.dimension()
        if D2 > maxdim: print("skip", ps, "D =", D2, "above KS_MAXDIM"); continue
        rec = {"plaquettes": ps, "kinds": [int(kind[p]) for p in ps], "L": R.L, "V": R.V}; t = time.time()
        for jm in JMS:
            R.jmax2 = jm; R.prepare(); rec[f"D_j{jm}"] = R.D
            for g2 in G2LIST:
                for var in ("uniform", "fib_all", "fib_pure", "fib_mixed", "shuffle0", "shuffle1"):
                    if var.startswith("shuffle"): w = list(np.random.default_rng(int(var[-1])).permutation(np.array(K.weights("fib_all", ps, cp, kind))))
                    else: w = K.weights(var, ps, cp, kind)
                    v = R.spectrum(g2, w, k=4); rec[f"j{jm}_{var}_g2_{g2}"] = {"E0": float(v[0]), "gap": float(v[1]-v[0]), "gap2": float(v[2]-v[0])}
        res.append(rec); print(ps, "L", R.L, "D", {f"j{jm}": rec[f"D_j{jm}"] for jm in JMS}, f"({time.time()-t:.0f}s)", flush=True)
        json.dump(res, open(f"ks_j1_n{n}.json", "w"), indent=1)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate": validate()
    elif cmd == "validate32":      # single plaquette at j <= 3/2 against the full 30^4 space (slow, matrix-free)
        lk, pq = [(0, 1), (1, 2), (3, 2), (0, 3)], [[(0, 1), (1, 1), (2, -1), (3, -1)]]
        R = Reduced1(lk, pq, 3); R.prepare(); a = R.spectrum(1.0, [1.0], k=3); b, gl = full_space(lk, pq, 1.0, [1.0], 3, k=3)
        print("j<=3/2 single plaquette: reduced", np.round(a, 6), "full space", np.round(b, 6), "Gauss^2", np.round(gl, 4), "diff %.1e" % np.abs(a-b).max())
    elif cmd == "plan": plan(int(sys.argv[2]) if len(sys.argv) > 2 else 6, int(sys.argv[3]) if len(sys.argv) > 3 else 19)
    elif cmd == "run": run(int(sys.argv[2]) if len(sys.argv) > 2 else 6, int(sys.argv[3]) if len(sys.argv) > 3 else 19)
