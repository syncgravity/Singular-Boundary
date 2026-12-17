# Track 1: Lorentzian lift of 2I × 2I via the J-operator Wick rotation — pre-registered program (2026-12-16)

**Build order** (from user directive, 2026-12-16): Track 3 → Track 2 → **Track 1**. Track 3 (E8-X-L4-ORBIT-SIGNATURES Phase 2) closed on 2026-12-16 as `SIGNATURE_LARGE`; Track 2 (Connes spectral triple + gauge sector on D_0) closed with `SIGNATURE_BRIDGE_CLOSED` at `κ(ω_c) ↔ Σ_O w(t_O)|O|sig[O,c]` via Loewner + Track 3 Phase 2 signatures. Track 1 begins here.

## Strict scope and non-goals

Track 1 investigates the Lorentzian structure that emerges when the Euclidean 2I × 2I symmetry of the E8 → H_4 ⊕ H_4' cut-and-project model set is subjected to the J-operator Wick rotation (per Paper 3 of the dissertation, `Sharpe_Paper3_J_Operator_Hidden_Domain.pdf`). It is **exploratory within strict scope guards** — no spacetime claim, no continuum, no Yang-Mills consequence.

**NON-GOALS (not claimed at any phase):**

- **No continuum spacetime claim.** The 2I × 2I model set is discrete; any Lorentzian structure recovered is a discrete algebraic structure, not a classical (3+1)D spacetime.
- **No proof of the "Im z₂ = ict" constitutive hypothesis.** The user's memory records this as an open hypothesis from Paper 3 that must not be assumed or fixed; Track 1 may provide structural evidence consistent with it but does not prove it.
- **No Yang-Mills existence claim** (Q1 of `YM_FOUR_QUESTIONS_AUDIT_2026_12_15.md` remains `open`).
- **No mass-gap claim** (Q4 remains `open`).
- **No OS / reflection positivity claim** (Q3 remains `open`).
- **No scaling-limit claim** (Q2 remains `open`; E8-X-NONCRYST already rules out the hypercubic R⁴ limit).
- **No literal Penrose conformal infinity 𝒥 claim.** The user's directive separates the three moves (Penrose 𝒥 on ∂W as symbolic only, reflective gravity as symmetry/projection coupling, interior stress-energy as dynamical hypothesis). Track 1 stays symbolic on 𝒥.

A positive Track 1 outcome at best **structurally characterizes which discrete Lorentzian subgroup lives inside 2I × 2I under the Paper 3 J-operator**, and reports its relation to the window, the 60 H_4 reflections, and the Track 2/3 constructions. That is the full deliverable; nothing beyond.

## Primitives this will build on

- **2I × 2I group action** — the 14,400 (A, B) block-diagonal pairs from `scripts/verify_e8_symmetry_actions.py:find_stab()`, already used in Track 2 Phase 2 to build the 1.1M-site patch and in Track 3 Phase 2 Phase 1 to enumerate the 276 G-orbits of the 1.26M tuples.
- **E8 root system and model-set window** — R8 coordinates in `scripts/e8_r2d_inputs.json`, and the window inequalities (NW, bW).
- **Paper 3 J-operator** — the precise definition of J as a map on perpendicular space must be read from `Sharpe_Paper3_J_Operator_Hidden_Domain.pdf`. Phase 1's first step is to extract J's explicit form and pin it to a concrete numerical object before any enumeration.
- **60 H_4 reflections** — the user's memory records "60 H_4 reflections, det A = det B always" as part of the 2I × 2I structure. These must be enumerated explicitly as a prerequisite for the Wick-rotation classification. Expected source: the 120 roots of H_4 (60 ±pairs), each defining a mirror plane.

## Phase 1 — Enumeration of the 60 H_4 reflections + J-operator classification (pre-registered 2026-12-16)

### Objects

