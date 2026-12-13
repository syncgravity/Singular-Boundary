#!/usr/bin/env python3
"""E8-X-GRAV-R2C step 2: exact local D0 moments m2, m4, m6, m8 (spinor-traced, 4-hop balls from the window rule, links de-duplicated) for each G-class from 20_r2c_enumerate.py; usage: python3 21_r2c_moments.py SHARD NSHARDS [START]; the classes with index < START are skipped (the 37 classes with |x|^2 <= 60 were computed in an earlier run with the same class keys and are merged by 22; the class index is the row of the sorted key table, which is the same for the first 37 rows in the |x|^2 <= 60 and <= 100 enumerations).
Scope: exact local moments of a lattice operator on the infinite model set; no continuum Yang-Mills, OS positivity or mass-gap statement.  Pre-registered before the run.
Per class: two representatives (the first two stored); (D1) relative spread of m2, m4, m6, m8 between them < 1e-14; (D2) |m2 - d| < 1e-9 with d the failure-band degree.  If the two representatives disagree (spread >= 1e-14) the class key merges different orbits: up to six representatives are computed and the class is split by clustering on m4 (relative tolerance 1e-9); each split is reported as its own class, flagged 'split'.
Output e8x_grav_r2c_moments_SHARD.json."""
import os,sys,json,time,importlib.util,numpy as np,scipy.sparse as sps
here=os.path.dirname(os.path.abspath(__file__));T0=time.time();SH=int(sys.argv[1]);NS=int(sys.argv[2]);START=int(sys.argv[3]) if len(sys.argv)>3 else 0
def imp(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(here,f));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
GC=imp("gc","12_grav_common.py");m02=imp("m02","02_zero_modes_symmetry.py");GAM=m02.L.G
D=GC.load();R8,eq=D["R8"],D["eq"];nrm=eq[:,:4];bb=eq[:,4];RA=R8[:,:4];RP=R8[:,4:]
def inW(Yc):return np.min(-(Yc@nrm.T+bb[None,:]),axis=1)>=-1e-9
def fb_degree(y):return int(sum(inW(y[None,:]+RP[k][None,:])[0] for k in range(240)))
def ball(x0,y0,K=4):
    nodes=[np.r_[x0,y0]];key=lambda c:tuple(np.round(c*1e6).astype(np.int64));idx={key(nodes[0]):0};hop=[0];E_i=[];E_j=[];frontier=[0]
    for h in range(K):
        new=[]
        for a in range(0,len(frontier),400):
            fr=np.array(frontier[a:a+400]);C=np.array([nodes[i] for i in fr]);Yc=(C[:,None,4:]+RP[None,:,:]).reshape(-1,4);ok=np.array([inW(Yc[b:b+20000]) for b in range(0,len(Yc),20000)],dtype=object);ok=np.concatenate(list(ok)) if len(ok)>1 else ok[0]
            ok=ok.reshape(len(fr),240)
            for r,i in enumerate(fr):
                for k in np.where(ok[r])[0]:
                    c=nodes[i]+np.r_[RA[k],RP[k]];kk=key(c)
                    if kk not in idx:idx[kk]=len(nodes);nodes.append(c);hop.append(h+1);new.append(idx[kk])
                    E_i.append(i);E_j.append(idx[kk])
        frontier=new
    pr=np.unique(np.sort(np.stack([np.array(E_i),np.array(E_j)],1),axis=1),axis=0)
    return np.array(nodes),pr[:,0],pr[:,1],np.array(hop)
def moments(x0,y0):
    nd,Ei,Ej,hop=ball(x0,y0);Xs=nd[:,:4];n=len(nd);d=Xs[Ej]-Xs[Ei];nh=d/np.linalg.norm(d,axis=1)[:,None];blk=0.5j*np.einsum("kc,cab->kab",nh,GAM);ar=np.arange(4)
    rows=np.concatenate([(4*Ei[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel(),(4*Ej[:,None,None]+ar[None,:,None]+0*ar[None,None,:]).ravel()]);cols=np.concatenate([(4*Ej[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel(),(4*Ei[:,None,None]+0*ar[None,:,None]+ar[None,None,:]).ravel()])
    vals=np.concatenate([blk.ravel(),blk.conj().transpose(0,2,1).ravel()]);H=sps.coo_matrix((vals,(rows,cols)),shape=(4*n,4*n)).tocsr();H.sum_duplicates()
    V=np.zeros((4*n,4),complex);V[:4,:]=np.eye(4);m=[];cur=V;vs=[V]
    for k in range(1,5):cur=H@cur;vs.append(cur)
    return [float((np.abs(vs[k])**2).sum()) for k in range(1,5)],n

z=np.load("e8x_grav_r2c_sites.npz");key=z["key"];cnt=z["count"];allS=z["allS"];nrep=np.minimum(6,cnt);off=np.r_[0,np.cumsum(nrep)];res=[]
for c in range(len(key)):
    if c%NS!=SH or c<START:continue
    mems=allS[off[c]:off[c]+nrep[c]];mo=[]
    for r in mems[:2]:mo.append(moments(r[:4],r[4:])[0])
    mo=np.array(mo);spread=float(np.max(np.abs(mo[0]-mo[-1])/np.abs(mo[0]))) if len(mo)>1 else 0.0;split=False;groups=[(mo[0],len(mo))]
    if spread>=1e-14 and len(mems)>2:
        split=True;mo=np.array([moments(r[:4],r[4:])[0] for r in mems]);groups=[];used=np.zeros(len(mo),bool)
        for i in range(len(mo)):
            if used[i]:continue
            g=np.abs(mo[:,1]-mo[i,1])/mo[i,1]<1e-9;used|=g;groups.append((mo[i],int(g.sum())))
    for gi,(m,ng) in enumerate(groups):
        res.append(dict(x2=float(key[c][0]),y2=float(key[c][1]),omega=float(key[c][2]),degree=int(key[c][3]),n_sites=int(cnt[c]),sub=gi,split=split,m2=m[0],m4=m[1],m6=m[2],m8=m[3],q4=m[1]/m[0]**2,q6=m[2]/m[0]**3,q8=m[3]/m[0]**4,rep_spread=spread,m2_minus_degree=float(m[0]-key[c][3])))
    print(c,len(key),key[c],"q4",round(res[-1]["q4"],6),"spread",spread,int(time.time()-T0),"s",flush=True)
    json.dump(res,open(f"e8x_grav_r2c_moments_{SH}.json","w"),indent=1,default=float)
print("done",int(time.time()-T0))
