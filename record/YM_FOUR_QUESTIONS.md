# Four Yang-Mills questions and where the E8 record stands on each

Each question is stated as a requirement, followed by what the record verifies (with the ledger row and the evidence file that carries each number), what it does not determine, and what a determination would need. Every number below is checked against its evidence file by record/tools/build_ym_map.py --check. The questions are named Q1-Q4 and are separate from the three pillars of the Record Atlas.

## Q1. A gauge action on an inhomogeneous point set

**Requirement.** A lattice gauge action defined on the E8 model-set site and link set, whose local structure is controlled well enough to state what is being summed over.

**Verified in the record.**

- The enumerated patch is complete to |x| = 5.09 with 12,001 sites. ([E8-X-WINDOW](LEDGER.md#e8-x-window), `research/evidence/PF_E8X_NSCALE_AUDIT_2026_12_14.json`)
- The local environment is not uniform: the site degree ranges from 40 to 120 over the 255 analysed classes. ([E8-X-GRAV-R2D](LEDGER.md#e8-x-grav-r2d), `research/evidence/PF_E8X_INVARIANTS_2026_12_14.json`)
- The moment ratios q4, q6, q8 are not functions of |y|^2 alone: 74 groups of classes with equal |y|^2 all differ. ([E8-X-GRAV-R2E](LEDGER.md#e8-x-grav-r2e), `research/evidence/PF_E8X_TIE_ABLATION_2026_12_14.json`)
- Neighbour-degree and boundary-depth profiles explain the within-group variance of q4 only to W = 0.41 (cross-validated). ([E8-X-TIE-ABLATION](LEDGER.md#e8-x-tie-ablation), `research/evidence/PF_E8X_TIE_ABLATION_2026_12_14.json`)
- Exact orbit and stabilizer signatures (stabilizer order, facet-depth spectrum, active-facet geometry) add at most 0.04 to that within-group variance explained when taken together. ([E8-X-ORBIT-SIGNATURES](LEDGER.md#e8-x-orbit-signatures), `research/evidence/PF_E8X_ORBIT_SIGNATURES_2026_12_14.json`)
- Multi-hop walk counts and directional invariants raise the within-group variance of q4 explained to W = 0.99 (q6 0.93, q8 0.83), a cross-validated statistical fit. ([E8-X-WALK-PROBE](LEDGER.md#e8-x-walk-probe), `research/evidence/PF_E8X_WALK_PROBE_2026_12_14.json`)
- One class key (|x|^2 = 243.64, degree 71) is three G-orbits of sizes 7,200, 2,400, 3,600 whose q4 differs by 1.9%. ([E8-X-WALK-PROBE](LEDGER.md#e8-x-walk-probe), `research/evidence/PF_E8X_WALK_PROBE_2026_12_14.json`)
- The fourth moment of the spinor walk operator D0 is an exact identity in the degrees and the Clifford-weighted closed 4-cycle sum L4, to 1e-14 on 255 classes. ([E8-X-SPINOR-WALK](LEDGER.md#e8-x-spinor-walk), `research/evidence/PF_E8X_SPINOR_WALK_2026_12_15.json`)
- With parallel and perpendicular link vectors the closed-4-walk sums are Galois conjugates a + b sqrt5 and a - b sqrt5 with rational a, b on all 255 classes. ([E8-X-GALOIS-WALK](LEDGER.md#e8-x-galois-walk), `research/evidence/PF_E8X_GALOIS_WALK_2026_12_15.json`)
- The closed 4-cycle sum in the exact m4 identity is a sum of indicators of four-window intersections over 1,260,720 root 4-tuples, exact to 1e-14 on 255 classes. ([E8-X-L4-WINDOW](LEDGER.md#e8-x-l4-window), `research/evidence/PF_E8X_L4_WINDOW_2026_12_15.json`)

**Not determined.** No gauge action is constructed in the record. The local structure an action would sum over depends on the position in the window beyond |y|^2; it is statistically predicted by multi-hop connectivity and link directions, but no closed form or exact identity is found.

**What a determination needs.** A definition of the action on the link set with its local weights, together with the local statistics it depends on.

**Status.** open

## Q2. A defined scaling or continuum limit

**Requirement.** A statement of what limit is taken, with the count and local statistics converging or provably failing to.

**Verified in the record.**

- N/R^4 over ten blocks to R = 15.81 runs from 17.46 to 19.20 and is not monotone. ([E8-X-NSCALE-AUDIT](LEDGER.md#e8-x-nscale-audit), `research/evidence/PF_E8X_NSCALE_AUDIT_2026_12_14.json`)
- The last four block values are not stable within 1.5%. ([E8-X-NSCALE-AUDIT](LEDGER.md#e8-x-nscale-audit), `research/evidence/PF_E8X_NSCALE_AUDIT_2026_12_14.json`)
- The boundary count is lumpy: it is 2,400 sites up to R = 11.18 and 48,000 at R = 15.81. ([E8-X-NSCALE-AUDIT](LEDGER.md#e8-x-nscale-audit), `research/evidence/PF_E8X_NSCALE_AUDIT_2026_12_14.json`)
- Inflation diag(phi, -1/phi) maps the model set into itself but only 26.7% of sites have a site preimage. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- No finite-patch search for an R^4 continuum limit is run; the program is re-centred on exact cut-and-project properties. ([E8-THESIS](LEDGER.md#e8-thesis))

**Not determined.** Whether any scaling limit exists. The data cover R <= 15.81 and give no constant; exhaustiveness beyond |x| = 5.09 is not independently proved. Neither convergence nor failure is shown.

**What a determination needs.** The criteria proposed in E8-X-SCALING-CRITERIA applied to a defined sequence, and an independent completeness check.

**Status.** open

## Q3. Reflection positivity

**Requirement.** A reflection symmetry of the site set and action, and a positivity argument across the reflection plane.

**Verified in the record.**

- The block-diagonal symmetry group of the root system has 14,400 elements. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- It contains 60 reflections, and det A = det B for every element. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- The window is invariant under all of them. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- The swap of parallel and perpendicular space maps no root to a root. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- A bond-midplane reflection maps 42.7% (or 13.1%) of sites to sites, against all sites for the plane through the origin. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)
- On the origin plane 4,856 of 241,080 counted links (2.0%) join sites strictly on opposite sides, so the standard no-crossing condition is not met. ([E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry), `research/evidence/PF_E8X_SYMMETRY_2026_12_15.json`)

**Not determined.** Whether reflection positivity holds for some action on the model set. Only the textbook argument for translation-covariant lattices with no crossing links is shown to be unavailable.

**What a determination needs.** A reflection-positivity argument adapted to a window-restricted site set, or a no-go for a defined class of actions.

**Status.** open

## Q4. A mass gap

**Requirement.** A gauge-invariant Hamiltonian or transfer operator on a defined state space, with a spectral gap statement.

**Verified in the record.**

- The zero-field Dirac operator D0 on the patch has an equivariant-index lower bound dim ker >= 4, observed dim ker = 4 for R = 1.236 to 5.09. ([E8-X-ZEROMODES](LEDGER.md#e8-x-zeromodes))
- The two root classes are the two G-orbits, so Fibonacci class weights keep D0 equivariant and keep the index-protected zero modes. ([E8-X-FIBINPUT](LEDGER.md#e8-x-fibinput))
- Extra zero-mode multiplets (28 = 4 + 24) occur only at weight ratio phi^2 exactly and only at R = 3.236. ([E8-X-EXTRAMODES](LEDGER.md#e8-x-extramodes))
- The E8 slice set is a proper subset of the product-window set (45.6% of the window volume); E8 and product graphs differ in degree, triangles and zero modes. ([E8-X-SLICE](LEDGER.md#e8-x-slice))

**Not determined.** These are statements about a fermionic operator on finite patches. None is a spectral gap of a gauge-theory Hamiltonian, and no such operator is defined in the record. The external committee statement (SRC-YM, source-asserted, unverified) leaves confinement and the mass gap open.

**What a determination needs.** A gauge-invariant operator on a defined state space and a gap statement for it.

**Status.** open

