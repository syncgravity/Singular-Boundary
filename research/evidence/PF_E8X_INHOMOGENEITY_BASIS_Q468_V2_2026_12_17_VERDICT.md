# E8-X-INH-BASIS-Q468 · Amendment A1 · B_1′ verdict (2026-12-17)

## Scope
Amendment A1 to `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`. Strictly
extends B_1 with 17 new columns, all deterministic functions of the frozen Track-3
and R2D inputs. No new enumeration. Same pre-registered verdict labels and
thresholds. Same guardrails (not "permanent"; inflation and spectral features not
"local"). Same domain: E8-X-GRAV-R2D (255 non-split classes, |x|² ≤ 250).

## B_1′ = B_1 ∪ 17 columns

- **Orbit-size-stratified raw sums (6):** `S_size_{120, 1440, 2400, 3600, 7200, 14400}[c]`
  = sum of `sig[O, c]` over orbits of each size.
- **Normalized per-orbit multiplicity, stratified (6):** `N_size_s[c] = S_size_s[c] / s`
  — per-tuple expected overlap at each orbit size.
- **Orbit-weighted moment PROXIES for q_6, q_8 (3):**
  `orbit_moment_proxy_M2_sig[c] = Σ_O |O|·sig[O,c]²`,
  `…_M3_sig[c] = Σ_O |O|·sig[O,c]³`,
  `…_log1p_M2[c] = log(1 + M2_sig/n_sites(c))`.
  **Labelled proxies**, not Track-3 identities. The closed-form Track-3 orbit-sum
  identity we have is for m_4 only (Phase 2). 6-tuple / 8-tuple orbit enumerations
  are not in-repo.
- **Within-degree-family signature distinctiveness (3):**
  `sig_sib_L2_min[c]`, `sig_sib_L2_mean[c]`, `sig_cos_to_centroid[c]`.
  0 by convention for singleton-degree families.

Total k = 21 + 17 = 38.

## Pooled fits (n = 255, k_B0 = 5, k_B1 = 21, k_B1′ = 38)

| target | B_0 R² | B_1 R² | **B_1′ R²** | B_0 RMS | B_1 RMS | **B_1′ RMS** |
| :----- | -----: | -----: | ----------: | ------: | ------: | -----------: |
| q_4    | 0.9192 | 1.0000 | **1.0000**  | 4.39e-2 | 1.17e-15 | **4.73e-15** |
| q_6    | 0.9576 | 0.9932 | **0.9944**  | 1.03e-1 | 4.12e-2 | **3.74e-2** |
| q_8    | 0.9465 | 0.9776 | **0.9812**  | 3.02e-1 | 1.95e-1 | **1.79e-1** |

## Verdict: PARTIAL_BASIS (q_4 excluded as TRACK3_IDENTITY)

B_1′ strictly beats B_1 pooled on both q_6 and q_8 (adjusted R² 0.9926 → 0.9933 and
0.9756 → 0.9777). The improvement is small (~0.1 pp on q_6, ~0.2 pp on q_8). The
residual RMS does not approach numerical noise: q_6 at 3.74 × 10⁻² and q_8 at
1.79 × 10⁻¹ remain well above the 10⁻⁶ BASIS_COMPLETE_CANDIDATE threshold. The
moment-proxy and orbit-stratified features provide genuine but modest additional
pooled signal.

q_4 is TRACK3_IDENTITY via `L4_q4_recon` (Phase-2 identity at 7.2 × 10⁻¹⁶). Not a
basis-completeness statement.

### A sharp within-family structural finding

Inside every degree family with cap ≥ 2, the 33 B_1′ extras (after per-family
variance filtering) collapse to **rank 2** after orthogonalization against
B_0^fam = {const, x2, y2}:

```
d      n   cap  rank
46    10    7    2
49    10    7    2
50    11    8    2
52    16   13    2
54    13   10    2
58    15   12    2
...
```

11 of 33 families have cap ≥ 5 and rank = 2 — enough to trigger the
CONFOUNDED_NO_STRATA diagnostic locally on those 11 (33 %). The 50 %-of-families
threshold the pre-registration locked is not reached, so the pooled verdict
remains PARTIAL_BASIS. But the **within-family rank-2 ceiling** is itself a real
algebraic finding worth recording:

> Inside each degree family, all 17 new B_1′ orbit-stratified /
> moment-proxy / distinctiveness features span the **same 2-dimensional
> affine subspace** of the within-family column space. Adding further
> orbit-weighted projections of `sig[:, c]` cannot increase this
> within-family rank, because the within-family variation of the signature
> columns is itself 2-dimensional after orthogonalizing against `(x², y²)`.

This is consistent with the pooled finding that the pc1/omega/sig_col_l2/sig_col_max
cluster is one dominant direction — the pooled multi-dimensional structure of the
signature matrix arises from **across-family** variation in (x², y², d), not
within-family variation.

### Collinearity (pooled VIF on B_1′)

As expected, the 12 orbit-stratified sums `S_size_*` and `N_size_*` each report
VIF → ∞ (they are linear combinations of the same `col_vec` columns that already
feed `pc1..pc5`, `sig_col_l2`, `sig_col_max`). The moment proxies M2_sig, M3_sig,
log1p_M2 have VIF 16 – 293. The distinctiveness features `sig_cos_to_centroid`
and `sig_sib_L2_*` are the lowest-VIF additions (1.4 – 4.8), i.e. the most
independent new information.

## What this says about the hypothesis

**B_1′ does not close q_6 or q_8 to numerical noise.** The marginal improvement over
B_1 (≈ 0.1–0.2 pp in adjusted R²) is real but modest. The within-family rank-2
ceiling says that **further orbit-weighted projections of the existing Track-3
signature matrix will not, by themselves, close q_6/q_8**. Closing the gap
plausibly requires either:

- a **true** Track-3-style closed-form identity for m_6 and m_8 (requiring
  6-tuple and 8-tuple orbit enumerations currently not in the repo), analogous to
  the Phase-2 m_4 identity that gave the q_4 tautology;
- additional structural features outside the 276-orbit signature matrix (e.g., shell
  index of the ϕ-inflation image class, degree-of-degree family centroid moments);
- a confirmation that the within-family rank-2 ceiling is an exact algebraic
  statement (not a numerical artifact), which would promote PARTIAL_BASIS to a
  bounded obstruction with a definite structural source.

None of those are launched in this PR.

## Reproduction
```
python3 scripts/run_inhomogeneity_basis_q468.py --seed 20261216 --variant B1prime
```
Writes `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V2_<UTC>.{json,log}`. Takes
< 1 s on the cloud workspace. Needs numpy only. All inputs SHA-256-pinned at run time.
