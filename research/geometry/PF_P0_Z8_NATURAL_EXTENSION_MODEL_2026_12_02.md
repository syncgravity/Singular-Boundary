# P0-Z8: a candidate Z8 model as the extension of the Z5 case (derivation and what is open)

**2 December 2026. Written by Claude with the author's direction (the E8 over Z[phi] choice and the phason reading of u are the author's). AI-agent work only, no human review.** A candidate completion, derived from structure the repository can check. CH is unproven; this note proposes a model and says how it relates to CH. It does not prove the model is the right one.

## 1. Z5 as a structure, not as a picture

The coupled-Z5 construction is: the lattice A4 (sum-zero part of Z^5, with height slices as cosets), a C5 generator g acting as (omega, omega^2), a physical plane P (eigenvalue omega, z1), a perpendicular plane Q (eigenvalue omega^2, z2 = sum m_j omega^(2j)), related by the Galois map tau: omega -> omega^2, and a window W in Q. The phason space is the set of offsets in Q (the torus T^2).

## 2. The extension, in three steps

1. Replace Z[omega] by Z[omega]^2 (rank 2 over the same cyclotomic ring). The result is rank 8, and the even unimodular choice is E8. The icosian description is E8 over Z[phi] (checked in `PF_P0_Z8_E8_H4_POINT_SET_2026_12_02.md`).
2. Keep g. In the lattice there are elements a x b (a, b of order 10 in the binary icosahedral group) acting as (omega, omega^2) on the physical R^4 and as (omega^2, omega^4) on the perpendicular R^4 (checked, 9 of 9 pairs). So physical R^4 = P1 + P2 and perpendicular R^4 = Q1 + Q2 with Q1 the Galois partner of P1 and Q2 of P2.
3. **The Z5 case is an exact slice.** L = E8 intersect (P1 + Q1) is a rank-4 lattice of determinant 5 with 20 roots (A4), and L' = E8 intersect (P2 + Q2) is another. Hence E8 contains A4 + A4 with index 5 (det 25 = index squared). The Z5 cut-and-project, with physical plane P1 and perpendicular plane Q1, sits inside the E8 model; the second copy supplies P2.

So: **E8 = two copies of the Z5 structure with a Z5 glue** (the glue group is A4*/A4 = Z5, the same group that labels the height slices of Z^5; I have not checked that the five glue cosets correspond to the heights 1 to 4 used in the coupled graph).

## 3. Roles of the coordinates

| Object | Z5 (CH) | Z8 candidate |
|---|---|---|
| (x, y) = z1 | physical plane | P1, physical |
| z2 = (u, v) | perpendicular plane, bounded | split: physical P2 (u, ict), extended; and its Galois partner Q2, bounded |
| Hidden / window plane (Lambda_eff, failure bands, T^2) | the z2 plane | Q1 (the Z5 slice reproduces it unchanged) and Q2 |
| Phason space | T^2 | T^4 (offsets in Q1 + Q2); the Z5 T^2 is the Q1 factor |

This is the author's reading made precise: u is not a compact chain fixed in the physical space; each extended coordinate has a bounded Galois partner, and the partner carries the configuration (phason) freedom. **Im z2 = ict as time holds in P2. Re z2 = u is extended in P2, and its bounded partner is a phason coordinate in Q2.** The old compactness of u becomes the boundedness of the Q2 window, not a property of physical space. Whether this reading is faithful to CH is the author's call; it keeps what Paper 3 uses (the Galois pairing z1 <-> z2 under tau) and moves the extended time into the physical R^4.

## 4. The simplest completion of the gauge side (not yet computed on a set)

Take the sublattice A4 + A4 (the product of two Z5 structures) with a product window W1 x W2:

