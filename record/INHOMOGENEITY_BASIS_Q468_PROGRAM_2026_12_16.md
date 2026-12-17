# Inhomogeneity basis for q_4, q_6, q_8 on the infinite E8 model set — pre-registration (2026-12-16)

## Scope and guardrails (fixed before any run; may be amended only in-file with a dated note)

**Domain.** Exact local moments (m_2, m_4, m_6, m_8) of the zero-field spinor-walk
Dirac operator D_0 on the **infinite** E8 → H_4 ⊕ H_4′ model set, as already enumerated
and verified by E8-X-GRAV-R2D (|x|² ≤ 250, 257 class-moment rows, 1,109,761 sites,
D1 spread ≤ 1.17e-15, D2 |m_2 − d| ≤ 7.1e-15). No patch truncation of the window rule.

**Pre-continuum.** Results are finite-patch algebraic identities about a finite class
enumeration of the infinite model set. We do NOT claim Yang–Mills existence, a
continuum limit, OS positivity, a mass gap, or asymptotic invariance. Terminology
guardrails:

- Any algebraic invariance reported here is **patch-level / frozen-enumeration
  invariance**. We do not use "permanent" — that would suggest an asymptotic or
  infinite-scale lock-in which the finite class enumeration cannot prove.
- Quasiperiodic inflation (M_2 = M_1²) is described as a **global, scale-stepped
  map** on the model set — not "local". It moves whole shells of the enumeration
  in one step.
- Track-3 window-overlap / entanglement features are described as **non-local,
  four-window intersection descriptors** — they couple class content across shells
  and ∂W via the simultaneous constraint W ∩ (W − s_1) ∩ (W − s_2) ∩ (W − s_3),
  not a neighborhood of a single site.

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

---

## Amendment A1 (2026-12-17): B_1′ extension — orbit-stratified, moment-proxy, and
## within-family distinctiveness features

**Motivation.** B_1 reaches PARTIAL_BASIS on the pooled fit but leaves RMS 4.7 × 10⁻²
on q_6 and 2.0 × 10⁻¹ on q_8. The B_1 spectral block uses only the first five PCs of
the signature matrix and three scalar summaries. The three groups below strictly
extend B_1 with features drawn directly from the Track-3 orbit-size histogram and the
within-degree neighborhood structure of the signature matrix, without any new
enumeration.

**B_1′ = B_1 ∪ {17 new columns}**, all deterministic functions of the frozen inputs:

- **Orbit-size-stratified signature sums (6 columns).** The 276 orbits partition into
  six size strata `s ∈ {120, 1440, 2400, 3600, 7200, 14400}` with counts
  `{18, 84, 24, 12, 132, 6}`. For each stratum, `S_s[c] = Σ_{O : |O| = s} sig[O, c]`.
  Small-orbit strata carry the sharpest symmetry weight per tuple; large-orbit strata
  carry the diffuse contribution.
- **Normalized per-orbit multiplicity, stratified (6 columns).** `N_s[c] = Σ_{O : |O| = s}
  sig[O, c] / s`. The per-tuple expected overlap at each orbit size — invariant to
  how many G-images one orbit casts.
- **Orbit-weighted moment PROXIES for q_6, q_8 (3 columns).** We do NOT have a
  closed-form Track-3 orbit-sum identity for m_6 or m_8 (those would require
  enumerating sum-zero 6-tuples and 8-tuples of E₈ roots, ≫ 10⁸ tuples, not
  in-repo). We therefore name the following as **proxies**, not identities:
    - `M2_sig[c] := Σ_O |O| · sig[O, c]²`
    - `M3_sig[c] := Σ_O |O| · sig[O, c]³`
    - `log1p_M2[c] := log(1 + M2_sig[c] / n_sites(c))`
  These are higher statistical moments of the 4-walk signature distribution weighted
  by orbit size; any correlation with q_6, q_8 is an empirical observation about the
  4-walk distribution, not a Track-3 identity statement about m_6, m_8.
- **Within-degree-family signature distinctiveness (3 columns).** For each class `c`
  with degree `d`, let `siblings(c) := {c′ : degree(c′) = d, c′ ≠ c}` on the enumerated
  patch.
    - `sig_sib_L2_min[c] := min_{c′} ‖sig[:, c] − sig[:, c′]‖_2`
    - `sig_sib_L2_mean[c] := mean_{c′} ‖sig[:, c] − sig[:, c′]‖_2`
    - `sig_cos_to_centroid[c] := cosine(sig[:, c], mean_{c′ ∈ siblings(c) ∪ {c}} sig[:, c′])`
  These are 0 by convention for the 15 singleton-degree families (no siblings).

**No change** to B_0, to verdict labels, or to the guardrails. The verdict rule is
applied to B_1′ with the SAME thresholds. CONFOUNDED_NO_STRATA still fires on
rank-deficit ≥ 50% of ≥3-class families; BASIS_COMPLETE_CANDIDATE still requires
pooled RMS ≤ 1e-10 and max|res| ≤ 1e-8 on every q_{2k}. The amendment adds columns,
not thresholds.

