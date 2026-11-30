"""Exact finite-state checks of the link-polymer cumulant identity and tree bound.
Links: independent stationary continuous-time chains (non-reversible allowed).
Observables: arbitrary (non-tensor) functions of the links in their support."""
import itertools, math, random, functools
import numpy as np
from scipy.linalg import expm

def set_partitions(xs):
    if not xs: yield []; return
    h, t = xs[0], xs[1:]
    for p in set_partitions(t):
        yield [[h]] + p
        for i in range(len(p)): yield p[:i] + [[h] + p[i]] + p[i+1:]

class Link:
    def __init__(s, rng, n):
        R = rng.random((n, n)) + .05; np.fill_diagonal(R, 0)
        s.L = R - np.diag(R.sum(1)); s.n = n
        w, v = np.linalg.eig(s.L.T); p = np.real(v[:, np.argmin(abs(w))]); s.pi = p/p.sum()
        D = np.diag(np.sqrt(s.pi)); Di = np.linalg.inv(D)
        S = D @ s.L @ Di; s.gap = -np.sort(np.linalg.eigvalsh((S+S.T)/2))[-2]
    def P(s, t): return expm(s.L*t)

def moment(links, sup, A, times, B, F=None):
    """E_F[prod_{i in B} A_i]. F=None: true law. Else F = set of (link,a,b) bonds kept;
    all other bonds are cut (independent restart). B listed in time order."""
    if not B: return 1.0
    args, letters, used = [], iter("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"), {}
    for i in B:
        for e in sup[i]: used[(e, i)] = next(letters)
    for i in B: args.append((A[i], "".join(used[(e, i)] for e in sup[i])))
    for e, lk in enumerate(links):
        obs = [i for i in B if e in sup[i]]
        for k, i in enumerate(obs):
            prev = obs[k-1] if k else None
            if prev is None or (F is not None and (e, prev, i) not in F):
                args.append((lk.pi, used[(e, i)]))
            else:
                args.append((lk.P(times[i]-times[prev]), used[(e, prev)] + used[(e, i)]))
    return float(np.einsum(",".join(s for _, s in args)+"->", *[a for a, _ in args], optimize=True))

def cumulant(m, mom):
    return sum((-1)**(len(p)-1)*math.factorial(len(p)-1)*math.prod(mom(tuple(sorted(b))) for b in p)
               for p in set_partitions(list(range(m))))

def components(m, strings):
    par = list(range(m))
    def f(x):
        while par[x] != x: x = par[x]
        return x
    for _, R in strings:
        for r in R[1:]: par[f(r)] = f(R[0])
    out = {}
    for i in range(m): out.setdefault(f(i), []).append(i)
    return list(out.values())

@functools.lru_cache(None)
def ursell(n, E):
    tot = 0
    for k in range(len(E)+1):
        for S in itertools.combinations(E, k):
            if len(components(n, [(0, list(x)) for x in S])) == 1: tot += (-1)**k
    return tot

def terms(m, sup, nlinks):
    """All string families F with polymer decomposition valid and nonzero Ursell weight.
    Yields (strings, polymers, phi, witnesses)."""
    per = []
    for e in range(nlinks):
        I = [i for i in range(m) if e in sup[i]]
        per.append([[(e, tuple(sorted(b))) for b in p if len(b) > 1] for p in set_partitions(I)])
    for choice in itertools.product(*per):
        S = [s for c in choice for s in c]
        comps = components(m, S)
        if any(len(c) < 2 for c in comps): continue
        which = {i: k for k, c in enumerate(comps) for i in c}
        # each string must be consecutive among its own polymer's observers of the link
        if any(any(e in sup[i] and which[i] == which[R[0]] and i not in R for i in range(R[0], R[-1]+1))
               for e, R in S): continue
        wit = {}
        for e, R in S:
            for r in range(R[0]+1, R[-1]):
                a, b = which[R[0]], which[r]
                if e in sup[r] and a != b: wit.setdefault(tuple(sorted((a, b))), ((e, R), r))
        phi = ursell(len(comps), tuple(sorted(wit)))
        if phi: yield S, comps, phi, wit

