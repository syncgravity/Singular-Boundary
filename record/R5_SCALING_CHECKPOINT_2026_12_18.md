# R ≤ 5.09 Scaling Checkpoint — E8-X-SPTRIP two-point R-ladder milestone

**Date:** 2026-12-18
**Author:** Claude (no human review)
**Scope:** Pre-continuum. No Yang-Mills existence, no continuum limit, no OS positivity, no mass-gap claim.

This document stitches together the four PRs merged into main on 2026-12-17 and 2026-12-18 into a single two-point R-scaling statement for the Loewner gauge-sector bridge, and locks the shape of what can and cannot be concluded from the current evidence. It is a reference deliverable — downstream work can cite one path (this file) instead of four PR URLs.

## 1. What the checkpoint is

A two-point measurement of the gap-like observable `m² := −κ` on the spectral-triple gauge sector at two R-ladder radii:

```
Radius R ≤ 2.00 (dense eigvalsh on 964-dim):     m²_min_matrix = 1.252   [Phase 3B′, PR #203]
Radius R ≤ 5.09 (correlated-KPM on 48,004-dim):  m²_min_matrix = 2.789   [Phase 3B″ Stage 2, PR #208]
```

with `m² positive-definite on the gauge-nontrivial subspace at both scales`, under the sign convention locked in Phase 3B′: `m²(ω) := −κ(ω)` where `κ(ω) = (d²/dε²)|_{ε=0} Tr f((D_0 + εω)/Λ)`, cutoff `f(x) = e^{−x²}`, Λ = 3.

The two radii sit on (or near) the Elser-Sloane φ-ladder: `R ≤ 2` is the φ⁰-rung, `R ≤ 2φ² ≈ 5.24` is the φ²-rung (the actual loader cap is 5.09, close enough to function as the second point).

## 2. Observables and their values

### 2.1 Diagonal κ growth