- **R⁴_perp** — the perpendicular 4-space of the E8 → H_4 ⊕ H_4' cut-and-project. The window W lives here.
- **120 H_4 roots {α_i}** — generators of the H_4 Coxeter reflection group. Equivalent to the 120 unit vectors of the icosian root system, or the 120 non-zero vectors of 2I ⊂ R⁴ (binary icosahedral).
- **60 reflection mirror planes** — one per ±pair of roots. Reflection `r_α(v) = v − 2(v · α)/|α|² · α`.
- **J-operator** — read from Paper 3: a map `J: R⁴_perp → R⁴_perp` (or a complexification `J: R⁴_perp → C⁴`) representing the Wick rotation `v → iv` on a specific subspace, or a more subtle operator of mixed signature. **Phase 1 Step 0 extracts J's explicit definition from Paper 3 before running any enumeration.**

### Phase 1 Step 0 — J-operator extraction (pre-registered)

Before enumerating anything, Phase 1 reads `Sharpe_Paper3_J_Operator_Hidden_Domain.pdf` and the related `Sharpe_Paper4_Conformal_Boundary_CC.pdf` (which uses Paper 3's J) to extract:

1. The exact algebraic definition of J on R⁴_perp (matrix form, canonical basis specified).
2. J's eigenvalues and eigenspaces.
3. Whether J acts on 1D, 2D, or 4D of R⁴_perp (partial vs full Wick rotation).
4. The identification of the "temporal" direction `Im z₂ = ict` from Paper 3.

If J cannot be unambiguously extracted from Paper 3, Phase 1 **HALTS** with a plain report that the operator's definition must be clarified before Track 1 proceeds. This is a strict gate against proceeding with an underdetermined construction.

### Phase 1 Step 1 — H_4 reflection enumeration

Build the 60 mirror planes of H_4 explicitly on R⁴_perp:

1. Load the 120 H_4 roots from the perpendicular projections of the 240 E8 roots (`R8[:, 4:]`, de-duplicated by sign).
2. For each ±pair, construct the reflection matrix `R_α = I − 2 · α αᵀ / (α · α)` (a 4×4 orthogonal matrix of det = −1).
3. Verify that the 60 reflections generate a group of size 14,400 = |H_4|.

### Phase 1 Step 2 — J-classification of the 60 reflections

For each of the 60 reflections R_α and the J operator from Step 0:

Compute the **commutator** `[R_α, J]` and **anti-commutator** `{R_α, J}` as 4×4 matrices. Classify each reflection into one of three categories:

- **Anchor** — `[R_α, J] = 0`. The reflection commutes with J; it survives Wick rotation unchanged. Expected: reflections in subspaces invariant under J (the "spatial" subspaces).
- **Pair** — `R_α · J = J · R_α'` for some other R_α' in the 60. The Wick rotation maps one reflection to another; the pair forms a Lorentzian "mixing" structure.
- **Complex** — `R_α · J` is not of the form `J · R_β` for any R_β in the 60. The reflection acquires a complex / non-real character under J; it does not survive as a real Lorentzian symmetry.

### Phase 1 gates (fixed before first run)

- **L1A (J definition).** J extracted unambiguously from Paper 3, explicit matrix form stored. **HALT if ambiguous.**
- **L1B (reflection enumeration).** 60 distinct ±pairs of unit-norm H_4 roots enumerated from `R8[:, 4:]`; the 60 reflection matrices verified to generate a group of order 14,400 (check: 14,400 distinct matrices by product closure, via a Cayley table or multi-step product enumeration up to a word-length bound). **HALT on count mismatch.**
- **L1C (J-classification partition).** Every reflection classified into exactly one of {Anchor, Pair, Complex}. Partition counts reported as `(n_anchor, n_pair, n_complex)` with `n_anchor + n_pair + n_complex = 60`. **HALT on partial classification.**
- **L1D (Lorentzian subgroup lower bound).** The subgroup generated by {Anchor reflections ∪ Pair-closed reflections} is identified; its order and (if possible) its isomorphism type reported. **Report-only** (Phase 2 refines this).

### Phase 1 classification (pre-registered)

- `J_CLASSIFIED` — L1A, L1B, L1C all PASS; the 60 reflections partitioned into (Anchor, Pair, Complex) categories with explicit counts.
- `HALT_L1A` — J definition from Paper 3 ambiguous; Track 1 stops pending clarification.
- `HALT_L1B` / `HALT_L1C` — strict gate failure.

### Expected compute (Phase 1)

< 10 seconds on R⁴ dense 4×4 matrix arithmetic. The costly step is reading the PDFs for J's definition.

## Phase 2 — Discrete Lorentzian structure via Cz₂-stabilizer and J-centralizer (pre-registered 2026-12-16, Phase 1 having passed as J_CLASSIFIED)

### Re-scoping based on Phase 1

Phase 1 found all 60 H_4 reflections to be J-Paired (none Anchor, none Complex), so the Paper 3 J-operator is in the normalizer of H_4 in O(4), and no reduction to a smaller group emerges from the Pair/Complex partition. **Phase 2 pivots to the correct identification of the operational discrete Lorentzian structure**: it is not a proper subgroup identified by "which reflections survive J", but rather the **intersection of the (u, v)-plane stabilizer with the J-centralizer** within H_4.

Rationale: The operational Lorentzian structure for an observer coupled to the Cz₂ = (u, v) plane (where `v = ict` lives in Paper 3's identification) consists of H_4 elements that (i) preserve the Cz₂ plane as a plane (so the observer stays within their algebraic environment), AND (ii) commute with J (so the Wick rotation is a symmetry of the observer's dynamics).

### Gates (fixed before Phase 2 runs)

- **L2A (Cz₂-stabilizer).** Enumerate the subgroup `G_Cz2 ⊂ H_4` of elements `g` such that `g · (u-axis) ⊂ span(u, v)` AND `g · (v-axis) ⊂ span(u, v)` (equivalently, `g` has block-diagonal form `diag(A_{xy}, B_{uv})` in the (x, y, u, v) basis). Report `|G_Cz2|` and its structure (as a known finite group). **HALT on empty stabilizer.**
- **L2B (J-centralizer).** Enumerate the subgroup `Z_H4(J) = {g ∈ H_4 : g·J = J·g}` of H_4 elements commuting with J. Report `|Z_H4(J)|` and structure. **HALT on empty centralizer.**
- **L2C (discrete Lorentzian group).** Compute `G_Lorentz = G_Cz2 ∩ Z_H4(J)`. Report `|G_Lorentz|` and structure. Interpret: these are the H_4 elements an observer in Cz₂ sees as Wick-rotation-covariant symmetries. **HALT on empty intersection.**
- **L2D (30 J-pair 2-planes).** Enumerate the 30 2-planes `P_i = span(α_i, J·α_i)` from the Phase 1 pair orbits. Report H_4's action on these 30 planes: are the 30 planes a single H_4-orbit, or do they split into multiple orbits? **Report-only.**
- **L2E (relation to Track 3 signatures, report-only).** Does G_Lorentz act on the Track 3 Phase 1 orbit structure? Specifically, if G_Lorentz is a subgroup of 2I × 2I via the parallel-side action, does it refine the 276-orbit decomposition? **Report-only.**

### Classification (pre-registered)

- `LORENTZ_STRUCTURE_IDENTIFIED` — L2A, L2B, L2C all pass; `G_Lorentz` characterized with explicit order and (if possible) isomorphism type.
- `LORENTZ_STRUCTURE_TRIVIAL` — L2C yields only the identity {e}; the operational Lorentzian group is trivial.
- `HALT_L2A/L2B/L2C` — strict gate failure (empty stabilizer / centralizer / intersection).

### Expected compute

The full H_4 group (14,400 elements) was enumerated at word depth 3 in Phase 1. Phase 2 iterates over these 14,400 elements and applies two filters (block-diagonal check + J-commutation check). < 10 seconds.

## Phase 3 — Window transformation under Wick rotation (pre-registered 2026-12-16, Phase 2 having passed)

Given Phase 2's `G_Lorentz = ℤ₄ × ℤ₂` preserves Cz₂ and commutes with J, Phase 3 characterizes the window `W` under these operations.

### Gates (fixed before Phase 3 runs)

- **L3A (G_Lorentz invariance of W).** Two equivalent tests:
  - **L3A (algebraic)**: Verify `g` maps the set of the 1200 halfspace normals to itself (i.e., permutes the W-defining inequalities). Strict: PASS if `g · {n_i} = {n_j}` as a set, for all `g ∈ G_Lorentz`.
  - **L3A' (vertex)**: Numerically verify `g · v ∈ W` for every vertex (720 vertices). PASS if `max_violation < 1e-6` (scipy's HalfspaceIntersection vertex solve has ~1e-7 floating-point noise, so the 1e-9 initially pre-registered was unrealistic).
  Expected to pass since G_Lorentz ⊂ H_4 and W is H_4-invariant by construction.
  **HALT only if the algebraic permutation test fails** — the vertex test is a numerical sanity check.

