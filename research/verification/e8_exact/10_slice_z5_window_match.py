#!/usr/bin/env python3
"""E8-X-SLICE, task 1: match the E8 slice window W1 = W n Q1 to the Z5 factor window with an explicit identification of L with A4.
Scope: lattice algebra and window geometry; the Z5 coupled graphs are not rebuilt; no continuum, OS or mass-gap statement.
Z5 conventions (repository builder PF-I9, and the directive): m in Z^5, z1 = sum m_j w^j, z2 = sum m_j w^(2j), w = exp(2 pi i/5); heights h = sum m_j in 1..4;
 the window of height h is the hull of the sums of h of the unit vectors PERP_j = w^(2j) (regular pentagon, radius 1 for h = 1, 4 and phi for h = 2, 3).
Pre-registered gates (written before the run; none relaxed afterwards):
 (A1) Identification.  Choose a simple system of four roots of L with A4 Gram matrix, map it to e0-e1, ..., e3-e4 (an isometry L -> A4 in Z^5).  Of the 240 isometries a in Aut(A4) = S5 x {+-1} composed with it,
      count those for which the Q1-coordinate (y part) of the 20 roots of L equals c * z2(a(root)) or c * conj(z2(a(root))) for one complex constant c (residual < 1e-8), and likewise for the P1-coordinate (x part) with z1.
      Expectation (not a gate on the outcome): a nonempty set whose members share |c|.
 (A2) Scale.  Report |c_y| and |c_x|; R(W1)/|c_y| compared with the Z5 hull radius phi (hull of all four height windows) and with 1 (hull of heights 1 and 4).  'Equal' means |difference| < 1e-6.
 (A3) Orientation.  Angles of the W1 vertices (divided by c_y) against the vertex angles of the Z5 decagon hull (h = 2,3 hull); report the offset modulo 36 degrees for each admissible a (a decagon has 10-fold symmetry, so only the offset modulo 36 degrees is meaningful).
 (A4) Per-class comparison.  For E8 sites of the stored patch (R <= 5.09) of L*-class k (k = 0..4, by the generator label of 07), the y1 values fill pi1(W) (area 2.78379) for every k, whereas the Z5 height windows are pentagons.  Report, in z2 units,
      the area of pi1(W)/|c_y|^2 against the Z5 areas (h = 1: 2.3776, h = 2: 6.2247, hull of heights 1,4; hull of 2,3) and the marginal density f(y1) = area{y2 : (y1,y2) in W} at y1 = 0 and at the vertices and edge midpoints of W1 (as fraction of f(0)).
      The Z5 factor has a uniform (indicator) density on each pentagon; no prediction for the E8 profile is made.
Run in the directory with the e8_inputs arrays and e8x_window_exact.json (as for 07).  Output e8x_slice_z5_window_match.json."""
import sys,os,json,itertools,numpy as np
from scipy.spatial import ConvexHull,HalfspaceIntersection
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,"07_z5_slice_exact.py")).read().split('out["S3"]=')[0]
g={"__file__":os.path.join(here,"07_z5_slice_exact.py"),"__name__":"s07"};exec(compile(src,"07_head","exec"),g)
R8,E,S1,S2,Q1,Q2,W1,eq,Vy=g["R8"],g["E"],g["S1"],g["S2"],g["Q1"],g["Q2"],g["W1"],g["eq"],g["Vy"]
PHI=(1+5**.5)/2;w=np.exp(2j*np.pi/5)
P1=S1[:2,:4]
Sm1=S1.T@np.linalg.pinv(S1@S1.T)@S1;Sm2=S2.T@np.linalg.pinv(S2@S2.T)@S2
inL=np.array([np.linalg.norm(r-r@Sm1)<1e-7 for r in R8]);roots=R8[inL];assert len(roots)==20
Gm=roots@roots.T
chain=None
for t in itertools.permutations(range(20),4):
    M=Gm[np.ix_(t,t)]
    if np.allclose(M,[[2,-1,0,0],[-1,2,-1,0],[0,-1,2,-1],[0,0,-1,2]]):chain=t;break
assert chain is not None
B=roots[list(chain)]                                   # simple system
coef=np.rint(roots@B.T@np.linalg.inv(B@B.T)@np.eye(4)).astype(int)  # coefficients in simple roots (A4 roots are integer combos)
assert np.allclose(coef@B,roots,atol=1e-8)
S_=np.array([[1,-1,0,0,0],[0,1,-1,0,0],[0,0,1,-1,0],[0,0,0,1,-1]])
A=coef@S_                                              # images in Z^5 (sum zero)
om=lambda k:w**(k*np.arange(5))
z1=lambda M:M@om(1);z2=lambda M:M@om(2)
yc=(roots[:,4:]@Q1.T)@np.array([1,1j]);xc=(roots[:,:4]@P1.T)@np.array([1,1j])
def fit(a,b):
    c=np.vdot(b,a)/np.vdot(b,b);return c,float(np.abs(a-c*b).max())
