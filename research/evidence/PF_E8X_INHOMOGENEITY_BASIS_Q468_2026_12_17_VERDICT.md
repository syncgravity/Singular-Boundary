# E8-X-INH-BASIS-Q468 — verdict (2026-12-17)

## Domain and scope
Exact local moments m_2..m_8 of the zero-field spinor-walk Dirac operator D_0 on the
infinite E8 → H_4 ⊕ H_4' model set, on the finite class enumeration E8-X-GRAV-R2D
(|x|² ≤ 250, 257 class rows, 255 non-split; 1,109,761 sites; D1 spread ≤ 1.17 × 10⁻¹⁵;
D2 |m_2 − d| ≤ 7.11 × 10⁻¹⁵; E1 count 12,001 at |x|² ≤ 5.09² matches). Pre-continuum:
no Yang–Mills, continuum, OS or mass-gap statement is made.

Guardrails: candidate features are not described as "permanent"; inflation
(M_2 = M_1²) and Track-3 signature features are not described as "local".

## Inputs (SHA-256, frozen)
- PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl       ceb561712821…
- PF_E8X_GRAV_R2D_SUMMARY_2026_12_14.json        40db11c627f5…
- PF_E8X_INVARIANTS_2026_12_14.json              71817e15b22f…
- PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json 5ffd84c97444…
- PF_E8X_INFLATION_EXACT_2026_12_11.json         a1e91e7a8c1e…

## Hypothesis
Boundary (∂W) features, quasiperiodic inflation (M_2 = M_1²) features, and non-local
spectral/entanglement features (Track 3 2I × 2I orbit-signature projections) together
with vertex degree form a basis of inhomogeneity for q_{2k} = m_{2k}/m_2^k,
k ∈ {2, 3, 4}, on this enumeration.

## Verdict
**PARTIAL_BASIS**

### Pooled fits (n = 255 non-split classes)

| target | B_0 R² | B_1 R² | B_0 RMS | B_1 RMS | B_0 max\|res\| | B_1 max\|res\| |
| :----- | -----: | -----: | ------: | ------: | ------------: | ------------: |
| q_4    | 0.9179 | 0.9965 | 4.43e-2 | 9.11e-3 |      1.38e-1  |      2.91e-2  |
| q_6    | 0.9575 | 0.9912 | 1.03e-1 | 4.66e-2 |      5.45e-1  |      3.77e-1  |
| q_8    | 0.9463 | 0.9758 | 3.03e-1 | 2.03e-1 |      2.19e+0  |      1.72e+0  |

B_1 strictly beats B_0 on every target, and all adjusted R² gains are positive. B_0
columns: `const, d, d², |x|², |y_⊥|²` (5). B_1 adds boundary (`ω, 1[ω=0], d·ω, (1-ω)²`),
inflation (`ϕ_shell, |x|² mod ϕ², has_sibling_at_ϕ⁴`), and Track-3 spectral
(`pc1..pc5` of the 276×255 signature matrix columns, `col L2 norm, col nnz, col max`,
and the Track-3 orbit-sum reconstruction `L4_q4_recon = m_4^Track3 / m_2²`) for
16 extra columns (total k = 21).

Residual is not reduced to numerical noise on any q_{2k}, so the "complete basis
candidate" bar is not reached. The gap grows with moment order (q_4 residual RMS
9.1 × 10⁻³ → q_8 residual RMS 2.0 × 10⁻¹), consistent with the R2D within-degree
pooled ρ progression reported in E8-X-GRAV-R2D.

### Per-matched-degree stratified (≥3 classes, 33 degrees)
Within each family `d` and `d²` are constant (correctly dropped), so B_0^fam reduces
to {const, x2, y2}. Within-family extras after orthogonalization against B_0^fam
reach `extras_capacity = min(n − 3, n_extras)` in **every family** — no rank
deficit. B_1^fam saturates each family's remaining degrees of freedom and fits the
3 q_{2k} to machine precision (RMS between 1.6 × 10⁻¹⁶ and 9.6 × 10⁻¹³). This is
saturation, not evidence of basis completeness: with 16 extras and typically
3–18 classes per family, the within-family system is designed to be solvable; the
diagnostic it answers is the collinearity one, and the answer is **no collinearity
collapse inside families**.

### Collinearity (pooled VIF on B_1)
`pc1, omega, sig_col_l2, sig_col_max` all VIF > 4 500 — they encode the same
distance-to-∂W direction and are nearly collinear in the pooled table. `d, d²,
d·omega, (1-ω)², y2, pc2` all VIF > 170. Low-VIF columns: `phi_shell (3.8),
x2 (3.4), sibling_phi4 (1.3), omega_eq_0 (1.2), x2_mod_phi2 (1.2)`. The real extra
*dimensions* in B_1 beyond B_0 are smaller than the column count suggests; a compact
basis variant would prune pc1 and the signature-column summaries in favour of `omega`
alone.

Classification against the pre-registered **CONFOUNDED_NO_STRATA** rule:
0 / 33 families show the extras rank dropping below (cap − 2). Not confounded.

## What this does NOT establish
- No continuum limit, no OS positivity, no mass gap.
- No scale-invariant refinement along the ϕ-ladder: the R2D block table shows
  N/R⁴ fluctuating inside 17.46 – 19.20 across the 10 blocks (|x|² ≤ 25 .. 250),
  last-four spread ±2.76% of the mean, `completeness.stable = False`; see Workstream 2
  in the evidence JSON for the ladder.
- No proof that the enumeration is exhaustive beyond |x| = 5.09 (R2D's own disclaimer).
- No closed form in φ: the residual on q_6 and q_8 is well above any numerical-noise
  threshold.

## Reproduction
```
python3 scripts/run_inhomogeneity_basis_q468.py --seed 20261216
```
Writes `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_<UTC>.{json,log}`. Takes
< 1 s on the cloud workspace. Needs numpy only. All inputs are frozen; the SHA-256s
are recorded in the evidence JSON and compared at run time.