def completion(S, comps, wit):
    """Union of string paths, then split along a spanning tree of the incompatibility graph."""
    chains = {(e, R): list(R) for e, R in S}
    seen, todo = {0}, [0]
    while todo:
        x = todo.pop()
        for (a, b), (s, r) in wit.items():
            y = b if a == x else a if b == x else None
            if y is not None and y not in seen:
                seen.add(y); todo.append(y); chains[s] = sorted(chains[s]+[r])
    assert len(seen) == len(comps)
    return [(s[0], a, b) for s, c in chains.items() for a, b in zip(c, c[1:])]

def run(seed, m, nlinks, dmax):
    rng = np.random.default_rng(seed); py = random.Random(seed)
    links = [Link(rng, int(rng.integers(2, 4))) for _ in range(nlinks)]
    Delta = min(l.gap for l in links)
    while True:
        sup = [tuple(sorted(py.sample(range(nlinks), py.randint(1, dmax)))) for _ in range(m)]
        if len(components(m, [(0, [i, j]) for i in range(m) for j in range(i+1, m)
                              if set(sup[i]) & set(sup[j])])) == 1: break
    times = np.sort(rng.random(m)*3)
    A = []
    for i in range(m):
        a = rng.standard_normal([links[e].n for e in sup[i]])
        w = functools.reduce(np.multiply.outer, [links[e].pi for e in sup[i]])
        a = a - (a*w).sum(); A.append(a)   # centred; generically not a tensor product
    direct = cumulant(m, lambda B: moment(links, sup, A, times, list(B)))
    norm = math.prod(abs(a).max() for a in A)
    # maximum spanning tree weight on the overlap graph (Kruskal)
    E = sorted([(times[j]-times[i], i, j) for i in range(m) for j in range(i+1, m) if set(sup[i]) & set(sup[j])])
    tree, length = [], 0.0
    for l, i, j in E:
        if len(components(m, [(0, [a, b]) for a, b in tree])) > len(components(m, [(0, [a, b]) for a, b in tree+[(i, j)]])):
            tree.append((i, j)); length += l
    Mt = math.exp(-Delta*length)
    cache = {}
    def z(V, SV):
        key = (tuple(V), tuple(sorted(SV)))
        if key not in cache:
            bonds = [(e, a, b) for e, R in SV for a, b in zip(R, R[1:])]
            cache[key] = sum((-1)**(len(bonds)-k)*moment(links, sup, A, times, list(V), set(Fp))
                             for k in range(len(bonds)+1) for Fp in itertools.combinations(bonds, k))
        return cache[key]
    formula, N, worst = 0.0, 0, 0.0
    for S, comps, phi, wit in terms(m, sup, nlinks):
        prod = math.prod(z(V, [s for s in S if s[1][0] in V]) for V in comps)
        formula += phi*prod; N += abs(phi)
        G = completion(S, comps, wit)
        assert all(e in sup[a] and e in sup[b] for e, a, b in G)
        assert len(components(m, [(0, [a, b]) for _, a, b in G])) == 1
        wS = math.exp(-Delta*sum(times[R[-1]]-times[R[0]] for _, R in S))
        wG = math.exp(-Delta*sum(times[b]-times[a] for _, a, b in G))
        assert math.isclose(wS, wG, rel_tol=1e-9) and wG <= Mt*(1+1e-9)
        worst = max(worst, abs(prod)/(norm*Mt))
    return abs(direct-formula), abs(direct), N, worst, abs(direct)/(max(N,1)*norm*Mt)

if __name__ == "__main__":
    for m, nl, d, trials in [(2,3,2,40),(3,3,2,40),(4,3,3,60),(4,4,3,40),(5,3,2,20),(6,3,2,6)]:
        res = [run(1000*m+10*nl+k, m, nl, d) for k in range(trials)]
        err = max(r[0] for r in res)
        print(f"m={m} links={nl} deg<={d} trials={trials}: max|direct-formula|={err:.2e} "
              f"max|kappa|={max(r[1] for r in res):.3f} max term/(norm*M)={max(r[3] for r in res):.3f} "
              f"max kappa/bound={max(r[4] for r in res):.3f}", flush=True)
        assert err < 1e-8 and all(r[3] <= 1+1e-9 for r in res)
    # worst-case coefficient at m=4: one merged link for every row subset of size >= 2
    subsets = [c for k in (2,3,4) for c in itertools.combinations(range(4), k)]
    sup4 = [tuple(e for e, I in enumerate(subsets) if i in I) for i in range(4)]
    print("N_4 =", sum(abs(t[2]) for t in terms(4, sup4, len(subsets))))
