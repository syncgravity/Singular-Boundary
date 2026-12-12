"""e8_exact 08: the extra zero modes of the class-weighted D0 (short phi^2, long 1) at R = 3.236 (ledger target E8-X-FIBINPUT follow-up; found in 06: dim ker = 28 instead of 4).
Scope: finite open patches, class-weighted zero-field D0.  No gauge field, continuum, OS-positivity or mass-gap statement.
Questions: are the 24 extra modes (a) product modes f (x) C^4, (b) forced by representation theory (index count), (c) a tuned accidental degeneracy at the ratio t = phi^2, or (d) a sign of an enlarged symmetry?
Pre-registered tests (before the run; no gate relaxed afterwards):
 (X1) Product test: the common kernel of the four weighted direction matrices A_mu(t) (t = weight of the short class, 1 for the long class) has dimension 1 at t = phi^2 (so the extra modes are NOT f (x) C^4).  (Already seen once in scratch for 13 values of t; recorded here.)
 (X2) Index count: the chirality multiplicities m_L(rho), m_R(rho) of 03 (weight independent, since weights are class functions) give index bound 4 at R = 3.236; the extra modes therefore are not forced by the index.
 (X3) Weight scan: dim ker D_w(t) (sector method of 02/03, |E| < 1e-9) for t in {1/phi^2, 0.5, 1/phi, 1, 1.5, 2, phi^2 - 0.05, phi^2 - 0.01, phi^2, phi^2 + 0.01, phi^2 + 0.05, 3, 4, phi^3}, and the smallest |E| outside the kernel at each t.  Prediction: none.  Interpretation rule fixed here: the extra modes are 'tuned' if dim ker returns to 4 at nearby t (the 24 modes lift linearly in |t - phi^2|);
      they are 'structural' if dim ker >= 28 on an interval or at several unrelated t.
 (X4) Representation content of the kernel at t = phi^2: character decomposition of the 28-dim kernel under G (irreps (a)x(b) of 2I x 2I, chirality-split), as in 03.  Prediction: the 4 protected modes appear as (1x2)+(2x1); the content of the other 24 is reported.
 (X5) Same weights at the other radii of 06 (1.236, 2.0, phi^2) and R = 3.8: dim ker at t = phi^2 (short phi^2, long 1).
Output e8x_extra_zero_modes.json.  Run in a directory with the e8_inputs arrays.
"""
import sys,os,json,time,importlib.util,numpy as np,scipy.sparse as sps,scipy.sparse.csgraph as cg,scipy.linalg as sl
HERE=os.path.dirname(os.path.abspath(__file__))
def load(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(HERE,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
M=load("m02","02_zero_modes_symmetry.py");M3=load("m03","03_zero_modes_representation.py")
Q,L,PHI,GAM,U,Uc,qm=M.Q,M.L,M.PHI,M.GAM,M.U,M.Uc,M.qm
def Hw(pt,w):
    X,I,J=pt["X"],pt["I"],pt["J"];N=len(X);d=X[J]-X[I];n=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*w[:,None,None]*np.einsum("kc,cab->kab",n,GAM);ar=np.arange(4)
    rows=np.concatenate([(4*I[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*J[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()]);cols=np.concatenate([(4*J[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*I[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    return sps.csr_matrix((np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]),(rows,cols)),shape=(4*N,4*N))
def sectors(pt):
    X,Y=pt["X"],pt["Y"];N=len(X);idx={tuple(np.round(np.r_[x,y],4)):i for i,(x,y) in enumerate(zip(X,Y))};one=M3.ONE;i1=M.order10(0);perms=[];Us=[]
    for (a,b) in ((i1,one),(one,i1)):
        m=M.sitemap(X,Y,a,b,idx);S=M.spin(M.Omat(a,b));perms.append(m)
        Us.append(sps.csr_matrix((np.tile(S.ravel(),N),((4*m[:,None,None]+np.arange(4)[None,:,None]+0*np.arange(4)[None,None,:]).ravel(),(4*np.arange(N)[:,None,None]+0*np.arange(4)[None,:,None]+np.arange(4)[None,None,:]).ravel())),shape=(4*N,4*N)))
    r2=[];c2=[]
    for m in perms:r2+=list(range(N));c2+=list(m)
    nco,lo=cg.connected_components(sps.coo_matrix((np.ones(len(r2)),(r2,c2)),shape=(N,N)),directed=False);sect={}
    for c in range(nco):
        sites=np.where(lo==c)[0];loc={int(s_):k for k,s_ in enumerate(sites)};n=len(sites);Ml=[]
        for m,Ug in zip(perms,Us):
            D=np.zeros((4*n,4*n),complex)
            for s_ in sites:t=loc[int(m[s_])];D[4*t:4*t+4,4*loc[int(s_)]:4*loc[int(s_)]+4]=Ug[4*m[s_]:4*m[s_]+4,4*s_:4*s_+4].toarray()
            Ml.append(D)
        T,Z=sl.schur(Ml[0]+0.3719*Ml[1],output="complex");l1=np.diag(Z.conj().T@Ml[0]@Z);l2=np.diag(Z.conj().T@Ml[1]@Z);rowsg=(4*sites[:,None]+np.arange(4)[None,:]).ravel()
        for k in range(4*n):sect.setdefault((round(round(float(np.angle(l1[k])),5)%6.28318,4),round(round(float(np.angle(l2[k])),5)%6.28318,4)),[]).append((rowsg,Z[:,k]))
    out=[]
    for key,lst in sect.items():
        r=len(lst);B=sps.lil_matrix((4*N,r),dtype=complex)
        for j,(rg,z) in enumerate(lst):B[rg,j]=z
        out.append((key,B.tocsr()))
    return out,idx
def spectrum(H,secs,keepvec=False):
    ev=[];vec=[]
    for key,B in secs:
        Hs=(B.conj().T@(H@B)).toarray();w,V=np.linalg.eigh((Hs+Hs.conj().T)/2);ev+=[(abs(x),key) for x in w]
        if keepvec:
            for k in np.where(np.abs(w)<1e-9)[0]:vec.append(B@V[:,k])
    ev.sort(key=lambda z:z[0]);return ev,(np.array(vec).T if keepvec else None)
def weights(pt,t):
    X,I,J=pt["X"],pt["I"],pt["J"];ln=np.round(np.linalg.norm(X[J]-X[I],axis=1)**2,5);lv=np.unique(ln);return np.where(ln==lv[0],t,1.0)
if __name__=="__main__":
    t0=time.time();out={"scope":"extra zero modes of the class-weighted D0; no continuum/OS/mass-gap statement"};R=3.236;pt=Q.e8_patch_y(L,R);N=len(pt["X"]);secs,idx=sectors(pt);out["N"]=int(N);out["sectors"]=len(secs)
    assert abs(Hw(pt,np.ones(len(pt["I"])))-L.sparse_H(pt)).max()<1e-12
    # X1
    X,I,J=pt["X"],pt["I"],pt["J"];d=X[J]-X[I];nn=d/np.linalg.norm(d,axis=1)[:,None];x1={}
    for t in (1.0,PHI**2):
        w=weights(pt,t);Am=[]
        for m in range(4):
            a=sps.coo_matrix((w*nn[:,m],(I,J)),shape=(N,N)).tocsr();Am.append(a-a.T)
        Mm=sum((a.T@a).toarray() for a in Am);ww=sl.eigvalsh(Mm,subset_by_index=[0,3]);x1[f"{t:.5f}"]=dict(common_kernel_dim=int((ww<1e-9).sum()),smallest=[float(v) for v in ww])
    out["X1"]=x1
    # X3 scan
    scan={}
    for t in [1/PHI**2,0.5,1/PHI,1.0,1.5,2.0,PHI**2-0.05,PHI**2-0.01,PHI**2,PHI**2+0.01,PHI**2+0.05,3.0,4.0,PHI**3]:
        ev,_=spectrum(Hw(pt,weights(pt,t)),secs);kd=sum(1 for e,_ in ev if e<1e-9);nz=[e for e,_ in ev if e>=1e-9][:6]
        scan[f"{t:.5f}"]=dict(dim_ker=kd,next_levels=[float(x) for x in nz]);print("t=%.5f dim ker %d next %s"%(t,kd,["%.3e"%x for x in nz[:3]]),flush=True)
    out["X3"]=scan
    # X4 representation content at t=phi^2
    ev,K=spectrum(Hw(pt,weights(pt,PHI**2)),secs,keepvec=True);K,_=np.linalg.qr(K);out["X4_dim"]=int(K.shape[1])
    SLt,SRt=M3.lifts();G5=np.tile(np.array([1,1,-1,-1.0]),N);g5=K.conj().T@(G5[:,None]*K);evg,vv=np.linalg.eigh((g5+g5.conj().T)/2);Kc=K@vv;out["X4_gamma5_counts"]=dict(plus=int((evg>0.5).sum()),minus=int((evg<-0.5).sum()),other=int((np.abs(evg)<=0.5).sum()))
    keys=list(M3.CL);X_,Y_=pt["X"],pt["Y"];ch={};chp={};chm={};dev=0.0;ONE=M3.ONE
    for ka in keys:
        for kb in keys:
            iu,iv=M3.CL[ka][0],M3.CL[kb][0];m=M.sitemap(X_,Y_,iu,iv,idx);UK=M3.Uact(m,SLt[iu]@SRt[iv],Kc,N);Mk=Kc.conj().T@UK;dev=max(dev,float(np.linalg.norm(Kc@Mk-UK)));ch[(ka,kb)]=np.trace(Mk);chp[(ka,kb)]=np.trace(Mk[evg>0][:,evg>0]);chm[(ka,kb)]=np.trace(Mk[evg<0][:,evg<0])
    def decomp(c):
        o={}
        for a in M3.IRR:
            for b in M3.IRR:
                v=sum(len(M3.CL[ka])*len(M3.CL[kb])*(M3.XT[a][M3.CL[ka][0]]*M3.XT[b][M3.CL[kb][0]])*c[(ka,kb)] for ka in keys for kb in keys)/14400
                if abs(v)>1e-6:o[f"{a}x{b}"]=round(float(v.real),6)
        return o
    out["X4_invariance_dev"]=dev;out["X4_decomposition"]=decomp(ch);out["X4_gamma5_plus"]=decomp(chp);out["X4_gamma5_minus"]=decomp(chm)
    # X5 other radii
    x5={}
    for Rr in (1.236,2.0,PHI**2,3.8):
        p=Q.e8_patch_y(L,Rr);sc,_=sectors(p);ev,_=spectrum(Hw(p,weights(p,PHI**2)),sc);x5[f"{Rr:.3f}"]=dict(N=int(len(p["X"])),dim_ker=sum(1 for e,_ in ev if e<1e-9),next=float([e for e,_ in ev if e>=1e-9][0]));print("R",Rr,x5[f"{Rr:.3f}"],flush=True)
    out["X5_t_phi2"]=x5;out["seconds"]=round(time.time()-t0,1);json.dump(out,open(os.path.join(HERE,"e8x_extra_zero_modes.json"),"w"),indent=1);print(json.dumps({k:out[k] for k in ("X1","X4_dim","X4_gamma5_counts","X4_invariance_dev","X4_decomposition","X4_gamma5_plus","X4_gamma5_minus")},indent=1))
