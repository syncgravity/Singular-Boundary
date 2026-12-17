# E8-X-INH-BASIS-Q468 · Amendment A2 · B_2 verdict (2026-12-17)

## Scope
Amendment A2 to `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`, Step 1 of
the three-step follow-up sequence after PR #201 landed PARTIAL_BASIS. Strictly
extends B_1′ with 33 **extra-matrix** structural descriptors — features that live
outside the 276-orbit Track-3 signature matrix. Same pre-registered verdict labels,
same guardrails. Same domain: E8-X-GRAV-R2D (255 non-split classes, |x|² ≤ 250,
1,109,761 sites).

**Terminology (locked in Amendment A2).**
Any invariance reported here is **patch-level / frozen-enumeration invariance**,
not "permanent". Inflation (M_2 = M_1²) is a **global, scale-stepped map** on the
model set. Track-3 features are **non-local four-window intersection descriptors**.
The q_6 / q_8 orbit-weighted moments in B_1′ remain labelled proxies, not Track-3
identities.

## B_2 = B_1′ ∪ 33 extra-matrix columns

Grouped (see pre-reg A2 section for full definitions):

- **(A) Neighborhood-degree summaries (11):** `nb1_*`, `nb2_*` from INVARIANTS.
- **(B) Local graph / Hessian curvature (5):** `gap2, ncontact, p12, p60, med`.
- **(C) ϕ-inflation image & lineage (6):** forward / backward one-step ϕ² images
  (existence, degree, ω of the image class).
- **(D) Degree-family centroid (6):** family centroids in (x², y², ω) and per-class
  displacements.
- **(E) Non-signature shell descriptors (5):** fractional ϕ-shell position,
  shell-level ω/degree ranges.

Total k = 38 (B_1′) + 33 = **71 columns before de-collinearization**. After
column-pivoted-QR filtering (tol = 1e-8 · R[0,0]), **65 kept / 7 dropped**. Dropped:
`S_size_120, S_size_1440, S_size_7200, N_size_2400, N_size_3600, N_size_14400,
shell_omega_spread` — stratified-sum and shell-spread features linearly dependent on
the other kept columns. The fit uses all 71 raw columns; VIF and rank diagnostics use
the 65-column filtered matrix.

## Pooled fits (n = 255)

| target | B_0 R² | B_1 R² | B_1′ R² | **B_2 R²** | B_0 RMS | B_1 RMS | B_1′ RMS | **B_2 RMS** |
| :----- | -----: | -----: | ------: | ---------: | ------: | ------: | -------: | ----------: |
| q_4    | 0.9192 | 1.0000 | 1.0000  | **1.0000** | 4.39e-2 | 1.17e-15 | 4.73e-15 | **1.80e-15** |
| q_6    | 0.9576 | 0.9932 | 0.9944  | **0.9989** | 1.03e-1 | 4.12e-2 | 3.74e-2  | **1.67e-2** |
| q_8    | 0.9465 | 0.9776 | 0.9812  | **0.9960** | 3.02e-1 | 1.95e-1 | 1.79e-1  | **8.30e-2** |

## Verdict: PARTIAL_BASIS (q_4 excluded as TRACK3_IDENTITY)

B_2 strictly beats B_1′ pooled on both q_6 and q_8 (adjusted R² 0.9933 → 0.9984 and
0.9777 → 0.9944). Residual RMS is cut by **55 %** on q_6 (3.74e-2 → 1.67e-2) and
**54 %** on q_8 (1.79e-1 → 8.30e-2). Residual max |res| is cut by **77 %** on q_6
(3.14e-1 → 7.30e-2) and **75 %** on q_8 (1.54 → 3.84e-1). These are substantial
improvements — the extra-matrix descriptors genuinely move the needle where the
signature-matrix extensions in B_1′ could not.

But residual RMS remains well above the 10⁻⁶ BASIS_COMPLETE_CANDIDATE threshold on
both q_6 and q_8. The verdict stays PARTIAL_BASIS.

q_4 is TRACK3_IDENTITY via L4_q4_recon (Phase-2 identity at 7.2 × 10⁻¹⁶). Unchanged.

### Within-family rank ceiling persists under B_2 — a sharpened finding

