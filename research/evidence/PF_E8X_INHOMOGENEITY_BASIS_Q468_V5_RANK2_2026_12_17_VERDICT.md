# E8-X-INH-BASIS-Q468 · Amendment A4 · Within-family rank-2 ceiling verification (2026-12-17)

## Scope
Amendment A4 to `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`. Step 3
(Option 3) of the three-step follow-up sequence. Direct SVD measurement of the
within-family rank of the Track-3 signature matrix after orthogonalization against
B_0^fam ∪ {ω} = {const, x², y², ω}. All inputs frozen and SHA-256-pinned at run time.

## Pre-registered conjecture (tested)

> For each ≥3-class degree family d of E8-X-GRAV-R2D, after centering and
> orthogonalization against the within-family basis {const, x², y², ω}, the
> Track-3 signature matrix M_sig_resid(d) has **rank 1** at computational
> precision (gate (i): σ₂/σ₁ ≤ 10⁻⁸ strict, ≤ 10⁻⁴ approximate). Combined
> with ω from F_B0 (gate (ii) non-trivial residual) and non-collinearity
> with the signature direction (gate (iii)), the total F_sig + F_B0
> modulo B_0^fam would have dimension exactly 2.

## Verdict: **F_SIG_RANK_GT1**

The conjecture is **refuted on the patch**. Within-family F_sig rank is **not 1**;
it is as high as the residual space allows.

### Per-family measurement

Effective rank of `M_sig_resid(d)` at tolerance 10⁻⁶ · raw σ₁:

| n (family size) | # families | observed `eff_rank` |
| :-- | --: | :-- |
| 3     | 6 | 0 (basis absorbs all signatures) |
| 4     | 5 | 0 |
| 5     | 5 | **1** |
| 6     | 4 | 2 |
| 7     | 4 | 3–4 |
| 8     | 1 | 3 |
| 9     | 1 | 5 |
| 10    | 4 | 6 |
| 11    | 1 | 7 |
| 13    | 1 | 9 |
| 15    | 1 | 11 |
| 16    | 1 | 12 |

The pattern is unambiguous: `eff_rank ≈ max(0, n − 4)` in every family. The
signature content within each family is as **high-rank as the residual space
admits** — the basis {const, x², y², ω} absorbs at most 4 dimensions, and the
remaining signature content occupies the full remaining n − 4 dimensions.

Gate pass counts:

| gate | threshold | families passing | of total |
| :-- | :-- | --: | --: |
| (i) strict (σ₂/σ₁ ≤ 10⁻⁸) | rank-1 strict | 5 | 33 |
| (i) approx (σ₂/σ₁ ≤ 10⁻⁴) | rank-1 approx | 5 | 33 |
| (ii) ω residual ≥ 10⁻⁶ | F_B0 contributes 1 | 28 | 33 |
| (iii) `1 − |cos θ| ≥ 10⁻⁴` | non-collinear | 33 | 33 |

The 5 families that pass gate (i) are all small (n = 5): d ∈ {53, 59, 63, 65, 79}.
In those families, n − 4 = 1, so the residual has at most 1 effective direction
by dimension counting — not a structural rank-1 statement, a trivial consequence
of the basis saturating the family's degrees of freedom.

## What this means — honestly

### The "within-family rank-2 ceiling" of B_1′ and B_2 was a feature-engineering artifact

Across the A1, A2 and A3 runs we repeatedly observed that under B_1′ and B_2, the
extras after orthogonalization against B_0^fam = {const, x², y²} collapsed to
**rank 2** in every ≥3-class family. We framed this as a structural statement
about F_sig + F_B0. A4 shows that framing was wrong.

The **direct SVD measurement** of the signature matrix within each family,
projected against {const, x², y², ω}, shows the remaining signature content is
**full rank** — up to n − 4 dimensions. The 2-D collapse observed under B_1′ and
B_2 was a property of the specific linear combinations of `sig[:, c]` those
feature families built (pc1..pc5, sig_col_l2, sig_col_max, stratified sums,
distinctiveness scalars). Those combinations happened to span only a 2-D subspace
of the available signature content inside each family. They were not spanning
the signature matrix.