**AMENDMENT 2026-12-16 (before Phase 3 results recorded):** L3A tolerance was initially 1e-9; the vertex test shows ~6e-7 numerical noise from scipy's HalfspaceIntersection (acceptable at the 1e-6 threshold). The halfspace permutation test is the correct algebraic criterion. Same discipline as prior amendments.

- **L3B (J acting on Cz₂ slice of W).** Compute `W ∩ Cz₂` = the 2D section of W by the (u, v) plane, as a convex region in R². Apply J restricted to Cz₂ (which is the 90° rotation `R(π/2)` on (u, v)). Verify `J · (W ∩ Cz₂) = W ∩ Cz₂` by checking that each vertex `v` of the 2D slice maps to a vertex of the same slice. Report the slice vertex count and J-cycle structure. **HALT on vertex-count mismatch after J-action.**

- **L3C (30 J-pair planes vs ∂W).** For each of the 30 J-pair 2-planes `P_i = span(α_i, J·α_i)`, compute `W ∩ P_i` as a 2D convex region, and the boundary `∂(W ∩ P_i)` as a polygon. Report:
  - The vertex count of each 2D slice (expected: polygon with some reflection symmetry).
  - Whether J acting within P_i preserves `W ∩ P_i`.
  - The common structure across the 30 planes (single H_4-orbit by L2D, so expected identical up to H_4 action).
  - **Report-only**; no 𝒥 claim is made beyond structural observation.

