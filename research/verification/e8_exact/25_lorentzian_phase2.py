"""E8-X-LORENTZ Phase 2: discrete Lorentzian structure via Cz_2 stabilizer and J-centralizer (pre-registered 2026-12-16).

SCOPE.  Given Phase 1's result that Paper 3's J is in Normalizer(H_4) and all 60 H_4 reflections are J-paired, the operational discrete Lorentzian structure for a Cz_2-observer is:
  G_Lorentz = {g in H_4 : g preserves Cz_2 as a plane} intersect {g in H_4 : g commutes with J}
This script enumerates both subgroups on the full |H_4| = 14,400 group and reports their intersection.

NON-GOALS: no continuum spacetime, no Yang-Mills, no mass gap, no OS, no proof of Im z_2 = ict (that identification is the setting Paper 3 picks for J, not a theorem established here).  Q1-Q4 of YM_FOUR_QUESTIONS remain open.

PRE-REGISTERED GATES (per record/LORENTZIAN_LIFT_WICK_ROTATION_PROGRAM_2026_12_16.md Phase 2 section):
 L2A  Cz_2-stabilizer: elements that preserve span(e_u, e_v) as a plane.  HALT if empty.
 L2B  J-centralizer: elements that commute with J.  HALT if empty.
 L2C  G_Lorentz = L2A intersect L2B.  HALT if empty.
 L2D  30 J-pair 2-planes: report H_4's action on them.
 L2E  Report-only: relation to Track 3 signatures.

Usage:
  python3 25_lorentzian_phase2.py
"""
import json, time, os, sys, importlib.util
import numpy as np
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.normpath(os.path.join(HERE, "..", "..", "evidence"))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))

J = np.array([[0, -1, 0,  0],
              [1,  0, 0,  0],
              [0,  0, 0, -1],
              [0,  0, 1,  0]], dtype=float)

