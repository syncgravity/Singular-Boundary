"""Kogut-Susskind SU(2) Hamiltonian in the gauge-invariant (spin-network) basis, j in {0, 1/2} on every link.
Same Hamiltonian as 16_ks_hamiltonian_cluster.py, H = (g^2/2) sum_l C_l + (1/g^2) sum_p w_p (2 - Re Tr U_p), with Gauss's law solved exactly instead of penalised,
so memory scales with the gauge-invariant dimension and not with 5^L.

Basis. The links carrying j = 1/2 form an even subgraph S (a cycle of the complex over GF(2)); at each vertex the 2k half-integer ends are coupled to a singlet
(Catalan(k) states). Tr U_p toggles the 4 links of p (S -> S xor p), so a matrix element only needs the intertwiners at the 4 vertices of p; the rest are spectators.
Matrix elements are computed from the same truncated link operators as script 16 (so the two scripts must agree, and `validate` checks that).

Usage (repository root):
  python3 research/verification/p0_z8/20_ks_reduced_basis.py validate          # agree with script 16 on 1 and 2 plaquettes
  python3 research/verification/p0_z8/20_ks_reduced_basis.py plan  [n] [Lmax]  # dimension and memory estimate of candidate clusters, builds nothing
  python3 research/verification/p0_z8/20_ks_reduced_basis.py run   [n] [Lmax]  # spectra for uniform / fib_all / fib_pure / fib_mixed / shuffled null
Environment: KS_MAXDIM (default 400000) refuses to build a cluster above this gauge-invariant dimension; KS_RAD (default 3.0) the product-complex radius.
"""
import sys, os, itertools, pathlib, json, time, importlib.util, resource
from functools import lru_cache
from math import comb
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import eigsh
HERE = pathlib.Path(__file__).resolve().parent
def _load(name, fname):
    s = importlib.util.spec_from_file_location(name, str(HERE/fname)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
K = _load("ks16", "16_ks_hamiltonian_cluster.py")
Mop, sig = K.Mop, K.sig
GEN = {'T': [s/2 for s in sig], 'H': [-(s/2).T for s in sig]}

def catalan(n): return comb(2*n, n)//(n+1)
def vdim(k): return 0 if k % 2 else catalan(k//2)

@lru_cache(maxsize=None)
def inv_basis(types):
    """Orthonormal basis of SU(2) singlets in the product of the end spaces (tail end: sigma/2, head end: -sigma^T/2). Shape (d, 2, ..., 2)."""
    k = len(types)
    if k == 0: return np.ones((1,), complex)
    if k % 2: return np.zeros((0,)+(2,)*k, complex)
    if k > 10: raise ValueError("vertex with more than 10 half-integer ends")
    dim = 2**k; Hs = np.zeros((dim, dim), complex)
    for a in range(3):
        T = np.zeros((dim, dim), complex)
        for i, t in enumerate(types): T += np.kron(np.kron(np.eye(2**i), GEN[t][a]), np.eye(2**(k-i-1)))
        Hs += T.conj().T @ T
    w, v = np.linalg.eigh(Hs); nul = v[:, w < 1e-9]
    assert nul.shape[1] == catalan(k//2), (types, nul.shape[1])
    return nul.T.reshape((-1,)+(2,)*k)

def gf2_nullspace(A):
    """Basis (as python ints, bit l = link l) of {x in GF(2)^L : A x = 0}, A a 0/1 matrix (V x L)."""
    A = A.copy() % 2; V, L = A.shape; piv = []; r = 0
    for c in range(L):
        rows = [i for i in range(r, V) if A[i, c]]
        if not rows: continue
        A[[r, rows[0]]] = A[[rows[0], r]]
        for i in range(V):
            if i != r and A[i, c]: A[i] ^= A[r]
        piv.append(c); r += 1
        if r == V: break
    free = [c for c in range(L) if c not in piv]; out = []
    for f in free:
        x = np.zeros(L, int); x[f] = 1
        for ri, pc in enumerate(piv):
            if A[ri, f]: x[pc] = 1
        out.append(sum(1 << l for l in range(L) if x[l]))
    return out

def ein(pairs, out, **kw):
    """einsum with arbitrary hashable labels (numpy integer sublists must be < 52)."""
    m = {}
    for _, sub in pairs:
        for x in sub: m.setdefault(x, len(m))
    for x in out: m.setdefault(x, len(m))
    args = []
    for op, sub in pairs: args += [op, [m[x] for x in sub]]
    return np.einsum(*args, [m[x] for x in out], **kw)

class Reduced:
    def __init__(s, links, plaqs):
        s.links, s.plaqs = links, plaqs; s.L = len(links)
        s.verts = sorted({x for l in links for x in l}); s.V = len(s.verts); s.vi = {v: i for i, v in enumerate(s.verts)}
        inc = np.zeros((s.V, s.L), int)
        for l, (t, h) in enumerate(links): inc[s.vi[t], l] ^= 1; inc[s.vi[h], l] ^= 1
        s.cyc = gf2_nullspace(inc); s.c = len(s.cyc)
        s.vlinks = [[l for l, (t, h) in enumerate(links) if v in (t, h)] for v in s.verts]
    def dimension(s):
        tot = 0
        for m in range(2**s.c):
            S = 0
            for b in range(s.c):
                if m >> b & 1: S ^= s.cyc[b]
            d = 1
            for vl in s.vlinks: d *= vdim(sum(1 for l in vl if S >> l & 1))
            tot += d
        return tot
    def ends(s, S, v):
        e = []
        for l in s.vlinks[s.vi[v]]:
            if S >> l & 1:
                t, h = s.links[l]
                if t == v: e.append((l, 'T'))
                if h == v: e.append((l, 'H'))
        return sorted(e)
    def build_basis(s):
        s.sec = {}; s.S = []; s.dims = []; s.off = []; off = 0
        for m in range(2**s.c):
            S = 0
            for b in range(s.c):
                if m >> b & 1: S ^= s.cyc[b]
            d = np.array([vdim(len(s.ends(S, v))) for v in s.verts])
            s.sec[S] = len(s.S); s.S.append(S); s.dims.append(d); s.off.append(off); off += int(np.prod(d))
        s.D = off
        s.diag_cas = np.zeros(s.D)
        for i, S in enumerate(s.S): s.diag_cas[s.off[i]:s.off[i]+int(np.prod(s.dims[i]))] = 0.75*bin(S).count('1')
    def plaq_op(s, p):
        plaq = s.plaqs[p]; pl = [l for l, _ in plaq]; sg = [g for _, g in plaq]
        Pm = sum(1 << l for l in pl)
        legpos = {}                                    # (plaquette position k, 'T'/'H') -> integer label
        for k, l in enumerate(pl): legpos[(l, 'T')] = 2*k; legpos[(l, 'H')] = 2*k+1
        pv = sorted({x for l in pl for x in s.links[l]}); assert len(pv) == 4, "plaquette must have 4 distinct vertices"
        others = [v for v in s.verts if v not in pv]
        rows, cols, vals = [], [], []
        Lop = {}
        for k in range(4):
            for i in range(2):
                for j in range(2): Lop[(k, i, j)] = Mop[(i, j)] if sg[k] > 0 else Mop[(j, i)].conj().T
        for S in s.S:
            S2 = S ^ Pm; a, b = s.sec[S], s.sec[S2]
            dS, dS2 = s.dims[a], s.dims[b]
            if dS.prod() == 0 or dS2.prod() == 0: continue
            # link tensors Z_k[i, j, e_tail, e_head]
            ops = []; subs = []; ids = [100, 101, 102, 103]
            for k in range(4):
                z = np.zeros((2, 2, 2, 2), complex); inS = bool(S >> pl[k] & 1)
                for i in range(2):
                    for j in range(2):
                        M = Lop[(k, i, j)]
                        for m in range(2):
                            for n in range(2): z[i, j, m, n] = M[0, 1+2*m+n] if inS else M[1+2*m+n, 0]
                ops.append(z); subs.append([ids[k], ids[(k+1) % 4], 2*k, 2*k+1])
            tv = []; bra_lab = {}; ket_lab = {}
            for vn, v in enumerate(pv):
                ke, be = s.ends(S, v), s.ends(S2, v)
                Bk, Bb = inv_basis(tuple(t for _, t in ke)), inv_basis(tuple(t for _, t in be))
                spare = {}
                def lab(e, spare=spare):
                    if e in legpos: return legpos[e]
                    return spare.setdefault(e, 200+len(spare)+1000*vn)
                ks = [lab(e) for e in ke]; bs = [lab(e) for e in be]
                al, be_ = 300+vn, 310+vn
                pl_legs = sorted(set(l for l in ks+bs if l < 100))
                t = ein([(np.conj(Bb), [be_]+bs), (Bk, [al]+ks)], [be_, al]+pl_legs)
                ops.append(t); subs.append([be_, al]+pl_legs)
            outsub = [x for vn in range(4) for x in (310+vn, 300+vn)]
            amp = ein(list(zip(ops, subs)), outsub, optimize=True)
            amp = amp.reshape([dd for vn in range(4) for dd in (len(inv_basis(tuple(t for _, t in s.ends(S2, pv[vn])))), len(inv_basis(tuple(t for _, t in s.ends(S, pv[vn])))))])
            # amp axes: (b1, a1, b2, a2, b3, a3, b4, a4) -> (b1..b4, a1..a4)
            amp = amp.transpose(0, 2, 4, 6, 1, 3, 5, 7)
            nb, nk = int(np.prod([dS2[s.vi[v]] for v in pv])), int(np.prod([dS[s.vi[v]] for v in pv]))
            amp = amp.reshape(nb, nk); ib, ik = np.nonzero(np.abs(amp) > 1e-12)
            if len(ib) == 0: continue
            pbg = np.indices([dS2[s.vi[v]] for v in pv]).reshape(4, -1).T
            pkg = np.indices([dS[s.vi[v]] for v in pv]).reshape(4, -1).T
            od = [dS[s.vi[v]] for v in others]
            og = np.indices(od).reshape(len(others), -1).T if others else np.zeros((1, 0), int)
            if others: assert all(dS[s.vi[v]] == dS2[s.vi[v]] for v in others)
            n_o = og.shape[0]
            Xr = np.zeros((len(ib), n_o, s.V), int); Xc = np.zeros_like(Xr)
            for q, v in enumerate(pv): Xr[:, :, s.vi[v]] = pbg[ib, q][:, None]; Xc[:, :, s.vi[v]] = pkg[ik, q][:, None]
            for q, v in enumerate(others): Xr[:, :, s.vi[v]] = og[:, q][None, :]; Xc[:, :, s.vi[v]] = og[:, q][None, :]
            r = s.off[b] + np.ravel_multi_index(Xr.reshape(-1, s.V).T, tuple(dS2))
            c = s.off[a] + np.ravel_multi_index(Xc.reshape(-1, s.V).T, tuple(dS))
            rows.append(r); cols.append(c); vals.append(np.repeat(amp[ib, ik], n_o))
        if not rows: return sp.csr_matrix((s.D, s.D), dtype=complex)
        return sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(s.D, s.D)).tocsr()
    def prepare(s):
        s.build_basis(); s.T = [s.plaq_op(p) for p in range(len(s.plaqs))]
    def hamiltonian(s, g2, w):
        H = sp.diags((g2/2)*s.diag_cas).astype(complex).tocsr(); I = sp.identity(s.D, format="csr", dtype=complex)
        for wp, T in zip(w, s.T): H = H + (wp/g2)*(2*I - 0.5*(T + T.conj().T))
        return H.tocsr()
    def spectrum(s, g2, w, k=4):
        H = s.hamiltonian(g2, w)
        if s.D <= 600: return np.sort(np.linalg.eigvalsh(H.toarray()))[:k]
        return np.sort(eigsh(H, k=k, which="SA", return_eigenvectors=False))

G2LIST = [1.0/float(x) for x in os.environ.get("KS_INVG2", "1.0,0.5,0.25").split(",")]   # KS_INVG2 = list of 1/g^2

def gf2_rank(A):
    A = A.copy() % 2; r = 0
    for c in range(A.shape[1]):
        rows = [i for i in range(r, A.shape[0]) if A[i, c]]
        if not rows: continue
        A[[r, rows[0]]] = A[[rows[0], r]]
        for i in range(A.shape[0]):
            if i != r and A[i, c]: A[i] ^= A[r]
        r += 1
    return r

def h1_check(R):
    B = np.zeros((len(R.plaqs), R.L), int)
    for i, p in enumerate(R.plaqs):
        for l, _ in p: B[i, l] ^= 1
    rk = gf2_rank(B); return R.c - rk   # b1 = dim(cycle space) - rank(d2)

def rss_mb(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6 if sys.platform == "darwin" else resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e3

def validate():
    ok = True
    one = K.single_plaquette(); R1 = Reduced(one.links, one.plaqs); R1.prepare()
    print("single plaquette: L", R1.L, "V", R1.V, "cycle dim", R1.c, "gauge-invariant dim", R1.D)
    for g2 in (1.0, 2.0, 4.0):
        a = R1.spectrum(g2, [1.0], k=2); b, gl = one.spectrum(g2, [1.0], k=2)
        print(f"  g2={g2}: reduced {np.round(a,6)}  script16 {np.round(b,6)}  diff {np.abs(a-b).max():.2e}"); ok &= np.abs(a-b).max() < 1e-7
    # two plaquettes sharing a link (7 links)
    cx, cp, kind, cl = K.clusters_from_product(3.0, n_two=1, n_three=0)
    ps, C = cl[0]; R2 = Reduced(C.links, C.plaqs); R2.prepare()
    print("two plaquettes: L", R2.L, "V", R2.V, "cycle dim", R2.c, "gauge-invariant dim", R2.D, "(script 16 space 5^L =", 5**C.L, ")")
    w = [1.0, 1.7]
    for g2 in (1.0, 2.0):
        a = R2.spectrum(g2, w, k=4); b, gl = C.spectrum(g2, w, k=4)
        print(f"  g2={g2}: reduced {np.round(a,6)}  script16 {np.round(b,6)}  gauss2 {np.round(gl,5)}  diff {np.abs(a-b).max():.2e}"); ok &= np.abs(a-b).max() < 1e-6
    print("VALIDATION", "PASSED" if ok else "FAILED")

def grow(cx, n, Lmax, seed):
    rng = np.random.default_rng(seed); byl = {}
    for pi, p in enumerate(cx["plaq"]):
        for l, _ in p: byl.setdefault(l, []).append(pi)
    for _ in range(5000):
        ps = [int(rng.integers(len(cx["plaq"])))]
        while len(ps) < n:
            nb = sorted({q for p in ps for l, _ in cx["plaq"][p] for q in byl[l] if q not in ps})
            if not nb: break
            ps.append(int(rng.choice(nb)))
        if len(ps) < n: continue
        ls = sorted({l for p in ps for l, _ in cx["plaq"][p]})
        if len(ls) > Lmax: continue
        li = {l: i for i, l in enumerate(ls)}
        links = [tuple(int(x) for x in cx["links"][l]) for l in ls]
        pl = [[(li[l], sg) for l, sg in cx["plaq"][p]] for p in ps]
        return ps, Reduced(links, pl)
    return None, None

def candidates(n, Lmax, count=6, rad=3.0):
    s_ = importlib.util.spec_from_file_location("g14", str(HERE/"14_product_su2_wilson.py")); g = importlib.util.module_from_spec(s_); s_.loader.exec_module(g)
    cx = g.build(rad); w = cx["w"]; kind = np.array(cx["kind"]); cp = np.array([w[[l for l, _ in p]].mean() for p in cx["plaq"]])
    out = []; seen = set()
    for seed in range(400):
        ps, R = grow(cx, n, Lmax, seed)
        if ps is None or tuple(sorted(ps)) in seen: continue
        seen.add(tuple(sorted(ps))); out.append((ps, R))
        if len(out) >= count: break
    return cx, cp, kind, out

def plan(n, Lmax):
    cx, cp, kind, cl = candidates(n, Lmax)
    maxdim = int(os.environ.get("KS_MAXDIM", 400000))
    print(f"{len(cl)} candidate clusters of {n} plaquettes, L <= {Lmax}. gauge-invariant dimension D; est. memory ~ D x 120 B x (n+2)  (sparse T_p, H, Lanczos vectors)")
    for ps, R in cl:
        D = R.dimension(); mb = D*120*(n+2)/1e6
        print(f"  plaquettes {ps} kinds {[int(kind[p]) for p in ps]}  L={R.L} V={R.V} cycles={R.c}  D={D}  ~{mb:.0f} MB  {'OK' if D <= maxdim else 'above KS_MAXDIM'}")

def run(n, Lmax):
    maxdim = int(os.environ.get("KS_MAXDIM", 400000)); cx, cp, kind, cl = candidates(n, Lmax); res = []
    for ps, R in cl:
        D = R.dimension()
        if D > maxdim: print("skip", ps, "D =", D, "above KS_MAXDIM"); continue
        t = time.time(); R.prepare(); tb = time.time()-t
        rec = {"b1": h1_check(R), "plaquettes": ps, "kinds": [int(kind[p]) for p in ps], "L": R.L, "V": R.V, "D": R.D}
        rng = np.random.default_rng(0)
        for g2 in G2LIST:
            for var in ("uniform", "fib_all", "fib_pure", "fib_mixed", "shuffle0", "shuffle1"):
                if var.startswith("shuffle"):
                    c = np.array(K.weights("fib_all", ps, cp, kind)); w = list(np.random.default_rng(int(var[-1])).permutation(c))
                else: w = K.weights(var, ps, cp, kind)
                v = R.spectrum(g2, w, k=4); rec[f"{var}_g2_{g2}"] = {"E0": float(v[0]), "gap": float(v[1]-v[0]), "gap2": float(v[2]-v[0])}
        res.append(rec)
        print("b1", rec["b1"], ps, "kinds", rec["kinds"], "L", R.L, "D", R.D, f"build {tb:.0f}s peak {rss_mb():.0f} MB; gap at first g2 uniform/fib_all/fib_pure/fib_mixed/shuf0/shuf1:",
              *[round(rec[f"{v}_g2_{G2LIST[0]}"]["gap"], 4) for v in ("uniform", "fib_all", "fib_pure", "fib_mixed", "shuffle0", "shuffle1")], flush=True)
        json.dump(res, open(f"ks_reduced_n{n}.json", "w"), indent=1)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate": validate()
    elif cmd == "plan": plan(int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    elif cmd == "run": run(int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 12)