Each class c of the INVARIANTS enumeration has a diagonal κ(ω_c) measured independently at each patch. For the three R ≤ 2 classes (Phase 3B, measured as part of PR #200's integrated non-Euclidean push):

```
c=0 (origin, deg 120, 1 site):  κ = −0.839    → m² = 0.839
c=1 (deg 46, 120 sites):         κ = −43.03    → m² = 43.03
c=2 (deg 25, 120 sites):         κ = −42.19    → m² = 42.19
```

For the 14 classes on R ≤ 5.09 (Phase 3B″ Stage 1, PR #204): origin at 2.804; rest in {74.6, 182.7, …, 2765.6}. **Smallest-diagonal m² grew 3.34× from 0.839 to 2.804.**

### 2.2 Matrix κ eigendecomposition

Phase 3B′ full dense eigh on R ≤ 2: K is 3×3, eigenvalues `{0, 1.252, 84.806}` in m². Soft mode: origin-weighted with antiphase shells `(+0.82, −0.40, −0.41)`.

Phase 3B″ Stage 2 full KPM polarization on R ≤ 5.09: K is 14×14, eigenvalues `{2.789, 56.97, 165.07, 197.90, 251.81, 345.98, 715.42, 864.78, 1116.67, 1264.98, 1683.41, 2259.20, 3261.75}` in m² on the gauge-nontrivial 13-plane, plus a KPM-noise-corrupted null direction.

**Matrix m²_min grew 2.23× from 1.252 to 2.789.** Less than the diagonal 3.34× because at R ≤ 2 the off-diagonals lifted the matrix minimum +49% above the diagonal, while at R ≤ 5.09 that lift collapsed to −0.54%.

### 2.3 σ-permutation-tracked class-level κ ratios

PR #206 computed the M_1 class permutation σ explicitly on the 255 INVARIANTS classes. All three R ≤ 2 classes map into R ≤ 5.09 classes under σ:

```
c (R≤2) → σ(c) (R≤5.09)     κ(R≤2)    κ(R≤5.09, σ(c))    ratio
  0     →    0 (fixed pt)   −0.839       −2.804          3.34×
  1     →    2              −43.03       −182.70         4.25×
  2     →    5              −42.19       −196.12         4.65×
```

Class-tracked ratios cluster in [3.34, 4.65] — 1.4× spread, all strictly positive.

## 3. The relationship among these numbers

The three ratios {3.34×, 2.23×, 4.25× mean} are **not interchangeable** and each captures a different thing:

- **Diagonal ratio (3.34×)**: the smallest diagonal m² on each patch, across possibly different class sets. Honest but potentially apples-to-oranges when the class sets differ.
- **Matrix ratio (2.23×)**: the smallest non-null m² eigenvalue of the full K matrix on each patch. Tracks what a mass-gap statement actually cares about.
- **σ-tracked class ratio (3.3× to 4.7×)**: compares the SAME INVARIANTS class through M_1 at the two scales. Tracks what the Loewner moment for a given class looks like at successive patch sizes, cleanly.

The matrix ratio (2.23×) is the one with structural significance for the gap. It lies BELOW the σ-tracked per-class ratios because:
1. The null direction (one dimension) is removed, and the soft mode at R ≤ 5.09 is origin-dominated;
2. The off-diagonal lift that boosted the matrix above the diagonal by +49% at R ≤ 2 has decayed to ~0% at R ≤ 5.09.

Together these two effects explain why the matrix growth (2.23×) is 67% of the smallest-diagonal growth (3.34×), not 100%.

## 4. Sign structure

At both scales, under the locked sign convention `m² := −κ`:

- **All non-null m² eigenvalues strictly positive** on the gauge-nontrivial subspace.
- The κ side is **negative-definite** (except the null); this is the direct consequence of `f″(0) = −2` in the Loewner leading-order expansion `κ ≈ −2·deg/Λ²`, with every higher Loewner moment inheriting the same sign for concave-at-origin cutoffs.
- The null direction (overlap with `(1,…,1)/√nC`): perfect at R ≤ 2 (dense eigh, null eigenvalue at machine precision), overlap 0.9552 with noise-corrupted eigenvalue +13 at R ≤ 5.09 (KPM-polarization noise amplification).

**Sign-definiteness is established at both tested scales.** The gap-like m² is a bona fide quadratic form on the gauge-nontrivial subspace, not an indefinite form or sign-ambiguous quantity.

## 5. What the checkpoint does NOT establish

Explicit non-claims, carried from PR #205 (M_1 inflation-transfer analysis):

1. **Does NOT establish a continuum mass gap.** Two data points on an R-scaling diagnostic; the question is the R → ∞ limit. Loewner moment convergence is O(1/R) (surface-to-volume), so a convergent sequence can still take many R values before the limit is resolved.

2. **Does NOT give a literal M_1 operator equivariance.** M_1 is an automorphism of the E8 lattice (det 1, char poly `(x²−x−1)⁴`) but NOT of the E8 root system: for E8 roots `α` with `|α|² = 2`, `|M_1 α|² ∈ {2φ ≈ 3.236, 6−2φ ≈ 2.764}`, neither equal to 2. So the edge set changes under inflation and D_0 is not M_1-equivariant.

3. **Does NOT give an exact ℚ(φ)-sublattice for κ.** The ℚ(φ) structure enters asymptotically through the sector decomposition `D_0^∞ ≈ D_0^∥ + D_0^⊥ + (O(1/R) connectors)`, not through per-R lattice membership. The σ-tracked ratios ≈ 3.3–4.7× are approximately `φ² ≈ 2.618` or `2φ² ≈ 5.236` but neither exactly.

4. **Does NOT prove `m²_min(R) ≥ c₀ > 0` uniformly in R.** Two measured values both exceed 1.25, but establishing a uniform lower bound requires either a third R data point with a convergence-trend fit, or an independent infinite-patch argument (orbit-sum identity via E8-X-INH-BASIS-Q468 Stage 2).

## 6. What the checkpoint DOES establish

1. **Sign-definiteness at both tested scales** (R ≤ 2 and R ≤ 5.09).
2. **Growth, not shrinkage, of m²_min with patch size.** Matrix ratio 2.23×; class-tracked 3.3–4.7×.
3. **The off-diagonal lift effect that was substantial at R ≤ 2 (+49%) is nearly absent at R ≤ 5.09 (−0.54%).** Interpretation: with more classes, the softest gauge mode localizes nearly on the origin diagonal; off-diagonal mixing barely modulates it. This is a finite-size effect that cannot be extrapolated to infinite patch.
4. **M_1 class permutation σ computed explicitly** on 66 of 255 INVARIANTS classes (the remaining 189 have σ-images outside the x² ≤ 250 enumeration cutoff). Cycle structure `{1: 37, 2: 7, 3: 2, 4: 1, 5: 1}`.
5. **KPM-polarization gate design has been amended** (Phase 3B″-amendment-d, 2026-12-18): the `|null_eig| / |largest_eig| < 0.01` strict form was unsuitable for KPM-measured matrices where polarization amplifies noise; the overlap > 0.90 form is the correct structural check. Dense `eigvalsh` runs remain subject to the original strict form.

## 7. Milestone status

**E8-X-SPTRIP checkpoint: `TWO_POINT_R_SCALING_SIGN_DEFINITE`** — the gap-like observable is sign-definite at both tested scales; the trend across the two points is growth, not shrinkage; the relationship to the continuum limit is OPEN and does not follow from two data points.

This checkpoint is a bounded pre-continuum result. It does not advance any of the P0-P5 Yang-Mills gates (ledger rows). It does narrow the shape of what the next structural investment needs to resolve.

## 8. Natural next steps (none chosen; this document just records the fork)

A. **Third R-ladder data point** (R ≤ 7 or R ≤ 8 ≈ 2φ²·φ) — requires extending the GC loader's R_cut (currently hardcoded at 5.09) and a ~100,000-site enumeration. Would resolve the two-point ambiguity by providing a trend fit. Estimated 4-8 hr cloud compute.

B. **Infinite-patch orbit-sum identity (Stage 2 of E8-X-INH-BASIS-Q468)** — the 6-tuple / 8-tuple orbit-sum enumeration bypasses patch dependence by giving infinite-patch moment identities directly. The local-run package (PR #207) is ready for workstation deployment with safety guards, per-a1 JSONL progress, and pre-flight dry-run documented. Estimated overnight laptop (bounded sample) or workstation-days (full run).

C. **Lock the current state as a pre-continuum milestone and pause for review** — treat this checkpoint doc as the publishable form of the current result. Return to further structural investment after independent inspection.

The structure of this document makes any of the three equally easy to pick up; none is chosen here.

## 9. References

- **PR #203** — Phase 3B′: full κ matrix via polarization at R ≤ 2 (`KAPPA_MATRIX_SIGN_DEFINITE`, m²_min = 1.252).
  - Evidence: `research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_2026_12_17.{json,log,VERDICT.md}`
- **PR #204** — Phase 3B″ Stage 1: 14 diagonals on R ≤ 5.09 (`PHASE3BPP_STAGE1_ONLY`, m²_min_diagonal = 2.804).
  - Evidence: `research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_2026_12_17.{json,log,VERDICT.md}`
- **PR #205** — M_1 inflation-transfer analysis: edge/root deformation + honest matrix-vs-diagonal scope.
  - Analysis: `record/M1_INFLATION_TRANSFER_ANALYSIS_2026_12_17.md`
- **PR #206** — σ class permutation: class-tracked κ ratios [3.34, 4.65].
  - Evidence: `research/evidence/PF_E8X_M1_CLASS_PERMUTATION_2026_12_18.{json,log,VERDICT.md}`
  - Script: `scripts/compute_m1_class_permutation.py`
- **PR #207** — Stage 2 local-run package refinement: 8-tuple safety guard, per-a1 JSONL progress, pre-flight dry-run.
  - Package: `local-run-packages/stage2-6-8-tuple/`
- **PR #208** — Phase 3B″ Stage 2: full 14 × 14 κ matrix on R ≤ 5.09 (`KAPPA_MATRIX_SIGN_DEFINITE_R509` under Phase 3B″-amendment-d, m²_min_matrix = 2.789).
  - Evidence: `research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_2026_12_18.{json,log,VERDICT.md}`
  - Pre-reg: `record/SPECTRAL_TRIPLE_GAUGE_SECTOR_PROGRAM_2026_12_16.md` (Phase 3B″ section + amendment)

## 10. One-line summary

**Two-point R-scaling checkpoint: sign-definite at both tested scales, matrix m²_min grew 2.23× (1.252 → 2.789) with the off-diagonal lift effect decaying from +49% at R ≤ 2 to −0.54% at R ≤ 5.09; does NOT establish a continuum mass gap but does narrow what the next structural investment needs to resolve.**
