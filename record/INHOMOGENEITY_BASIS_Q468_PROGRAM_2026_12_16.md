# Inhomogeneity basis for q_4, q_6, q_8 on the infinite E8 model set — pre-registration (2026-12-16)

## Scope and guardrails (fixed before any run; may be amended only in-file with a dated note)

**Domain.** Exact local moments (m_2, m_4, m_6, m_8) of the zero-field spinor-walk
Dirac operator D_0 on the **infinite** E8 → H_4 ⊕ H_4′ model set, as already enumerated
and verified by E8-X-GRAV-R2D (|x|² ≤ 250, 257 class-moment rows, 1,109,761 sites,
D1 spread ≤ 1.17e-15, D2 |m_2 − d| ≤ 7.1e-15). No patch truncation of the window rule.

**Pre-continuum.** Results are finite-patch algebraic identities about a finite class
enumeration of the infinite model set. We do NOT claim Yang–Mills existence, a
continuum limit, OS positivity, a mass gap, or asymptotic invariance. Terminology
guardrails inherited from the user's 2026-12-16 directive:

- the candidate features are NOT described as "permanent" (no asymptotic/infinite lock-in is proved),
- quasiperiodic inflation (M_2 = M_1²) is NOT described as "local" (inflation is global/scale-stepped),
- spectral / window-overlap features (Track 3 signatures) are NOT described as "local" (they couple non-locally across shells and ∂W).

## Hypothesis under test

> Acceptance-window boundary features (∂W), quasiperiodic inflation features (M_2 = M_1²
> orbit/shell scaling), and non-local spectral/entanglement features (Track 3 2I × 2I
> orbit-signature projections) leave measurable structural signatures that may, together
> with vertex degree d, establish a complete basis of inhomogeneity for the normalized
> higher moments q_{2k} = m_{2k} / m_2^k, k ∈ {2, 3, 4}, on the finite class enumeration
> of the infinite E8 model set recorded in E8-X-GRAV-R2D.

## Inputs (frozen SHA-256; no re-enumeration)

- `research/evidence/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl` — 257 per-class rows
  (x², y², ω, degree, n_sites, split, m_2..m_8, q_4..q_8, rep_spread, m_2 − d).
- `research/evidence/PF_E8X_GRAV_R2D_SUMMARY_2026_12_14.json` — block table, bands,
  family sizes, S1/S2 tests, completeness audit.
- `research/evidence/PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json` — 276 × 255
  signature matrix, INVARIANTS-indexed; 104 distinct signature rows, rank 95 over ℝ;
  Track 3 orbit-sum identity verified at 7.2e-16 on all 255 classes.
- `research/evidence/PF_E8X_INVARIANTS_2026_12_14.json` — the 255 non-split class table
  used as the Track 3 column index (status reproduced at run time).
- `research/evidence/PF_E8X_INFLATION_EXACT_2026_12_11.json` — M_1 Fibonacci recurrence
  (M_1² = M_1 + I) on the E8 icosian lattice, charpoly (x² − x − 1)⁴, det 1,
  integral inverse.

A hash of each input is written into the evidence file so a re-run on altered inputs is
rejected.

## Feature sets

Keys are per-class rows. All features are deterministic functions of the stored class
record; no new enumeration.

- **B_0 (baseline).** The minimal degree/radial basis against which the spec asks for
  comparison.
  Columns: `1, d, d², |x|², |y_⊥|²`.

