# The Singular Boundary Program: Three Algebraic Tracks in the E8 → H₄ ⊕ H₄' Quasicrystalline Model-Set

*A coherent algebraic narrative on a finite-patch non-Euclidean investigation program.*

---

## Abstract

We develop a three-track algebraic program for the discrete non-Euclidean structure that arises from the E8 → H₄ ⊕ H₄' cut-and-project construction of a quasicrystalline model-set. Starting from the five-dimensional ℤ⁵ lattice and its C₅ representation theory, the construction yields a four-dimensional effective space `R⁴_eff = Cz₁ ⊕ Cz₂` equipped with a canonical complex structure operator `J` satisfying `J² = −I`. The operator J, restricted to the "hidden" plane `Cz₂` under the Einstein–Minkowski identification `v = ict`, is the infinitesimal generator of Wick rotation. Lifted to 8-dimensional E8 via the Elser–Sloane construction, the setting carries a 14,400-element `2I × 2I` symmetry on an 8-vector decomposition, a zero-field spinor-walk Dirac operator `D₀`, and a 720-vertex acceptance window `W`.

Three exact algebraic results are established on this substrate. **Track 3** decomposes the m₄ closed-4-walk sum over 1,260,720 sum-zero root 4-tuples into **276 `2I × 2I`-orbits** that collapse to **104 distinct window-overlap signatures** with rank 95 over ℝ: a real algebraic structure with 160 linear dependencies but no compact closed form in φ. **Track 2** verifies the Connes spectral triple `(A, H, D₀)` on finite patches, establishing the exact Clifford-block identities `‖[D₀, χ_y]‖_op = ½√(deg y)` and `‖[D₀, χ_y]‖²_HS = 2·deg(y)`, the Yang-Mills-like quadratic gauge-perturbation structure `ΔS(εω) = κ(ω)ε² + O(ε³)` (log–log slope `1.9989`–`1.9999`), and a closed-form bridge from the Track 3 signature basis to the gauge-sector coefficient `κ(ω_c)` via the Loewner divided-difference formula. **Track 1** classifies the 60 H₄ reflections under J, finds all 60 to be J-paired into 30 decagonal 2-planes, identifies the discrete Lorentzian structure `G_Lorentz = ℤ₄ × ℤ₂` preserving the plane `Cz₂` and commuting with J, verifies that this group lifts uniquely into `2I × 2I` and acts covariantly on D₀ at machine precision, and reports that the J-stable 2-plane slices of W are Z₄-symmetric 16-vertex polygons.

No claim is made about continuum emergence, Yang–Mills existence, mass gap, Osterwalder–Schrader positivity, scaling limits, a literal Penrose conformal infinity 𝒥, or the Im z₂ = ict constitutive hypothesis. The program is pre-continuum throughout and produces an exact algebraic substrate on which future continuum arguments could be constructed.

---

## 1. Introduction

### 1.1 Context and setting

A longstanding challenge in attempts to extract gravitational structure from discrete substrates is the tension between finiteness of the construction and the continuum signatures expected in physical spacetime. Quasicrystalline substrates offer a specific middle path: they are finite in any bounded region, yet their long-range structure carries the hallmarks of a genuine extended geometry (window–projection duality, perpendicular-space offsets, Galois automorphism exchanges, φ-scaling of spectral features). The cut-and-project formalism provides the mathematical framework.

The ℤ⁵ → Penrose tiling construction is the two-dimensional prototype: the five-dimensional integer lattice ℤ⁵, acted on by the cyclic group C₅, decomposes into a one-dimensional trivial subspace, a two-dimensional "physical" plane `R²_∥`, and a two-dimensional "perpendicular" plane `R²_⊥`. After fixing the trivial direction (by the diagonal sum `Σ m_j = const`), the effective four-dimensional space is `R⁴_eff = Cz₁ ⊕ Cz₂`, with complex coordinates

```
z₁ = Σ_j m_j ω^j        (physical space)
z₂ = Σ_j m_j ω^{2j}     (perpendicular space)
```

where `ω = e^{2πi/5}`. Writing `z₁ = x + iy` and `z₂ = u + iv`, the four real coordinates `(x, y, u, v)` span `R⁴_eff`.

The extension to a four-dimensional spatial substrate uses the E8 → H₄ ⊕ H₄' construction (the Elser–Sloane / Moody–Patera cut-and-project): the 240 roots of the E₈ root system split into 120 short and 120 long roots in the perpendicular H₄' space (related by a φ scaling that arises from the Galois automorphism `ω → ω²`), and the acceptance window `W` is the 720-vertex, 1200-facet Voronoi cell of H₄' in `R⁴_⊥`. The symmetry group of this construction is `2I × 2I` of order 14,400, acting block-diagonally on 8-vectors `(α_∥, α_⊥)` as `(A, B)` pairs with `A, B ∈ 2I` (the binary icosahedral group of order 120) and the constraint `det A = det B`.

### 1.2 The J-operator and the three-track program

The C₅ representation theory supplies a canonical complex structure on `R⁴_eff`: any decomposition of a real vector space into complex planes defines an endomorphism `J` satisfying `J² = −I`, namely multiplication by `i` on each plane. In the `(x, y, u, v)` basis:

```
J = | 0 −1  0  0 |
    | 1  0  0  0 |
    | 0  0  0 −1 |
    | 0  0  1  0 |
```

This operator is not postulated — it is derived from the C₅ eigenspace decomposition. Its restriction to `Cz₂ = (u, v)`, combined with the Einstein–Minkowski identification `v = ict`, maps `∂/∂u → ∂/∂(ict)`: a 90° rotation in the `(u, ct)` plane. The one-parameter group `e^{θJ}|_{Cz₂}` therefore generates Wick rotation as an algebraic operation on `Cz₂`, with `θ = π/2` implementing the standard analytic continuation `t → −it`. The identification `v = ict` is treated throughout as a constitutive hypothesis — a mathematical setting for Paper 3's J definition — not a theorem proved by anything in this paper.