The per-matched-degree stratified check shows **rank 2 in every family** after the
B_2 extras are orthogonalized against B_0^fam = {const, x2, y2}:

```
d      n   cap  rank
46    10    7    2
49    10    7    2
50    11    8    2
52    16   13    2
54    13   10    2
58    15   12    2
88    10    7    2
120    8    5    2
...
```

11 of 33 ≥3-class families have cap ≥ 5 and rank = 2 — the same 33 % that triggered
the local CONFOUNDED diagnostic under B_1′, still below the 50 % global threshold.
The **within-family rank-2 ceiling now persists even with 33 extra-matrix features
added** (neighborhood statistics, graph curvature, ϕ-inflation images, family
centroids, shell descriptors). This is the sharpened version of the B_1′ finding:

> Under the frozen E8-X-GRAV-R2D enumeration, within each degree family,
> **every** per-class scalar descriptor built so far — Track-3 signature
> projections, orbit-stratified sums and moment proxies, neighborhood-degree
> statistics, graph curvature, ϕ-inflation lineage, degree-family centroids,
> and non-signature shell descriptors — reduces to a 2-dimensional affine
> subspace after orthogonalization against (x², y²). The within-family
> inhomogeneity of q_{2k} that B_2 does not explain must come either from
> within that 2-D subspace itself (which B_2 is exercising) or from
> genuinely new structure outside the class-scalar frame (e.g., 6-tuple /
> 8-tuple Track-3 identities, or an exact algebraic form that the current
> pre-registered OLS fit cannot see).

This upgrades the rank-2 ceiling from "noted" to "patch-level algebraic
observation stable under two independent extension directions". It is Step 3 of
the follow-up plan's target.

## Collinearity (pooled VIF on the 65-column de-collinearized B_2)

As expected, the extended B_2 still has a tight boundary / signature cluster
(`omega`, `med`, `pc1`, `d_omega`, `d²`, `sig_col_max`, `sig_col_l2` all
VIF > 10⁴ — `omega` and `med` are near-perfectly collinear, VIF ≈ 7 × 10¹¹).
This is informative: the INVARIANTS `med` column encodes depth and overlaps with
Voronoi `omega` essentially exactly.

The **lowest-VIF additions** (VIF < 10) — i.e. the features carrying the most
genuinely independent information after de-collinearization — are:
`sig_cos_to_centroid, sig_sib_L2_*, omega_eq_0, phi_shell, x2_mod_phi2, x2,
sibling_phi4, orbit_moment_proxy_log1p_M2, shell_omega_min, fractional_phi_shell`,
and the degree-family displacement features `dist_{x2,y2,omega}_to_deg_centroid`.
These are mostly from Amendment A2 groups C, D, E — the newly-computed
extra-matrix descriptors — confirming that A2 is where the genuinely new
information lives.

## What this does NOT establish

- No continuum limit, OS positivity or mass gap.
- No basis completeness for q_6 or q_8 — RMS 1.67e-2 and 8.30e-2 remain many orders
  of magnitude above numerical noise.
- No proof of the rank-2 ceiling — Step 3 of the follow-up plan.
- No 6-tuple / 8-tuple Track-3 identity for m_6 and m_8 — Step 2 of the follow-up
  plan.
- No change to the Workstream 2 inflation-ladder observation (unchanged).

## Reproduction
```
python3 scripts/run_inhomogeneity_basis_q468.py --seed 20261216 --variant B2
```
Writes `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_V3_<UTC>.{json,log}`.
Needs numpy + scipy. All inputs SHA-256-pinned at run time. < 1 s on the cloud
workspace.

## Next steps (follow-up plan, not in this amendment)

- **Step 2 (Option 1):** 6-tuple and 8-tuple closed-form orbit-sum identities for
  m_6 and m_8. Analogous to Track-3 Phase 2 for m_4. Requires enumerating sum-zero
  6-tuples and 8-tuples of E₈ roots under the 2I × 2I orbit action; large but finite.
- **Step 3 (Option 3):** Algebraic characterization of the within-family rank-2
  ceiling. The persistence under B_2 strongly suggests an exact 2D substructure;
  proving it would promote PARTIAL_BASIS to a bounded obstruction with a
  definite structural source.
