"""e8_exact 04: the exact acceptance window of the E8 -> H4 + H4' icosian model set (ledger target E8-X-WINDOW).
Scope: geometry of the window W and of the stored model-set patches only.  No gauge field, continuum limit, OS positivity or mass-gap statement.
Setting: Lambda = E8 (icosian lattice, embedding of e8_inputs: x = sqrt(xi) q, y = sqrt(xi') sigma(q)).  P = { lambda in Lambda : y(lambda) in W }, W = projection of the E8 Voronoi cell V to the y-space R^4.
 V = { z in R^8 : z.r <= |r|^2/2 for r in the 2400 relevant vectors = 240 roots + 2160 norm-4 vectors } (the same inequalities as the builder e8_inputs/01 uses to make mask.npy; the patches therefore use the EXACT W).
 The 1500-direction support polytope of p5_dynamical_phason ('proxy') is only used for the window-depth observable of the dW/W0 test; this script measures how far it is from W.
Pre-registered statements (before the run; no gate relaxed afterwards):
 (W1) 240 roots and 2160 norm-4 vectors are found; Monte-Carlo volume of V in the unit ball is within 3% of 1 (V has volume det = 1 for the unimodular E8): sanity for the relevant-vector set.
 (W2) The vertex set of W is closed under the 2I x 2I action y -> sigma(u) y sigma(v); the convex hull of that set has the property that for every facet the LP support value of V in the facet normal equals the facet offset within 2e-6 (facet planes are clustered from the unrounded hull equations; a certificate that hull = W up to tolerance).
      Reported: numbers of vertices and facets, vertex orbits with exact |y|^2 in Q(sqrt5), facet orbits (by offset).
 (W3) Every vertex orbit of W lifts to a vertex z of V with rational lattice coordinates c (denominators <= 12).  AMENDMENT 11 Dec (after a first run in which the float residual of c was 5.7e-8 > the 1e-8 first written, an LP-tolerance artefact): the float-residual gate is replaced by an EXACT check
      in rational arithmetic: with the integer Gram matrix G of the lattice basis, c G m <= (m G m)/2 for all 2400 relevant coefficient vectors m, with equality for at least 8 linearly independent m (so c is an exact vertex of V), and exact |z|^2 = c G c in {1, 8/9}.  |y|^2 is then an exact element of Q(sqrt5) (sympy).
 (W4) Density check: N(R)/vol(B_R) of the stored patches at non-shell radii R = 4.6 and 5.09 agrees with vol(W) (lattice det 1) within 3%; if not, the stored patch is incomplete at that radius and every statement about it is restricted.  Reported either way.
 (W5b) Boundary sites: the number of sites of the phi^3 patch whose y lies on the boundary of W (exact depth < 1e-6) is REPORTED (no prediction); it bears on closed-vs-open window conventions.
 (W5c, report-only, ADDED AFTER SEEING W5b at phi^3: boundary-site counts at every radius R in {1.236, 2, phi^2, 3.236, 3.8, phi^3, 4.6, 5.09}; W2b, report-only: inradius^2 - (25 + 11 sqrt5)/60, a numerical identification found after the first run.)
 (W5) Proxy: ratio vol(proxy)/vol(W), maximum vertex excess of the proxy over W, and the difference between proxy and exact depth min_f (h_f - n_f.y) on the phi^3 patch (max |difference|, share of sites whose depth rank-order changes is NOT computed).
 (W6) Inflation anchor: for every site of the R = phi^2 patch, (phi x, phi' y) is a site of the stored model set (0 missing), and phi' W lies inside W with margin (1 - |phi'|) * inradius.
Run in a directory with the five e8_inputs arrays (about 6 min).  Output: e8x_window_exact.json.
"""
import sys,os,json,time,itertools,importlib.util,numpy as np,sympy as sp
from scipy.optimize import linprog
from scipy.spatial import ConvexHull,HalfspaceIntersection,cKDTree
from fractions import Fraction
HERE=os.path.dirname(os.path.abspath(__file__))
s=importlib.util.spec_from_file_location("m02",os.path.join(HERE,"02_zero_modes_symmetry.py"));M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
U,Uc,qm,Q,L,PHI=M.U,M.Uc,M.qm,M.Q,M.L,M.PHI;PHIC=(1-5**.5)/2
t0=time.time();Bi=np.load("icosian_basis.npy");u0,v0,k0=np.load("xi.npy");xi=(u0+v0*PHI)/k0;xs=(u0+v0*PHIC)/k0
emb=lambda row,f:np.array([(a+b*f)/2 for a,b in row.reshape(4,2)])
E=np.hstack([np.array([emb(r,PHI) for r in Bi])*np.sqrt(xi),np.array([emb(r,PHIC) for r in Bi])*np.sqrt(xs)])
R8=np.load("roots8.npy");n4=set()
for i in range(len(R8)):
    for j in np.where(np.abs(R8@R8[i])<1e-7)[0]:n4.add(tuple(np.round(R8[i]+R8[j],6)))