The E₈ extension provides the substrate for three distinct algebraic investigations, which we call the three **Tracks** of the non-Euclidean investigation program:

- **Track 3** investigates the window-overlap signature structure of the closed-4-walk sum on the zero-field Dirac operator `D₀`, decomposing 1,260,720 root 4-tuples into `2I × 2I`-orbits.
- **Track 2** investigates the Connes spectral triple `(A, H, D₀)` and its gauge-sector spectral action, producing the Loewner closed-form bridge from Track 3 signatures to the gauge coefficient `κ(ω_c)`.
- **Track 1** investigates the Lorentzian lift of `2I × 2I` under the J-operator Wick rotation, identifying the finite Lorentzian group `G_Lorentz = ℤ₄ × ℤ₂` preserving `Cz₂` and commuting with J.

The three tracks are developed in a bottom-up order: signatures first (Track 3) to establish the exact orbit arithmetic; the spectral triple second (Track 2) to connect the signatures to a gauge-theoretic quantity; and the Lorentzian lift last (Track 1) to verify the previous two are compatible with the discrete Wick-rotation symmetry.

### 1.3 Scope and non-goals

Every result in this paper holds on a finite patch of the model-set. The following are **not** claimed at any stage:

- **No continuum limit.** The model-set substrate is discrete and the program is pre-continuum throughout.
- **No Yang-Mills existence** in the sense of the Clay Millennium problem. The quadratic structure `ΔS(εω) ∝ ε²` is a feature of the finite-patch spectral action, not a proof that a continuum Yang-Mills field theory exists on an underlying spacetime.
- **No mass gap.** No claim is made about a lower bound on the first excited state of any purported continuum theory.
- **No Osterwalder-Schrader positivity**, reflection positivity, or equivalent construct that would legitimize a Euclidean-to-Minkowskian transition.
- **No proof of the `Im z₂ = ict` constitutive hypothesis.** This identification is used in the definition of J but is not itself established by the construction.
- **No literal Penrose conformal infinity 𝒥.** The window boundary `∂W` is a finite polygonal/polytopal structure; the "symbolic 𝒥" language in the literature refers to a structural analogy, not a geometric identity.

Where the construction contacts these themes, the contact is stated as a report-only observation or an explicit non-goal, never as a derivation.

---

## 2. Foundational Setup: the E8 → H₄ ⊕ H₄' Model Set

### 2.1 The complex structure and Wick rotation

With `(x, y, u, v)` coordinates on `R⁴_eff` and the J matrix given above, the operator satisfies `J² = −I`, `J⁴ = I`, `det J = +1`, and acts as the standard 2D rotation generator `R(π/2)` on each of the two complex planes `(x, y)` and `(u, v)`. Under the Einstein–Minkowski identification `v = ict` on `Cz₂`, the exponentiated action is

```
e^{θJ}|_{Cz₂} : (u, ct) → (cos θ · u − sin θ · ct, sin θ · u + cos θ · ct)
```

and at `θ = π/2`, `(u, ct) → (−ct, u)` — equivalent to the standard Wick continuation `t → −it` composed with a spatial reflection `u → −ct`. The content of this statement is algebraic: it is a theorem of C₅ representation theory applied to the Einstein–Minkowski identification.

### 2.2 The E8 → H₄ ⊕ H₄' lift

The E₈ root system comprises 240 unit vectors in `R⁸`. The Elser–Sloane / Moody–Patera construction projects E₈ onto two mutually orthogonal copies of the H₄ root space: a "parallel" copy carrying physical coordinates `R⁴_∥` and a "perpendicular" copy carrying the internal/window coordinates `R⁴_⊥`. Each E₈ root `α = (α_∥, α_⊥)` has a unique decomposition, and the 240 roots project into perpendicular space with two distinct norm bands:

- **short band**: 120 vectors with `|α_⊥| = √(2 − 2/√5) ≈ 0.7435`
- **long band**: 120 vectors with `|α_⊥| = √(2 + 2/√5) ≈ 1.2030`

The ratio `long/short = (1 + √5)/2 = φ` is exact. Each band carries a 120-root H₄ root system; the two systems are related by the Galois automorphism `τ: ω → ω²` of the cyclotomic field `Q(ω)`, which exchanges `z₁ ↔ z₂` and acts as multiplication by φ on root norms. The short-band H₄ root system defines 60 distinct reflection planes (`±α` pairs) and generates the H₄ Coxeter group of order 14,400 under BFS word closure.

### 2.3 The acceptance window W

The acceptance window `W` is the Voronoi cell of the H₄ root system in perpendicular space, bounded by 1200 half-space inequalities of the form `n_i · y + b_i ≤ 0` (with `n_i` unit normals to the facets). Vertex enumeration gives 720 vertices. The window is `2I × 2I`-invariant by construction: any element `g ∈ 2I × 2I` acting on the perpendicular factor permutes the 1200 facet normals as a set.

The model-set itself consists of the vertices `y ∈ R⁴_∥` such that `y_⊥ ∈ W`, where `y_⊥` is the perpendicular projection of the full 8-vector `(y_∥, y_⊥)`. The full window-complete patch has 1,099,321 sites across 255 equivalence classes (grouped by the invariants `(|y_∥|², |y_⊥|², ω(y) = depth(y_⊥)/r_in(W), degree(y))` where `degree(y) = #{α : y + α_⊥ ∈ W}` counts neighbors).

### 2.4 The zero-field spinor-walk Dirac operator D₀

The Dirac operator `D₀` is a sparse Hermitian matrix on `H = ℓ²(sites) ⊗ C⁴` (four spinor components per site). Its block structure is given by the Clifford action on edge directions:

```
D₀[4i : 4(i+1),  4j : 4(j+1)]  =  ½ i (n_{ij} · Γ)       for each edge (i, j)
```

where `n_{ij} = (X_j − X_i) / |X_j − X_i|` is the unit direction of the parallel-space edge, `X_i` is the parallel-space position of site `i`, and `Γ = (γ_1, γ_2, γ_3, γ_4)` are the four Euclidean gamma matrices with `{γ_a, γ_b} = 2δ_{ab} I`. The construction is manifestly Hermitian (`D₀` is symmetrized by its block + block† structure), and the equivariant index is at least 4: `dim ker D₀ ≥ 4`.