### Classification (pre-registered)

- `WINDOW_J_CHARACTERIZED` — L3A and L3B pass; L3C reports the structural data cleanly.
- `HALT_L3A` / `HALT_L3B` — strict gate failure; Lorentzian lift does not preserve the window as expected, which would require re-examining Phase 1-2 interpretations.

### Expected compute

The window has 720 vertices and 1200 facets (stored in `scripts/e8_r2d_inputs.json` as the `eq` matrix of 1200 half-space inequalities). Phase 3 applies G_Lorentz, J, and the 30 plane projections, each a few-thousand-operation task. Total runtime < 10 s.

## Phase 4 — Integration with Tracks 2 and 3 (pre-registered 2026-12-16, Phase 3 having passed)

### Setup

Phase 1–3 identified `G_Lorentz = ℤ₄ × ℤ₂` of order 8 as the discrete Wick-rotation-covariant subgroup preserving Cz₂, generated by Paper 3's J and a Cz₁ parity reflection. Phase 4 integrates this structure with the Track 2 (spectral triple) and Track 3 (signature basis) constructions.

### Key observation (fixed before Phase 4 runs)

G_Lorentz lives in H_4 (14,400, acting on perp R⁴), NOT directly in 2I × 2I (14,400, acting as (A, B) pairs on E8 R⁸). These are two distinct 14,400-element groups. The embedding question — whether G_Lorentz's 8 elements appear as B factors in the 2I × 2I = `find_stab()` pair list — is the first Phase 4 gate.