def main():
    t0 = time.time(); log = []
    def P(msg): print(msg, flush=True); log.append(msg)

    P("=" * 72); P("E8-X-LORENTZ Phase 2: Cz_2 stabilizer + J-centralizer -> G_Lorentz"); P("=" * 72)

    # Rebuild the 60 reflections + full H_4 group (mirror of Phase 1)
    P("\n[1/5] rebuilding the 60 H_4 reflections and the full 14,400-element group ...")
    zz = json.load(open(os.path.join(SCRIPTS, "e8_r2d_inputs.json")))
    R8 = np.array(zz["R8"])
    RP = R8[:, 4:]
    norms = np.linalg.norm(RP, axis=1)
    short_mask = norms < 0.5 * (norms.min() + norms.max())
    RP_short = RP[short_mask]

    def dedup_pm(V, tol=1e-6):
        seen = []
        for v in V:
            is_new = True
            for u in seen:
                if np.linalg.norm(v - u) < tol or np.linalg.norm(v + u) < tol:
                    is_new = False; break
            if is_new: seen.append(v)
        return np.array(seen)

    roots60_raw = dedup_pm(RP_short)
    roots60 = roots60_raw / np.linalg.norm(roots60_raw, axis=1, keepdims=True)
    def reflection(alpha):
        return np.eye(4) - 2 * np.outer(alpha, alpha) / np.dot(alpha, alpha)
    R_list = [reflection(a) for a in roots60]

    def mat_key(M, prec=5):
        return tuple(np.round(M.ravel(), prec).tolist())

    group = {mat_key(np.eye(4)): np.eye(4)}
    for R in R_list: group[mat_key(R)] = R
    frontier = dict(group)
    while True:
        new_el = {}
        for g in frontier.values():
            for R in R_list:
                M = g @ R
                k = mat_key(M)
                if k not in group:
                    new_el[k] = M
        if not new_el: break
        group.update(new_el); frontier = new_el
        if len(group) >= 14400: break
    P(f"  |H_4| = {len(group)}  (expected 14,400)")
    assert len(group) == 14400, f"Group closure failed: {len(group)}"

    # --------------------------------------------------------------
    # L2A: Cz_2 stabilizer
    # --------------------------------------------------------------
    P("\n[2/5] L2A: Cz_2-stabilizer (elements preserving span(e_u, e_v))")
    # An element g preserves Cz_2 iff g has block-diagonal form in the (x,y,u,v) basis:
    #   g(e_u) in span(e_u, e_v)  <=>  g[:2, 2:4] = 0  (first two rows of cols 2,3 are zero: no x,y components from u,v basis vectors)
    #   Wait more carefully: g is 4x4; column j of g is g(e_j).
    #   g(e_u) = g[:, 2];  g(e_v) = g[:, 3].
    #   Preserve Cz_2 iff g[0:2, 2:4] = 0 (x and y components of images of u and v are zero).
    #   AND g(e_x), g(e_y) preserve Cz_1 iff g[2:4, 0:2] = 0.
    #   The "preserve Cz_2 as a plane" condition is just g[0:2, 2:4] = 0 (and automatically g[2:4, 0:2]=0 for a block-diagonal orthogonal matrix).
    # Equivalent: g is block-diagonal, which for orthogonal matrices means both blocks are preserved.

    cz2_stabilizer = {}
    for k, g in group.items():
        if np.abs(g[0:2, 2:4]).max() < 1e-8 and np.abs(g[2:4, 0:2]).max() < 1e-8:
            cz2_stabilizer[k] = g
    P(f"  |Cz_2 stabilizer| (block-diagonal elements): {len(cz2_stabilizer)}")
    L2A_pass = len(cz2_stabilizer) > 0

    # Decompose the stabilizer: each element is diag(A, B) where A, B are 2x2 orthogonal.
    # Count distinct A and B separately.
    A_blocks = set(); B_blocks = set()
    for g in cz2_stabilizer.values():
        A_blocks.add(mat_key(g[0:2, 0:2]))
        B_blocks.add(mat_key(g[2:4, 2:4]))
    P(f"  Distinct Cz_1 blocks A: {len(A_blocks)}")
    P(f"  Distinct Cz_2 blocks B: {len(B_blocks)}")
    P(f"  Stabilizer order factors: {len(cz2_stabilizer)} = {len(A_blocks)} * {len(B_blocks)} ? ({'yes' if len(cz2_stabilizer) == len(A_blocks) * len(B_blocks) else 'no (constrained product)'})")

    # --------------------------------------------------------------
    # L2B: J-centralizer
    # --------------------------------------------------------------
    P("\n[3/5] L2B: J-centralizer (elements commuting with J)")
    J_centralizer = {}
    for k, g in group.items():
        if np.abs(g @ J - J @ g).max() < 1e-8:
            J_centralizer[k] = g
    P(f"  |J-centralizer| in H_4: {len(J_centralizer)}")
    L2B_pass = len(J_centralizer) > 0

    # --------------------------------------------------------------
    # L2C: G_Lorentz = L2A intersect L2B
    # --------------------------------------------------------------
    P("\n[4/5] L2C: G_Lorentz = Cz_2 stabilizer intersect J-centralizer")
    G_Lorentz = {k: g for k, g in cz2_stabilizer.items() if k in J_centralizer}
    P(f"  |G_Lorentz|: {len(G_Lorentz)}")
    L2C_pass = len(G_Lorentz) > 0

    # Characterize G_Lorentz
    # Block-diagonal + commutes with J means: g = diag(A, B) with A @ J_xy = J_xy @ A and B @ J_uv = J_uv @ B
    # where J_xy = [[0,-1],[1,0]] and J_uv = [[0,-1],[1,0]] are the diagonal blocks of J.
    # 2x2 orthogonal matrices commuting with [[0,-1],[1,0]] are the rotations R(theta).
    # So G_Lorentz consists of (rotation on Cz_1) x (rotation on Cz_2) elements with (R_xy, R_uv) in H_4.
    # Let's extract the angles.
    def rot_angle(R2):
        # R2 is 2x2, det +1; return angle in [0, 2pi)
        c, s = R2[0,0], R2[1,0]
        return np.arctan2(s, c) % (2*np.pi)
    angle_pairs = []
    for g in G_Lorentz.values():
        A = g[0:2, 0:2]; B = g[2:4, 2:4]
        if abs(np.linalg.det(A) - 1) < 1e-6 and abs(np.linalg.det(B) - 1) < 1e-6:
            tA = rot_angle(A); tB = rot_angle(B)
            angle_pairs.append((round(tA, 4), round(tB, 4)))
    P(f"  G_Lorentz elements with det(A)=det(B)=+1 (pure rotations): {len(angle_pairs)}")
    angle_counter = Counter(angle_pairs)
    # Distinct Cz_1 angles
    xy_angles = sorted(set(a for a, b in angle_pairs))
    uv_angles = sorted(set(b for a, b in angle_pairs))
    P(f"  Distinct Cz_1 angles (theta_xy): {len(xy_angles)}  -> {[round(a * 180 / np.pi, 2) for a in xy_angles]} deg")
    P(f"  Distinct Cz_2 angles (theta_uv): {len(uv_angles)}  -> {[round(a * 180 / np.pi, 2) for a in uv_angles]} deg")
    P(f"  Angle pair multiset (first 20): {list(angle_counter.most_common(20))}")

    # --------------------------------------------------------------
    # L2D: 30 J-pair 2-planes and H_4 action on them
    # --------------------------------------------------------------
    P("\n[5/5] L2D: 30 J-pair 2-planes and H_4 orbit structure")
    # From Phase 1: pair_map  R_i -> R_j where J(alpha_i) = ±alpha_j
    # Rebuild pair_map here
    root_lookup = {}
    for i, a in enumerate(roots60):
        for s in [+1, -1]:
            root_lookup[tuple(np.round(s * a, 6).tolist())] = (i, s)
    pair_map = {}
    for i, alpha in enumerate(roots60):
        Jalpha = J @ alpha
        k = tuple(np.round(Jalpha, 6).tolist())
        if k in root_lookup:
            j, s = root_lookup[k]
            pair_map[i] = (j, s)

    # Each J-pair {i, j} defines a 2-plane span(alpha_i, alpha_j).
    # Enumerate the 30 distinct unordered pairs.
    pair_orbits = []
    seen = set()
    for i, (j, s) in pair_map.items():
        if i in seen or j in seen: continue
        pair_orbits.append((i, j))
        seen.add(i); seen.add(j)
    P(f"  30 J-pair 2-planes enumerated: {len(pair_orbits)}")

    # Compute each 2-plane as an orthonormal basis pair
    def plane_from_pair(pair):
        i, j = pair
        v1 = roots60[i]
        v2 = roots60[j] - v2_proj_on_v1(roots60[j], v1) if False else roots60[j]
        # Gram-Schmidt
        u1 = v1 / np.linalg.norm(v1)
        v2 = roots60[j]
        v2 = v2 - (v2 @ u1) * u1
        u2 = v2 / np.linalg.norm(v2)
        return np.vstack([u1, u2])  # (2, 4)
    def v2_proj_on_v1(v, u):
        return (v @ u) * u / (u @ u)

    planes = [plane_from_pair(p) for p in pair_orbits]
    # Compute projection operator onto each plane: P = basis^T @ basis (basis is (2, 4))
    plane_projs = [bs.T @ bs for bs in planes]

    # H_4 acts on 2-planes by g : P -> g P g^T
    # Compute the orbit of a plane under H_4 by iterating through all 14,400 group elements
    # and checking which planes it maps planes[0] to.
    # Simpler: compute image of plane_projs[0] under all g, collect distinct projections, those are the orbit.
    def proj_key(P, prec=5):
        return tuple(np.round(P.ravel(), prec).tolist())

    # Orbit of planes[0] under H_4
    orbit0 = set()
    for g in group.values():
        gPgT = g @ plane_projs[0] @ g.T
        orbit0.add(proj_key(gPgT))
    P(f"  Orbit of plane 0 under H_4: {len(orbit0)} distinct planes")

    # Compare to the 30 J-pair planes
    phase1_proj_keys = set(proj_key(P) for P in plane_projs)
    overlap = orbit0 & phase1_proj_keys
    P(f"  Overlap with 30 J-pair planes: {len(overlap)} / 30")

    # Report H_4 orbit structure on the 30 planes
    plane_keys = [proj_key(P) for P in plane_projs]
    key_to_idx = {k: i for i, k in enumerate(plane_keys)}
    orbit_label = [-1] * 30
    nlabel = 0
    for i in range(30):
        if orbit_label[i] != -1: continue
        # Compute orbit of plane i under H_4
        this_orbit = set()
        for g in group.values():
            this_orbit.add(proj_key(g @ plane_projs[i] @ g.T))
        orbit_label[i] = nlabel
        for j in range(30):
            if plane_keys[j] in this_orbit:
                orbit_label[j] = nlabel
        nlabel += 1
    orbit_count = Counter(orbit_label)
    P(f"  30 J-pair planes under H_4 split into {len(orbit_count)} orbit(s) with sizes: {dict(orbit_count)}")

    # Classification
    all_pass = L2A_pass and L2B_pass and L2C_pass
    if len(G_Lorentz) == 1:
        status = "LORENTZ_STRUCTURE_TRIVIAL"
    elif all_pass:
        status = "LORENTZ_STRUCTURE_IDENTIFIED"
    else:
        status = "HALT"
    P(f"\nSTATUS: {status}")

    out = dict(
        schema="E8-X-LORENTZ/phase2/1",
        status=status,
        L2A=dict(cz2_stabilizer_order=len(cz2_stabilizer),
                 n_distinct_A_blocks=len(A_blocks),
                 n_distinct_B_blocks=len(B_blocks),
                 pass_L2A=bool(L2A_pass)),
        L2B=dict(J_centralizer_order=len(J_centralizer), pass_L2B=bool(L2B_pass)),
        L2C=dict(G_Lorentz_order=len(G_Lorentz),
                 n_distinct_xy_angles=len(xy_angles),
                 n_distinct_uv_angles=len(uv_angles),
                 xy_angles_deg=[round(a * 180 / np.pi, 2) for a in xy_angles],
                 uv_angles_deg=[round(a * 180 / np.pi, 2) for a in uv_angles],
                 n_rotation_pairs=len(angle_pairs),
                 angle_multiset_top=list(angle_counter.most_common(30)),
                 pass_L2C=bool(L2C_pass)),
        L2D=dict(n_J_pair_planes=30,
                 H_4_orbit_count=len(orbit_count),
                 H_4_orbit_sizes=dict(orbit_count),
                 orbit_of_plane_0_size=len(orbit0),
                 note="report-only"),
        seconds=round(time.time() - t0, 2),
    )
    _write(out, log, t0)

def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = f"PF_E8X_LORENTZ_PHASE2_{date}.json"
    lp = f"PF_E8X_LORENTZ_PHASE2_{date}.log"
    def _fix(obj):
        if isinstance(obj, dict):
            return {(str(k) if not isinstance(k, (str, int, float, bool)) else k): _fix(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [_fix(x) for x in obj]
        return obj
    out = _fix(out)
    with open(jp, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print(f"wrote {jp} and {lp}")

if __name__ == "__main__":
    main()
