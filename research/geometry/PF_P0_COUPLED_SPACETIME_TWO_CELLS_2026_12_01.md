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

So under R1 the two-complex is the planar Penrose rhombus complex: connected, simply connected as far as the rank test shows (the faces span the whole cycle space), no 3-cells, every interior link in exactly two faces. In particular **no two-cell involves a direction that is not already in the tiling plane**. The directions u and v enter only through which labels are accepted.

This agrees with SU2-I11 (accepted-rhombus Wilson complexes collapse to graphs and the Euclidean partition function factorises face by face) and gives it an independent check on the direct builder. It also means R1 is the null case for the question "does reading the graph as 4D change the gauge dynamics?": under R1 it does not.

A further fact from the source's own windows: z2 is bounded (|z2| at most phi), so the 4D point set is extended only in (x, y). That is what CH states (two extended spatial directions, one compact, time compact). It means a 3+1 extended gauge theory is not what CH literally describes.

## 3. Inputs for the vacuum-gap theorem (VAC-GAP)

Under R1: faces have r = 4 links with coordinate orientation (the plaquette is U_j(m) U_k(m + e_j) U_j(m + e_k)^-1 U_k(m)^-1), so the Fourier-algebra norm of a face is A = 4. Each link lies in at most D = 2 faces. So s = 4 * 2 * b = 8b and the condition s <= 3a/32 reads **b/a <= 3/256** (a is the smallest electric weight). At b/a = 1/50000: s = 0.00016 a, R < 0.000161 a, gap rho > 0.49968 a.

The theorem therefore applies to this complex as a spatial 2-complex (a 2+1 Hamiltonian reading), uniformly in the size of the ball, at strong coupling. It does not apply to a 3+1 reading, because R1 supplies no space-time plaquettes. Which electric weights a_e the Fibonacci hopping induces is not defined by the source (hopping weights belong to the scalar Laplacian); with a_e proportional to the hopping, a is the smaller weight, a factor phi^2 below the larger.

## 4. What would be needed for a 4D gauge dynamics (labelled options, none chosen)

R1 contains no plaquette that mixes the plane with u or v. A nontrivial 4D reading needs a two-cell rule that is not the Z^5 unit square: for example (a) cells of a 4D Delone or Voronoi complex of the point set, (b) longer cycles, (c) a rule imposed by a stated action. Each is a modelling choice outside the source, to be listed as a deviation against the consistency checks of `PF_P0_CONSTITUTIVE_FIDELITY_GATE_2026_12_01.md`. The P0-H3D set (ledger P0-H3D-DEV) is one such choice that fails several checks.

## 5. What this record does not do

It does not show that CH is false or true. It does not produce a 3+1 gauge theory, a refinement, or a continuum limit. The finite balls (radius 8 and 14, one phason offset) are samples; the planarity argument (an accepted square has four tiling edges, and a unit parallelogram with only four corner vertices is one tile) is a short proof that the extra-square count must be zero, but the check here is finite.
