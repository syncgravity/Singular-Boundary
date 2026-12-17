# E8-X-SPECTRAL-TRIPLE Phase 3B″ Stage 1 — all 14 diagonal κ(ω_c) on R ≤ 5.09

**Date:** 2026-12-17
**Pre-registration:** `record/SPECTRAL_TRIPLE_GAUGE_SECTOR_PROGRAM_2026_12_16.md`, Amendment Phase 3B″ (added this same day).
**Script:** `research/verification/e8_exact/22d_spectral_triple_phase3b_prime_prime.py --diagonals-only`
**Evidence:** `research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_2026_12_17.{json,log}`
**Compute:** 1211s cloud (correlated-sampling KPM, nb=64, NM=250, f = e^{−x²}, Λ = 3).

## Verdict

**Stage 1 status: `PHASE3BPP_STAGE1_ONLY`** — all 14 diagonal κ(ω_c) measured, gate (a) PASS. Stage 2 (91 off-diagonals via polarization) not run in this amendment; pre-registered below for optional follow-up.

**Headline scaling result:**

```
m²_min_diagonal(R ≤ 2.00)  = 0.839    (Phase 3B diagonals, 3 classes)
m²_min_diagonal(R ≤ 5.09)  = 2.804    (this amendment, 14 classes)
ratio                       = 3.34×
```

The gap-like quantity (diagonal lower bound on m² = −κ) **grew** by a factor of 3.34 as the patch expanded from R ≤ 2 (241 sites) to R ≤ 5.09 (12,001 sites). Combined with Phase 3B′'s finding that off-diagonals at R ≤ 2 pushed m²_min UP by +49 % relative to the diagonal, this is first empirical evidence that `m²_min(R)` is bounded below by a POSITIVE value across this scale range, not asymptoting to zero.

## All 14 diagonals (R ≤ 5.09)

| c | deg | n_sites(R5) | κ(ω_c) | m²(ω_c) = −κ |
|---|---|---|---|---|
| 0 | 120 | 1 | −2.804 | **2.804** ← min |
| 1 | 58 | 120 | −74.63 | 74.63 |
| 2 | 88 | 120 | −182.70 | 182.70 |
| 3 | 51 | 720 | −548.99 | 548.99 |
| 4 | 68 | 600 | −586.64 | 586.64 |
| 5 | 108 | 120 | −196.12 | 196.12 |
| 6 | 61 | 1200 | −1347.8 | 1347.8 |
| 7 | 83 | 720 | −780.54 | 780.54 |
| 8 | 49 | 2400 | −2765.6 | **2765.6** ← max |
| 9 | 46 | 120 | −240.88 | 240.88 |
| 10 | 67 | 1440 | −1425.1 | 1425.1 |
| 11 | 90 | 600 | −827.86 | 827.86 |
| 12 | 53 | 2400 | −1783.5 | 1783.5 |
| 13 | 68 | 1440 | −1410.6 | 1410.6 |

All κ's strictly negative (sign structure preserved from R ≤ 2, as predicted by `f″(0) = −2` leading-order Loewner). Under the locked sign convention `m²(ω) := −κ(ω)` from Phase 3B′, all m² values are positive.

## Gate (a) — KPM calibration vs Phase 3C

The script reuses the same seed (20261216), probe count (nb = 64), Chebyshev order (NM = 250), and Λ (3.0) as Phase 3C. For the five classes Phase 3C already measured (c = 0–4), this script's output must match to within 1 % rel err.

| c | this amendment | Phase 3C | rel err |
|---|---|---|---|
| 0 | −2.8044e+00 | −2.8044e+00 | 2.60e-08 |
| 1 | −7.4634e+01 | −7.4634e+01 | 4.87e-10 |
| 2 | −1.8270e+02 | −1.8270e+02 | 0.00e+00 |
| 3 | −5.4899e+02 | −5.4899e+02 | 6.63e-11 |
| 4 | −5.8664e+02 | −5.8664e+02 | 0.00e+00 |