- **B_1 (candidate basis).** B_0 plus three groups:
  1. **Boundary (∂W).** `ω, 1[ω = 0], (d · ω), (1 − ω)²` — exact Voronoi depth ω =
     depth(y)/r_in (clipped at 0), the boundary indicator (B0 locus), a degree-weighted
     interior/boundary interaction, and the squared interior gap.
  2. **Inflation (M_2 = M_1²).** `ϕ_shell := ⌊log_ϕ(max(|x|, 1))⌋, (|x|² mod ϕ²),
     1[∃ sibling at ϕ-inflated shell]` — the ϕ-shell index, the |x|² residual modulo
     the inflation step, and a one-hot flag for whether the class has a sibling in the
     ϕ²-scaled shell (|x|² · ϕ⁴ within tolerance 1e-4 of another class's |x|²).
  3. **Non-local spectral / window-overlap (Track 3).** The INVARIANTS-indexed column
     sig[:, c] ∈ ℝ^104 of the Track 3 L4 signature matrix (104 distinct rows after
     orbit collapse). Two projection modes are evaluated side by side:
     (a) `pc1…pc5` — the first five principal components of sig (recentred by class);
     (b) `L4_m4 := Σ_O w(t_O) · |O| · sig[O, c] / n_sites(c)` — the Track 3 orbit-sum
     reconstruction of m_4(y), rescaled by 1/m_2(y)² to expose q_4 directly (and the
     analogous shell-coupled ratios for q_6, q_8).

## Diagnostics

- `R²`, adjusted `R²`, RMS of residual, max |residual|, per target q_{2k}.
- Variance Inflation Factor (VIF) for every column of B_1; flag any column with VIF ≥ 10.
- **Exact-degree stratification.** For each degree d with ≥ 3 classes (33 degrees in
  R2D), fit B_0 and B_1 independently and report within-family R², RMS, max |residual|;
  if the exact-degree stratum of B_1 shrinks to the minimum (1 class per family, or
  collinear within-family), flag the result `NO_STRATA`.
- **Pure gauge-null.** Columns with a stored column-wise null vector (d ≡ 120 single
  class, origin) are excluded from the stratified fit and reported separately.

## Pre-registered verdict labels (exact wording, locked before run)

- **BASIS_COMPLETE_CANDIDATE** — B_1 reduces unexplained residual variance in q_4, q_6
  and q_8 to numerical noise (RMS residual ≤ 10^-10 and max |residual| ≤ 10^-8)
  **across all 33 matched-degree families with ≥ 3 classes**, with no flagged
  collinearity on the chosen inflation / spectral columns (every retained column's VIF
  < 10 inside at least one family stratum).
- **PARTIAL_BASIS** — B_1 strictly beats B_0 on out-of-fold R² and within-tie explained
  variance for every q_{2k}, within matched-degree families, but statistically /
  algebraically significant residual variance remains
  (OLS residual RMS > 10^-6 on at least one q_{2k}).
- **CONFOUNDED_NO_STRATA** — Collinearity prevents separating the candidate features
  from `d` and shell labels on the enumerated set. Triggered if the within-family
  rank of B_1's extra columns drops below `n_extra_cols − 2` on at least half of the
  ≥ 3-class families, or the ϕ-shell index and Track 3 PC1 are collinear with the
  centred `d`-residual to rank deficiency.

## Workstream 2 — multi-radius inflation / scaling check (M_2 = M_1²)

Reuses the N/R⁴ block table and family statistics from the existing R2D summary and the
rg_inflation_m2 campaign; no new sweep is launched. The question tracked is whether
block-to-block N/R⁴ fluctuations persist or narrow across ϕ-blocks on the
already-recorded ladder, without relaxing any prior KPM / validation gate. Report is
observational only; it does not change any prior verdict.

## Out of scope for this run

- No attempt at a Bałaban-style continuum limit, OS reflection positivity, mass-gap
  statement or RG flow of a gauge coupling.
- No new Markov-chain or HMC pilot; the p5 campaign (Stage 1 bound 0.6–1.4% at R = 2.0)
  stands unchanged.
- No new ledger row for `e8-quasicrystal` claims that would upgrade any open gate.

## Deliverables

- `scripts/run_inhomogeneity_basis_q468.py` — the script (numpy + scipy only, pinned
  SEED 20261216). Writes an evidence JSON and a log alongside the existing R2D files.
- `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_2026_12_16.{json,log}` — the
  structured result: per-class table, B_0 vs B_1 collinearity and residual table,
  per-degree-family residuals, exact verdict label.
- One ledger row (`E8-INH-BASIS-Q468`) recording the exact domain, the input SHA-256s,
  the three negative/confounded/positive strata, and the explicit pre-continuum scope.
- `build_record.py --check`, `verify_knowledge_graph.py`, `verify_local_links.py` all
  exit 0 before merge.
