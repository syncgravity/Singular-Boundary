#!/usr/bin/env python3
"""E8-X-SLICE follow-up: compare the slice windows W1, W2 (and projections) of the E8 model set with the
windows of the repository's Z5 direct cut-and-project factor (PF-I9 build_direct).

Pre-registered gates (written before running; none relaxed afterwards):
 (Z1) Z5 windows are read from their definition: height h = sum(m) in 1..4, window = hull of the sums of h of the five
      perp vectors PERP_j = (cos 4 pi j/5, sin 4 pi j/5). Report vertex count and the radii/area of each.
 (Z2) Shape test for W1 and W2: decagon edge-length pattern and vertex radii pattern (as ratios to the mean), versus the
      h=2 (= h=3) Z5 decagon. 'Same shape' means equal up to rotation, scaling and reflection with tolerance 1e-6 on the
      sorted radius ratio list and the sorted edge ratio list. Report Yes/No for W1 and W2 separately.
 (Z3) Report area ratio W1 / Z5 h=2 window and the h=1 pentagon area, as numbers only.
 (Z4) Report whether W1 is regular (all edge lengths equal).
(Z6, ADDED AFTER the first run, exploratory, not a pre-registered gate: after Z1-Z4 showed the Z5 height windows are
 pentagons while W1, W2 are decagons, compare W1 with the convex hull of the h=1 and h=4 pentagons together, and of the h=2 and
 h=3 pentagons together: similarity ratio of circumradii and edge lengths.)
No statement about the Z5 coupled graphs themselves is made by this script; they are not rebuilt. No continuum, OS or
mass-gap claim.
Run in the directory holding the e8_inputs arrays and e8x_window_exact.json (see 07)."""
import sys, os, json, itertools, numpy as np
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,"07_z5_slice_exact.py")).read().split('out["S3"]=')[0]
g={"__file__":os.path.join(here,"07_z5_slice_exact.py"),"__name__":"s07"}
exec(compile(src,"07_head","exec"),g)
W1,W2=g["W1"],g["W2"]
th=2*np.pi*np.arange(5)/5; PERP=np.column_stack([np.cos(2*th),np.sin(2*th)])
from scipy.spatial import ConvexHull
def hullpts(P):
    h=ConvexHull(P); return P[h.vertices],float(h.volume)
Z5={}
for h in (1,2,3,4):
    P=np.array([PERP[list(c)].sum(axis=0) for c in itertools.combinations(range(5),h)])
    V,A=hullpts(P); Z5[h]=(V,A)
def stats(V):
    c=V.mean(axis=0); r=np.linalg.norm(V-c,axis=1)
    ang=np.arctan2(*(V-c).T[::-1]); o=np.argsort(ang); Vo=V[o]; ro=r[o]
    e=np.linalg.norm(np.roll(Vo,-1,axis=0)-Vo,axis=1)
    return dict(n=len(V),radii=ro.tolist(),edges=e.tolist())
def norm_pattern(v): 
    v=np.array(v); v=v/v.mean(); return v
def cyc_equal(a,b,tol=1e-6):
    a=norm_pattern(a);b=norm_pattern(b)
    if len(a)!=len(b):return False
    for s in range(len(b)):
        for rev in (False,True):
            bb=np.roll(b[::-1] if rev else b,s)
            if np.abs(a-bb).max()<tol:return True
    return False
out={"scope":"window shapes only; Z5 coupled graphs not rebuilt; no continuum/OS/mass-gap statement"}
zs={h:dict(vertices=len(V),area=A,**stats(V)) for h,(V,A) in Z5.items()}
out["Z1_z5_windows"]={str(h):dict(vertices=z["vertices"],area=z["area"],radii=[round(x,6) for x in z["radii"]],edges=[round(x,6) for x in z["edges"]]) for h,z in zs.items()}
for name,W in (("W1",W1),("W2",W2)):
    s=stats(W)
    out[name]=dict(vertices=s["n"],radii=[round(x,6) for x in s["radii"]],edges=[round(x,6) for x in s["edges"]],area=float(ConvexHull(W).volume),
      regular=bool(np.ptp(s["edges"])<1e-6),
      same_shape_as_z5_h2=bool(cyc_equal(s["edges"],zs[2]["edges"]) and cyc_equal(s["radii"],zs[2]["radii"])),
      area_ratio_to_z5_h2=float(ConvexHull(W).volume/zs[2]["area"]),
      edge_ratio_max_over_min=float(max(s["edges"])/min(s["edges"])),
      radius_ratio_max_over_min=float(max(s["radii"])/min(s["radii"])))
out["Z5_h2_edge_ratio_max_over_min"]=float(max(zs[2]["edges"])/min(zs[2]["edges"]))
out["Z5_h2_radius_ratio_max_over_min"]=float(max(zs[2]["radii"])/min(zs[2]["radii"]))
out["Z5_h1_pentagon_area"]=zs[1]["area"]
hu={}
for lab,hs in (("h1+h4",(1,4)),("h2+h3",(2,3))):
    P=np.vstack([Z5[h][0] for h in hs]); V,A=hullpts(P); st=stats(V)
    hu[lab]=dict(vertices=len(V),area=A,circumradius=float(np.mean(st["radii"])),edge=float(np.mean(st["edges"])),regular=bool(np.ptp(st["edges"])<1e-6),
      W1_circumradius_over=float(np.mean(stats(W1)["radii"])/np.mean(st["radii"])),W1_edge_over=float(np.mean(stats(W1)["edges"])/np.mean(st["edges"])),W1_area_over=float(ConvexHull(W1).volume/A))
out["Z6_exploratory_hull_of_height_pairs"]=hu
json.dump(out,open(os.path.join(here,"e8x_z5_window_compare.json"),"w"),indent=1)
print(json.dumps(out,indent=1))
