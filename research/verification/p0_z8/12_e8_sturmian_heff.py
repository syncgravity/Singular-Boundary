# H_eff = zeta_fib/zeta_uni on the E8 model-set patch, Sturmian hopping by lifted A4* level (no comparator).
# Run in a directory that holds cand.npy, mask.npy, roots8.npy (from 03) and the 06/08 modules.
import numpy as np, itertools, scipy.sparse as sp, sys
from scipy.linalg import eigvalsh
exec(open("08_e8_glue_classes.py").read().split("cand=np.load")[0])   # E, XL, XLp
cand=np.load("cand.npy"); mask=np.load("mask.npy"); R8=np.load("roots8.npy"); P=cand[mask]
PHI=(1+5**.5)/2
def proj(X,Xb): return (X@Xb.T@np.linalg.inv(Xb@Xb.T))@Xb
def simplex(Xb):
    # the ten projections of E8 roots with norm 4/5 on this A4 factor: +-w_j; pick the 5 with pairwise product -1/5
    q=proj(R8,Xb); n=(q**2).sum(1); V=np.unique(np.round(q[np.isclose(n,0.8)],6),axis=0)
    assert len(V)==10
    w0=V[0]; S=[w0]+[v for v in V if np.isclose(v@w0,-0.2)]
    assert len(S)==5 and all(np.isclose(a@b,-0.2) for a,b in itertools.combinations(S,2))
    return np.array(S)
W=[simplex(XL),simplex(XLp)]; XB=[XL,XLp]
def lift(p,f,sign=1):
    # canonical integer lift m_j with sum in {0..4}: m_j = q.w_j + s/5
    q=proj(p[None],XB[f])[0]; fj=sign*(W[f]@q); s=int(round((-5*fj[0])%5))%5
    m=np.round(fj+s/5).astype(int); assert np.allclose(m,fj+s/5,atol=1e-6) and m.sum()==s; return m
def stur(level,tA,tB): return tA if int(np.floor((level+1)/PHI))!=int(np.floor(level/PHI)) else tB
keyf=lambda x:tuple(np.round(x,5)); idx={keyf(x):i for i,x in enumerate(P)}
rp=[proj(R8,XB[0]),proj(R8,XB[1])]; rn=[(rp[0]**2).sum(1),(rp[1]**2).sum(1)]
def root_kind(r):
    for f in (0,1):
        if np.isclose(rn[f][r],0.8): return ("unit",f)
    return ("intra",0 if np.isclose(rn[1][r],0) else 1)
kinds=[root_kind(r) for r in range(len(R8))]
def weights(i,j,r,tA,tB,sign,mode):
    # i -> j = i + R8[r]; returns Sturmian weight, or tavg where mode leaves the link unmodulated
    kd,f=kinds[r]; tavg=(tA+tB)/2
    if kd=="unit":
        v=sign*(rp[f][r]@W[f].T)           # component along the +-w_j: +1 at one j, -1/5 elsewhere (identify the j)
        a=int(np.argmax(np.abs(np.round(v*1.25,6)>=0.99)*1.0+ (np.abs(v)>0.79)*1.0)); a=int(np.argmax(np.abs(v)))
        up=(v[a]>0)
        p0=P[i] if up else P[j]
        m=lift(p0,f,sign); return stur(m[a],tA,tB) if mode!="intra_only" else tavg
    # intra root e_a - e_b inside factor f: mean of the two unit-step weights
    v=sign*(rp[f][r]@W[f].T); a=int(np.argmax(v)); b=int(np.argmin(v))
    m=lift(P[i],f,sign); wa=stur(m[a],tA,tB); wb=stur(m[b]-1,tA,tB)
    return 0.5*(wa+wb) if mode!="glue_only" else tavg
def run(Rint,sign,mode):
    inner=np.where(np.linalg.norm(P[:,:4],axis=1)<=Rint)[0]; pos={i:n for n,i in enumerate(inner)}
    tA=1.0; tB=1/PHI**2; I=[];J=[];Wf=[]
    for i in inner:
        for r in range(len(R8)):
            j=idx.get(keyf(P[i]+R8[r]))
            if j is not None and j in pos and pos[j]>pos[i]:
                I.append(pos[i]);J.append(pos[j]);Wf.append(weights(i,j,r,tA,tB,sign,mode))
    N=len(inner); I=np.array(I);J=np.array(J);Wf=np.array(Wf)
    lap=lambda w:(lambda A:np.diag(np.asarray(A.sum(1)).ravel())-A.toarray())(sp.coo_matrix((np.r_[w,w],(np.r_[I,J],np.r_[J,I])),shape=(N,N)).tocsr())
    f=lambda l,s=-.5,m2=1e-4:np.mean((l[l>1e-10]+m2)**(-s))
    lq=np.sort(eigvalsh(lap(Wf))); out={"N":N,"links":len(I),"frac_tA":float(np.isclose(Wf,tA).mean()),"frac_tB":float(np.isclose(Wf,tB).mean())}
    for name,t in (("arith(tA,tB)",(tA+tB)/2),("mean link weight",Wf.mean())):
        lu=np.sort(eigvalsh(lap(np.full(len(I),t)))); out["H_eff vs "+name]=f(lq)/f(lu)
    return out
if __name__=="__main__":
    for Rint in (3.2,4.0):
        for sign in (1,-1):
            for mode in ("all","glue_only","intra_only"):
                print(Rint,"sign",sign,mode,run(Rint,sign,mode),flush=True)
