#!/usr/bin/env python3
"""Numerical tests of the inequalities in
research/theorems/PF_I16_UNIFORM_VACUUM_HESSIAN_AND_GAP_2026_11_30.md.

Tests on small link sets with spins 0, 1/2, 1. They can refute a mis-stated
inequality or constant; they do not prove the theorem. Needs numpy and scipy.
"""
from functools import reduce
import numpy as np
from scipy.linalg import expm

rng = np.random.default_rng(20261130)

def spin(j):
    """Anti-hermitian generators X_k = -i J_k for spin j (basis m = j..-j)."""
    d = int(round(2 * j + 1))
    m = j - np.arange(d)
    Jz = np.diag(m).astype(complex)
    Jp = np.zeros((d, d), complex)
    for i in range(1, d):
        Jp[i - 1, i] = np.sqrt(j * (j + 1) - m[i] * (m[i] + 1))
    Jx, Jy = (Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / 2j
    return [-1j * Jx, -1j * Jy, -1j * Jz]

kron = lambda ms: reduce(np.kron, ms, np.eye(1, dtype=complex))
dim = lambda J: int(np.prod([int(2 * j + 1) for j in J]))
trnorm = lambda M: np.linalg.svd(M, compute_uv=False).sum()
cas = lambda j: j * (j + 1)

def link_gen(J, e, k):
    return kron([spin(j)[k] if i == e else np.eye(int(2 * j + 1)) for i, j in enumerate(J)])

CG = {}
def decompose(j, k):
    """[(l, isometry V_l)] with V_l^+ (D^j x D^k) V_l = D^l."""
    if (j, k) in CG:
        return CG[j, k]
    dj, dk = int(2 * j + 1), int(2 * k + 1)
    X = [np.kron(spin(j)[a], np.eye(dk)) + np.kron(np.eye(dj), spin(k)[a]) for a in range(3)]
    Jx, Jy, Jz = [1j * x for x in X]
    C = -sum(x @ x for x in X)
    out, l = [], abs(j - k)
    while l <= j + k + 1e-9:
        stack = np.vstack([C - cas(l) * np.eye(dj * dk), Jz - l * np.eye(dj * dk)])
        top = np.linalg.svd(stack)[2][-1].conj()
        cols = [top]
        for step in range(int(round(2 * l))):
            m = l - step
            v = (Jx - 1j * Jy) @ cols[-1]
            cols.append(v / np.sqrt(cas(l) - m * (m - 1)))
        out.append((l, np.array(cols).T))
        l += 1
    CG[j, k] = out
    return out

def product_components(J, M, K, N):
    """Peter-Weyl components {L: coefficient} of Tr(M pi_J) Tr(N pi_K)."""
    n = len(J)
    shape = [int(2 * j + 1) for j in J] + [int(2 * k + 1) for k in K]
    full = np.kron(M, N).reshape(shape + shape)
    order = [x for e in range(n) for x in (e, n + e)]
    full = full.transpose(order + [2 * n + o for o in order])
    D = dim(J) * dim(K)
    full = full.reshape(D, D)
    out = {}
    per_link = [decompose(J[e], K[e]) for e in range(n)]
    def walk(e, L, isos):
        if e == n:
            V = kron(isos)
            out[tuple(L)] = V.conj().T @ full @ V
            return
        for l, V in per_link[e]:
            walk(e + 1, L + [l], isos + [V])
    walk(0, [], [])
    return out

def rand_coeff(J):
    d = dim(J)
    M = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    if rng.random() < 0.5:                       # low rank: closer to extremal
        u, s, vh = np.linalg.svd(M)
        M = np.outer(u[:, 0], vh[0])
    return M / trnorm(M) * rng.uniform(0.1, 1.0)

def rand_series(nlink, terms):
    S = {}
    while len(S) < terms:
        J = tuple(float(rng.choice([0, 0.5, 1.0], p=[0.35, 0.45, 0.2])) for _ in range(nlink))
        if any(J) and sum(j > 0 for j in J) <= 3:
            S[J] = rand_coeff(J)
    return S

w = lambda J, a: sum(a[e] * cas(j) for e, j in enumerate(J))
def norm(S, a):
    return max(sum(w(J, a) * trnorm(M) for J, M in S.items() if J[x] > 0) for x in range(len(a)))

def haar():
    q = rng.normal(size=4); q /= np.linalg.norm(q)
    return 2 * np.arccos(np.clip(q[0], -1, 1)) * q[1:] / max(np.linalg.norm(q[1:]), 1e-12)

def rep(J, angles):
    return kron([expm(sum(angles[e][k] * spin(j)[k] for k in range(3))) for e, j in enumerate(J)])

results = {}
def record(name, ratio):
    results[name] = max(results.get(name, 0.0), float(ratio))

# 0. representation check: product components reproduce the pointwise product
err = 0.0
for _ in range(20):
    J, K = [tuple(float(rng.choice([0, .5, 1])) for _ in range(2)) for _ in range(2)]
    M, N = rand_coeff(J), rand_coeff(K)
    U = [haar(), haar()]
    lhs = np.trace(M @ rep(J, U)) * np.trace(N @ rep(K, U))
    rhs = sum(np.trace(C @ rep(L, U)) for L, C in product_components(J, M, K, N).items())
    err = max(err, abs(lhs - rhs))

# 1. facts (b), (c) and the bilinear lemma
for trial in range(300):
    n = int(rng.integers(2, 4))
    a = rng.uniform(1.0, 3.0, size=n)
    S, T = rand_series(n, int(rng.integers(1, 4))), rand_series(n, int(rng.integers(1, 4)))
    gamma = {}
    for J, M in S.items():
        for e in range(n):
            for k in range(3):
                if J[e] > 0:
                    record('(c) derivative', trnorm(link_gen(J, e, k) @ M) / (J[e] * trnorm(M)))
        for K, N in T.items():
            comp = product_components(J, M, K, N)
            record('(b) algebra', sum(map(trnorm, comp.values())) / (trnorm(M) * trnorm(N)))
            for e in range(n):
                if J[e] > 0 and K[e] > 0:
                    for k in range(3):
                        for L, C in product_components(J, link_gen(J, e, k) @ M,
                                                       K, link_gen(K, e, k) @ N).items():
                            gamma[L] = gamma.get(L, 0) + a[e] * C
    lhs = max(sum(trnorm(C) for L, C in gamma.items() if L[x] > 0) for x in range(n))
    record('lemma ||B(S,T)||', lhs / (8 / (3 * a.min()) * norm(S, a) * norm(T, a)))

# 2. Hessian inequality, plus a finite-difference check of the formula used
fd_err = 0.0
for trial in range(300):
    n = int(rng.integers(2, 4))
    a = rng.uniform(1.0, 3.0, size=n)
    S = rand_series(n, int(rng.integers(1, 4)))
    U = [haar() for _ in range(n)]
    v = rng.normal(size=(n, 3))
    base = {J: rep(J, U) for J in S}
    hess, Y = 0, {}
    for J, M in S.items():
        Y[J] = sum(v[e, k] * link_gen(J, e, k) for e in range(n) for k in range(3))
        hess += np.trace(M @ base[J] @ Y[J] @ Y[J])
    g = sum(np.dot(v[e], v[e]) / a[e] for e in range(n))
    record('Hessian', abs(hess) / (norm(S, a) * g))
    if trial < 20:
        h = 1e-4
        f = lambda t: sum(np.trace(M @ base[J] @ expm(t * Y[J])) for J, M in S.items())
        fd_err = max(fd_err, abs((f(h) - 2 * f(0) + f(-h)) / h ** 2 - hess) / (1 + abs(hess)))

# 3. single plaquette: exact ground state against the fixed-point radius
N = 24
js = np.arange(N) / 2
theta = (np.arange(4000) + 0.5) * np.pi / 4000
weight = 2 / np.pi * np.sin(theta) ** 2 * (np.pi / 4000)
chi = np.array([np.sin((2 * j + 1) * theta) / np.sin(theta) for j in js])
plaquette = []
for ratio in [1 / 50000, 0.001, 0.005, 3 / 256]:
    a_, b = 1.0, ratio
    Hm = np.diag(4 * a_ * js * (js + 1))
    for i in range(N - 1):
        Hm[i, i + 1] = Hm[i + 1, i] = -b / 2
    vals, vecs = np.linalg.eigh(Hm)
    psi = (vecs[:, 0] * np.sign(vecs[0, 0])) @ chi
    coeff = chi @ (weight * np.log(psi))
    # A(chi_j(U1 U2 U3 U4)) = (2j+1)^4 ; keep j <= 3, the rest is rounding noise
    nS = sum(4 * a_ * j * (j + 1) * abs(coeff[i]) * (2 * j + 1) ** 4
             for i, j in enumerate(js[:7]) if j > 0)
    s = 8 * b
    M_ = 8 / (3 * a_)
    R = (1 - np.sqrt(max(0.0, 1 - 4 * M_ * s))) / (2 * M_)
    plaquette.append((ratio, s, nS, R, a_ / 2 - 2 * R, vals[1] - vals[0]))
    record('plaquette ||S||/R', nS / R)

# 4. A(p_f) for Wilson loops with arbitrary orientations
import itertools
eps = np.array([[0, 1], [-1, 0]], dtype=float)
eps_inv = np.linalg.inv(eps)
orient_err, loop_err = 0.0, 0.0
for r in (2, 3, 4):
    for pattern in itertools.product([1, -1], repeat=r):
        M = np.zeros((2 ** r, 2 ** r))
        for idx in itertools.product(range(2), repeat=r):
            terms = [((), (), 1.0)]
            for e, sign in enumerate(pattern):
                i, k = idx[e], idx[(e + 1) % r]
                if sign == 1:
                    options = [(i, k, 1.0)]
                else:   # U^-1 = eps U^T eps^-1
                    options = [(y, x, eps[i, x] * eps_inv[y, k]) for x in range(2) for y in range(2)
                               if eps[i, x] * eps_inv[y, k]]
                terms = [(R_ + (p,), C_ + (q,), c * z) for R_, C_, c in terms for p, q, z in options]
            for rows, cols, c in terms:
                M[int(''.join(map(str, cols)), 2), int(''.join(map(str, rows)), 2)] += 0.5 * c
        # check Tr(M (U1 x ... x Ur)) equals the loop trace
        U = [rep((0.5,), [haar()]) for _ in range(r)]
        loop = reduce(np.matmul, [U[e] if s == 1 else U[e].conj().T for e, s in enumerate(pattern)])
        loop_err = max(loop_err, abs(np.trace(M @ kron(U)) - np.trace(loop) / 2))
        m = sum(pattern[i] != pattern[(i + 1) % r] for i in range(r)) // 2
        orient_err = max(orient_err, abs(trnorm(M) - 2 ** (r - 1 - m)))
print('Wilson loop representation error %.1e, error in A(p_f)=2^(r-1-m) %.1e' % (loop_err, orient_err))

print('representation error %.1e, finite-difference error %.1e' % (err, fd_err))
for name, value in results.items():
    print('%-20s largest (left side)/(bound) = %.4f' % (name, value))
print('single plaquette: b/a, s, ||S||, R, rho, radial class-function gap')
for row in plaquette:
    print('  ' + '  '.join('%.6g' % x for x in row))
ok = (err < 1e-8 and fd_err < 1e-4 and loop_err < 1e-8 and orient_err < 1e-8 and all(v <= 1 + 1e-9 for v in results.values())
      and all(r[4] <= r[5] for r in plaquette))
print('PASS' if ok else 'FAIL')
raise SystemExit(0 if ok else 1)