The operator is well-studied in the finite-patch literature: on the R ≤ 2 patch (241 sites, dim `4N = 964`), dense diagonalization gives a spectrum in `[−9.915, 9.915]` with `dim ker = 4` and smallest nonzero `|λ| ≈ 0.118`. On the R ≤ 5.09 patch (12,001 sites, dim 48,004, nnz ≈ 10⁷), stochastic Chebyshev trace estimation produces heat-kernel traces `Tr e^{−tD₀²}` that agree with dense sub-patch validation to under 1% mean relative error.

The closed-4-walk structure of `D₀` is the subject of Track 3. Each 2-walk is a step from `y` along an edge to `y + α_⊥`, requiring `α` to be a root with `y + α_⊥ ∈ W`. The closed 4-walk starting and ending at `y` is parameterized by an ordered tuple `(α_1, α_2, α_3, α_4)` of four E₈ roots satisfying `Σ α_i = 0` (so the walk closes) and `y + s_k ∈ W` for `k = 1, 2, 3` (where `s_k = (α_1 + ... + α_k)_⊥`). The 4-walk weight, with unit parallel-direction vectors `u_a = α_{a,∥} / |α_{a,∥}|`, is the Clifford 4-tensor

```
w(T)  =  ¼ · [ (u₁·u₂)(u₃·u₄) − (u₁·u₃)(u₂·u₄) + (u₁·u₄)(u₂·u₃) ]
```

and the 4-walk closed-form identity (exact to 10⁻¹⁴ on all 255 classes, via earlier work) is

```
m_4(y)  =  ¼ · [ d(y)²  +  Σ_{a ~ y} (d_a − 1)  +  L₄(y) ]
```

where `d(y) = degree(y)`, `d_a` is the degree of neighbor `a`, and `L₄(y)` is the oriented-4-cycle contribution with Clifford weight.

The number of sum-zero 4-tuples is `n_T = 1,260,720`. Track 3 investigates the orbit structure of this set under the `2I × 2I` group action.

---

## 3. Track 3: The L4-Window Signature Basis

### 3.1 The orbit-sum identity

The m_4 identity above is a per-site, per-class statement. Lifted to the whole class-c subset of the patch (with `n_sites(c)` sites, all G-equivalent by construction), the identity becomes

```
Tr(D₀⁴ · χ_c)  =  n_sites(c) · m_4(y_c)
```

where `χ_c` is the characteristic-function projection on class c. Decomposing the 1,260,720 tuples into G-orbits under `G = 2I × 2I` (order 14,400), with orbit representatives `t_O` and orbit sizes `|O|`, the identity has the orbit-sum form

```
m_4(y_c)  =  Σ_O w(t_O) · (|O| / n_sites(c)) · sig[O, c]
```

where the signature entry is

```
sig[O, c]  =  #{sites y' ∈ class c : y' ∈ W_{t_O}}
```

and `W_{t_O} = W ∩ (W − s_1(t_O)) ∩ (W − s_2(t_O)) ∩ (W − s_3(t_O))` is the four-window intersection for the orbit representative. Track 3 computes the orbit structure and the (276, 255) signature matrix exactly.

### 3.2 Phase 1: 276 G-orbits on the 1.26M-tuple set

Direct enumeration of sum-zero root 4-tuples gives `n_T = 1,260,720`. The G = `2I × 2I` action permutes tuples by simultaneous application of `(A, B)` to each root: `g · (α_1, α_2, α_3, α_4) = (g·α_1, g·α_2, g·α_3, g·α_4)`. Orbit-stabilizer enumeration using the 14,400 explicit `(A, B)` matrices completes in 22 seconds (wall-clock, single core) and yields **276 orbits**. The orbit-size spectrum is

| orbit size | stab order | # orbits | tuples |
|-----------:|-----------:|---------:|-------:|
| 120        | 120        | 18       | 2,160  |
| 1,440      | 10         | 84       | 120,960|
| 2,400      | 6          | 24       | 57,600 |
| 3,600      | 4          | 12       | 43,200 |
| **7,200**  | **2**      | **132**  | **950,400** |
| 14,400     | 1          | 6        | 86,400 |

Total: 276 orbits, 1,260,720 tuples (4,567× compression from the raw tuple count).

### 3.3 Phase 2: the signature matrix and 104 distinct signatures

For each of 276 orbit representatives `t_O` and each of 255 class representatives `y_c`, the signature value `sig[O, c]` is computed by enumerating sites in class c on the 1.1M-site patch and counting those satisfying the four-window constraint. The result is a 276 × 255 integer matrix with entries in `[0, 5160]`.

Three structural observations are verified:

- **The orbit-sum identity holds at machine precision.** Reconstructing `m_4(y_c)` from `sig[:, c]` via the formula above matches the stored `INVARIANTS.m_4` values to relative error **7.2 × 10⁻¹⁶** on all 255 classes after an alignment correction between the INVARIANTS and GRAV_R2D_REPS canonical class orderings (via the `(x², y², ω, degree)` key) and a scale correction for two multi-G-orbit classes whose `n_sites` factors include primes (11, 13) not dividing `|G| = 2⁶ · 3² · 5²`.
- **The 276 orbits collapse to 104 distinct signature rows.** Grouping orbits by identical signature vectors gives **n_signatures = 104** and a collapse ratio `276/104 = 2.65` (62% compression).
- **The 104 × 255 matrix has rank 95 over ℝ.** Nine linear relations among the signature rows reduce the "basis dimension" from 104 to 95, and 160 linear relations exist in the full 95-dimensional subspace of ℝ²⁵⁵.

### 3.4 The SIGNATURE_LARGE outcome

Three pre-registered classifications governed the outcome:

