# E8-X-INH-BASIS-Q468 · Amendment A3 · B_3 verdict (2026-12-17)

## Scope
Amendment A3 to `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`. Stage 1 of
Step 2 (Option 1) of the three-step follow-up sequence. Strictly extends B_2 with
10 walk-closure columns that encode the hypothesis "q_6 and q_8 are polynomial
functions of q_4 through the Track-3 Phase-2 m_4 identity". Same domain, same
pre-registered verdict labels, same guardrails. Pre-registration also includes the
Stage-2 full 6-tuple / 8-tuple orbit-sum identity ansatz; Stage 2 is **not run** in
this session (combinatorial scale ~10⁷ / 10⁹ sum-zero tuples before orbit reduction).

## B_3 = B_2 ∪ 10 walk-closure columns

All features deterministic in the frozen inputs. The key pivot is that
`L4_q4_recon = q_4` at Phase-2 identity precision (7.2 × 10⁻¹⁶), so every column
below is a closed-form Track-3 object (not a proxy):

- **Polynomial in q_4 (3):** `q4_recon, q4_recon_sq, q4_recon_cu`.
- **q_4 crossed with B_0 (5):** `q4_times_d, q4_times_d2, q4_times_x2, q4_times_y2,
  q4_times_omega`.
- **Wick-like m_2 products (2):** `m2_times_q4 = d·q_4, m2_times_q4_sq = d·q_4²`.

Total k = B_2 (71) + 10 = **81 columns before de-collinearization**. After the
column-pivoted QR filter, 64 kept / 17 dropped (strata and shell cols newly
subsumed by the q_4 cross-terms).

## Pooled fits (n = 255, scale-invariant lstsq)

| target | B_0 R² | B_1 R² | B_1′ R² | B_2 R² | **B_3 R²** | B_0 RMS | B_1 RMS | B_1′ RMS | B_2 RMS | **B_3 RMS** |
| :----- | -----: | -----: | ------: | -----: | ---------: | ------: | ------: | -------: | ------: | ----------: |
| q_4    | 0.9192 | 1.0000 | 1.0000  | 1.0000 | **1.0000** | 4.39e-2 | 1.17e-15 | 4.73e-15 | 1.80e-15 | **~e-15** |
| q_6    | 0.9576 | 0.9932 | 0.9944  | 0.9989 | **0.9994** | 1.03e-1 | 4.12e-2 | 3.74e-2  | 1.67e-2 | **1.25e-2** |
| q_8    | 0.9465 | 0.9776 | 0.9812  | 0.9960 | **0.9978** | 3.02e-1 | 1.95e-1 | 1.79e-1  | 8.30e-2 | **6.06e-2** |

B_3 **strictly beats B_2** on q_6 (RMS cut 25%) and q_8 (RMS cut 27%). Max |res|
cut by 10% (q_6: 7.30e-2 → 6.54e-2) and 11% (q_8: 3.84e-1 → 3.41e-1). Residual
stays above the 1e-6 BASIS_COMPLETE_CANDIDATE threshold. q_4 unchanged
(TRACK3_IDENTITY).

### Walk-closure verdict: **WALK_CLOSURE_PARTIAL**

B_3 strictly beats B_2 on both q_6 and q_8, but neither target reaches
numerical-noise residual. Walk closure through the Phase-2 m_4 identity captures
real additional structure — approximately 25% of the remaining q_6 and q_8
variance at B_2 — but **not all of it**. The remaining residual (RMS 1.25e-2 on
q_6 and 6.06e-2 on q_8) lives in a space that no polynomial-in-q_4 construction
built from `L4_q4_recon` can reach. This is the signature of a **genuinely
connected** higher-walk content that would need a true Track-3-style orbit-sum
identity for m_6 and m_8 to resolve.

## Pure-polynomial-in-q_4 diagnostic (q_6 and q_8 vs orders 1–3)

A direct test of "q_{2k} is polynomial(q_4)" — no B_0, no B_2, no B_3 extras:

| target | order 1 R² | order 2 R² | order 3 R² | order 2 RMS | order 3 RMS |
| :----- | ---------: | ---------: | ---------: | ----------: | ----------: |
| q_6    | 0.9611     | 0.9860     | 0.9860     | 5.90e-2     | 5.90e-2     |
| q_8    | 0.8829     | 0.9586     | 0.9592     | 2.66e-1     | 2.64e-1     |