- **Points:** pairs (m, m') with m accepted in factor 1 and m' in factor 2 (a product of two Penrose vertex sets, plus the four non-zero glue cosets in the full E8).
- **Links:** the Z5 links in each factor (+-e_j in each), so degree is at most 7 + 7 = 14 for the product, not 51 to 120 as with all E8 roots.
- **Two-cells (rule R1 on the product):** unit squares of Z^5 x Z^5 with all four corners accepted. Within a factor these are the Penrose rhombi (checked in P0-2CELL). **Mixed squares** (one link in each factor) are new: with a product window a mixed square is accepted exactly when its two links are, so they are plaquettes in the planes spanned by (x, y) and (u, ict) directions. These are space-time plaquettes, which R1 on the Z5 graph alone lacked.
- **Faces per link.** For a link in factor 1: 2 rhombi plus one mixed square per link of factor 2 at the partner vertex. Deep Z5 vertices have degree 3 to 7 (radius-14 ball: 240 of degree 3, 45 of 4, 141 of 5, 15 of 6, 25 of 7, mean 4.0), so D lies between 5 and 9. With face norm A = 4 (coordinate squares), VAC-GAP gives b/a <= 3/(128 D), which is between 1/384 (D = 9) and 3/640 (D = 5). **This is a formula consequence under the product assumption, not a computation on a built 4D set.**

## 5. What this does not establish

- The E8 point set with the Voronoi-cell window (P0-Z8) is not the product set. They differ in the window and in the glue; which is the right 4D model, or whether the product set is a sub-case, is open.
- The Paper 3 observations (0.833 at s = -1/2, degree deficit, R = B x O x V x D) are unchanged on the Z5 slice only if the Laplacian and hopping are those of the Z5 graph; on the 4D set they are untested.
- No continuum limit, no refinement, no reflection positivity. SC-1 (b/a grows under refinement) is untouched by the geometry.
- The coordinate-role table is an interpretation of the algebra, not a theorem.

## 6. Proposed checks (next, in order)

1. Build the product set (two Z5 vertex sets from the repository builder) and compute the mixed-square counts and D exactly, with the full R1 face list, GF(2) cycle-space rank and the Euler characteristic of the 4D 2-complex.
2. Compare the Voronoi-window E8 set with the product set (windows, point densities, how the glue cosets act).
3. Compute the VAC-GAP inputs for both rules, and the spectral zeta ratio of the scalar Laplacian on the 4D graph, against 0.833 on the Z5 slice (F2, F3).

## 7. Update, 3 December: the product set built and compared (scripts 07 to 09)

**Product of two Z5 patches (repository builder), R1 two-cells (pure and mixed squares).** Exact counts, radius 4, one phason offset: 3,136 vertices, 10,640 links, 4,480 pure and 9,025 mixed faces, 7,600 cubes, 1,600 four-cells; Euler characteristic 1 (full complex), connected, and the GF(2) rank of the faces equals the cycle-space dimension (7,505). Same result at radius 3 and with two different phason offsets. At radius 8 (60,516 vertices) the counts and faces per link are computed; the rank is not. **Faces per link: at most 9, attained** (pure 2 plus up to 7 mixed, the largest Z5 vertex degree being 7). With A = 4, VAC-GAP gives s = 36 b, so **b/a <= 3/1152 = 1/384** for R1 on the product. This is the Wilson-face rule on the product patch, strong coupling only, no refinement.

**E8 against the product.** E8 lies in the product lattice A4* + A4* with index 5 (det 1 against 1/25); its glue classes are correlated, k' = +-2k (the class norms k(5-k)/5 force it). Counting the Voronoi-window model set (ball of radius 3.2, 1,681 points) by class: the four correlated nonzero classes have 325 points each (density 0.628 per unit 4-volume) and the class-0 component 381 (0.736, 23% of the points). The Penrose product restricted to the same four classes has density 0.467 each (heights 1, 4 have density 0.165 and 2, 3 have 0.45 in the repository's units, ratio about phi^2; in E8 units multiply by 6.25), no class 0 (Penrose heights are 1 to 4).

So the Voronoi-window E8 set and the Penrose product agree in form on the correlated classes (equal density across the four) and differ in amplitude (factor 1.34) and in the class-0 component, which has no Penrose counterpart. **The E8 Voronoi-window set is not a sub-product of Penrose sets, and the product graph (single-factor links) is not closed on the correlated subset**, since a single-factor link changes only one class. They are different models: the product is built from the source's own Z5 sets and links; the E8 set is the Elser-Sloane-type native 4D set. Which carries the intended physics is open.

## 8. Scalar-Laplacian ratio on the product graph (script 10)

