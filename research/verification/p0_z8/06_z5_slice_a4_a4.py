import numpy as np, itertools
exec(open("05_c5_lattice_symmetry.py").read().split("ok=0;tot=0")[0])   # reuse: phi, B, xi, xs, emb, els, q, qmul, A, Bq, E
L=lambda z:np.array([qmul(z,e) for e in np.eye(4)]).T
R=lambda z:np.array([qmul(e,z) for e in np.eye(4)]).T
a,b=A[0],Bq[0]
gp=L(q(a,phi))@R(q(b,phi)); gq=L(q(a,phis))@R(q(b,phis))
g=np.zeros((8,8)); g[:4,:4]=gp; g[4:,4:]=gq
w=np.exp(2j*np.pi/5)
def eigplane(M,lam):  # real 2-plane (basis rows) = Re/Im of eigenvectors with eigenvalue lam
    ev,V=np.linalg.eig(M); idx=[i for i in range(len(ev)) if abs(ev[i]-lam)<1e-8]
    vs=V[:,idx]; 
    Z=np.hstack([vs.real,vs.imag]); u,s,vt=np.linalg.svd(Z,full_matrices=False); r=(s>1e-8).sum(); return u[:,:r].T
Pp=lambda lam:eigplane(gp,lam); Pq=lambda lam:eigplane(gq,lam)
P1,P2=Pp(w),Pp(w**2); Q1,Q2=Pq(w**2),Pq(w**4)   # Q1 = Galois partner of P1 (eigenvalue w^2), Q2 partner of P2 (w^4)
print("plane dims:",P1.shape[0],P2.shape[0],Q1.shape[0],Q2.shape[0])
def embed(Pm,part):
    Z=np.zeros((Pm.shape[0],8)); 
    if part=="p": Z[:,:4]=Pm
    else: Z[:,4:]=Pm
    return Z
S1=np.vstack([embed(P1,"p"),embed(Q1,"q")]); S2=np.vstack([embed(P2,"p"),embed(Q2,"q")])
def inspan(X,S,tol=1e-7):
    proj=X@S.T@np.linalg.pinv(S@S.T)@S
    return np.linalg.norm(X-proj,axis=1)<tol
# short lattice vectors: norms 2,4,6 via coefficient box
Gm=E@E.T
C=np.array(list(itertools.product(range(-2,3),repeat=8)),dtype=np.int8).astype(float)
X=C@E; Qn=np.einsum('ij,ij->i',X,X)
sel=(Qn>1e-6)&(Qn<6.5)
Cs,Xs,Qs=C[sel],X[sel],Qn[sel]
for name,S,Sc in (("L =E8∩(P1⊕Q1)",S1,S2),("L'=E8∩(P2⊕Q2)",S2,S1)):
    m=inspan(Xs,S); Cm=Cs[m]
    rk=np.linalg.matrix_rank(Cm) if len(Cm) else 0
    print(name,": short vectors in slice:",int(m.sum()),"rank",rk, "norm counts",sorted(zip(*np.unique(np.round(Qs[m],4),return_counts=True))))
    if rk==4:
        # integer basis via HNF-lite: pick 4 independent by greedy then compute Gram det of Z-span using sympy HNF
        import sympy
        from sympy.matrices.normalforms import hermite_normal_form
        Mi=sympy.Matrix(Cm.astype(int).tolist()); H=hermite_normal_form(Mi.T).T
        Hb=np.array(H.tolist(),dtype=float); Hb=Hb[:4] if Hb.shape[0]>=4 else Hb
        Xb=Hb@E; Gl=Xb@Xb.T; print("   Gram det of Z-span of short vectors (rank-4 sublattice):",round(np.linalg.det(Gl),6)); 
# g acts on each slice with g^5=1: orbit-sum check for a norm-4 vector in L
m=inspan(Xs,S1); v=Xs[m][np.isclose(Qs[m],4)][0] if (m.sum() and np.isclose(Qs[m],4).any()) else None
if v is not None:
    orb=[np.linalg.matrix_power(g,j)@v for j in range(5)]; print("orbit sum norm:",np.linalg.norm(sum(orb)),"Gram:",np.round(np.array(orb)@np.array(orb).T,3).tolist()[0])
# index of L⊕L' in E8: det(L)*det(L')/idx^2 = 1
