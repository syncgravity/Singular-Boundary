# E8-X-INH-BASIS-Q468 — verdict (2026-12-17; revised after solver fix)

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
- PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json         c163079bf57d… *(orbit sizes, needed by B_1′)*

## Solver fix (2026-12-17)
First pass used a ridge-conditioned OLS. Switched to a scale-invariant lstsq (column
L2 normalization → SVD solve → unscale). The previous ridge was shrinking the
`L4_q4_recon` coefficient away from 1 and hiding a Track-3 identity (see below).
Revised numbers below supersede the first-pass V1 report. No change to features,
inputs, pre-registration, or verdict labels.

## Hypothesis
Boundary (∂W) features, quasiperiodic inflation (M_2 = M_1²) features, and non-local
spectral/entanglement features (Track-3 2I × 2I orbit-signature projections) together
with vertex degree form a basis of inhomogeneity for q_{2k} = m_{2k}/m_2^k,
k ∈ {2, 3, 4}, on this enumeration.

## Pooled fits (n = 255 non-split classes, B_0 = 5 cols, B_1 = 21 cols)

| target | B_0 R² | B_1 R² | B_0 RMS | B_1 RMS | status |
| :----- | -----: | -----: | ------: | ------: | :----- |
| q_4    | 0.9192 | **1.0000** | 4.39e-2 | **1.17e-15** | **TRACK3_IDENTITY** |
| q_6    | 0.9576 | 0.9932 | 1.03e-1 | 4.12e-2 | residual remains |
| q_8    | 0.9465 | 0.9776 | 3.02e-1 | 1.95e-1 | residual remains |

## Verdict: PARTIAL_BASIS (q_4 excluded as identity)

### Why q_4 is TRACK3_IDENTITY, not basis completeness
`L4_q4_recon := m_4^{Track3} / m_2²` is a column of B_1. The Track-3 Phase-2
orbit-sum identity verifies `m_4^{Track3} = m_4` to 7.2 × 10⁻¹⁶ on **all 255 classes**
(Phase-2 gate `q2` in `PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json`). So
`L4_q4_recon = q_4` at machine precision. An OLS fit of q_4 against any basis
containing that column is tautologically perfect. This does not say the candidate
basis spans q_4 — it says Track-3 Phase-2 already does, and the regression is
rediscovering that identity. q_4 is reported as `TRACK3_IDENTITY` and excluded from
the basis-completeness check.

### q_6 and q_8 (the real tests)
B_1 strictly beats B_0 on both: adjusted R² 0.9568 → 0.9926 (q_6) and 0.9454 → 0.9756
(q_8). Residual RMS stays above 1e-6 on both, so BASIS_COMPLETE_CANDIDATE does not
fire. Max |residual| remains at 2.94e-1 (q_6) and 1.46 (q_8). The signal grows with
moment order — consistent with the R2D within-degree pooled ρ progression already in
the ledger (E8-X-GRAV-R2D).

### Per-matched-degree stratified (≥3 classes, 33 families)
Inside each degree family, `d` and `d²` are constant and dropped; B_0^fam reduces to
{const, x2, y2}. The B_1 extras after orthogonalization against B_0^fam reach
`extras_capacity = min(n − 3, n_extras)` in **every** family (0 / 33 rank deficit,
0 % flagged). CONFOUNDED_NO_STRATA does not fire for B_1.

### Collinearity (pooled VIF on B_1)
A tight cluster {omega, d_omega, pc1, d², sig_col_max, sig_col_l2} all VIF > 7 000 —
they encode the same distance-to-∂W direction. Low-VIF columns are the inflation
features (`phi_shell`, `sibling_phi4`, `x2_mod_phi2`), the boundary indicator
(`omega_eq_0`), and the orthogonalized PCs (`pc3..pc5`). A compact basis variant
could prune to a much smaller effective dimension (ω plus a few PCs) without loss.

## What this does NOT establish
- No continuum limit, OS positivity or mass gap.
- No basis completeness for q_6 or q_8 — see B_1′ amendment for the next step.
- No scale-invariant refinement along the ϕ-ladder (Workstream 2 in the evidence
  JSON: N/R⁴ stays in 17.46 – 19.20 across 10 blocks, last-four within ±2.76 %, 
  `completeness.stable = False`).

## Reproduction
```
python3 scripts/run_inhomogeneity_basis_q468.py --seed 20261216 --variant B1
```
Writes `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_<UTC>.{json,log}`. Takes
< 1 s on the cloud workspace. Needs numpy only. All inputs SHA-256-pinned at run time.

For the B_1′ amendment (Track-3 orbit-stratified, moment-proxy, and within-family
distinctiveness features), see
`PF_E8X_INHOMOGENEITY_BASIS_Q468_V2_2026_12_17_VERDICT.md` and
the Amendment A1 section of `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`.