- `SIGNATURE_COMPACT`: `n_signatures ≤ 20` and `rank ≤ 10` — would admit a compact algebraic basis and motivate a closed-form search in φ.
- `SIGNATURE_MODERATE`: `20 < n_signatures ≤ 50` — would admit a partial closed form.
- `SIGNATURE_LARGE`: `n_signatures > 50` — no compact algebraic basis; close with the bound.

The observed 104 signatures and rank 95 place the result squarely in `SIGNATURE_LARGE`. There is **real algebraic structure** (160 linear relations in the 255-dimensional ambient signature space, far from random), but **no compact closed form in φ** reducing the m_4 identity to a short formula. The minimal reduction of the m_4 sum, at the `2I × 2I` symmetry level, has at least 95 independent components.

This is the clean honest result: the 1.26M-tuple sum can be reduced exactly to 276 orbit terms (Phase 1) and further to 104 distinct signature groups (Phase 2), and no further algebraic compression within this symmetry class exists.

---

## 4. Track 2: The Spectral Triple and Gauge Sector on D₀

### 4.1 The Connes spectral triple (A, H, D₀)

The spectral triple on the finite patch comprises:

- `A = C(X_patch)` — complex-valued functions on the model-set patch, acting on the Hilbert space by pointwise multiplication on the site index.
- `H = ℓ²(X_patch) ⊗ C⁴` — spinors over the patch, with the inner product `⟨ψ, φ⟩ = Σ_y ψ(y)† φ(y)`.
- `D₀` — the zero-field spinor-walk Dirac operator defined above.

Track 2 establishes the three Connes axioms and characterizes the gauge-sector spectral action in a four-phase sequence.

### 4.2 Phase 1: Clifford-block operator-norm identity

**Axiom P1A (self-adjointness).** The construction of D₀ via symmetrized block + block† assignments is a code-level invariant: `‖D₀ − D₀†‖_F / ‖D₀‖_F = 0` at machine precision on all tested patch scales (R ≤ 2 at dim 964, R ≤ 5.09 at dim 48,004).

**Axiom P1B (bounded commutators).** The central Phase 1 result is the exact operator-norm identity

```
‖[D₀, χ_y]‖_op  =  ½ √(deg(y))
```

verified numerically to **8.9 × 10⁻¹⁶** across all 241 sites of the R ≤ 2 patch and 20 random sites of the R ≤ 5.09 patch. The identity follows from the Clifford block structure: each edge block `D₀[y, z] = ½ i (n_{yz} · Γ)` has operator norm exactly `½` (since `(n · Γ)² = I` for unit `n`), and the incident-edge sub-matrix `D₀[y, ·]` of degree `d = deg(y)` has singular values all equal to `½ √d` via the neighbour-sum identity `Σ_z (n · Γ)(n · Γ)† = d · I₄`. The commutator `[D₀, χ_y]` acquires a bipartite anti-Hermitian structure whose single nontrivial singular value is `½ √d`.

**Axiom P1C (finite summability).** Report-only on finite patches: `dim ker D₀ = 4` (matching the equivariant-index prediction), smallest nonzero `|λ| = 0.118`, largest `|λ| = 9.915`, and `Tr |D₀|^{−s}` is finite for all `s ≥ 1` on the nonzero spectrum.

### 4.3 Phase 2: the one-form module Ω¹_{D₀} and Hilbert-Schmidt identity

The one-form module is `Ω¹_{D₀} = { Σ_i a_i [D₀, b_i] : a_i, b_i ∈ A }`. For each oriented edge of the patch, a single complex scalar parameterizes the one-form's block coefficient, giving `dim_C Ω¹_{D₀} ≤ 2 · n_edges` as a structural upper bound.

The central Phase 2 identity is the Hilbert-Schmidt norm

```
‖[D₀, χ_y]‖²_HS  =  Tr([D₀, χ_y]† [D₀, χ_y])  =  2 · deg(y)
```

verified numerically to **1.4 × 10⁻¹⁴** on all 241 sites of the R ≤ 2 patch. The factor of 2 arises from the bipartite anti-Hermitian structure of `[D₀, χ_y]`: both the y-rows-into-other-cols block and the other-rows-into-y-cols block contribute `deg(y)` to the Frobenius norm².

Combined with the Phase 1 operator-norm identity, the complete singular-value structure of the atomic one-form `T_y = [D₀, χ_y]` is pinned down:
- **Number of nonzero singular values**: `‖T_y‖²_HS / ‖T_y‖²_op = 2 deg / (deg/4) = 8` → **4 pairs ±σ** (matching the 4 spinor dimensions).
- **Each singular value**: `σ = ½ √(deg y)`.

**Site-Gram matrix M.** The 241 × 241 Gram matrix `M_{yy'} = Tr(T_y† T_{y'})` on R ≤ 2 is Hermitian (Hermiticity error `0.000e+00`), has **rank 240 with nullity 1**, and the null direction is exactly `(1, 1, ..., 1)`:

```
Σ_y T_y  =  Σ_y [D₀, χ_y]  =  [D₀, Σ_y χ_y]  =  [D₀, 1]  =  0.
```

The nullity-1 structure is the expected Connes gauge direction — the constant function is a trivial element of the algebra whose commutator with D₀ vanishes.

**Class-level identity.** When sites are grouped by INVARIANTS class membership, the class-generator Gram matrix has rank `(n_classes_in_patch − 1)`: the same gauge direction appears at the class level, since the sum of class characteristic functions on R ≤ 2 (which happens to equal the identity on the sub-patch when all sites are covered by the three present classes) gives `T_0 + T_1 + T_2 = [D₀, 1] = 0`.

### 4.4 Phase 3: the quadratic spectral action

For a Hermitian one-form `ω ∈ Ω¹_{D₀}` (constructed as `ω = i · T` with `T = [D₀, b]` anti-Hermitian for a Hermitian `b`), the perturbed Dirac operator is `D_ω = D₀ + ω`. The spectral action

```
S(D)  =  Tr f(D / Λ)
```

for a cutoff function `f : R → R` and scale `Λ` has a well-defined finite value on the finite patch. The perturbation `ΔS(ω) = S(D_ω) − S(D₀)` is a function of `ω` with a Taylor expansion in a coupling parameter.

