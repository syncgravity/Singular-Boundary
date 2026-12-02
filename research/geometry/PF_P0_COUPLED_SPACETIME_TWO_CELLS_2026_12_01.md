# P0: the coupled-Z^5 graph on 4D points, its two-cells and the vacuum-gap counts

**1 December 2026. Written by Claude at the author's request. AI-agent work only, no human review.** Combinatorial and geometric facts about a finite cut-and-project complex. No gauge-theory result, no continuum limit, no gate closed. The constitutive hypothesis (CH) is treated as unproven: this record tests one candidate two-cell rule against it and does not assume it.

## 1. What was built

- **Points.** Accepted Z^5 labels from the repository's direct cut-and-project builder (PF-I9: four hypersimplex windows, generic phason offset `GAMMA_GENERIC` from the author's `paper3_coupled_compute.py`, no pentagrid lines). Each label m gets the 4D point (Re z1, Im z1, Re z2, Im z2).
- **Links.** Pairs m, m + e_j with both labels accepted. PF-I9 shows these are exactly the tiling edges of the complete Penrose tiling. Every link has 4D length sqrt 2 (checked to 1e-9). All ten pairs of basis vectors have the same 4D inner product, -1/2, so every rhombus has the same 4D angle (cosine -1/4).
- **Candidate two-cell rule R1.** Every unit square of Z^5 (m; j < k) whose four corners are accepted.

R1 is the only two-cell rule the source supplies for this graph: Paper 2 gives the adjacency and a scalar Laplacian, and no action or face set.

## 2. Result

Verifier: `research/verification/verify_p0_coupled_spacetime_two_cells_2026_12_01.py`. Output: `research/evidence/PF_P0_COUPLED_SPACETIME_TWO_CELLS_2026_12_01.json`.

| Ball radius | Vertices | Links | Two-cells | Accepted squares that are not tile rhombi | Faces per link (links at least 3 from the edge) | Cubes | Components | Euler char. | GF(2) rank of faces = cycle dimension |
|---|---|---|---|---|---|---|---|---|---|
| 8 | 246 | 435 | 190 | 0 | exactly 2 (194 of 194) | 0 | 1 | 1 | 190 |
| 14 | 756 | 1,435 | 680 | 0 | exactly 2 (936 of 936) | 0 | 1 | 1 | 680 |

So under R1 the two-complex is the planar Penrose rhombus complex: connected, no 3-cells, every interior link in exactly two faces, and the faces span the cycle space over GF(2). (A GF(2) rank test does not by itself prove the fundamental group is trivial; that follows from the patch being a convex ball of a planar tiling, a topological fact, not from the rank count.) In particular **no two-cell involves a direction that is not already in the tiling plane**. The directions u and v enter only through which labels are accepted.

This agrees with SU2-I11 (accepted-rhombus Wilson complexes collapse to graphs and the Euclidean partition function factorises face by face) and gives it an independent check on the direct builder. It also means R1 supplies no plaquette outside the tiling plane. That is a statement about the two-cell rule, not about the dynamics: the same vertices and links can carry other actions (section 4).

A further fact from the source's own windows: z2 is bounded (|z2| at most phi), so the 4D point set is extended only in (x, y). That is what CH states (two extended spatial directions, one compact, time compact). It means a 3+1 extended gauge theory is not what CH literally describes.

## 3. Inputs for the vacuum-gap theorem (VAC-GAP)

Under R1: faces have r = 4 links with coordinate orientation (the plaquette is U_j(m) U_k(m + e_j) U_j(m + e_k)^-1 U_k(m)^-1), so the Fourier-algebra norm of a face is A = 4. Each link lies in at most D = 2 faces. So s = 4 * 2 * b = 8b and the condition s <= 3a/32 reads **b/a <= 3/256** (a is the smallest electric weight). At b/a = 1/50000: s = 0.00016 a, R < 0.000161 a, gap rho > 0.49968 a.

The theorem therefore applies to this complex with the Wilson-face magnetic terms of R1 (a 2+1 Hamiltonian reading), uniformly in the size of the ball, at strong coupling. This is not a trivial dynamics: the electric terms couple neighbouring faces. R1 supplies no space-time plaquettes, so it does not by itself give a 3+1 Euclidean action.

VAC-GAP is not tied to R1. It applies to any finite set of Peter-Weyl magnetic terms V_J on these links through s = max_e sum_{J containing e} A(V_J) <= 3a/32, so terms for longer cycles or products of faces are covered once their Fourier-algebra norms and incidence are computed. The coefficients of such terms are undetermined by the source; the counts here are for R1 only. Which electric weights a_e the Fibonacci hopping induces is not defined by the source (hopping weights belong to the scalar Laplacian); with a_e proportional to the hopping, a is the smaller weight, a factor phi^2 below the larger.

## 4. What a nontrivial gauge dynamics on this graph needs

The source supplies points, links and a scalar Laplacian. It supplies no gauge action and no two-cell rule beyond what R1 gives. Anything further is a **completion**: a definition the source does not contain. A completion is not a deviation from CH. It becomes a deviation only if it changes the graph (fails F1) or fails F2 to F5.

- **Same graph, different action.** The rhombi span the cycle space (section 2), so every closed loop is a product of rhombus holonomies. For SU(2) that does not make the dynamics trivial: an action with terms for longer cycles, or products of faces, is a different action on the same vertices and links. This keeps F1 and changes nothing in the geometry.
- **Different two-cells.** Cells that are not Z^5 unit squares, for example from the geometry of the 4D point set. Careful: the set is bounded in (u, v) by the window, so it is not relatively dense in R^4, and an ordinary 4D Voronoi complex has unbounded cells at the slab boundary. Such a rule would have to be defined inside the slab. This is a correction to the earlier version of this paragraph, which listed a 4D Delone or Voronoi complex as if it were available.

Whether either choice gives gauge degrees of freedom that couple the plane to u and v in a way that bears on 3+1 physics is open. The extended directions are only (x, y).

## 5. What this record does not do

It does not show that CH is false or true. It does not produce a 3+1 gauge theory, a refinement, or a continuum limit. The finite balls (radius 8 and 14, one phason offset) are samples; the planarity argument (an accepted square has four tiling edges, and a unit parallelogram with only four corner vertices is one tile) is a short proof that the extra-square count must be zero, but the check here is finite.

## 6. Related record

The dissertation's stated pathway to physical extension (Paper 4 section 14.2), with what is and is not reproduced: `research/geometry/PF_P0_DISSERTATION_PATHWAY_2026_12_02.md`.