**Honest scope reminder.** The q_6 / q_8 "moment proxies" are called that because
the closed-form Track-3 identity we have is for m_4 only. Using them as regressors is
legitimate statistical signal; calling the extension a "closed-form Track-3
reconstruction for q_6 / q_8" would be an overclaim. The evidence file labels them
`orbit_moment_proxy_*` to prevent drift in later sessions.

**Expected addition to deliverables.**
- Extended run of `run_inhomogeneity_basis_q468.py --variant B1prime`.
- `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V2_2026_12_17.{json,log,VERDICT.md}`.
- In-place amendment to the existing ledger row `E8-INH-BASIS-Q468` (B_1′ result
  appended under Amendment A1), not a new row.

---

## Amendment A2 (2026-12-17): B_2 extra-matrix extension — extra-matrix structural
## descriptors beyond the 276-orbit signature matrix

**Motivation.** B_1 and B_1′ both hit the pre-registered PARTIAL_BASIS verdict on
q_6 and q_8, with B_1′ showing a within-family rank-2 ceiling in the Track-3
signature projections. The ceiling says further orbit-weighted projections of the
same 276 × 255 signature matrix cannot close the gap alone. Step 1 of the three-step
follow-up plan is to extend with **extra-matrix** structural descriptors — features
that come from the existing class and patch structure but **not** from projections
of `sig[O, c]`.

**B_2 = B_1′ ∪ {33 new columns}**, grouped as:

- **(A) Neighborhood-degree summary statistics (11 columns)**, already stored in
  `PF_E8X_INVARIANTS_2026_12_14.json` and never used in B_1 / B_1′:
  `nb1_mean, nb1_std, nb1_min, nb1_max, nb1_fracdW, nb1_omega,
   nb2_count, nb2_mean, nb2_std, nb2_fracdW, nb2_omega`.
  These are summary statistics of the first- and second-neighbor degree and ω
  distributions per class, computed from the model-set graph adjacency — a
  genuine extra-matrix signal.

- **(B) Local graph / Hessian curvature (5 columns)**, also from INVARIANTS:
  `gap2, ncontact, p12, p60, med`. Local scalar-Laplacian spectral-gap and contact
  features; structural neighborhood descriptors independent of the signature matrix.

- **(C) ϕ-inflation image & lineage descriptors (6 columns)**, computed from the
  frozen class table:
    - `phi_fwd_image_exists[c]` = 1 if ∃ c′ with `|x²(c′) − ϕ²·x²(c)| < 1e-3` and
      `|y²(c′) − ϕ⁻²·y²(c)| < 1e-3` (one forward inflation step);
    - `phi_fwd_image_degree[c]`, `phi_fwd_image_omega[c]`: the image's degree / ω
      (0 if no image);
    - `phi_bwd_image_*` similarly for one backward step (|x²/ϕ²|, |y²·ϕ²|).
  Inflation (M_2 = M_1²) acts as a **global, scale-stepped map** — these features
  say which classes stand in the inflation lineage of each other on the enumerated
  patch.

- **(D) Degree-family centroid descriptors (6 columns)**, computed:
    - `deg_family_x2_centroid[c]`, `deg_family_y2_centroid[c]`,
      `deg_family_omega_centroid[c]` — centroid of (x², y², ω) across siblings
      sharing `d`;
    - `dist_x2_to_deg_centroid[c]`, `dist_y2_to_deg_centroid[c]`,
      `dist_omega_to_deg_centroid[c]` — class displacement from its family's
      centroid along each axis.

- **(E) Non-signature shell descriptors (5 columns)**, computed from the class
  table (NOT from `sig[O, c]`):
    - `fractional_phi_shell[c] = log_ϕ(|x|) − ⌊log_ϕ(|x|)⌋` — the fractional
      position within the current ϕ-shell;
    - `shell_omega_min[c], shell_omega_max[c], shell_omega_spread[c]` — ω range of
      other classes at the same integer ϕ-shell;
    - `shell_degree_spread[c]` — degree range at the same ϕ-shell.

**Numerical hygiene.**
- Scale-invariant lstsq solve retained (same as the A1 revision).
- **De-collinearization pass.** Before computing per-column VIF and per-family
  rank, drop columns whose contribution to a column-pivoted QR of the standardized
  B_2 matrix is below `tol = 1e-8 · R[0,0]`. The pivot-kept column list is logged
  in the evidence file; dropped columns are reported with the pivot they collapsed
  into. This keeps VIF and rank numbers honest without changing the fit.

**Verdict labels unchanged.** Same thresholds; same pre-registered rules. The
q_4 TRACK3_IDENTITY exclusion from A1 remains in force — the basis-completeness
check scores q_6 and q_8 only.

**Expected addition to deliverables.**
- Extended run of `run_inhomogeneity_basis_q468.py --variant B2`.
- `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V3_2026_12_17.{json,log,VERDICT.md}`.
- In-place amendment to the existing ledger row (B_2 result appended under
  Amendment A2), not a new row.
- New evidence item `E-E8XINHBASISQ468-A2`.