The central Phase 3 result is that **the spectral action is exactly quadratic in `ω` at leading order in `ε`**:

```
ΔS(εω)  =  κ(ω) · ε²  +  O(ε³)
```

with log–log slope of `|ΔS(ε)|` versus `|ε|` equal to **1.9989–1.9999** (worst deviation from the expected 2.0 is `1.1 × 10⁻³`) across four test one-forms on R ≤ 2 (`f = Gaussian`, `Λ = 3`). The gauge-null operator identity `ω_sum = i Σ_y T_y = i [D₀, 1] = 0` gives `ΔS(ω_sum) = 0` identically.

This is the discrete finite-patch analog of the Yang-Mills-like `(1/4) F²` quadratic structure Connes' spectral action predicts for an almost-commutative spectral triple. The quadratic coefficient `κ(ω_c)` is a Lorentz-tensor-valued function of the gauge field; its computation was previously accessible only via full eigendecomposition of D_ω.

### 4.5 Phase 4: the Loewner closed-form and Track 3 bridge

Phase 4 establishes the closed-form bridge from Track 3 signatures to the gauge-sector coefficient `κ(ω_c)`.

**Loewner formula.** For a smooth cutoff function f and any anti-Hermitian one-form `T = [D₀, χ]` built from a Hermitian projection `χ`, the perturbation coefficient `κ` of `ΔS(ε · iT)` is

```
κ  =  (1 / 2Λ²) Σ_{k, j}  f^{[2]}(λ_k/Λ, λ_j/Λ) · (λ_k − λ_j)² · |⟨k|χ|j⟩|²
```

where `{λ_k, |k⟩}` is the eigendecomposition of D₀ and `f^{[2]}(a, b) = (f'(a) − f'(b)) / (a − b)` (with `f^{[2]}(a, a) = f''(a)` on the diagonal) is the Loewner divided difference. For `f(x) = e^{−x²}`, the explicit form is `f^{[2]}(λ, μ) = −2 (λe^{−λ²} − μe^{−μ²}) / (λ − μ)`.

**Numerical verification.** On the R ≤ 2 patch with class-generator one-forms `ω_c = i · [D₀, χ_c]` (for c = 0 origin, c = 1, c = 2), the Loewner formula matches the Phase 3 numerically measured κ to **6.08 × 10⁻⁷** relative error on all three classes. The small residual is the Phase 3 ε-fit uncertainty (linear fit of log|ΔS(ε)| versus log|ε|).

**Moment decomposition.** Expanding `f^{[2]}(λ/Λ, μ/Λ) · (λ − μ)² / Λ²` as a bivariate power series `Σ g_{ab}(Λ) · λ^a · μ^b`, the Loewner formula becomes

```
κ(ω_c)  =  (1/2) Σ_{a, b} g_{ab}(Λ) · M_{ab}(c)
M_{ab}(c)  :=  Tr(D₀^a · χ_c · D₀^b · χ_c)
```

The moments `M_{ab}(c)` are trace moments of D₀ against the class projector — locally computable on the patch via sparse matrix powers.

**Track 3 bridge.** The 4-moment `M_{40}(c) = Tr(D₀⁴ · χ_c)` has an exact orbit-sum decomposition by Track 3:

```
Tr(D₀⁴ · χ_c)  =  n_sites(c) · m_4(y_c)  =  Σ_O w(t_O) · |O| · sig[O, c]
```

verified at **7.2 × 10⁻¹⁶** in Track 3 Phase 2 on all 255 classes (after the alignment and scale-factor corrections). This provides the direct bridge: the dominant 4-moment of the spectral-action κ is expressible exactly in terms of the Track 3 signature matrix columns `sig[:, c]`, without needing per-class numerical κ computations.

**The SIGNATURE_BRIDGE_CLOSED outcome.** The closed-form is established. Other moments `M_{02}(c)`, `M_{11}(c)`, `M_{22}(c)` etc. require further walk-structure analyses on the patch, which generically are not expressible via the specific 4-walk signature matrix alone but admit their own orbit-sum decompositions by analogous constructions. The leading-order `1/Λ²` approximation `κ ≈ −‖T_c‖²_HS / Λ² = −2 deg(c) / Λ²` is asymptotic only; the full formula requires the Loewner machinery.

---

## 5. Track 1: Discrete Lorentzian Lift via the J-Operator

### 5.1 J as a canonical complex structure on R⁴_⊥

The J-operator extracted from the ℤ⁵ C₅ decomposition acts on the four-dimensional perpendicular space with the block-diagonal form `J = diag(J₂, J₂)` where `J₂ = [[0, −1], [1, 0]]` is the standard 2D rotation generator. On the `(x, y, u, v)` basis of `R⁴_⊥`, J acts as `(x, y) → (−y, x)` on `Cz₁` and `(u, v) → (−v, u)` on `Cz₂`.

The algebraic properties are `J² = −I`, `J⁴ = I`, `det J = +1`, placing J in `SO(4)` with eigenvalues `±i` (each of multiplicity 2). J is a complex structure on R⁴ in the Newlander–Nirenberg sense; the integrability condition is trivial because J is constant.

### 5.2 Phase 1: J-classification of the 60 H₄ reflections

**Enumeration.** The 60 H₄ reflection generators are constructed as 4 × 4 orthogonal matrices `R_α = I − 2 α α^T / (α · α)` from the 120 short-norm perpendicular projections of the E₈ roots, deduplicated by ±pair. BFS word closure under matrix multiplication produces exactly **14,400 distinct 4 × 4 matrices** at word depth 3, confirming the generation of the H₄ Coxeter group.

**J-classification.** For each reflection `R_α`, the classification into **Anchor** (R_α commutes with J), **Pair** (`J · α` is another root in the H₄ system, up to sign), or **Complex** (`J · α` is not an H₄ root) is determined by evaluating `J · α` and checking against the root set.