The signal **saturates at order 2** on both q_6 and q_8. Order 3 adds essentially
zero. Interpretation: q_6 ≈ a_0 + a_1·q_4 + a_2·q_4² + residual, and the residual
(RMS 5.9e-2 for q_6, 2.6e-1 for q_8) is exactly what the extra-matrix and
walk-closure B_3 features then compress to 1.25e-2 and 6.06e-2 pooled — but no
further. The order-3 flatness means the **irreducible non-polynomial q_4 content
of q_6 and q_8 is not a higher-order polynomial-in-q_4 phenomenon**.

## Within-family rank-2 ceiling: **SHATTERED under B_3**

Previously, under B_1′ and B_2, the 17–50 extras after orthogonalization against
B_0^fam = {const, x_2, y_2} collapsed to rank 2 in essentially every degree
family — a persistent 2-D ceiling under two independent extension directions.
Under B_3, the within-family stratified fit now reaches **RMS ~10⁻¹⁵ in every
family with cap > 0**, saturating each family's remaining degrees of freedom.

The mechanism: B_3's walk-closure cross-terms `q_4·x_2, q_4·y_2, q_4·ω` are
**linearly independent** of {const, x_2, y_2, ω} inside each family, because q_4
itself varies across siblings sharing a degree (different (x², y², ω) coordinates
give different q_4 values via the Phase-2 identity). These cross-products are the
first features we have introduced that mix the signature-derived scalar q_4 with
the within-family (x², y²) frame.

**Sharpened structural statement.** The within-family rank-2 ceiling observed
under B_1′ and B_2 was a ceiling specifically for features that factor cleanly as
*"signature-only" × "B_0-only"*. Once a feature product mixes the two — e.g.
q_4·x_2 — it breaks the ceiling. The B_1′ / B_2 extras all satisfy this clean
factorization, which is why they capped at 2 (one per factor family, roughly).
B_3 is the first of our variants that violates the factorization explicitly.

This is a candidate for an **exact algebraic theorem**:

> Let F_sig denote the real vector space of class-scalars built from
> {sig[:, c], L4_q4_recon} alone (polynomials and rational combinations) and
> F_B0 denote the real vector space of class-scalars built from {d, x², y², ω}
> alone. Then within each degree family of the frozen E8-X-GRAV-R2D enumeration,
> after orthogonalization against B_0^fam = {const, x², y²}, the sum
> F_sig + F_B0 has dimension exactly **2** on this patch.

Only features in `F_sig · F_B0` (the tensor product, containing products like
q_4·x_2) raise this dimension. B_3 is the first variant that exercises the tensor
product directly. This is the exact target for Step 3 (Option 3).

## What this says about Step 2

- **Walk closure through m_4 moves the needle, but does not close q_6 or q_8.** The
  Phase-2 identity captures 25–27% of the remaining residual as additional
  polynomial content in q_4; the rest is structurally outside any construction
  built from m_4 alone.

- **A true 6-tuple / 8-tuple orbit-sum identity remains the natural next step.**
  Stage 2 of A3 pre-registers the ansatz, its gates (P1 count, P2 identity at
  ≤ 1e-14 relative error, P3 signature-collapse count), and the combinatorial scale
  (~10⁷ sum-zero 6-tuples, ~10⁹ sum-zero 8-tuples before orbit reduction). Stage 2
  is not run in this session.

- **The within-family rank-2 ceiling is confirmed as a structural statement about
  the (F_sig + F_B0) decomposition**, not a feature-engineering artifact. This is
  Option 3's target.

## What this does NOT establish

- No continuum limit, OS positivity, or mass gap.
- No basis completeness for q_6 or q_8 — WALK_CLOSURE_SUFFICIENT not reached.
- No execution of the Stage-2 6/8-tuple orbit-sum enumeration.
- No proof of the (F_sig + F_B0) rank-2 statement — it is a conjecture informed
  by the empirical data.

## Reproduction

```
python3 scripts/run_inhomogeneity_basis_q468.py --seed 20261216 --variant B3
```

Writes `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V4_<UTC>.{json,log}`.
Needs numpy + scipy. All inputs SHA-256-pinned at run time. < 1 s on the cloud
workspace.

## Next step

**Step 3 (Option 3):** algebraic characterization and proof of the within-family
rank-2 ceiling under the (F_sig + F_B0) decomposition. The Stage-1 walk-closure
run makes the ceiling statement much sharper: the ceiling is exactly the
dimension of F_sig + F_B0 modulo B_0^fam within each degree family. If this
dimension equals 2 exactly on the patch, we have a bounded obstruction with a
definite algebraic source — upgrading the PARTIAL_BASIS verdict from an
observation to a theorem on the frozen enumeration.
