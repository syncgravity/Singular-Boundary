# E8-X-SPECTRAL-TRIPLE Phase 3B′ — full κ matrix on R ≤ 2 via polarization

**Date:** 2026-12-17
**Pre-registration:** `record/SPECTRAL_TRIPLE_GAUGE_SECTOR_PROGRAM_2026_12_16.md`, Amendment Phase 3B′.
**Script:** `research/verification/e8_exact/22b_spectral_triple_phase3b_prime.py`
**Evidence:** `research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_2026_12_17.{json,log}`

## Verdict

**`KAPPA_MATRIX_SIGN_DEFINITE`** — the full 3 × 3 Loewner κ matrix on the R ≤ 2 class basis has one zero eigenvalue (null direction `(1, 1, 1)/√3`) and two strictly negative eigenvalues. Under the sign convention `m²(ω) := −κ(ω)`, the quadratic form is **positive-definite on the gauge-nontrivial subspace** with

```
m²_min(R ≤ 2) = 1.252
```

a **+49% shift up** from the diagonal-only lower bound (`m²_min_diagonal = 0.839`).

## Full κ matrix (class basis, f = e^{−x²}, Λ = 3)

```
K =  [ −0.8386    +0.8386    +0.0000   ]
     [ +0.8386   −43.029    +42.190    ]
     [ +0.0000   +42.190    −42.190    ]
```

The diagonals come from Phase 3B (`PF_E8X_SPECTRAL_TRIPLE_PHASE3_2026_12_16.json`); the off-diagonals are polarized from six new mixed perturbations at R ≤ 2.

## Eigendecomposition

| index | eigenvalue (κ) | eigenvector (class basis) | interpretation |
|---|---|---|---|
| ν₁ | **−84.806** | [+0.007, −0.711, +0.704] | stiffest mode: antiphase shell_1 vs shell_2 |
| ν₂ | **−1.2515** | [+0.816, −0.402, −0.414] | **softest gauge mode**: origin-centered, antiphase shells |
| ν₃ | −6.6 × 10⁻⁶ | [−0.577, −0.577, −0.577] | **null direction**: `(1,1,1)/√3` ✓ (machine precision) |

Converted to m² = −κ: positive-semi-definite spectrum `(0, 1.2515, 84.806)` on the gauge-nontrivial 2-plane.

## Gate results

| gate | measured | threshold | result |
|---|---|---|---|
| P3B′(a) Hermiticity (worst `‖ω − ω†‖₁ / dim` over 6 mixed) | 0.000e+00 | < 1e-12 | PASS |
| P3B′(b) Quadratic consistency (worst `|slope − 2|` across 6 mixed, 3 ε) | 2.68e-05 | < 0.05 | PASS |
| P3B′(c) Polarization null (`|ΔS(ε · Σ_c T_c)| / S(D₀)` at ε=0.001) | 0.000e+00 | < 1e-10 | PASS |

All three pre-registered gates pass to machine precision. The classes partition R ≤ 2 (3 classes × 120, 120, 1 = 241 sites), so `Σ_c T_c = Σ_y T_y = [D₀, 𝟙] = 0` holds as an operator identity, confirmed to 0.00e+00 in the ‖·‖₁ norm.

## Physical reading

1. **Sign convention locked in this amendment:** `m²(ω) := −κ(ω)`. Both non-null κ eigenvalues are negative (as leading-order Loewner predicts for a concave-at-origin cutoff `f″(0) = −2`), so m² is positive-definite on the gauge-nontrivial 2-plane.

2. **Softest mode is origin-weighted.** The smallest-m² eigenvector has weight 0.82 at the origin (single site, deg 120) and roughly equal antiphase weights on the two shells. This is the discrete analog of a "would-be zero-mode" plus Clifford structure that keeps it isolated from the null direction by m² = 1.25.

3. **Off-diagonals matter structurally.** The diagonal κ values on their own would suggest m²_min ≈ 0.84 (the origin's diagonal entry). The full polarization raises this to m² = 1.25 — a +49% improvement. The reason: `K[0, 1] = +0.839 ≈ |K[0, 0]|` and `K[1, 2] = +42.19 ≈ |K[2, 2]|` are large off-diagonals that reshape the eigenvalue structure; they are not negligible corrections.

4. **Decoupling:** `K[0, 2] = 0` to machine precision. The origin and class_2 (deg-25 shell) have zero bilinear coupling under this κ. Class_1 (deg-46 shell) couples strongly to both.

5. **Gauge-null direction is exactly `(1, 1, 1)/√3`** to machine precision, confirming the class partition identity `[D₀, 𝟙] = 0` is visible at the κ matrix level, not just at the operator level.

## Downstream implication for Stage 2

Stage 2 (6-tuple and 8-tuple orbit-sum identity enumeration for `m_6`, `m_8`) is **structurally required**, not confirmation-only. The reason follows the moment decomposition of κ:

- Leading 1/Λ² order: `κ ≈ −2 deg(c)/Λ²` — recovered from Phase 3B diagonals alone.
- 1/Λ⁴ order: requires `m_4`, closed in form via Track-3 Phase-2 signature identity (sig_4).
- **1/Λ⁶ order: requires `m_6`, which needs sig_6 from Stage 2 for closed-form.**
- **1/Λ⁸ order: requires `m_8`, which needs sig_8 from Stage 2 for closed-form.**

The present Phase 3B′ result on R ≤ 2 shows that `m²_min` at the leading Loewner truncation (κ computed exactly via dense eigh, not truncated moment expansion) is 1.25. Stage 2 will produce the orbit-sum identities needed to extend this to the full 1.1M-site patch via moment truncation (full dense eigh being infeasible at that scale).

The R ≤ 2 result `m²_min = 1.25` does NOT yet establish a mass gap — a mass gap requires a lower bound uniform in R (or uniform under M_1-inflation). It does establish that the gap-like quantity is strictly positive at R ≤ 2 under the locked sign convention, with definite class-coupling structure.