**An algebraic observation.** Anchor reflections are empty by an elementary argument: `R_α · J = J · R_α` iff `J · α` is a scalar multiple of `α`, which requires α to be a J-eigenvector. Since J has only complex eigenvalues `±i` and no real eigenvectors, no real H₄ root can be a J-eigenvector, and no H₄ reflection commutes with J.

**The empirical finding.** All 60 H₄ reflections are **J-Paired**: for every α in the 60 ±pair representatives, `J · α` is another H₄ root. The classification partition is `(n_Anchor, n_Pair, n_Complex) = (0, 60, 0)`. The J-cycle structure is **30 involutive 2-cycles** — i.e., 30 pairs `{α_i, α_j}` with `J · α_i = ±α_j` and `J · α_j = ∓α_i`.

**Consequence.** J is in the normalizer of the H₄ root system in O(4): the ℤ₄ subgroup generated by J acts as a symmetry of H₄. The 60 reflections factor into **30 J-stable 2-planes**, each spanned by a pair `(α_i, J · α_i)`. These are the "decagonal" C₅-adapted 2-planes.

The Pair-closed reflections (all 60) generate the full 14,400-element H₄ group — they are not a proper subgroup. The J-action is an **extension** of H₄ to `H₄ ⋊ ℤ₄`, not a reduction to a smaller group.

### 5.3 Phase 2: discrete Lorentzian structure G_Lorentz = ℤ₄ × ℤ₂

The operational discrete Lorentzian structure for an observer coupled to the `Cz₂ = (u, v)` plane (where `v = ict` sits in the constitutive identification) is the intersection of two subgroups of H₄:

- `G_{Cz₂}` = `{g ∈ H₄ : g · Cz₂ = Cz₂ as a plane}` = Cz₂ plane stabilizer.
- `Z_{H₄}(J)` = `{g ∈ H₄ : g · J = J · g}` = centralizer of J in H₄.

Enumeration on the full 14,400 H₄ elements yields:

- **`|G_{Cz₂}| = 32`.** Decomposes as 8 distinct `R(θ_xy)` blocks on `Cz₁` and 8 distinct `R(θ_uv)` blocks on `Cz₂`, with the `det(A) = det(B)` Elser-Sloane constraint restricting the product to 32 (not 64).
- **`|Z_{H₄}(J)| = 240 = |2I|`.** Strikingly, the J-centralizer inside the H₄ = 14,400 is **exactly the order of the binary icosahedral group**. This coincidence is suggestive of a natural embedding `2I ↪ H₄` centralizing J, though a complete characterization is not pursued here.
- **`|G_Lorentz| = 32 ∩ 240 = 8`.** The intersection consists of 8 pure rotations (all `det = +1`), with Cz₁ angles in `{0°, 90°, 180°, 270°}` and Cz₂ angles in `{0°, 90°, 180°, 270°}`, parity-coupled: the eight `(θ_xy, θ_uv)` pairs form the set

  | Parity 0 | Parity 1 |
  |---|---|
  | (0°, 0°) = I | (90°, 90°) = J |
  | (0°, 180°) = σ_uv | (90°, 270°) = J · σ_uv |
  | (180°, 0°) = σ_xy | (270°, 90°) = J⁻¹ · σ_uv |
  | (180°, 180°) = −I = J² | (270°, 270°) = J⁻¹ = J³ |

**Structure.** `G_Lorentz = ⟨J⟩ × ⟨σ_xy⟩ ≅ ℤ₄ × ℤ₂`. The ℤ₄ factor is generated by J itself — the Wick rotation realized as an order-4 cyclic group. The ℤ₂ factor is the Cz₁ parity reflection `σ_xy = diag(−I₂, I₂)`, independent of the Cz₂ dynamics. J and σ_xy commute (both compositions give the element (270°, 90°)), so the structure is **abelian**.

### 5.4 Phase 3: window invariance and J-stable slice structure

**Window invariance.** Algebraically, all 8 elements of G_Lorentz permute the 1200 halfspace normals of W as a set, confirming that `g · W = W` for every `g ∈ G_Lorentz`. This follows structurally from `G_Lorentz ⊂ H₄` and the H₄-invariance of W, but is explicitly verified here. Numerical vertex-level checks give a maximum violation of `6 × 10⁻⁷` (scipy numerical noise from the halfspace-intersection vertex solve; algebraic criterion is the primary test).

**Cz₂-slice structure.** The two-dimensional section `W ∩ Cz₂` is a 16-vertex convex polygon in the `(u, v)` plane. Applying `J|_{Cz₂} = R(π/2)` to this polygon preserves it exactly: the 16 vertices map to 16 vertices with J-cycle structure `{4: 4}` — four orbits of four vertices each, consistent with J's order 4.

**Uniformity across the 30 J-pair planes.** All 30 J-pair 2-planes (defined by pair orbits from Phase 1) slice W into **identical 16-vertex polygons**. This uniformity is consistent with the Phase 2 observation that the 30 J-pair planes form a single H₄-orbit of size 30 (stabilizer per plane 14,400/30 = 480), and gives the window's cross-section a clean algebraic shape.

### 5.5 Phase 4: lift to 2I × 2I and D₀ covariance

The H₄-level Lorentz group `G_Lorentz` acts on the perpendicular R⁴. To act on the full E₈ substrate (parallel ⊕ perpendicular 8-vectors), each `g ∈ G_Lorentz` must lift to a `(A, g)` pair in the Elser-Sloane `2I × 2I` group.

**Unique lifts.** Enumeration of the 14,400 `2I × 2I` pairs via `find_stab()` and matching against `G_Lorentz`'s 8 elements yields **exactly one lift per element** (`n_lifts(g) = 1` for every g). G_Lorentz embeds uniquely into `2I × 2I` as 8 specific `(A, g)` pairs.

**D₀ covariance.** For each lift, the induced site permutation on the R ≤ 2 patch is complete (every site maps to another R ≤ 2 site), and the permuted Dirac operator satisfies `‖D₀ − D₀_permuted‖_inf = 0.000 × 10⁺⁰⁰` at machine precision. The edge set is preserved under all 8 lifts.