Product Laplacian L x 1 + 1 x L on two copies of the coupled-Z5 graph (author's builder, unmodified, N_grid 7 and 10, factor sizes 1,550 and 3,042; the product has 2.4 million and 9.3 million vertices), comparator = product of the two finite triangular comparators, ratio as the author defines it (m2 = 1e-4). Result:

| N_grid | s | factor ratio | product ratio | D_eff factor -> product | H_eff factor -> product |
|---|---|---|---|---|---|
| 7 | -1/2 | 0.8338 | 0.8447 | 0.8053 -> 0.8111 | 1.0354 -> 1.0414 |
| 10 | -1/2 | 0.8304 | 0.8421 | 0.8001 -> 0.8067 | 1.0378 -> 1.0439 |
| 7, 10 | -1 | 0.7370, 0.7339 | identical | | |

The s = -1 value is a trace and is unchanged by taking a product (not a test). At s = -1/2 the product gives a suppression of about 15.5 to 15.8% against 16.7% on the factor: **weaker, not stronger**, and outside the 0.8332 +- 0.0018 band. The Paper 4 ladder (R(-1/2) about 0.92, 0.833, 0.727 for one, two and three dimensions) goes the other way, but it concerns different, non-product constructions, so this is not a contradiction of the paper; it means the 0.833 figure is a property of the single coupled-Z5 graph and does not carry over to a Cartesian product with the same weights. What the 4D graph's Laplacian should be (product weights, glue-class weights, or the E8 root weights) is a choice not supplied by the source. Paper 3's "3+1 product value" (11.9%, not reproduced here) is not compared; what it is a product of has not been checked.

## 9. The class-weight (alpha) test on the E8 root graph (script 11)

The Z5 links +-e_j are not E8 vectors (they change the glue class). Inside E8 the class-preserving links are the 40 roots of A4+A4 and the class-changing links are the other 200 roots. Weight 1 on the first and alpha on the second, Laplacian on the induced subgraph of the Voronoi-window set (N = 1,681 at |p| <= 3.2 and 6,121 at |p| <= 4.0):

- The graph is not sparse: mean degree 47.5 and 45.8, with 83% of links class-changing. Making alpha small reduces the weight, not the degree.
- With comparators defined as D4 (degree 24) and Z^4 (degree 8) patches of the same size at uniform hopping equal to the mean weight (an assumption, the source has no 4D comparator), R(-1/2) is 1.50 to 1.62 against D4 and 2.58 to 2.79 against Z^4 at every alpha. Ratios above 1 come from the degree mismatch (46 against 24 or 8), so **R(-1/2) here measures the comparator, not quasicrystalline suppression**.
- The comparator-free ratio (weighted against uniform weights on the same graph) moves from 1.0000 at alpha = 1 to 0.989 at alpha = 0.05. The class weights do not act like the Fibonacci modulation (tA/tB = phi^2, which gives H_eff of 1.04 to 1.10 on the Z5 graph).
- The 0.727 in the conformal-boundary paper (section 15.6) is the 3D icosahedral (Z^6) value; no 4D value exists in the source, so there is nothing here to land on.

Conclusion: the alpha family does not discriminate between models. A meaningful 4D test needs (i) a rule for the quasicrystalline hopping modulation on the 4D graph (the analogue of tA/tB assigned by grid family) and (ii) a comparator that is the periodic counterpart of the same link rule. Neither is fixed by the source; they are the two choices the author has to make. Paper 3's 11.9% (section 8.3) was a different product: Penrose (N about 19,000) times the 1D u-QC chain (N_u about 476), with eigenvalue sums over sampled pairs, so it is not comparable to the 2D x 2D product of section 8.

## 10. Sturmian hopping on the E8 graph (scripts 12 and 13)

Level rule (the Z5 code uses the integer index along the link's own axis). Every class-changing root projects to a unit step +-w_j in exactly one A4* factor, so the Z5 level is defined on the 200 glue roots through the canonical lift (sum of the five integers in 0..4); the 40 class-preserving roots are two-axis steps e_a - e_b (here: mean of the two unit-step weights). The "C5 integer height" is not a defined integer, since C5 fixes planes and not an axis; the A4* lift is its Z5-code analogue. Links where the lift wraps (sum 4 to 5) have no Z5 counterpart (the tiling has no vertex there); they are included.

Result, H_eff = zeta_fib/zeta_uni at s = -1/2, no comparator:

| patch | all roots | glue only | intra only |
|---|---|---|---|
| r = 3.2 (N 1,681), vs (tA+tB)/2 | 1.012 | 1.014 | 0.998 |
| r = 3.2, vs mean link weight | 0.9992 | 0.9997 | 0.9999 |
| r = 4.0 (N 6,121), vs (tA+tB)/2 | 1.034 | 1.029 | 1.005 |
| r = 4.0, vs mean link weight | 0.9979 | 0.9985 | 0.9998 |

The Z5 control (script 13) shows the reference matters: with the uniform graph at (tA+tB)/2, as in the source, H_eff is 1.033, 1.038, 1.043 (N_grid 8, 10, 12); with the uniform graph at the actual mean link weight it is 0.988 at every size. The 1.04 on Z5 is largely a reference-weight effect (tA is 60% of links, so the mean weight exceeds (tA+tB)/2). By the mean-link measure Fibonacci modulation lowers the ratio by 1.2% on Z5 and by 0.02 to 0.2% on the E8 graph, about ten times less. Modulating only the 40 intra links dilutes it further. So the E8 root graph with this level rule does not reproduce the Z5 modulation effect, and the pass criterion "1.04 to 1.10" is not meaningful on the (tA+tB)/2 reference. The graph is dense (degree 46 to 48): a unit-step modulation on 83% of links averages out. The reading is limited to this rule; the source does not fix a level rule, and the wrap links, the intra-root rule and the lift range are my choices.

## 11. Route 1: SU(2) Wilson action on the product complex (script 14)

Statement of what is established: a 4D SU(2) lattice gauge theory is defined on the Z^5 x Z^5 product complex (explicit 2-skeleton; radius 3: 1,296 vertices, 3,960 links, 4,465 plaquettes; radius 4: 3,136, 10,640, 13,505 = 4,480 pure + 9,025 mixed), with the Fibonacci modulation entering only as an explicit plaquette coupling. Continuum existence, rotational and translational restoration, Osterwalder-Schrader positivity and the refinement problem SC-1 remain open. Nothing below is a mass-gap result.

Setup. Action beta_p sum (1 - 1/2 Tr U_p), heatbath on unit quaternions (sampler checked against I2/I1; 12 link colours). Couplings: uniform beta, or beta_p proportional to the mean Sturmian weight (tA = 1, tB = phi^-2, level = the Z5 index of the link) of the plaquette's four links, normalised to mean 1 over the modulated set (all pure, all mixed, or both), so each variant has the same mean coupling in the set it modulates. beta = 0.5, 1.0, 1.5, 2.0; 600 sweeps; 120 disc clusters of n = 1 to 5 plaquettes for Wilson loops.

Findings.
- Code check: uniform beta = 0.5 gives <P> = 0.124 (strong coupling beta/4 = 0.125) and the two-plaquette loop 0.0155 against (beta/4)^2 = 0.0156, on both patches.
- Uniform beta: pure and mixed squares agree within 0.1% at radius 3 and 4.
- Modulation response is local. The change in <P> against uniform matches an independent-plaquette prediction (mean of I2/I1 at beta_p over I2/I1 at beta) within 0.5 to 1% at beta <= 1.5, for example fib_all, pure squares, beta = 1.0: 0.918 against 0.917. Deviations that look collective appear only at beta = 2.0 and are 1 to 3% (fib_mixed on mixed squares: 0.952 against 0.968 at radius 3; 0.965 against 0.974 at radius 4); the statistical errors are about 0.002 on <P> and W.
- "fib_all" normalised over the whole set separates pure from mixed squares because their mean link weights differ (0.537 against 0.607 at radius 3; 0.691 against 0.707 at radius 4), a patch-size effect that is not quasicrystalline order. fib_pure and fib_mixed isolate where the modulation sits.
- Wilson loops: at beta = 2.0 the uniform ratios W(n+1)/W(n) are 0.53, 0.56, 0.59, 0.58 (radius 3) and 0.54, 0.58, 0.61, 0.64 (radius 4). These are not constant, the clusters' minimal areas can be below n, and the volume is small, so no string tension is extracted. At beta <= 1.5 the n >= 3 loops are within noise.

Conclusion: at these sizes the Fibonacci coupling changes the observables only through the local response of each plaquette; the data do not show a collective spectral effect. Tests that could: the Hamiltonian (Kogut-Susskind) spectrum rather than Euclidean averages, correlators of plaquette operators at distance, larger radius with the GF(2) rank check, and the refinement question (SC-1).

## 12. Radius-8 topology check and the Kogut-Susskind Hamiltonian on small clusters (scripts 15, 16)

Topology. Each Z5 factor is connected with H_1(F2) = 0 at radius 3, 4, 5, 6 and 8 (radius 8: 246 vertices, 435 links, 190 rhombi, GF(2) rank 190 = cycle-space dimension 190). By the Kunneth formula over F2 the product (radius 8: 60,516 vertices) has H_1 = 0, which is the statement the radius-3 and radius-4 rank computations recorded. The product's mixed squares do not change H_1, which depends only on the 2-skeleton. This is a statement about the patch at each radius; it says nothing about how the patches are related by inflation.

Hamiltonian code. H = (g^2/2) sum_l C_l + (1/g^2) sum_p w_p (2 - Re Tr U_p), Peter-Weyl truncation j in {0, 1/2} (five states per link), link operators by exact quadrature over the 120 binary-icosahedral elements, Gauss-law penalty. Checks: the plaquette operator commutes with every Gauss generator (2e-16); the two lowest levels have zero Gauss violation; the single-plaquette gap approaches the strong-coupling value 1.5 g^2 (12.0026 against 12 at g^2 = 8).

Result. Only one cluster finished (two plaquettes of the radius-3 product complex sharing a link, one mixed and one pure; 7 links, 525 s, about 6 GB; the next cluster was killed for memory). Its gap E_1 - E_0 under the Sturmian couplings against uniform: g^2 = 4: 6.0208 uniform and 6.0235 to 6.029 modulated (0.05 to 0.14%); g^2 = 2: 3.1596 uniform and 3.179 to 3.220 (0.6 to 1.9%); g^2 = 1: 2.395 uniform and 2.468 to 2.647 (3 to 10%). The shifts grow as g^2 falls, as a first-order effect of the weighted magnetic term should. A two-plaquette cluster says nothing about a collective gap. The cost is 5^L, so about 8 links is the limit; larger patches need a gauge-invariant spin-network basis, or a different method.

Reading of the idea that an unfolding order is missing: the static Sturmian weights tested here (scripts 12 and 14, this section) act on single plaquettes, as the Monte Carlo local-response check showed. A scale-to-scale test would compare patches related by the Penrose inflation (radius ratio phi^2 = 2.618) rather than patches of arbitrary radius; radius 3 and 8 are close to that ratio (3 x 2.618 = 7.85) but not equal, so no inflation statement is made.

## 13. Arrangement test (script 17): design and pilot

Question: at the same distribution of couplings, does the Sturmian arrangement matter? Controls: linkshuf (link-weight multiset permuted, plaquette couplings built the same way, so the short-range correlation from shared links stays) and sorted (positive control: the fib multiset ordered by distance from the centre). A plaquette-level shuffle was tried first and discarded: it also removes the link-sharing correlation that any link-derived coupling has, and gave a 30% difference at d = 1 that is not evidence of order.

Pilot (radius 4, beta 2.0, 5,000 source plaquettes, 2,000 sweeps; jackknife errors). Connected plaquette correlator C(d), fib against linkshuf: z = -35.6, -15.8, -3.0, +1.4, -0.6 for d = 1 to 5; sorted against linkshuf: -30.3, -17.3, -3.7, +0.1, -1.3. Mean plaquette: uniform 0.4848, fib 0.4703, sorted 0.4689, linkshuf 0.4757. So the Fibonacci arrangement changes the nearest-neighbour correlators by about 34% to 43% relative to random link weights, as a smooth arrangement does; this is expected from neighbouring couplings being correlated, and is not on its own evidence of long-range order. At d = 3 the difference is -53% with a 3-sigma sensitivity of 53%, and d >= 4 is noise: inconclusive. A radius-8 run with 20,000 sources and 3,000 sweeps is designed to reach about 30% sensitivity at d >= 3 (the largest radius where the Penrose inflation ratio is close: 3 x 2.618 = 7.85).

Pre-registered rule: long-range effect if fib differs from linkshuf by |z| >= 3 at two distances d >= 3 with one sign (or |z| >= 5 at one) and the positive control is detected at d >= 3; no long-range effect only if no d >= 3 reaches |z| >= 3, the positive control is detected and the 3-sigma sensitivity is 30% or better; otherwise inconclusive. Timing and memory measured here: radius 8 is 282,705 plaquettes and about 1.2 s per sweep per process with three processes; 30,000 sources at distance 5 needs about 4 GB in the parent alone, so ARR_DMAX=4 and 20,000 sources are the recommended settings.

## 14. Weak coupling: exact free-photon correlator, isotropy and arrangement (script 18), and a flaw in the section 13 rule

Monte Carlo pilot at beta = 3.0 (radius 4, 5,000 sources, 2,000 sweeps): fib against linkshuf gives z = +36, +19, +6.2, +1.2, -0.5 for d = 1 to 5, relative differences +0.40, +1.09, +1.75; at beta = 2.0 the sign was negative (-0.34, -0.43, -0.53). The sign change with beta and the growth of the relative difference with d show compounding of a nearest-neighbour correlation of couplings along a path, so the section 13 criterion (a difference at d >= 3 means order beyond neighbours) is not reliable. The correlation length is below one plaquette step in both pilots (C(d+1)/C(d) about 0.1).

Gaussian limit (exact, no noise). S = 1/2 sum_p c_p (B a)_p^2, correlator <F F^T> = B (B^T W B)^+ B^T by conjugate gradient. For two pure plaquettes in the same plane the free-Maxwell form is c_p c_q G_pq / (Area_p Area_q) R^4 = a (1 - 2 cos^2 theta), with cos theta the component of the separation in the plaquette plane over R (derivation in the script docstring; the physical R^4 embedding is z1 of factor A and z1 of factor B with equal scale, an assumption). Fit per R-bin: b/a (continuum value -2).
- Rotational shape: at R = 2.0 to 2.5, b/a = -1.66 (radius 4), -1.93 (radius 6), -1.99 (radius 8). At R = 3 to 4: -1.47, -1.69, -1.80. At R = 4 to 5: -1.39, -1.56, -1.69. The values approach -2 as the patch grows at fixed R, and fall away from -2 at larger R in each patch (free boundary), so the deviation at large R is at least partly a boundary effect; this is not separated from discretisation error here.
- Scatter: rms residual about the fitted shape is 0.3 to 0.5 of the amplitude (lattice-scale irregularity of the plaquette shapes); the radial amplitude a(R) of G R^4 drifts as R^(+0.1 to +0.2) rather than R^0 (boundary again).
- Arrangement: at radius 8 the shape is the same for uniform, fib and linkshuf (b/a differs by 0.02 or less). The amplitude of fib is 2 to 4% below the linkshuf seeds (0.1236 against 0.1271 and 0.1260 at R = 3 to 4; 0.1307 against 0.1362 and 0.1347 at R = 4 to 5), while the two shuffle seeds differ by 1% or less at radius 8 (up to 4% at radius 6, where fib is 4 to 8% below); a small effective-coupling difference, not a shape difference.
Reading: in the Gaussian limit the product complex reproduces the isotropic free-photon shape in the z1-plane against the z2-plane embedding to within 0.5% at R about 2 on the largest patch, and the Fibonacci arrangement leaves the shape unchanged. This is the abelian, weak-coupling regime only; it says nothing about the non-abelian dynamics, confinement or a mass gap, and a continuum limit would need a sequence of finer patches with beta tuned to keep a physical scale fixed (SC-1).

## 15. Free-photon test at radius 8 with 3,000 sources per class (author's run of script 18)

Run locally by the author (3,000 source plaquettes per class, 230,443 to 17,010,320 source-target pairs per R-bin, about 6 hours on an M1 laptop). It reproduces the 60-source run to three digits (for example, uniform, pure-A: b/a = -1.877, -1.988, -1.834, -1.799, -1.692, -1.576 against -1.867, -1.993, -1.830, -1.799, -1.692, -1.583), so the earlier numbers are not a sampling accident. Evidence: PF_P0_Z8_FREE_PHOTON_ISOTROPY_r8.0_3000src_2026_12_04.json, with the analysis below computed from it.

- Plane symmetry: the pure-A (z1 plane) and pure-B (z2 plane) classes agree to 0.0035 in b/a over all bins and couplings, as the product structure requires; this is not an independent check of rotation invariance.
- Shape: b/a = -1.99 at R = 2.27 (continuum -2), -1.80 at R = 3.55, -1.69 at R = 4.54, -1.58 at R = 5.81. Uniform and random-link-weight couplings give the same shape (difference under 0.002). Fib is 0.007 to 0.019 less negative than random link weights (the largest at R = 2.8, 0.019), a shift of under 1% and smaller at larger R.
- Amplitude, fib over the mean of the two random-link-weight seeds (shuffle seeds agree to 0.07 to 0.19%): R = 1.77: 0.9988; 2.27: 0.9805; 2.77: 0.9669; 3.55: 0.9587; 4.54: 0.9477; 5.81: 0.9355 (pure-B: 0.9899, 0.9804, 0.9655, 0.9579, 0.9474, 0.9360). Random link weights against uniform is a constant +1.8 to +2.2% over the same bins. The fib deficit therefore grows steadily with R, as R^(-0.05) (pure-A -0.053, pure-B -0.047), and had not saturated at R = 5.8.
- Reading: this is a clean, deterministic arrangement effect in the Gaussian limit, distinct from the constant 2% effect of random link weights. Two readings remain open and the data here do not separate them: (a) a scale-dependent effective coupling or slightly different falloff exponent produced by the Sturmian long-range correlations of the couplings; (b) a transient approach to a constant homogenised coupling that has not saturated yet, plus boundary contamination (R up to 5.8 on a patch of radius 8, common to both couplings, so only partly cancelled in the ratio). The test that separates them is a larger patch: under (b) the ratio flattens at a constant; under (a) it keeps falling as a power of R.
- Radius 12 (1.64 million plaquettes, 1.16 million links) takes about 8.5 s per solve and about 2 GB here; `ARR_ONLYA=1 python3 research/verification/p0_z8/18_free_photon_isotropy.py 12.0 300` is about 3 hours and prints the fib/linkshuf ratio table.
Scope: abelian, weak-coupling, free boundaries; nothing here concerns non-abelian dynamics, confinement or a gap.

## 16. Correction: the fib-versus-random comparison is confounded by position (scripts 17 and 18)

Checking the source selection before a radius-12 run (suggested: keep the seeds, extend the bins to R about 9.5 to 10) showed two problems, both mine.
1. The default sources are not central: they are the 30% of plaquettes nearest the centroid by 4D distance, which reaches 6.58 of an extent 7.85 at radius 8 and 10.23 of 11.91 at radius 12. The buffer to the free boundary assumed in the earlier reading never existed, so the drift of b/a with R (-1.99 at R 2.3, -1.58 at R 5.8) is at least partly boundary. A clean-buffer option now exists (`ARR_SRCMAX=S`: sources within S of the centre in each plane, R limited to extent - S - 1.5). At radius 8, S = 2.5, uniform couplings give b/a = -1.90, -2.07, -1.95 at R = 1.8, 2.3, 2.8 (free Maxwell -2), with no drift.
2. The Sturmian level is an absolute integer coordinate, so the fib coupling field is not homogeneous: the mean pure-A coupling is 0.51 within 1.5 of the centre, 1.13 at 3 to 4.5 and 0.91 at 6 to 7.5, while random link weights are flat (0.995 to 1.002). The fib/random amplitude ratio is 0.94 to 1.0 with the default sources but 0.73 to 0.79 with central sources, and it does not change when the local mean is matched (dividing by the 3-cell mean: 0.75 to 0.78; permuting within cells: 0.76 to 0.79). So the "deficit that grows with R" in section 15 comes from sampling different regions of an inhomogeneous coupling field and is not evidence of a scale-dependent arrangement effect; near the origin, where all five axes sit at level near 0, the pattern is coherent and the comparison is not a test of order. The Monte Carlo pilots (section 13 and 14) share this confound: their "sorted" positive control puts the lowest couplings at the centre, as fib does, which is why the two behave alike.

What stands: the isotropy shape for uniform and for random link weights (plane agreement 0.0035, approach to -2 with patch size, clean-source values near -2 at R below 3). What does not stand: any reading of fib against random link weights as an arrangement effect, in script 17 or 18, and the R^-0.05 statement. A valid comparison needs sources in a region where the Sturmian statistics are stationary and a null that matches the local coupling field; neither is built. The radius-12 run as designed (300 sources, four couplings) would repeat the confound and is not recommended.

## 17. Stationary sources and a locally matched null (script 18 options ARR_AXPHASE, ARR_LOCAL, ARR_SRCMAX)

Construction. (i) Axis-dependent Sturmian phase: level_j -> level_j + n_j with n = (0, 3, 11, 17, 29). This is a deviation from the source (one sequence for all axes); it removes the coherent core at the origin where all five axes sit at level near 0 and makes the pure-A mean coupling flat to about 10% (1.15, 1.04, 1.03, 0.96, 0.97 in z1-offset bins of 1.5; the other phase set tried, (0, 7, 19, 31, 47), gave 0.66 at the centre). A uniform shift of all levels would not do this. (ii) Sources within 2.5 of the centre in each plane (520 candidates), R limited to 3.85 (at least 1.5 from the free edge). (iii) Null: link weights permuted within 3 x 3 x 3 x 3 cells of the link tail, and fib and null both divided by the mean coupling in their cell, so the position profile and the weight distribution match cell by cell.

Result (radius 8, pure-A, 520 sources, two null seeds; the null and fib use the same sources, so the comparison is paired). fib over null amplitude: 0.989 (R 1.77), 0.978 (2.27), 0.983 (2.76); the seed-to-seed difference of the null amplitude is 1.1%, 0.5% and 0.2%. Shape b/a (continuum -2): uniform -1.898, -2.07, -1.94 (the null is the same to 0.005); fib is less negative than the null by 0.018, 0.018 and 0.027 (about 1% to 1.4%). The 120-source run with the same settings gave ratios 1.009, 0.999, 1.002 and shape differences 0.022, 0.022, 0.030. So the confound of section 16 is removed: the ratio goes from 0.73 to 0.79 to 0.98 to 1.0, and what remains is a 1% to 2% amplitude and about 1% shape difference between a Sturmian arrangement and a random arrangement of the same local couplings, not growing over R = 1.8 to 2.8.

Limits. Only three R bins out to 2.8 were usable at this buffer, and the cell size (3) was not varied, so the scale over which arrangement matters is not measured. The axis phases are my choice, not the source's rule. Only the Gaussian limit was tested, and only pure-A plaquettes. By the criterion set before running (ratio 1.00 within noise: no reason to run radius 12), the result is a 1% to 2% effect at the level of the noise estimates, so radius 12 is not justified by this evidence; a smaller cell size would be the next informative variable.

## 18. Kogut-Susskind spectrum in the gauge-invariant basis (script 20)

Script 20 solves Gauss's law exactly: the j = 1/2 links form an even subgraph (a GF(2) cycle), the ends at each vertex are coupled to singlets, and Tr U_p toggles the four links of p, so a matrix element needs only the four plaquette vertices. Memory scales with the gauge-invariant dimension D, not 5^L. Validation: it reproduces script 16 to 1e-14 on one plaquette (D=2) and on two plaquettes sharing a link (L=7, D=4, 5^L=78125). Clusters of 6 plaquettes (L=18-19) have D=92-177; of 10 plaquettes (L=28-31) D=2816-7618; building and diagonalising a cluster took under 10 s and under 100 MB. Spectra (j <= 1/2 truncation, six clusters each, g^2 = 1, 2, 4; uniform, fib_all, fib_pure, fib_mixed, two within-cluster weight permutations as null) are in the n6 and n10 evidence files. At g^2 = 2 the gaps are 3.08 to 3.24 for all variants (strong-coupling value 1.5 g^2 = 3), and the fib-minus-null differences are of the size of the spread between the two null permutations. No arrangement signal is resolved at this size and truncation; the clusters are chains of plaquettes whose cycle space is spanned by the chosen plaquettes, and j <= 1/2 cannot show a gap at weak coupling.

## 19. Phased cell-size scan (run locally, 5 Dec; script 19)

Radius 8, pure-A, 520 sources, clean buffer, axis phases 0,3,11,17,29, null = weights permuted within cells and cell-mean normalised, two null seeds. Cell 3.0 reproduces section 17 exactly (0.9889, 0.9783, 0.9833). fib over null at R = 1.77, 2.27, 2.76, 3.46: cell 2.0: 1.017, 1.015, 1.010, 0.9985; cell 3.0: 0.989, 0.978, 0.983, 0.967; cell 4.0: 1.024, 1.011, 1.006, 0.988. Null seed spreads 0.1% to 1.1%.

Reading. The sign of the 1 to 2% amplitude difference depends on the cell size used to define the null (below 1 for cell 3, above 1 for cells 2 and 4), and the scatter across cell sizes (about 4%) exceeds the seed spread. So the section 17 deficit is a property of the null definition, not an arrangement effect, and the amplitude ratio is 1.00 within about 2.5%. Two features are consistent across all three cells: the shape b/a of fib is less negative than the null by 0.014 to 0.032 (about 1%; null seed spread 0.003 in b/a), and the ratio falls with R by 2 to 4% between R = 1.8 and 3.5. Whether the downward trend is arrangement, a residual position profile or a finite-patch effect is not resolved; only R up to 3.85 is reachable at radius 8, and a radius 12 run would test it directly (R up to about 8) at a cost of several hours locally.

## 20. Kogut-Susskind coupling scan, 10-plaquette clusters (script 20, 5 Dec)

Six clusters of 10 plaquettes (L = 28-31 links), 1/g^2 = 0.2, 0.4, 0.8, 1.2, 1.6, 2.0, 2.5, j <= 1/2. GF(2) check on each cluster: b1 = 0 for five, b1 = 1 for one (the cluster [3623, ...]; a cycle of the cluster not generated by its plaquettes). Uniform gap: 7.51, 3.84, 2.42, 2.36, 2.58, 2.89, 3.32 (minimum near 1/g^2 = 1.2; the rise at weak coupling is a j <= 1/2 truncation effect, not physics). fib_all minus shuffled null (mean over clusters, sd across clusters; null-seed half spread): +0.001 (0.001; 0.001), +0.004 (0.006; 0.009), +0.027 (0.037; 0.033), +0.039 (0.062; 0.037), +0.023 (0.090; 0.068), 0.000 (0.130; 0.106), +0.011 (0.185; 0.159). So fib_all is indistinguishable from its null across the range. fib_pure and fib_mixed are compared here with the fib_all shuffle, which is not a matched null (a pure-only or mixed-only shuffle is needed); the +0.24 at 1/g^2 = 2.5 for fib_pure is therefore not an arrangement result. A radius 1.2-1.6 induced ball is out of reach for this method: the graph-distance-2 ball of the radius-3 complex has 86 links and 35 independent cycles (2^35 sectors); the clusters used here are plaquette-grown, 28-31 links, 10 cycles. The physical dimension is the sum over cycles of the product of vertex singlet counts, not 2^b1 (D = 2816 to 7618 against 2^10 = 1024).

## 21. Kogut-Susskind with j <= 1 (script 21, 5 Dec)

Script 21 extends script 20 to j in {0, 1/2, 1} on every link (14 states per link, Peter-Weyl basis on the binary icosahedral group). Validation against a brute-force full-space calculation with Gauss's law as a penalty (matrix-free): single plaquette at j <= 1/2 and j <= 1 (D = 2 and 3), and a plaquette with a chord at j <= 1/2 and j <= 1 (D = 4 and 11; spectator links carry spin 1), all to 1e-13; the j <= 1/2 limit equals script 20 on a two-plaquette cluster to 2e-15. Gauge-invariant dimension of 6-plaquette clusters (L = 18-19): 92-177 at j <= 1/2 and 8,276-16,818 at j <= 1; of 8-plaquette clusters (L = 23-24): 496-1,199 and 268,796-1,433,620, so six plaquettes is the practical size.

Partial result (two 6-plaquette clusters finished; the third did not complete in 19 minutes, probably the dense singlet-basis eigendecomposition at a high-degree vertex, not investigated). Uniform gap by 1/g^2 = 0.4, 0.8, 1.2, 1.6, 2.0, 2.5, cluster 1 / cluster 2: j <= 1/2: 3.84/3.84, 2.42/2.42, 2.45/2.42, 2.82/2.71, 3.29/3.08, 3.93/3.60; j <= 1: 3.78/3.78, 2.14/2.23, 1.99/2.15, 2.08/2.22, 2.22/2.35, 2.42/2.56. The weak-coupling rise of the j <= 1/2 gap is largely a truncation effect (at 1/g^2 = 2.5 the gap falls from about 3.8 to about 2.5 on adding j = 1) and the j <= 1 gap is not converged either. fib_all minus shuffled null at j <= 1: +0.00, +0.01/-0.01, +0.04/+0.02, +0.08/+0.06, +0.09/+0.10, +0.09/+0.13, against null-seed half spreads of 0.002-0.08; at the weakest couplings it is about one to two null spreads in one cluster. Two clusters cannot establish a difference, and no convergence in j has been shown.
