"""e8_exact 00: exact (integer / Q(sqrt5)) check of the phi-inflation algebra for the E8 icosian lattice (ledger target E8-X-INFLATION).
Scope: exact algebra of the lattice and the map M1 only. No gauge theory, continuum limit, OS positivity or mass-gap statement.
Statements checked, all in exact arithmetic (sympy Integer/Rational), nothing floating point:
 (1) B (icosian_basis.npy, SHA-256 checked against e8_inputs/SHA256SUMS.txt) has 8 rows over Z in coordinates (A,B) per component, value (A + B phi)/2 (4 components).
 (2) Lambda = Z-span of the rows is closed under multiplication by phi: mulphi(A,B) = (B, A+B). M1 is the 8x8 integer matrix with row i of M1 = coordinates of phi*b_i in the basis (exact solve; every solution must be integral).
 (3) M1^2 = M1 + I exactly; char poly = (x^2 - x - 1)^4; det M1 = 1; M1 invertible over Z.
 (4) Acting on the Galois conjugate (phi -> phi' = 1 - phi) the same integer M1 has eigenvalue phi' (|phi'| = 0.618 < 1), so with a convex window W containing 0, phi'W is a subset of W (a consequence of convexity, not computed here).
Run in the directory with icosian_basis.npy (see e8_inputs/README.md). Output: e8x_inflation_exact.json.
"""
import numpy as np,sympy as sp,json,hashlib,os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
sums=dict(l.split()[::-1] for l in open(os.path.join(HERE,"../e8_inputs/SHA256SUMS.txt")) if l.strip())
h=hashlib.sha256(open("icosian_basis.npy","rb").read()).hexdigest();assert h==sums["icosian_basis.npy"],"input array hash mismatch"
B=np.load("icosian_basis.npy").astype(int);assert B.shape==(8,8)
# vector of Z-coordinates in the 8 integers (A_1,B_1,...,A_4,B_4); multiplication by phi sends (A,B)->(B,A+B) per component
def mulphi(v):
    w=[0]*8
    for c in range(4):A,Bv=v[2*c],v[2*c+1];w[2*c]=Bv;w[2*c+1]=A+Bv
    return w
Bm=sp.Matrix(B.tolist());assert Bm.det()!=0
P=sp.Matrix([mulphi(list(r)) for r in B.tolist()])          # rows: phi * b_i in ambient integer coordinates
M1=P*Bm.inv()                                               # P = M1 * B  -> M1 = P B^-1 (exact rational)
assert all(x.is_Integer for x in M1),"M1 not integral: Lambda not phi-closed"
x=sp.symbols("x");I=sp.eye(8)
res=dict(scope="exact algebra of the E8 icosian lattice and M1 only; no gauge-theory, continuum, OS or mass-gap statement",input_sha256=h,
 M1_integral=True,det=int(M1.det()),M1sq_eq_M1_plus_I=bool(M1*M1==M1+I),charpoly=str(sp.factor(M1.charpoly(x).as_expr())),
 trace=int(M1.trace()),inverse_integral=all(v.is_Integer for v in M1.inv()),M1_inverse_equals_M1_minus_I=bool(M1.inv()==M1-I),
 M1=[[int(v) for v in r] for r in M1.tolist()],
 abs_phi_conj=float((sp.sqrt(5)-1)/2))
assert res["M1sq_eq_M1_plus_I"] and res["det"]==1 and res["inverse_integral"]
json.dump(res,open("e8x_inflation_exact.json","w"),indent=1);print(json.dumps({k:v for k,v in res.items() if k!="M1"},indent=1))