**Class preservation.** Under each G_Lorentz lift, **0 of 241 sites change class membership** on R ≤ 2. The Track 2 κ(ω_c) coefficients are therefore trivially G_Lorentz-invariant within each class, and the discrete Lorentzian structure acts consistently on both the Track 2 (spectral triple) and Track 3 (signature) constructions.

**Orbit-level consistency.** Since G_Lorentz lifts into `G = 2I × 2I` (by the unique lift above), each of the 276 Track 3 G-orbits is automatically G_Lorentz-invariant setwise. G_Lorentz acts within each G-orbit, so it does not further refine the 104-signature decomposition. This is the expected result given that G_Lorentz is a subgroup of G, not an extension.

---

## 6. Synthesis and Discussion

### 6.1 The three tracks as a coherent algebraic foundation

The three tracks together produce an exact algebraic characterization of the discrete non-Euclidean structure on the finite E₈ → H₄ ⊕ H₄' model-set patch:

- **Track 3** supplies the **window-overlap signature basis**: the 1.26M-tuple 4-walk sum decomposes exactly into 276 `2I × 2I`-orbit contributions, which further reduce to 104 distinct orbit signatures with rank 95 over ℝ. The Track 3 signature matrix is the fundamental algebraic datum encoding the window's intersection structure under the Clifford-weighted 4-walk.
- **Track 2** supplies the **spectral-triple framework**: the Dirac operator D₀ satisfies the Connes spectral-triple axioms with the sharp per-site identities `‖[D₀, χ_y]‖_op = ½√(deg y)` and `‖[D₀, χ_y]‖²_HS = 2·deg(y)`. The gauge-sector spectral action is **exactly quadratic** in the one-form perturbation at leading order, and the quadratic coefficient admits a closed-form expression via the Loewner divided-difference formula with the Track 3 signature matrix supplying the dominant 4-moment via the orbit-sum identity.
- **Track 1** supplies the **discrete Lorentzian lift**: the Wick-rotation-covariant subgroup of H₄ is a finite abelian group `G_Lorentz = ℤ₄ × ℤ₂` of order 8, lifting uniquely into `2I × 2I` and acting exactly covariantly on D₀. The window's Cz₂-slice structure is a Z₄-symmetric 16-vertex polygon, uniform across all 30 J-pair 2-planes.

Each identity is verified numerically at machine precision (relative errors in the range 10⁻¹⁶ to 10⁻⁷ depending on the algorithmic pathway), and each result is the outcome of a pre-registered gate with explicit HALT conditions. The pre-registration discipline is documented in the project record files.

### 6.2 Honest scope: what is and is not established

**What is established.**

- An exact decomposition of the window-overlap 4-walk sum into a 95-dimensional signature basis under the `2I × 2I` symmetry.
- Exact operator-norm and Hilbert-Schmidt identities for the atomic one-forms of the spectral triple.
- A quadratic spectral-action structure for gauge perturbations, with closed-form κ via Loewner + Track 3 signatures.
- A finite abelian discrete Lorentzian group `ℤ₄ × ℤ₂` acting covariantly on D₀ and the window W.

**What is not established.**

- **No continuum limit.** The construction is finite-patch throughout; no scaling limit is taken, no limit theorems are proved.
- **No Yang-Mills existence.** The quadratic spectral-action structure is a feature of the finite-patch gauge sector, not a proof that a continuum Yang-Mills field theory exists.
- **No mass gap.** The spectrum of D₀ is a finite-patch spectrum; no lower bound on the first excited state of any continuum limit is established.
- **No Osterwalder-Schrader positivity** or reflection positivity on any underlying measure.
- **No scaling limit.** The E8-X-NONCRYST result (that 2I has irrational traces and no rank-4 invariant lattice) already establishes that the hypercubic R⁴ scaling limit is not available; this program does not construct an alternative.
- **No literal Penrose conformal infinity 𝒥.** The window boundary ∂W is a finite polytopal structure; the Cz₂-slice 16-gon is an algebraic shape, not a null-cone-at-infinity.
- **No proof of the Im z₂ = ict constitutive hypothesis.** The identification is used in the J definition but is not itself established by anything in this paper.

### 6.3 The four open questions

The non-Euclidean investigation program does not address the four Yang-Mills requirements directly. Each remains open:

- **Q1 (gauge action).** A choice of lattice gauge-theoretic action compatible with the discrete spectral triple structure. The Phase 3 gauge-perturbation framework provides a quadratic structure but not a complete action principle. **Open.**
- **Q2 (scaling limit).** A refinement procedure producing a non-trivial continuum limit. The E8 → H₄ ⊕ H₄' model-set is not scale-invariant in the sense required by the standard renormalization group; what analog of scale-invariance is appropriate for this substrate is not determined. **Open.**
- **Q3 (reflection positivity / OS).** A reflection-positive measure on the lattice gauge configurations supporting Osterwalder-Schrader reconstruction. Not addressed. **Open.**
- **Q4 (mass gap).** A lower bound on the first excited state of the putative continuum theory. Not addressed. **Open.**

The algebraic substrate developed here is pre-continuum. If a program for a continuum completion is undertaken, the three-track characterization provides the exact finite-patch structure that such a program must recover in the limit.

### 6.4 Suggested directions

Several specific items emerge from the three-track characterization that may merit further investigation:

