# P0-Z8: E8 over Z[phi] (H4) point set, reproduction scripts (2 Dec 2026)

AI-agent work (Claude), no human review. Run in this order in one empty working directory
(scripts exchange .npy files through the current directory). Needs numpy, scipy, sympy.

1. `01_h4_coxeter_and_c5.py`: H4 Coxeter element exponents; order-5 elements and their eigen-angles.
2. `02_icosian_e8_lattice.py`: icosian ring (Z[phi]-span of the 120 binary icosahedral elements), integer basis, and the weight xi = (u+v phi)/k that makes Tr(xi N(q)) an even unimodular form with minimum 2. Writes `icosian_basis.npy`, `xi.npy`.
3. `03_model_set_voronoi_window.py`: E8 roots (240) and norm-4 vectors (2160); model set with window = projection of the E8 Voronoi cell (LP membership test); writes `cand.npy`, `mask.npy`, `roots8.npy` (about 3 minutes).
4. `04_links_delaunay.py`: root links, degrees, link lengths, Delaunay cells in physical R^4.
5. `05_c5_lattice_symmetry.py`: elements a x b (a, b in 2I of order 10) act as (omega, omega^2) on physical R^4 and preserve the lattice.

Results: `research/evidence/PF_P0_Z8_E8_H4_2026_12_02.json`. Note: the "even" line printed by script 3 is a floating-point artifact (x mod 2 near 2); the 240 and 2,160 counts are the check.

6. `06_z5_slice_a4_a4.py` (needs `05_c5_lattice_symmetry.py` in the same directory): the sublattices L = E8 intersect (P1 + Q1) and L' = E8 intersect (P2 + Q2), where P are the physical eigen-planes of the C5 element and Q their Galois partners. Both are rank 4, determinant 5, with 20 roots (A4), so E8 contains A4 + A4 with index 5. A norm-4 vector of L has a g-orbit that sums to zero.

7. `07_product_set_counts.py` (repository root): the product of two Z5 patches; exact cell counts, faces per link, GF(2) rank, Euler characteristic. Writes `research/evidence/PF_P0_Z8_PRODUCT_SET_2026_12_02.json`.
8. `08_e8_glue_classes.py` (after 05 and 06, scratch directory with `cand.npy`, `mask.npy` from script 3): glue classes of the E8 model-set points in L*/L and L'*/L'.
9. `09_penrose_height_densities.py` (repository root): vertex density per Z5 height and the product-class densities in E8 units.
10. `10_product_laplacian_zeta.py` (repository root): scalar-Laplacian one-loop ratio on the Cartesian product of two coupled-Z5 graphs (spectrum = sums of factor eigenvalues), with the product of the two triangular comparators; N_grid 7 and 10. Writes `research/evidence/PF_P0_Z8_PRODUCT_LAPLACIAN_ZETA_2026_12_02.json`.
11. `11_e8_alpha_weights.py` (after 03, 05, 06, 08 in one scratch directory): weighted Laplacian on the E8 model-set patch with weight 1 on the 40 class-preserving roots (A4+A4) and alpha on the 200 class-changing roots; ratio at s = -1/2 against D4 and Z^4 patches (stated comparator rule), and weighted against uniform on the same graph.
12. `12_e8_sturmian_heff.py` (same scratch directory as 11): Sturmian hopping tA=1, tB=1/phi^2 on the E8 patch by canonical integer A4* level (lift with sum in 0..4, level m_j of the +w_j step, as in the Z5 code); H_eff = zeta_fib/zeta_uni at s=-1/2 with two uniform references.
13. `13_z5_heff_conventions.py` (run from research/verification/): the same two references on the Z5 graph, N_grid 8, 10, 12.
14. `14_product_su2_wilson.py [radius] [sweeps]` (run from the repository root): SU(2) Wilson plaquette heatbath on the product complex (explicit pure and mixed squares), uniform vs Sturmian-modulated plaquette couplings at equal mean coupling, plaquette averages and disc-cluster Wilson loops. Sampler checked against I2/I1; 12 link colours, at most 9 plaquettes per link.
15. `15_factor_h1_by_radius.py [radii]` (repository root): H_1(F2) of the Z5 factor for radius 3 to 8; the product follows by the Kunneth formula.
16. `16_ks_hamiltonian_cluster.py` (repository root; argument `clusters` runs the scan): Kogut-Susskind SU(2) Hamiltonian with j in {0,1/2} truncation, exact sparse diagonalisation, Gauss penalty. No-argument run: single-plaquette validation. Memory limit: about 6 GB at 7 links.
17. `17_arrangement_test.py` (repository root; see its docstring): arrangement test for the Fibonacci coupling on the product complex. Compares fib against linkshuf (same link-weight multiset, Sturmian order destroyed) with a positive control (sorted), on plaquette-plaquette correlators by distance. Decision on d >= 3 only. Pilot at radius 4 (5,000 sources, 2,000 sweeps): short range d = 1, 2 differs strongly (z = -36, -16; the sorted control gives -30, -17), d = 3 at z = -3.0 with 3-sigma sensitivity 53%, so the long-range verdict is inconclusive at that size.
18. `18_free_photon_isotropy.py RADIUS [NSOURCES]` (repository root; numpy, scipy; about 5 minutes at radius 8): exact weak-coupling (Gaussian) plaquette correlator on the product complex by conjugate gradient, angular and radial test against the free-Maxwell form, for uniform, fib and linkshuf couplings. Script 14's `build` now also returns the physical R^4 position of each vertex (`pos`), which does not change its results.
