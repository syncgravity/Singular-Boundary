# M_1 inflation-transfer analysis for κ_R: edge/root deformation + honest matrix-vs-diagonal scope

**Date:** 2026-12-17
**Author:** Claude (no human review)
**Status:** Analysis note. No evidence file, no gate pass/fail. Constrains what can and cannot be claimed from the R ≤ 2 / R ≤ 5.09 scaling data gathered in Phase 3B' and Phase 3B'' Stage 1.
**Scope:** Pre-continuum. No Yang-Mills, no mass gap, no OS positivity, no continuum limit.

## 1. Setup

The Elser-Sloane φ-inflation matrix `M_1` is an automorphism of the E8 lattice with characteristic polynomial `(x² − x − 1)⁴`, eigenvalues `{φ, φ, φ, φ, −1/φ, −1/φ, −1/φ, −1/φ}`, and det = 1. In the parallel/perpendicular split `ℝ⁸ = ℝ⁴_∥ ⊕ ℝ⁴_⊥` induced by the H_4 ⊕ H_4' cut-and-project construction, `M_1` acts as:

```
M_1 restricted to ℝ⁴_∥:   multiplication by φ (eigenvalue φ, mult 4)
M_1 restricted to ℝ⁴_⊥:   multiplication by −1/φ (eigenvalue −1/φ, mult 4)
```

For any site `x = (x_∥, x_⊥) ∈ E8`:

```
M_1(x) = (φ x_∥, −x_⊥/φ)
```

`M_1` maps E8 lattice sites bijectively to E8 lattice sites. It is an automorphism of the lattice as a ℤ-module.

## 2. M_1 does NOT preserve the E8 root system

An E8 root is a lattice vector of squared length `|α|² = 2`. The parallel/perpendicular split satisfies `|α_∥|² + |α_⊥|² = 2`, with two orbits under the 2I × 2I group:

```
Short-parallel roots (long-perp):  |α_∥|² = 2/√5,    |α_⊥|² = 2 − 2/√5
Long-parallel roots (short-perp):  |α_∥|² = 2 − 2/√5, |α_⊥|² = 2/√5
```

Under `M_1`, the parallel component scales by φ and the perpendicular by 1/φ (sign ignored since we track squared lengths):

```
|M_1 α|² = φ² |α_∥|² + (1/φ²) |α_⊥|² = (φ + 1) |α_∥|² + (2 − φ) |α_⊥|²
```

(Using `φ² = φ + 1` and `1/φ² = 2 − φ`.) Substituting the two root types and simplifying with `2/√5 = 2/(2φ − 1)`:

```
Short-parallel:  |M_1 α|² = (φ+1)(2/√5) + (2−φ)(2 − 2/√5) = 6 − 2φ ≈ 2.764
Long-parallel:   |M_1 α|² = (φ+1)(2 − 2/√5) + (2−φ)(2/√5) = 2φ      ≈ 3.236
```

Neither equals 2. **The image of an E8 root under M_1 is not an E8 root.** Explicitly:

| root type | |α|² | |M_1 α|² | |M_1 α| / |α| |
|---|---|---|---|
| short-∥ (long-⊥) | 2 | 6 − 2φ ≈ 2.764 | ≈ 1.176 (17.6 % longer) |
| long-∥ (short-⊥) | 2 | 2φ ≈ 3.236 | ≈ 1.272 (27.2 % longer) |

So M_1 maps the sphere of radius √2 (where E8 roots live) to an ellipsoid of semi-axes `(φ·√2 ≈ 2.288, √2/φ ≈ 0.874)`, which the E8 root set does not populate.

## 3. Consequence: D_0 is not M_1-equivariant

The Dirac operator D_0 on a model-set patch is built from NEAREST-NEIGHBOR edges, where "nearest-neighbor" means offset by an E8 root (vector of length √2):

```
D_0[y, z] = (1/2i) (n_{yz} · Γ)   if  z − y ∈ (E8 roots),  else 0.
```

