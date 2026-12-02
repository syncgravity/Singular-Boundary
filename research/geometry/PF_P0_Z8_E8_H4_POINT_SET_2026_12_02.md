# P0-Z8: E8 over Z[phi] (H4): the native 4D point set, first facts

**2 December 2026. Written by Claude at the author's request. AI-agent work only, no human review.** Finite geometric facts. No gauge action, no two-cell rule, no continuum limit, no gate closed. CH is unproven and is not assumed.

## 1. Why this candidate

A cut-and-project set with a bounded window has bounded perpendicular coordinates. To have time (Im z2) extended, z2 must lie in physical space, so Re z2 is extended as well. Paper 4 (conformal boundary), section 15.6, names the E8 quasicrystal for the native (3+1)D case. E8 over Z[phi] keeps the golden ratio native to the arithmetic (the octagonal Z^8 has the silver ratio 1 + sqrt 2 instead). The author chose this candidate on 2 December.

## 2. What was checked (scripts in `research/verification/p0_z8/`, data in `research/evidence/PF_P0_Z8_E8_H4_2026_12_02.json`)

- **H4 Coxeter element.** Eigen-exponents over 30 are +-1 and +-11, i.e. the two planes k = 1 and k = 11 of the physical R^4. The group has order 14,400.
- **C5 as in Paper 3.** H4 contains 288 elements of order 5 whose eigen-angles are (72 deg, 72 deg, 144 deg, 144 deg), i.e. omega on one plane and omega^2 on the other: the action sigma(z1, z2) = (omega z1, omega^2 z2) of Paper 3 (J-operator paper, Prop. 2). In the lattice, elements x -> a x b with a, b in the binary icosahedral group (order 10, real parts cos 3pi/5 and cos pi/5) preserve it (9 of 9 pairs tested) and act on the perpendicular R^4 with the same angle set, with the roles of the two planes exchanged (the Galois exchange of Paper 3's J-operator paper, section 3).
- **Lattice.** The icosian ring with Euclidean form Tr(xi N(q)), xi = (4 + 2 phi)/5, is an even unimodular rank-8 lattice with 240 vectors of norm 2 and 2,160 of norm 4, which is E8.
- **Point set.** Window = projection of the E8 Voronoi cell to the perpendicular R^4 (membership by linear programming). 1,681 points in a physical ball of radius 3.2.
- **Links by the E8 roots** (one possible rule, not supplied by the source): a point joins x + r for each of the 240 roots r when both lie in the set. Degrees 51 to 120 (mean 64), physical link lengths exactly two values, 0.743 and 1.203, ratio 1.619 = phi.
- **Relatively dense.** Delaunay cells in the physical R^4 are bounded (circumradius at most 0.743 for the non-degenerate ones); 2,736 of 13,506 simplices are flat because the points are cospherical in many places, so the cells are polytopes, not all simplices. This removes the slab problem of the Z^5 graph.

## 3. What this means for CH (F5 under the checks of the fidelity gate)

- Im z2 can be the time plane inside the physical R^4. The C5 symmetry fixes the plane but not a real axis in it (no distinguished temporal line inside the plane; compare PF-I12).
- Re z2 is extended, not compact. A 4D physical cut-and-project set cannot have it compact. So **F5: consistent on time as Im z2, inconsistent with Re z2 compact as stated; whether CH extends to this level is the author's decision.**
- This graph is not the coupled-Z5 graph of the observations, so F1 to F4 (graph unchanged, 0.833 at s = -1/2, degree deficit, R = H x D) are not applicable to it and have not been computed here.

## 4. Not done

No two-cell rule, no electric weights, so no VAC-GAP input: with degrees up to 120 the number of faces per link D will be large, and the threshold b/a <= 3/(128 D) correspondingly small; this is a prediction of the formula, not a computed result. No comparison with the published Elser-Sloane window or point density. No Z^6 (icosahedral) set. No spectral zeta on this graph, so none of the Paper 3 observations is tested here. The root-link rule gives a very dense graph and may not be the right one; this is a choice to be made.