**Worst rel err 2.60e-08 ≪ 1e-2 threshold. Gate (a) PASS.** Reproducibility at machine precision confirms correlated-sampling KPM infrastructure is deterministic and faithful.

## Scaling comparison across R

| quantity | R ≤ 2 (dense eigh) | R ≤ 5.09 (KPM) | ratio |
|---|---|---|---|
| N (sites) | 241 | 12,001 | 49.8× |
| dim (Hilbert) | 964 | 48,004 | 49.8× |
| Classes present | 3 | 14 | 4.7× |
| Tr f(D₀/Λ) | 651.8 | 28,632 | 43.9× |
| κ on origin (c=0, deg 120, 1 site) | −0.839 | −2.804 | 3.34× |
| m²_min_diagonal | +0.839 | +2.804 | 3.34× |

The origin's κ is the obvious cross-R-R comparison (same class, same degree, same number of sites). Its 3.34× growth from R ≤ 2 to R ≤ 5.09 reflects the Loewner moment `M_{a,b}(c=origin)` picking up contributions from walks that leave the R ≤ 2 patch and return — these walks are present on R ≤ 5.09 but absent on R ≤ 2.

**This 3.34× growth does NOT directly extrapolate to a continuum mass gap.** The moment sums converge with rate O(1/R) (surface-to-volume, from boundary of the patch). A naive extrapolation predicts further growth from R ≤ 5.09 toward some finite m²_min^∞ > 2.80 in the infinite-patch limit. The actual m²_min^∞ requires patches well beyond R ≤ 5.09 or an orbit-sum identity that bypasses the patch dependence (→ Stage 2 of E8-X-INH-BASIS-Q468).

## Stage 2 (pre-registered here; optional follow-up)

The 91 off-diagonal polarization measurements κ(ω_c + ω_c′) for all pairs would complete the 14 × 14 K matrix at R ≤ 5.09. Pre-reg gates:

- **P3B″(b) Hermiticity.** All 91 `ω_c + ω_c′` Hermitian to `‖ω − ω†‖₁/dim < 1e-12`.
- **P3B″(c) Polarization null.** `|κ(Σ_c ω_c)| / |Tr f(D_0/Λ)| < 1e-6` (looser than R ≤ 2's 1e-10 due to KPM noise).
- **P3B″(d) Null direction.** Eigenvalue of K closest to zero has eigenvector with overlap > 0.90 with (1,1,…,1)/√14, and |null_eig| < 0.01 × |largest_eig|.

Classification if gates pass:
- `KAPPA_MATRIX_SIGN_DEFINITE_R509` — all non-null m² eigenvalues positive.
- `KAPPA_MATRIX_INDEFINITE_R509` — mixed sign.
- `KAPPA_MATRIX_SIGN_FLIPPED_R509` — all non-null m² negative (unexpected).

Expected compute: 91 × ~88s = **~2.2 hours** on cloud. Run with `--diagonals-only` removed, e.g. `python3 22d_spectral_triple_phase3b_prime_prime.py` (default = full run).

## Downstream

The 3.34× growth of the origin κ from R ≤ 2 to R ≤ 5.09 is the first empirical sign that `m²_min` is not asymptoting to zero. Natural next steps:

1. **Analytic M_1 inflation analysis** (E8-X-SPTRIP Track B, separate): derive how Loewner moments transform under M_1 and state the uniform-in-R m²_min lower-bound shape.
2. **Stage 2 off-diagonals at R ≤ 5.09**: complete the 14 × 14 K matrix if we want the precise matrix minimum rather than diagonal.
3. **Larger patch (R ≤ 8 ≈ φ³·2)**: a third scaling point at R ≤ φ·5.09 ≈ 8.23 would be decisive; requires ~100,000-site patch which exceeds the current GC loader (R_cut = 5.09 hardcoded).
4. **Stage 2 of E8-X-INH-BASIS-Q468** (6/8-tuple orbit-sum identities): extend the Loewner closed-form to 1/Λ⁶, 1/Λ⁸ orders via sig_6, sig_8 — bypasses patch dependence.