B_3's tensor-product cross-terms (q_4 · x_2, q_4 · y_2, q_4 · ω) exercised a
different polynomial family of the signatures and broke the ceiling. That too is
consistent with the A4 finding: the signature content was always there; a
polynomially richer feature family can see more of it.

### The PARTIAL_BASIS verdict on q_6 and q_8 is NOT lower-bounded by a rank obstruction

This is the practical consequence. We cannot claim

> "q_6 and q_8 residual under B_3 is a structural obstruction fixed by a
>  rank-2 ceiling in F_sig + F_B0" —

because that ceiling does not exist. The residual is bounded only by what the
specific polynomial family of sig[:, c]-features in B_3 reaches. Higher-order
polynomial features in sig[:, c] — or, equivalently, the exact Track-3 orbit-sum
identities for m_6 and m_8 that Stage 2 is pre-registered to enumerate — could
in principle close more of the gap.

### What the measurement ACTUALLY proves

The honest structural statement that survives:

> For each ≥3-class degree family d of E8-X-GRAV-R2D, the 276-dimensional
> Track-3 signature column `sig[:, c]` restricted to the d-family carries
> n − 4 independent directions of variation orthogonal to {const, x², y², ω},
> where n is the family size. Equivalently, the map
> `c ↦ sig[:, c]` is **injective** on each family and spans a
> (n − 4)-dimensional affine subspace of ℝ²⁷⁶ after removal of the
> {1, x², y², ω} contribution.

This is still a non-trivial structural fact: it says the signature matrix carries
enough per-class information to **distinguish** every class within a family
beyond the {1, x², y², ω} coordinates, but does so continuously (n − 4 dimensions
of distinguishing variation, matching the family's dimensional capacity exactly).

## Consequence for Steps 2 and the next PR actions

- **Step 3 does not produce the rank-2 ceiling theorem.** We retract the
  conjecture that F_sig + F_B0 modulo B_0^fam has dimension 2 on this patch. The
  empirical ceiling under B_1′/B_2 is a feature-engineering artifact, not an
  algebraic bound.

- **Step 2 Stage 2 (full 6/8-tuple orbit-sum identities) is the clear next step.**
  The full identities will use the complete n − 4 dimensions of signature
  content automatically (not a 2-D linear projection of them). Whether that
  closes q_6 / q_8 to numerical noise is the empirical question Stage 2 answers.

- **No new ceiling claim is appropriate here.** The PARTIAL_BASIS verdict on q_6
  and q_8 stands, but we do **not** describe it as "bounded by a structural
  rank-2 obstruction." It is bounded by the polynomial order of the B_3 feature
  family; higher-order features in sig[:, c] could in principle reduce it
  further.

## Honest summary of the three-step sequence

| Step | Hypothesis | Result |
| :-- | :-- | :-- |
| 1 (A2) | Extra-matrix features (outside the 276-orbit signature matrix) cut q_6 / q_8 residuals. | Confirmed. 55 % / 54 % cuts. Still PARTIAL_BASIS. |
| 2a (A3) | q_6 / q_8 polynomialize in q_4 through walk closure. | WALK_CLOSURE_PARTIAL. Partial closure, residual persists. |
| 3 (A4) | Within-family F_sig + F_B0 ≤ 2 as a structural ceiling. | **Refuted.** The ceiling was a feature-engineering artifact; within-family F_sig is full-rank (n − 4). |

## Reproduction

```
python3 scripts/verify_within_family_rank2.py --seed 20261216
```

Writes
`research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V5_RANK2_<UTC>.{json,log}`.
Needs numpy. < 0.1 s on the cloud workspace. All inputs SHA-256-pinned at run
time.

## Follow-up plan status, updated

- ✅ **Step 1 (Option 2)** — extra-matrix features (A2)
- ✅ **Step 2 Stage 1 (Option 1)** — walk-closure polynomial test (A3)
- ✅ **Step 3 (Option 3)** — rank-2 ceiling verification: **refuted**; feature-
  engineering artifact, not an algebraic bound (A4, this amendment)
- ⏳ **Step 2 Stage 2 (Option 1)** — 6- and 8-tuple orbit-sum identity
  enumeration. Local-run package being prepared next.