n4=np.array(sorted(n4));rel=np.vstack([R8,n4]);half=(rel**2).sum(1)/2;out={"scope":"geometry of the E8 acceptance window and stored patches; no continuum/OS/mass-gap statement"}
out["W1"]=dict(roots=int(len(R8)),norm4=int(len(n4)))
rng=np.random.default_rng(12345);cnt=0;tot=0
for _ in range(10):
    P=rng.normal(size=(200000,8));P/=np.linalg.norm(P,axis=1)[:,None];P*=rng.random((200000,1))**(1/8);cnt+=int((P@rel.T<=half[None,:]+1e-12).all(1).sum());tot+=len(P)
ball=np.pi**4/24;out["W1"]["MC_volume_V"]=cnt/tot*ball;out["W1"]["MC_gate_3pct"]=bool(abs(cnt/tot*ball-1)<0.03)
def lp(uvec):
    r=linprog(np.r_[np.zeros(4),-uvec],A_ub=rel,b_ub=half,bounds=[(None,None)]*8,method="highs");return -r.fun,r.x
# vertices of W from LP in random directions, then closure under the group (acting on all 8 coordinates)
def act(Z,iu,iv):
    X,Y=Z[:,:4],Z[:,4:];return np.hstack([qm(qm(U[iu][None],X),U[iv][None]),qm(qm(Uc[iu][None],Y),Uc[iv][None])])
ia=M.order10(0);ib=[i for i in range(120) if abs(U[i][0]-0.5)<1e-9][0];one=[i for i in range(120) if abs(U[i]-np.array([1,0,0,0])).max()<1e-12][0]
gens=[(ia,one),(ib,one),(one,ia),(one,ib)]
store={}
def add(Z):
    for z in Z:store.setdefault(tuple(np.round(z[4:],7)),z)
def dedup():
    Zs=np.array(list(store.values()));tr=cKDTree(Zs[:,4:]);drop=set()
    for i,j in tr.query_pairs(2e-6):drop.add(max(i,j))
    keep=[i for i in range(len(Zs)) if i not in drop];return Zs[keep]
def close():
    while True:
        n=len(store);Zs=np.array(list(store.values()))
        for g in gens:add(act(Zs,*g))
        if len(store)==n:break

for _ in range(3000):
    uv=rng.normal(size=4);uv/=np.linalg.norm(uv);h,z=lp(uv);add(z[None])
close();print("initial vertices",len(store),"%.0fs"%(time.time()-t0),flush=True)
def planes(Y):
    hull=ConvexHull(Y);eq=hull.equations;tr=cKDTree(eq);pr=tr.query_pairs(1e-6,output_type="ndarray");n=len(eq)
    nc,lab=cg.connected_components(sps.coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(n,n)),directed=False);P=np.array([eq[lab==c].mean(0) for c in range(nc)]);return hull,P