### Gates (fixed before Phase 4 runs)

- **L4A (G_Lorentz lift into 2I × 2I).** Enumerate `find_stab()` giving the 14,400 (A, B) pairs of the Elser-Sloane 2I × 2I. For each `g ∈ G_Lorentz`, count the A's such that `(A, g) ∈ 2I × 2I`. Report `n_lifts(g)` for each g. **HALT if any g has `n_lifts = 0`** (meaning G_Lorentz does not extend to any E8 automorphism).
- **L4B (D_0 covariance under G_Lorentz lift).** For each g with at least one lift, pick one lift `L_g = (A_g, g)` and verify that `L_g · D_0 · L_g^† = D_0` on the R≤2 patch (964-dim, dense). Numerical tolerance 1e-10. Report max violation per element. **HALT on any violation beyond 1e-10.**
- **L4C (Class orbit under G_Lorentz).** The 3 INVARIANTS classes present on R≤2 are {origin, class 1, class 2}. Track 2 Phase 3 computed κ for each. G_Lorentz lifts act on sites by (A, B) — do they map class-c sites to other class-c sites (i.e., preserve class membership)? If yes, κ(class_c) is trivially G_Lorentz-invariant. Report class permutation structure under G_Lorentz lifts.
- **L4D (Report-only: G_Lorentz orbit structure on Track 3 276 orbits).** Does G_Lorentz (as B-factor only) fix the 276 G-orbits setwise? Since G_Lorentz ⊂ G = 2I × 2I via the lift, each G-orbit is automatically G_Lorentz-invariant. The interesting question is whether some G_Lorentz lift maps between G-orbits that have the same signature — i.e., refines the 104-signature decomposition.

### Classification (pre-registered)

- `INTEGRATION_COMPLETE` — L4A, L4B pass; L4C, L4D report results.
- `HALT_L4A` — G_Lorentz has no lift into 2I × 2I; the Phase 2 group is a H_4 (perp-only) symmetry with no E8 covariant extension. This is a meaningful negative result.
- `HALT_L4B` — lifts exist but D_0 is not covariant; would require re-examining the lift choice.

### Expected compute

R≤2 patch dense computation, matrix conjugation on 964-dim operators, Track 3 orbit permutation enumeration: < 60 seconds total.

## Phase 4 — Integration with Tracks 2 and 3 (outlined)

Phase 4 asks whether the Lorentz subgroup G_Lorentz identified in Phase 2 acts consistently on:

- `D_0` (the zero-field spinor-walk Dirac of Track 2) — does Lorentz covariance hold at the discrete level?
- The Track 3 signature matrix — do the 276 G-orbits refine under G_Lorentz into Lorentz irreps?
- The κ(ω_c) coefficients from Track 2 Phase 4 — are these Lorentz-invariant?

This is the integration phase that closes the non-Euclidean investigation program.

## Verifier integration

Each phase's PASS commits add rows to `record/LEDGER.md` under the `E8-X-LORENTZ-*` symbol:

- `E8-X-LORENTZ-J-CLASSIFY` — the 60 H_4 reflections partitioned under J.
- `E8-X-LORENTZ-SUBGROUP` — the emergent Lorentz subgroup identified.
- `E8-X-LORENTZ-WINDOW` — window transformation characterized.
- `E8-X-LORENTZ-INTEGRATION` — consistency with Tracks 2 and 3.

No row is added to `YM_FOUR_QUESTIONS_AUDIT` by Track 1.

## Overall Track 1 compute outlook

Phases 1-2 are low-compute (4×4 and group arithmetic, seconds). Phase 3 involves 4D geometry (Voronoi-like computations, minutes). Phase 4 is the integration check — likely cheap given Tracks 2/3 evidence is already stored.

**Dependencies on Paper 3 / Paper 4:** Phase 1 Step 0 reads the dissertation PDFs to extract J. The HALT_L1A gate ensures we do not proceed with a guessed J.