sols=[]
perms=list(itertools.permutations(range(5)))
for pm in perms:
    for sg in (1,-1):
        Ai=sg*A[:,list(pm)]
        for conj in (False,True):
            Z2=z2(Ai);Z1=z1(Ai)
            Z2c=Z2.conj() if conj else Z2
            cy,ry=fit(yc,Z2c)
            if ry<1e-8:
                for conjx in (False,True):
                    Z1c=Z1.conj() if conjx else Z1
                    cx,rx=fit(xc,Z1c)
                    sols.append(dict(perm=list(pm),sign=sg,y_conj=conj,x_conj=conjx,c_y=[cy.real,cy.imag],abs_c_y=float(abs(cy)),arg_c_y_deg=float(np.degrees(np.angle(cy))),res_y=ry,c_x=[cx.real,cx.imag],abs_c_x=float(abs(cx)),res_x=rx,x_fits=bool(rx<1e-8)))
out={"scope":"window geometry and lattice algebra; Z5 coupled graphs not rebuilt; no continuum/OS/mass-gap statement","chain_roots":list(map(int,chain))}
fits=[s for s in sols if s["x_fits"]]
out["A1"]=dict(n_total_isometries=len(perms)*2,n_y_fit_any_conj=len({(tuple(s["perm"]),s["sign"],s["y_conj"]) for s in sols}),n_y_and_x_fit=len(fits),
   abs_c_y_values=sorted({round(s["abs_c_y"],8) for s in fits}),abs_c_x_values=sorted({round(s["abs_c_x"],8) for s in fits}),
   y_conj_flags=sorted({s["y_conj"] for s in fits}),x_conj_flags=sorted({s["x_conj"] for s in fits}),examples=fits[:3])
# Z5 hull
th=2*np.pi*np.arange(5)/5;PERP=np.exp(2j*th)
def hullc(hs):
    pts=np.array([sum(PERP[list(c)]) for h in hs for c in itertools.combinations(range(5),h)]);P=np.c_[pts.real,pts.imag];hl=ConvexHull(P);V=pts[hl.vertices];return V,float(hl.volume)
Vh23,Ah23=hullc((2,3));Vh14,Ah14=hullc((1,4));Vall,Aall=hullc((1,2,3,4))
out["Z5"]=dict(hull_all_heights=dict(vertices=len(Vall),area=Aall,circumradius=float(np.abs(Vall).mean())),hull_h23=dict(area=Ah23,circumradius=float(np.abs(Vh23).mean())),hull_h14=dict(area=Ah14,circumradius=float(np.abs(Vh14).mean())))
wv=W1[:,0]+1j*W1[:,1];RW=float(np.abs(wv).mean())
out["W1"]=dict(circumradius=RW,area=float(ConvexHull(W1).volume))
ang_z=np.degrees(np.angle(Vall))%36
res=[]
for s in fits[:]:
    c=complex(*s["c_y"]);z=wv/c
    if s["y_conj"]:z=np.conj(z)
    off=sorted({round(float(np.degrees(np.angle(zz))%36),4) for zz in z});zr=float(np.abs(z).mean())
    res.append(dict(perm=s["perm"],sign=s["sign"],y_conj=s["y_conj"],circumradius_in_z2_units=zr,diff_from_phi=abs(zr-PHI),diff_from_1=abs(zr-1),vertex_angle_offsets_mod36=off))
out["A2_A3"]=dict(Z5_vertex_angle_offsets_mod36=sorted({round(float(a),4) for a in ang_z}),per_solution=res[:8],n_solutions=len(res),
  circumradius_values=sorted({round(r["circumradius_in_z2_units"],8) for r in res}),
  all_equal_phi=bool(res and all(r["diff_from_phi"]<1e-6 for r in res)),all_equal_1=bool(res and all(r["diff_from_1"]<1e-6 for r in res)),
  orientation_matches_mod36=bool(res and all(set(r["vertex_angle_offsets_mod36"])<= {round(float(a),4) for a in ang_z} or all(min(abs(o-a)%36 for a in ang_z)<1e-3 for o in r["vertex_angle_offsets_mod36"]) for r in res)))
# A4: areas in z2 units and marginal density
cy=out["A1"]["abs_c_y_values"][0] if out["A1"]["abs_c_y_values"] else float("nan")
Ap=g["Ap1"] if "Ap1" in g else None
hl=ConvexHull(Vy@Q1.T);Apr=float(hl.volume)
out["A4"]=dict(pi1W_area=Apr,pi1W_area_over_c2=Apr/cy**2,Z5_pentagon_areas=dict(h1=2.377641290737884,h2=6.224745712206952),Z5_hull_h14_area=Ah14,Z5_hull_all_area=Aall,ratio_to_hull_h14=Apr/cy**2/Ah14,ratio_to_hull_all=Apr/cy**2/Aall)
def fy(y):                                   # area of {y2 : y1*Q1 + y2*Q2 in W}
    A_=eq[:,:4]@Q2.T;b=eq[:,4]+eq[:,:4]@(y@Q1)
    hs=HalfspaceIntersection(np.hstack([A_,b[:,None]]),np.zeros(2));P=hs.intersections;return float(ConvexHull(P).volume)
f0=fy(np.zeros(2));prof={"center":1.0}
for i,v in enumerate(W1[:10]):prof[f"vertex{i}"]=fy(v*0.999)/f0
mid=(W1+np.roll(W1,-1,axis=0))/2
for i in range(3):prof[f"edge_mid{i}"]=fy(mid[i]*0.999)/f0
prof["half_radius_vertex0"]=fy(W1[0]*0.5)/f0
out["A4"]["marginal_density_over_f0"]=prof;out["A4"]["f0"]=f0
json.dump(out,open(os.path.join(here,"e8x_slice_z5_window_match.json"),"w"),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!="A1" or True},indent=1)[:6000])