import scipy.sparse as sps,scipy.sparse.csgraph as cg
for it in range(25):
    Zd=dedup();hull,P=planes(Zd[:,4:]);bad=0
    for f in P:
        h,z=lp(f[:4])
        if h>-f[4]+2e-6:bad+=1;add(z[None])
    print("iter",it,"vertices",len(Zd),"planes",len(P),"uncertified",bad,flush=True)
    if bad==0:break
    close()
Zv=dedup();Vy=Zv[:,4:];hull,P=planes(Vy);Nf=P[:,:4];hf=-P[:,4];volW=float(hull.volume)
nv=[int((np.abs(Vy@P[c,:4]+P[c,4])<1e-6).sum()) for c in range(len(P))]
# facet orbits under the group (acting on normals as on y)
def orbit_sizes(Pts):
    tr=cKDTree(Pts);seen=np.zeros(len(Pts),bool);sizes=[]
    for i in range(len(Pts)):
        if seen[i]:continue
        orb={i};fr=[i]
        while fr:
            nf=[]
            for j in fr:
                for g in gens:
                    img=act(np.hstack([np.zeros((1,4)),Pts[j][None]]),*g)[0,4:];d,k=tr.query(img)
                    if d<1e-5 and k not in orb:orb.add(k);nf.append(k)
            fr=nf
        seen[list(orb)]=True;sizes.append(len(orb))
    return sorted(sizes)
out["W2"]=dict(vertices=int(len(Zv)),planes=int(len(P)),certified=bool(bad==0),iterations=it+1,volume_W=volW,inradius=float(hf.min()),circumradius=float(np.linalg.norm(Vy,axis=1).max()),
 facet_offsets=[float(o) for o in np.unique(np.round(hf,5))],vertices_per_facet=dict(zip(*[x.tolist() for x in np.unique(nv,return_counts=True)])),facet_orbit_sizes=orbit_sizes(Nf),vertex_orbit_sizes=orbit_sizes(Vy))
# W3 exact check of vertex orbits
G=np.rint(E@E.T);assert np.allclose(E@E.T,G,atol=1e-7),"Gram not integral";Einv=np.linalg.inv(E);Gi=[[int(v) for v in r] for r in G]
Mrel=[tuple(int(x) for x in np.rint(r@Einv)) for r in rel];assert all(np.allclose(np.array(m)@E,r,atol=1e-6) for m,r in zip(Mrel,rel))
def dotq(a,b):return sum(Fraction(a[i])*Gi[i][j]*b[j] for i in range(8) for j in range(8))
r2=np.round((Vy**2).sum(1),6);zn=np.round((Zv**2).sum(1),6);orbs=[];sq5=sp.sqrt(5);phic=(1-sq5)/2
for yv in np.unique(np.c_[r2,zn],axis=0):
    sel=np.where((r2==yv[0])&(zn==yv[1]))[0];z=Zv[sel[0]];c=z@Einv;fr=[Fraction(float(x)).limit_denominator(12) for x in c]
    slack=[Fraction(dotq(m,m),2)-dotq(fr,m) for m in Mrel];feas=all(x>=0 for x in slack);tight=[Mrel[i] for i,x in enumerate(slack) if x==0];rk=int(np.linalg.matrix_rank(np.array(tight,float))) if tight else 0
    z2=dotq(fr,fr);q=[[sum(sp.Rational(f.numerator,f.denominator)*int(Bi[i].reshape(4,2)[k][a]) for i,f in enumerate(fr)) for a in (0,1)] for k in range(4)]
    sqq=sum(((qa+qb*phic)/2)**2 for qa,qb in q);xsx=(int(u0)+int(v0)*phic)/int(k0);y2=sp.radsimp(sp.simplify(sp.expand(xsx*sqq)))
    orbs.append(dict(size=int(len(sel)),y2_float=float(yv[0]),y2_exact=str(sp.simplify(y2)),z2_exact=str(z2),lattice_coords=[str(f) for f in fr],exact_feasible_in_V=bool(feas),tight_constraints=len(tight),tight_rank=rk,exact_vertex=bool(feas and rk==8)))
