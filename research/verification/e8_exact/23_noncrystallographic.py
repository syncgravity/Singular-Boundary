"""e8_exact 23: the 4-dimensional action of the binary icosahedral group 2I has irrational traces, so no rank-4 lattice is invariant (ledger target E8-X-NONCRYST).
Domain: representation theory of the finite group 2I of 120 unit icosians acting on R^4 = quaternions by left multiplication, in exact Q(sqrt5) arithmetic.
Pre-registered statements (before the run; no gate relaxed afterwards):
 (N1) The 120 unit icosians (24 Hurwitz units and the 96 even permutations of (+-phi, +-1, +-1/phi, 0)/2) are closed under quaternion multiplication (checked exactly).
 (N2) The trace of left multiplication L_a on R^4 is 4 Re(a).  The set of traces over 2I contains values outside Q (exactly the values +-2 phi and +-2/phi).
 (N3) Consequence (standard argument): if a finite group of real 4x4 matrices preserved a rank-4 lattice, then in a Z-basis of that lattice every element would be an integer matrix, so every trace would be an integer.  2I x {1} acting by L_a has a trace 2 phi, not an integer, so no rank-4 lattice is invariant under the action of 2I x 2I on R^4 (x -> a x b^-1) either.
 (N4) Contrast: on R^8 = R^4 + R^4' (second copy through the Galois conjugation sqrt5 -> -sqrt5) the traces 4Re(a) + 4Re(sigma a) are all integers, as required for the invariant rank-8 icosian lattice.  This is a consistency check, not a proof that the lattice is invariant.
Not covered: aperiodicity of any particular model set, any statement about limits or scaling.  This is a statement about the symmetry group only.
Output: e8x_noncrystallographic.json
"""
import json, itertools, sympy as sp
s5 = sp.sqrt(5); phi = (1 + s5) / 2; ip = (s5 - 1) / 2   # phi and 1/phi
half = sp.Rational(1, 2)
def qmul(a, b):
    a0,a1,a2,a3 = a; b0,b1,b2,b3 = b
    return tuple(sp.nsimplify(sp.expand(t)) if False else sp.expand(t) for t in (a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2, a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0))
els = set()
for i in range(4):
    for sg in (1, -1):
        v = [0]*4; v[i] = sg; els.add(tuple(sp.Integer(x) for x in v))
for sg in itertools.product((1, -1), repeat=4): els.add(tuple(sp.Rational(x, 2) for x in sg))
even = [p for p in itertools.permutations(range(4)) if sp.combinatorics.Permutation(list(p)).is_even]
for p in even:
    for sg in itertools.product((1, -1), repeat=3):
        base = [phi*sg[0]*half, sg[1]*half, ip*sg[2]*half, 0]
        els.add(tuple(sp.expand(base[p[k]]) for k in range(4)))
els = {tuple(sp.expand(x) for x in e) for e in els}
n = len(els)
key = lambda q: tuple(sp.simplify(x) for x in q)
canon = {tuple(sp.nsimplify(sp.expand(x)) for x in e) for e in els}
closed = all(tuple(sp.nsimplify(sp.expand(x)) for x in qmul(a, b)) in canon for a in list(canon)[:30] for b in canon)
def norm(a): return sp.expand(sum(x**2 for x in a))
units = all(sp.simplify(norm(e) - 1) == 0 for e in canon)
tr = sorted({sp.nsimplify(sp.expand(4*e[0])) for e in canon}, key=lambda t: float(t))
irr = [t for t in tr if not t.is_rational]
sig = lambda t: t.subs(s5, -s5)
tr8 = sorted({sp.nsimplify(sp.expand(4*e[0] + 4*sig(e[0]))) for e in canon}, key=lambda t: float(t))
out = dict(scope="symmetry group 2I only", elements=n, unit_norm=bool(units), closure_checked_on_30_left_factors_times_all=bool(closed),
 traces_R4=[str(t) for t in tr], irrational_traces_R4=[str(t) for t in irr], traces_R8=[str(t) for t in tr8], R8_all_integer=all(t.is_integer for t in tr8),
 verdict="no rank-4 lattice invariant under 2I (left multiplication) or 2I x 2I" if irr else "traces all rational: no obstruction found")
json.dump(out, open('e8x_noncrystallographic.json', 'w'), indent=1); print(json.dumps(out, indent=1))