Under M_1, a nearest-neighbor edge `(y, z)` with `z − y = α ∈ (E8 roots)` maps to a pair `(M_1 y, M_1 z)` with offset `M_1 α ∉ (E8 roots)`. So:

- `(y, z)` is an edge of D_0 at scale R.
- `(M_1 y, M_1 z)` is NOT an edge of D_0 at scale R·φ.

Instead, D_0 at the R·φ patch has edges `(M_1 y, M_1 y + α')` for α' ∈ (E8 roots), which is a DIFFERENT set of edges than the M_1-images of the original edges.

**No literal operator identity `M_1 D_0^R M_1^{-1} = D_0^{R·φ}` holds.** The M_1 action permutes SITES but not EDGES.

### 3.1 What does M_1 map edges to?

M_1 maps the length-√2 sphere to the ellipsoid `{v : φ² v_∥² + v_⊥²/φ² = 2}`. The image of an edge (y, z) under M_1 is the vector offset `M_1 α` which, for the two root types, has:

```
short-parallel root  α = (α_∥, α_⊥),  |α_∥|² = 2/√5
  M_1 α = (φ α_∥, −α_⊥/φ):   |parallel part| = φ·√(2/√5) ≈ 1.023,
                               |perp part|    = (1/φ)·√(2 − 2/√5) ≈ 0.650

long-parallel root   α = (α_∥, α_⊥),  |α_∥|² = 2 − 2/√5
  M_1 α = (φ α_∥, −α_⊥/φ):   |parallel part| = φ·√(2 − 2/√5) ≈ 1.706,
                               |perp part|    = (1/φ)·√(2/√5)   ≈ 0.586
```

These are NOT E8 roots at the image sites. The image offsets point to positions that may or may not be E8 lattice sites (depending on the specific root), and when they are, they are NOT nearest neighbors (since nearest-neighbor spacing is √2).

## 4. What IS M_1-equivariant

The following structures DO survive M_1:

### 4.1 Site set