out["W3"]=dict(vertex_orbits=orbs,all_exact_vertices=bool(all(o["exact_vertex"] for o in orbs)))
# W4 density
N_all=np.linalg.norm(L.P8[:,:4],axis=1);dens={}
for Rr in (3.8,4.0,4.4,4.6,4.8,5.0,5.09):
    N=int((N_all<=Rr+1e-7).sum());dens[str(Rr)]=dict(N=N,ratio_to_volW=float(N/(np.pi**2/2*Rr**4)/volW))
out["W4"]=dict(volume_W=volW,ratios=dens,gate_3pct_at_R4p6_and_R5p09=bool(all(abs(dens[k]["ratio_to_volW"]-1)<0.03 for k in ("4.6","5.09"))))
# W5 proxy and boundary sites
p5=Q._imp("../p5_dynamical_phason/00_phason_coupled_pilot.py","p5mod");Up,Hp=p5.support(1500)
Pp=HalfspaceIntersection(np.hstack([Up,-Hp[:,None]]),np.zeros(4));pv=Pp.intersections;volP=float(ConvexHull(pv).volume)
exc=float((pv@Nf.T-hf[None,:]).max());pt3=Q.e8_patch_y(L,PHI**3);Y3=pt3["Y"];dprox=(Hp[None,:]-Y3@Up.T).min(1);dex=(hf[None,:]-Y3@Nf.T).min(1)
out["W5"]=dict(volume_proxy=volP,ratio=volP/volW,max_vertex_excess=exc,depth_max_abs_diff=float(np.abs(dprox-dex).max()),depth_mean_abs_diff=float(np.abs(dprox-dex).mean()),proxy_outer_everywhere=bool((dprox>=dex-1e-6).all()),N=int(len(Y3)),
 min_exact_depth=float(dex.min()),sites_on_boundary_exact=int((np.abs(dex)<1e-6).sum()),sites_outside=int((dex<-1e-6).sum()))
x2=np.round((pt3["X"]**2).sum(1),5);onb=np.abs(dex)<1e-6;out["W5"]["boundary_sites_by_x2"]={str(k):int(((x2==k)&onb).sum()) for k in np.unique(x2[onb])}
bys={}
for Rr in (1.236,2.0,PHI**2,3.236,3.8,PHI**3,4.6,5.09):
    ptr=Q.e8_patch_y(L,Rr);dd=(hf[None,:]-ptr["Y"]@Nf.T).min(1);xx=np.round((ptr["X"]**2).sum(1),5);ob=np.abs(dd)<1e-6;bys[f"{Rr:.3f}"]=dict(N=int(len(dd)),on_boundary=int(ob.sum()),by_x2={str(k):int(((xx==k)&ob).sum()) for k in np.unique(xx[ob])},min_depth=float(dd.min()))
out["W5c"]=bys;out["W2"]["inradius_sq_minus_25p11sqrt5_over_60"]=float(hf.min()**2-(25+11*5**.5)/60)
# W6 inflation anchor
pt=Q.e8_patch_y(L,PHI**2);Zs=np.hstack([pt["X"],pt["Y"]]);img=np.hstack([PHI*Zs[:,:4],PHIC*Zs[:,4:]]);keys={tuple(np.round(z,5)) for z in L.P8};miss=sum(tuple(np.round(z,5)) not in keys for z in img)
out["W6"]=dict(patch_R="phi^2",sites=int(len(Zs)),images_missing=int(miss),phi_conj_W_inside_W=bool(((Vy*abs(PHIC))@Nf.T-hf[None,:]).max()<0),margin_min=float((hf-(Vy*abs(PHIC))@Nf.T).min()),predicted_margin=float((1-abs(PHIC))*hf.min()))
out["seconds"]=round(time.time()-t0,1);json.dump(out,open(os.path.join(HERE,"e8x_window_exact.json"),"w"),indent=1);print(json.dumps(out,indent=1))