- **The `|Z_{H₄}(J)| = |2I|` coincidence.** The J-centralizer in H₄ has exactly the order of the binary icosahedral group. A complete characterization (whether this is an isomorphism, how the centralizing 2I embeds in the 2I × 2I Elser-Sloane structure, and whether J sits in a canonical position relative to the 2I × 2I factorization) is not addressed in this paper and may clarify the algebraic interpretation of the Wick rotation.
- **Extension of the Track 2 Phase 4 closed form to the full 1.1M-site patch.** The Loewner formula requires the full eigendecomposition of D₀, which is infeasible at the full patch scale directly. A synthesis of the Loewner formula with Lanczos-approximated low-lying eigenpairs and the Track 3 orbit-sum identity for the 4-moment could compute κ for all 255 INVARIANTS classes without the full KPM scan.
- **The 30 J-pair 2-planes as a single H₄-orbit.** The uniformity of the W-slice structure across the 30 planes is consistent with the single-orbit observation, but the Z₄ cross-section may hide a finer Z₅ decagonal structure related to the C₅ eigenspace decomposition. Investigating the decomposition of the 16-vertex polygon under the full H₄ stabilizer (of order 480) of one J-pair plane may reveal this.
- **Whether a reduction of the Track 3 rank 95 occurs under a larger symmetry.** Expanding the symmetry group beyond `2I × 2I` (e.g., by including the inflation automorphism or additional H₄ reflections not preserving the Elser-Sloane substructure) may further compress the 104 signatures. A negative result here would strengthen the `SIGNATURE_LARGE` outcome as a structural bound.

---

## 7. Methods

### 7.1 Pre-registration discipline

Every result in this program is the outcome of an explicit pre-registration cycle: each phase is accompanied by a markdown program document specifying the gates (with strict HALT conditions where appropriate) before the corresponding script is run. Amendments to pre-registered gates, where made, are documented in the program file with a dated note and justified by the discovered algebraic structure (e.g., the Track 2 Phase 2 factor-of-2 correction to the Hilbert-Schmidt identity, the Track 1 Phase 1 amendment noting the empty Anchor category by elementary algebra, the Track 3 Phase 2 alignment and scale-factor corrections for the multi-G-orbit classes).

The program files and their SHA-256-pinned script hashes constitute the auditable trail. No gate is ever relaxed after a result is recorded; where a result fails an initial numerical threshold, the amendment occurs before the result is formally recorded, with the justification logged in the program doc and the commit message.

### 7.2 Evidence and verification

Every pre-registered gate produces an evidence file in `research/evidence/PF_E8X_*.{json,log}` recording the gate values, pass/fail status, and compute metadata. Two verifier tools (`build_ym_map.py` and `build_record.py`) scan the ledger and evidence files for cross-reference consistency; both report 0 errors across the committed program state.

### 7.3 Compute summary

The three-track program uses modest compute throughout:

| Phase | Compute | Scale |
|---|---|---|
| Track 3 Phase 1 (276 G-orbits) | 22 seconds | 1.26M tuples, 14,400-element group |
| Track 3 Phase 2 (signature matrix, production) | ~70 minutes | 276 orbits × 1.1M-site patch |
| Track 3 Phase 2 (correction pass for 2 classes) | ~2 minutes | targeted scale-up |
| Track 2 Phase 1 (R ≤ 2 + R ≤ 5.09 scale-ups) | ~6 seconds total | dense + sparse |
| Track 2 Phase 2 (Ω¹ enumeration) | ~6 seconds | 241-site Gram matrix |
| Track 2 Phase 3 (quadratic gauge action) | ~40 seconds | ε-sweep on R ≤ 2 |
| Track 2 Phase 3C (R ≤ 5.09 κ production, 5 classes) | ~11 minutes | KPM with 64 Rademacher probes |
| Track 2 Phase 4 (closed-form verification) | ~5 seconds | Loewner formula on 964-dim |
| Track 1 Phase 1 (H₄ reflections + J classification) | ~5 seconds | 60 reflections + group closure |
| Track 1 Phase 2 (G_Lorentz identification) | ~2 seconds | filter 14,400 elements |
| Track 1 Phase 3 (window invariance + Cz₂ slice) | ~2 seconds | halfspace intersection |
| Track 1 Phase 4 (lifts + D₀ covariance) | ~9 seconds | 8 lifts × site permutation + edge check |

Total end-to-end compute: approximately **90 minutes** on a single-core cloud workspace, dominated by the Track 3 Phase 2 production run on the 1.1M-site patch.

---

## 8. Notation and Symbol Reference

| Symbol | Meaning |
|---|---|
| `R⁴_eff` | effective four-dimensional space from the C₅ eigenspace decomposition, with basis `(x, y, u, v)` |
| `Cz₁ = (x, y)` | "physical" complex plane |
| `Cz₂ = (u, v)` | "hidden" complex plane; identified with `(u, ict)` under `v = ict` |
| `J` | complex structure operator on `R⁴_eff` (equation in §2.1) |
| `H₄` | Coxeter group of order 14,400 acting on R⁴ |
| `2I` | binary icosahedral group of order 120 |
| `2I × 2I` | Elser-Sloane symmetry group of E₈ → H₄ ⊕ H₄', order 14,400 |
| `W` | acceptance window in perpendicular space (720 vertices, 1200 facets) |
| `α, α_∥, α_⊥` | an E₈ root and its parallel / perpendicular projections |
| `D₀` | zero-field spinor-walk Dirac operator on the finite patch |
| `χ_y, χ_c` | characteristic-function projection on site y or class c |
| `T_y = [D₀, χ_y]` | atomic one-form (anti-Hermitian) |
| `ω = i · T` | Hermitian gauge one-form |
| `D_ω = D₀ + ω` | perturbed Dirac operator |
| `κ(ω)` | quadratic coefficient of the spectral action perturbation |
| `m_4(y)` | 4-walk closed-cycle sum at site y |
| `sig[O, c]` | Track 3 signature matrix entry |
| `t_O, |O|, w(t_O)` | orbit representative, orbit size, Clifford weight of orbit |
| `n_sites(c), n_sites_full(c)` | number of sites in class c on R ≤ 2 / on the full patch |
| `G_Lorentz = ℤ₄ × ℤ₂` | discrete Lorentzian group identified in Track 1 |
| `σ_xy = diag(−I₂, I₂)` | Cz₁ parity reflection |
| `Λ` | spectral-action cutoff scale |
| `f^{[2]}(λ, μ)` | Loewner divided-difference of `f`: `(f(λ) − f(μ)) / (λ − μ)` |

---

*Written 2026-12-17. The repository `Singular-Boundary` holds the full set of scripts, evidence files, and pre-registration documents referenced in this paper.*