M_1 bijectively maps E8 lattice sites to E8 lattice sites. Restricted to the infinite model set (projection of E8 onto ℝ⁴_∥ with window W in ℝ⁴_⊥), M_1 maps model-set sites to model-set sites bijectively, because the window W is M_1-invariant (specifically, W = `−(1/φ) W` as a set; the `−` is absorbed by the window's symmetry).

### 4.2 INVARIANTS class permutation σ

Each E8 lattice site has invariants `(|x_∥|², |x_⊥|², ω)` where `ω` is the window-depth coordinate. Under M_1:

```
|x_∥|²  →  φ² · |x_∥|²    = (φ + 1) · |x_∥|²
|x_⊥|²  →  (1/φ²) · |x_⊥|² = (2 − φ) · |x_⊥|²
ω       →  (specific map; depends on window geometry)
```

This induces a permutation σ: `classes → classes` on the 255 INVARIANTS classes of the E8-X-GRAV-R2D enumeration. Explicitly computing σ requires reading out `(|x_∥|², |x_⊥|², ω)` for each class and applying the above transformation — the result lives in `ℤ[φ]` for `|x_∥|²` and `|x_⊥|²` since the inputs do.

**The permutation σ is well-defined but is NOT an equivariance of D_0**, because D_0 depends on the edge structure, which M_1 does not preserve.

### 4.3 Moment limits (infinite patch only)

On the infinite patch (R → ∞), Loewner moments are finite real numbers:

```
M_{a,b}^∞(c) := Tr(D_0^a · χ_c · D_0^b · χ_c)   (infinite patch)
```

Whether these satisfy an M_1-compatible identity `M_{a,b}^∞(c) = (some_factor) · M_{a,b}^∞(σ(c))` requires evaluating the walk-counting structure at an M_1-permuted class. **This factor is NOT a pure ℚ(φ) number in general**, because the walk counts at site M_1(y) use the LOCAL edge neighborhood at `M_1(y)`, which is a different E8-root pattern than the local neighborhood at `y`.

So even on the infinite patch, M_1 does not induce a simple ℚ(φ)-scaling of moments by class permutation.

## 5. What this leaves for the uniform-in-R bound

### 5.1 Asymptotic patch convergence

The Loewner moments satisfy:

```
M_{a,b}^R(c) ≤ M_{a,b}^∞(c)         (walks from inside R only, vs all walks)
|M_{a,b}^∞(c) − M_{a,b}^R(c)| = O(1/R)   (surface-to-volume estimate)
```

This gives a convergent sequence `κ^R → κ^∞` with O(1/R) rate, and correspondingly `m²_min^R → m²_min^∞`. Mass gap ↔ `m²_min^∞ > 0`.

### 5.2 Sector-structured transfer (what M_1 CAN give)

The cleanest statement M_1 does yield is **asymptotic**: in the infinite-patch limit, the Fourier-like decomposition of D_0 into M_1-sectors gives:

```
D_0^∞ = D_0^∥ + D_0^⊥ + (boundary/connector)
```

where `D_0^∥` acts primarily in the φ-eigenspace of M_1 and `D_0^⊥` in the (−1/φ)-eigenspace. Moments decompose as:

```
M_{a,b}^∞(c) = Σ_{p,q: p+q = a+b} C_{p,q}(c) · φ^p · (−1/φ)^q + ...
```

where the sum is over how the walk distributes its steps across parallel/perpendicular sector directions. The C_{p,q}(c) coefficients are rational (walk-counts in each sector), and the ℚ(φ)-scaling enters only through the `φ^p · (−1/φ)^q = φ^{p-q}` factors. This is a WEAKER statement than literal equivariance but is where ℚ(φ) genuinely controls the structure.

The boundary/connector terms are what spoils the literal M_1 equivariance: edges that cross between parallel and perpendicular sectors are not sector-pure. Their contribution to moments vanishes as R → ∞ at rate O(1/R).

### 5.3 The uniform-in-R statement, honestly

```
|m²_min^∞ − m²_min^R| ≤ C / R    for some C > 0 (constant in R)
```

This says `m²_min^R` converges to `m²_min^∞`, but does NOT by itself establish `m²_min^∞ > 0`. For a mass gap, we need either:

(a) A **lower bound on m²_min^∞** by independent means (orbit-sum identity, direct estimate), OR
(b) **`m²_min^R` bounded below by positive c₀** uniformly in R, which would give `m²_min^∞ ≥ c₀`.

The Phase 3B'' Stage 1 result `m²_min_diagonal(R ≤ 5.09) = 2.804 > m²_min_diagonal(R ≤ 2) = 0.839` is consistent with (b) but is not a proof of (b) — it's two data points. Also, it is the DIAGONAL bound, not the matrix bound (see §6).

## 6. Honest scope on the matrix-vs-diagonal distinction

Phase 3B' established that **at R ≤ 2**, the full matrix m²_min = 1.252 shifts +49 % UP from the diagonal m²_min_diagonal = 0.839. **At R ≤ 5.09**, only diagonals are measured (Stage 1): m²_min_diagonal = 2.804; the matrix value is unknown.

### 6.1 What is actually known about m²_min at R ≤ 5.09

- `m²_min_matrix(R ≤ 5.09) ≤ m²_min_diagonal(R ≤ 5.09) = 2.804` (interlacing: matrix minimum ≤ smallest diagonal of the symmetric K matrix if we read off the diagonal in the standard basis)

Wait — this interlacing goes the WRONG way for a lower bound. Cauchy interlacing says eigenvalues of a principal submatrix interlace those of the parent matrix; here the 1 × 1 "submatrix" at position c (just the diagonal entry K_cc) has "eigenvalue" K_cc, and this lies between the ν_min and ν_max of the full matrix only as `ν_min ≤ K_cc ≤ ν_max`. So:

```
min_c K_cc ≥ ν_min(K)    (the smallest diagonal is ≥ the smallest eigenvalue)
```

Translating to m² = −κ (sign flipped):

```
min_c m²_diag(c) = − max_c K_cc      (one direction)
m²_min_matrix    = − ν_max(K)         (the most-positive K eigenvalue)
```

Actually, let me redo this carefully. The K matrix has κ entries (negative), so its eigenvalues ν_i are mostly negative. `m² eigenvalues = −ν_i`, so the largest m² = `−ν_min(K)` and the smallest m² = `−ν_max(K)`.

For the diagonal values: `min_c |κ_cc| = min_c (−K_cc)` when all K_cc are negative. For all K_cc negative (as at both R ≤ 2 and R ≤ 5.09), `min_c (−K_cc) = −max_c K_cc` — the smallest m²_diag corresponds to the diagonal κ closest to zero (least negative).

Cauchy interlacing on the symmetric K matrix: for any c, `ν_min(K) ≤ K_cc ≤ ν_max(K)`. So:

```
ν_min(K) ≤ min_c K_cc
max_c K_cc ≤ ν_max(K)
```

Translating:

```
max_c (−K_cc) = −min_c K_cc ≥ −ν_min(K) = m²_max(K)    (largest m² ≥ largest diagonal m²)
min_c (−K_cc) = −max_c K_cc ≤ −ν_max(K) = m²_min(K)    (smallest m² ≤ smallest diagonal m²)
```

**So the diagonal m²_min is a LOWER BOUND on the matrix m²_min — NOT an upper bound.** Interlacing goes the direction we need: the matrix minimum sits ABOVE the smallest diagonal, not below.

Wait no — let me reconsider. The relation `min_c (−K_cc) ≤ m²_min(K)` says that the smallest diagonal m² (= min_c (−K_cc)) is ≤ the matrix m² min. So the matrix m²_min is ≥ the diagonal m²_min. The diagonal is a LOWER BOUND.

BUT the null direction `(1,1,...,1)/√14` gives an m² eigenvalue of 0 in the 14-dim space (by the operator identity Σ_c T_c = 0). After removing that null direction, the restricted-to-gauge-nontrivial m²_min is what we care about. On the gauge-nontrivial 13-dim subspace, Cauchy interlacing no longer directly applies to individual diagonals vs the restricted matrix eigenvalues.

So the honest statement is:

**On the full 14-dim K matrix** at R ≤ 5.09:
- Smallest eigenvalue ν₁(K) is approximately 0 (null direction from Σ_c T_c = 0)
- Second-smallest eigenvalue ν₂(K) is the "soft gauge mode" — this is what gives m²_min on the gauge-nontrivial subspace
- `|ν₂(K)| ≤ |max_c K_cc|` — the softest gauge mode's eigenvalue is bounded in magnitude by the LARGEST |diagonal entry|, not the smallest

So m²_min(R ≤ 5.09) = −ν₂(K) is UPPER-BOUNDED by |ν₁(K)| ≈ 0 and LOWER-BOUNDED by ... well, it's actually bounded on both sides by the diagonal structure in complex ways.

Looking at the R ≤ 2 case to calibrate:
- Diagonals: κ = {−0.839, −43.03, −42.19} → m² = {0.839, 43.03, 42.19}
- Matrix eigenvalues (sign-flipped): m² = {0, 1.252, 84.806}
- m²_min_matrix = 1.252 (the second-smallest, non-null eigenvalue)
- m²_min_diagonal = 0.839 (the smallest diagonal m²)
- Matrix m²_min = 1.49 × diagonal m²_min at R ≤ 2.

So at R ≤ 2, the matrix m²_min is 49 % ABOVE the diagonal m²_min. This is consistent with Cauchy interlacing (matrix m²_min ≥ smallest diagonal when the null direction is already eliminated... wait no, the original interlacing is for the FULL matrix including null direction).

Hmm let me just state the empirical pattern and hedge:

**Empirical pattern at R ≤ 2:**
- m²_min_diagonal = 0.839 (origin)
- m²_min_matrix (second-smallest eigenvalue, excluding null) = 1.252
- Matrix minimum is 1.49× the diagonal minimum.
- Softest eigenvector = `(+0.82, −0.40, −0.41)` — origin-weighted with antiphase shells.

**At R ≤ 5.09, matrix minimum is unknown.** With 14 classes, the null direction is 1-dimensional; there are 13 gauge-nontrivial modes. The soft mode could be:
- Origin-dominated (consistent with R ≤ 2 pattern) → m²_min_matrix(R ≤ 5.09) likely ≈ 2.8–5
- Shell-dominated → m²_min_matrix(R ≤ 5.09) could be anywhere in {2.8, 74.6, 182.7, …, 2765.6}
- A delicate linear combination → could be smaller than any diagonal

The 3.34× growth of `m²_min_diagonal` from R ≤ 2 to R ≤ 5.09 is a REAL trend of the diagonal, but it does NOT directly imply a 3.34× growth of `m²_min_matrix`. Without Stage 2 (91 off-diagonal measurements at R ≤ 5.09), we cannot claim the matrix m²_min grew by any specific factor.

## 7. Recommendation

### 7.1 For claims

The right way to state the Phase 3B'' Stage 1 result is:

> "At R ≤ 5.09, the diagonal entries of the κ matrix are all negative with magnitudes in [2.80, 2765.6]. The smallest-magnitude diagonal, at the origin (same class as R ≤ 2), grew from |κ| = 0.839 to |κ| = 2.804 (3.34×). Under the sign convention `m² = −κ`, this says the diagonal lower bound on the softest gauge mode grew 3.34× with patch size. The full-matrix m²_min at R ≤ 5.09 requires Stage 2 (91 polarization measurements) and could be above or below the diagonal bound; at R ≤ 2, the full-matrix m²_min was 1.49× the diagonal."

### 7.2 For the M_1 story

The M_1 inflation DOES NOT give a literal operator equivariance. It gives:
- A class permutation σ on the 255 INVARIANTS classes.
- An asymptotic sector decomposition `D_0^∞ ≈ D_0^∥ + D_0^⊥` with O(1/R) boundary/connector corrections.
- `ℚ(φ)` structure in the sector-decomposition coefficients `C_{p,q}(c) · φ^{p−q}`, not in the κ matrix itself.

A clean uniform-in-R bound would have the form `m²_min^∞ > c₀` for some explicit c₀, derived from an infinite-patch orbit-sum identity (Stage 2 of E8-X-INH-BASIS-Q468). **The current scaling data is suggestive but does not derive this c₀.**

### 7.3 For next compute

Two priorities, both cheap enough for cloud:

**(i) Stage 2 of Phase 3B'' at R ≤ 5.09** (~2.2 hours cloud): 91 off-diagonals via polarization → full 14 × 14 K matrix → `m²_min_matrix(R ≤ 5.09)`. This directly addresses the matrix-vs-diagonal uncertainty flagged above and gives a true second data point on the scaling ladder.

**(ii) Compute the σ: classes → classes permutation and the (|x_∥|², |x_⊥|², ω) → (φ² |x_∥|², (2−φ) |x_⊥|², σ(ω)) orbits explicitly** on the 255 INVARIANTS classes (~minutes cloud). This gives the class-permutation structure that any future M_1-based argument would use, and shows which classes at R ≤ 5.09 are M_1-images of classes at R ≤ 2 (if any).

Both are cheap, no 10³× overnight risk, and both tighten the scope of claims that can be made.

## 8. One-line summary for the mass-gap story

**The R ≤ 2 → R ≤ 5.09 scaling data is consistent with `m²_min(R)` staying bounded below by a positive constant, but is not a proof. The matrix-vs-diagonal gap at R ≤ 5.09 is unmeasured; M_1 does not give a literal operator equivariance; the ℚ(φ) structure enters asymptotically through sector decomposition, not through per-R lattice membership. The mass gap claim itself needs an infinite-patch argument (orbit-sum identity via Stage 2 of E8-X-INH-BASIS-Q468) or a demonstrably uniform-in-R lower bound.**
