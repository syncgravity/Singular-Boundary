import numpy as np, itertools
phi=(1+5**.5)/2; phis=(1-5**.5)/2
B=np.load("icosian_basis.npy"); u,v,k=np.load("xi.npy"); xi=(u+v*phi)/k; xs=(u+v*phis)/k
def emb(row,f): return np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
# exact 2I
els=set()
for i in range(4):
    for s in (1,-1):
        w=[(0,0)]*4; w[i]=(2*s,0); els.add(tuple(w))
for sg in itertools.product((1,-1),repeat=4): els.add(tuple((s,0) for s in sg))
base=[(0,1),(1,0),(-1,1),(0,0)]
for p in itertools.permutations(range(4)):
    if sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])%2: continue
    for s in itertools.product((1,-1),repeat=3):
        vals=[(s[0]*base[0][0],s[0]*base[0][1]),(s[1]*base[1][0],s[1]*base[1][1]),(s[2]*base[2][0],s[2]*base[2][1]),(0,0)]
        w=[None]*4
        for i in range(4): w[p[i]]=vals[i]
        els.add(tuple(w))
els=sorted(els)
def q(e,f): return np.array([(a+b*f)/2 for a,b in e])
def qmul(p,r):
    a1,b1,c1,d1=p;a2,b2,c2,d2=r
    return np.array([a1*a2-b1*b2-c1*c2-d1*d2,a1*b2+b1*a2+c1*d2-d1*c2,a1*c2-b1*d2+c1*a2+d1*b2,a1*d2+b1*c2-c1*b2+d1*a2])
A=[e for e in els if abs(q(e,phi)[0]-np.cos(3*np.pi/5))<1e-9]; Bq=[e for e in els if abs(q(e,phi)[0]-np.cos(np.pi/5))<1e-9]
Bc=np.hstack([emb(r,phi) for r in B]).reshape(8,4)  # not used
# lattice coordinates: x = (sqrt(xi) q_phys, sqrt(xs) q_perp), coefficients c = x @ E^-1
E=np.hstack([np.array([emb(r,phi) for r in B])*np.sqrt(xi),np.array([emb(r,phis) for r in B])*np.sqrt(xs)])
Einv=np.linalg.inv(E)
ok=0;tot=0;angs=None
for a in A[:3]:
    for b in Bq[:3]:
        # act on each basis vector
        good=True
        for r in B:
            qp=emb(r,phi); qq=emb(r,phis)
            np_=qmul(qmul(q(a,phi),qp),q(b,phi)); nq=qmul(qmul(q(a,phis),qq),q(b,phis))
            x=np.concatenate([np_*np.sqrt(xi),nq*np.sqrt(xs)]); c=x@Einv
            if not np.allclose(c,np.round(c),atol=1e-6): good=False
        tot+=1; ok+=good
        # perp eigen-angles of conjugate action
        L=lambda z:np.array([qmul(z,e) for e in np.eye(4)]).T
        R=lambda z:np.array([qmul(e,z) for e in np.eye(4)]).T
        gp=L(q(a,phi))@R(q(b,phi)); gq=L(q(a,phis))@R(q(b,phis))
        angs=(sorted(np.round(np.abs(np.angle(np.linalg.eigvals(gp)))/(2*np.pi)*5,3)), sorted(np.round(np.abs(np.angle(np.linalg.eigvals(gq)))/(2*np.pi)*5,3)))
print("(a,b) pairs preserving the lattice:",ok,"of",tot)
print("physical / perpendicular eigen-angles (units 2pi/5):",angs)
