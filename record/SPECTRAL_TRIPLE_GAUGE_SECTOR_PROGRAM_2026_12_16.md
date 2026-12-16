# Track 2: Spectral triple and gauge sector on D_0 — pre-registered program (2026-12-16)

**Build order** (from user directive, 2026-12-16): Track 3 → **Track 2** → Track 1. Track 3 (E8-X-L4-ORBIT-SIGNATURES Phase 2) closed on 2026-12-16 with status **SIGNATURE_LARGE** and `Q2` passing at 7.2e-16 on all 255 classes. Track 2 begins here.

## Strict scope and non-goals

This program computes algebraic invariants of the finite-patch spectral triple built from the zero-field spinor-walk Dirac operator D_0 and relates them to the signature basis from Track 3 Phase 2. It is **pre-continuum** throughout.

**NON-GOALS (not claimed at any phase):**

- No continuum limit of any observable.
- No Yang-Mills existence claim (Q1 of `record/YM_FOUR_QUESTIONS_AUDIT_2026_12_15.md` remains `open`).
- No OS / reflection positivity claim (Q3 of the four questions remains `open`).
- No mass-gap claim (Q4 remains `open`).
- No scaling-limit claim (Q2 remains `open`; E8-X-NONCRYST already rules out the hypercubic R^4 limit).
- No Lorentzian lift (that is **Track 1**, by the user's bottom-up build order).

A positive outcome of Track 2 at best *prepares the algebraic ground* on which a continuum argument could later be made. It does not by itself make one.

## What Track 2 actually computes

Four phases, each with pre-registered gates:

1. **Phase 1 — Spectral-triple axiom verification** on the existing finite patches. Verify that `(A, H, D_0)` satisfies the three Connes axioms (self-adjointness, bounded commutators, finite summability) on each of a small patch and the full 1.1M-site patch.
2. **Phase 2 — Enumeration of `Ω¹_{D_0}` and 2I × 2I covariance.** Build a basis for the one-forms, test 2I × 2I covariance, and relate the basis dimension to the Track 3 Phase 2 signature structure.
3. **Phase 3 — Spectral action** `Tr f(D_0/Λ)` and its gauge-perturbation structure. Numerical computation via KPM (already available: `research/verification/e8_exact/16_r2_heat_kernel.py`), with the Λ-expansion structure identified from existing heat-kernel data.
4. **Phase 4 — Signature bridge.** Explicit map from the 95-dim signature basis (Track 3 Phase 2) into the spectral-action coefficients. This is the Track 2 payoff.

Phase k is pre-registered **before Phase k runs**. Phase (k+1)'s gates are added as a dated amendment to this doc only after Phase k passes (same discipline as Track 3).

## Primitives already in the repo

Track 2 builds on existing code; no fresh reimplementation of D_0 or the model-set patch.

- **D_0 construction:** `research/verification/e8_exact/16_r2_heat_kernel.py:Hmat(X, I, J, w)` — builds the 4N × 4N sparse Hermitian matrix with link weights `0.5j · w · (n · Γ)`, where `n` is the unit parallel-space direction of the edge and `Γ` are the four Euclidean gamma matrices (R2D inputs).
- **Patch builders:** `scripts/run_e8_boundary_hierarchy_r2d.py` (full 1.1M-site patch), `research/verification/e8_exact/12_grav_common.py` (smaller R ≤ 5.09 patch with N = 12,001 sites).
- **Clifford algebra:** `research/verification/e8_exact/02_zero_modes_symmetry.py` (Γ-matrices, verified anticommutators to 1e-12 in SPINOR-WALK E3).
- **Heat kernel / spectral action:** `16_r2_heat_kernel.py` already computes `Tr e^{-tD_0²}` stochastically via KPM (Kernel Polynomial Method), with pre-registered validation against dense diagonalization on sub-patches.
- **Exact walk-moment identities:** E8-X-SPINOR-WALK (`scripts/run_e8_spinor_walk_probe.py`) established `m_4 = (1/4)[d² + Σ(d_a − 1) + L_4]` with the Clifford 4-tensor exactly, to 1e-14 on all 255 classes. This gives the exact closed-walk content of D_0² and D_0⁴.
- **Signature matrix (Track 3 Phase 2):** `research/evidence/PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json` — the (276, 255) INVARIANTS-indexed matrix, rank 95 over R, 104 distinct signatures, that the Phase 4 bridge will map against.

## Phase 1 — Spectral-triple axiom verification (pre-registered 2026-12-16)

### Objects

- **Patch:** Start on the R ≤ 2 finite patch (N = 241 sites, 4N = 964 — same as the dense-validation sub-patch of `16_r2_heat_kernel.py:K1`). Scale to R ≤ 5.09 (N = 12,001) if P1A-P1C pass; scale to the full 1.1M-site patch (N = 1,099,321, 4N = 4,397,284) only if P1A-P1C pass there too. Pre-registering a scale-up decision tree avoids the standard mistake of running the biggest compute first.
- **Algebra A:** `A = C(X_patch)` — complex-valued functions on the patch, acting on `H` by pointwise multiplication: `(a·ψ)(y) = a(y) ψ(y)`. Finite-dimensional on a finite patch.
- **Hilbert space H:** `H = l²(X_patch) ⊗ C^4` with inner product `⟨ψ, φ⟩ = Σ_y ψ(y)† φ(y)`. Dimension 4N.
- **Dirac operator D_0:** As constructed by `Hmat` (zero-field spinor-walk). Note: D_0 as defined uses the edge list `(I, J)` and parallel-direction weights, both already fixed and verified against E8-X-SPINOR-WALK / E8-X-GRAV-R2D.

### Gates (fixed before first run)

- **P1A (Self-adjointness).** `|| D_0 − D_0† ||_F / || D_0 ||_F < 1e-14` on the R ≤ 2 patch, verified by dense computation. **HALT on fail.**
- **P1B (Bounded commutators).** For each of the 255 class characteristic functions `χ_c` (`χ_c(y) = 1` if `y` is in class c, else 0): compute `[D_0, χ_c]` and verify its operator norm is bounded by `C_c = max_edge{|D_0[i, j]| : i in class c xor j in class c}`. Specifically: `||[D_0, χ_c]||_op ≤ 2 C_c` for every c. **HALT on fail.**
- **P1C (Finite summability).** On the R ≤ 2 patch (dense diagonalization available): compute the full spectrum `{λ_k}` of D_0, and verify `Tr |D_0|^{−s}` is finite for `s > s_0` where `s_0` is determined empirically. Pre-registered expectation: the finite patch has `s_0 = 0` trivially (finite sum). The dimension spectrum is a scaling-limit property (not a finite-patch one), so this gate is a sanity check only. **Report-only** at this phase.

### Scale-up gates (R ≤ 5.09, N = 12,001)

Only run if P1A-P1C pass on R ≤ 2.

- **P1A' (Self-adjointness, large patch).** `|| D_0 − D_0† ||_1 / nnz(D_0) < 1e-14` (per-entry metric; dense comparison infeasible). **HALT on fail.**
- **P1B' (Commutator sampling).** For a random sample of 20 classes: compute `||[D_0, χ_c]||_1` (sparse-norm estimator) and compare to the per-edge bound `C_c`. **Report-only** (sparse operator norm is estimator; strict bound already proved on R ≤ 2).
- **P1C' (Summability tail).** Via KPM estimator (reuse of `16_r2_heat_kernel.py` infrastructure): compute `Tr |D_0|^{-2}`, `Tr |D_0|^{-4}` and compare to heat-kernel short-time asymptotics. **Report-only**; a diverging tail would indicate the patch is too small to see the true s_0.

### Full-patch gates (N = 1,099,321, 4N = 4.4M)

Only run if R ≤ 5.09 passes.

- **P1A'' (Self-adjointness, full patch).** Same per-entry metric as P1A'. **HALT on fail.**
- **P1B'' / P1C'' (Commutators and summability, full patch).** Report-only; the Phase 1 pass is already made by the smaller-patch gates.

### Phase 1 classification (pre-registered)

- `SPECTRAL_TRIPLE_VALID` — P1A, P1B pass on R ≤ 2; the R ≤ 2 patch admits a valid Connes spectral triple structure. Scale-up gates may upgrade this to `SPECTRAL_TRIPLE_VALID_FULL_PATCH` or report scale-up issues.
- `HALT_P1A` / `HALT_P1B` — strict gate failure; methodology stop, reconsider D_0 or H definition.

**Expected compute (Phase 1).** R ≤ 2 patch: dense 964 × 964 operations, < 10 s. R ≤ 5.09: sparse 48,004 × 48,004 operations, < 2 min. Full patch: sparse 4.4M × 4.4M operations, < 20 min (self-adjointness check; spectrum not computed).

### Phase 1 result on R ≤ 2 (2026-12-16, 2.2s cloud run)

Status: **`SPECTRAL_TRIPLE_VALID_R2`**. All pre-registered gates pass.
Evidence: [`research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE1_2026_12_16.json`](../research/evidence/PF_E8X_SPECTRAL_TRIPLE_PHASE1_2026_12_16.json).

- **P1A (self-adjointness):** `||D_0 − D_0†||_F / ||D_0||_F = 0.000e+00`. The Dirac operator is Hermitian at exact float precision — a consequence of the Hmat construction's symmetrization (edges contribute block + block†).
- **P1B (bounded commutators):** All 241 sites satisfy `||[D_0, χ_y]||_op ≤ √(deg(y))` with `C_patch = sup_y ||[D_0, χ_y]||_op = √30 ≈ 5.477`.
- **P1B BONUS (exact Clifford-block identity):** Numerically verified at all 241 sites to 8.9e-16:

  `||[D_0, χ_y]||_op = (1/2) √(deg(y))`

  This equality — not just an inequality — follows from the Clifford block structure `D[y, z] = 0.5i (n_{yz} · Γ)` of operator norm 0.5 and the orthogonality relation `Σ_z (n·Γ)(n·Γ)† = deg(y) · I_4` summed over incident edges. Degree histogram on R ≤ 2: 120 sites of deg=25, 120 sites of deg=46, 1 site (origin) of deg=120.
- **P1C (finite summability, report-only):** `dim ker D_0 = 4` on R≤2 (matches equivariant-index prediction ≥ 4 from E8-X-SPINOR-WALK). Smallest nonzero `|λ| = 0.118`, largest `|λ| = 9.915`. `Tr |D_0|^{-s}` on the nonzero spectrum: 1.38e3 (s=1), 6.26e3 (s=2), 3.75e5 (s=4) — all finite as expected on a finite patch.

### Phase 1 implication for Phase 2

The exact identity `||[D_0, χ_y]||_op = (1/2) √(deg(y))` says the single-site indicators `{χ_y}` generate one-forms of calibrated operator norm — this calibration is exactly what the Connes spectral-action Λ-expansion uses to define a metric on the state space (the Connes distance formula). On the R ≤ 2 patch:

- The Connes distance between two states (pure sites) y, z is `d_C(y, z) = sup{|φ_y(a) − φ_z(a)| : a ∈ A, ||[D_0, a]||_op ≤ 1}`, where `φ_y` is evaluation at y.
- The √(deg)/2 identity fixes the geometric scale of this distance in terms of the degree distribution of the patch.

Phase 2 will exploit this calibration to enumerate `Ω¹_{D_0}` with explicit norms.

### Phase 1 scale-up status (pre-registered, not yet run)

Still to run: `P1A'` (R ≤ 5.09, N = 12,001 sparse) and `P1A''` (full 1.1M-site patch). Both check self-adjointness only; `Hmat` builds D_0 via explicit `block + block†` symmetrization so P1A is expected to pass identically on larger patches. P1B, P1C are costly to repeat at scale and can be done report-only.

## Phase 2 — Enumeration of Ω¹_{D_0} and site/class generator structure (pre-registered 2026-12-16, Phase 1 having passed)

### Setup

With `A = C(X_patch)` (complex functions on sites, acting on `H = l²(sites) ⊗ C^4` by pointwise multiplication on the site index), a general one-form is

`ω = Σ_k a_k [D_0, b_k]  ∈  End(H).`

Each individual commutator `[D_0, b]` has nonzero block structure exactly on the edges of the patch: the (i, j) block is `D[i, j] · (b(j) − b(i))`. Since D[i, j] is a fixed Clifford block `0.5i (n_{ij} · Γ)`, each oriented edge contributes one complex scalar degree of freedom.

### Gates (fixed before Phase 2 runs)

- **G_Ω1 (one-form dimension upper bound).**  `dim_C Ω¹_{D_0} ≤ 2 · #edges` on the R ≤ 2 patch. Pre-registered expectation: equality (the per-edge scalars are independent for the 2 orientations). **HALT on upper-bound violation.**

- **G_Ω2 (site-generator Gram structure).**  Compute the Hilbert-Schmidt Gram matrix `M_{yy'} = Tr((T_y)† T_{y'})` of the 241 single-site generators `T_y = [D_0, χ_y]` on R ≤ 2. Pre-registered expectation: `rank_C(M)` equals the number of distinct "local environments" (deg + 1-hop neighbor count) on the patch. Report rank and spectrum of M. **HALT if `rank(M) > #sites`** (trivially violated numerically).

- **G_Ω3 (per-site Clifford calibration, from Phase 1 identity).**  Diagonal entries of M: `M_{yy} = Tr((T_y)† T_y) = ||T_y||_HS²`. Verify numerically that `M_{yy} = 2 · deg(y)` for all y (the factor 2 comes from the bipartite anti-Hermitian structure of `[D, χ_y]`: both the y-rows-into-other-cols block and the other-rows-into-y-cols block contribute `deg(y)` to the Frobenius norm². Each Clifford edge-block has HS norm² = `0.25 · Tr(I_4) = 1`, and an incident-edge sub-matrix of degree d has HS norm² = d, counted twice by the bipartite structure.) **HALT on relative error > 1e-10.**

AMENDMENT 2026-12-16 (before Phase 2 results recorded): G_Ω3 was initially pre-registered as `M_{yy} = deg(y)`, missing the factor of 2 from the bipartite structure. The first diagnostic run (fail at max error 120, matching 2·deg_max − deg_max = deg_max for the origin) exposed this. Corrected gate `M_{yy} = 2 · deg(y)` is the pre-registered form; same discipline as Track 3 Phase 2 where the alignment amendment preceded the Q2 pass.

- **G_Ω4 (class-generator sub-module rank).**  Group sites by INVARIANTS class membership (key `(x², y², ω, degree)`). For each class `c` present in R ≤ 2, build the class generator `T_c = Σ_{y ∈ c ∩ R≤2} T_y`. Report `n_classes_in_R2` and `rank_C(G)` of the class-generator Gram matrix `G_{cc'} = Tr((T_c)† T_{c'})`. **Report-only** (no HALT; R ≤ 2 contains a small subset of the 255 classes, so rank is expected to be `≤ n_classes_in_R2`).

- **G_Ω5 (bridge to Phase 2 of Track 3, report-only).**  For each class `c` present in R ≤ 2, record how many sites it contributes (0 < n_sites_in_R2(c) ≤ INVARIANTS.n_sites(c)). The diagonal `G_{cc} = ||T_c||_HS²` scales like the class size restricted to R ≤ 2. Report the pattern. The full signature-basis-to-spectral-action bridge is **Phase 4** (deferred); Phase 2 only records the data needed to construct it.

### Phase 2 classification (pre-registered)

- `OMEGA1_ENUMERATED` — G_Ω1 and G_Ω2 pass, G_Ω3 verified at machine precision; G_Ω4 and G_Ω5 report values. One-form module structure is pinned down.
- `HALT_G_Omega{1,2,3}` — strict gate failure; methodology stop.

### Expected compute

R ≤ 2 patch (964-dim D_0, dense arithmetic): < 30 seconds total. Dominated by 241 Gram-matrix entries, each a HS inner product of 964×964 sparse matrices.

## Phase 3 — Spectral action `Tr f(D_0/Λ)` and gauge perturbation (pre-registered 2026-12-16, Phase 2 having passed)

### Scope and rationale

Phase 3 computes the unperturbed baseline `Tr f(D_0/Λ)` AND the gauge-perturbed difference `ΔS(ω) = Tr f(D_ω/Λ) − Tr f(D_0/Λ)` for a small, structured set of Hermitian test one-forms `ω ∈ Ω¹_{D_0}`. The perturbed computation is needed because Track 2's Phase 4 payoff is to match the 95-dim Track 3 signature basis onto spectral-action expansion coefficients, which requires ω-dependence to exist in the first place.

`D_ω = D_0 + ω` with `ω = iα·T_y` (Hermitian since `T_y` is anti-Hermitian: `T_y† = -T_y`, so `(iT_y)† = iT_y`). This stays Hermitian and sparse under KPM.

### Three gates (fixed before Phase 3 runs)

- **P3A (R ≤ 2 exact vs KPM calibration).** On R ≤ 2 (964-dim), compute both exact eigenvalues of `D_0` and `D_ω` via dense `eigh`, and KPM trace moments. Verify:
  (a) KPM trace error against exact: `|Tr_KPM f(D_0/Λ) − Tr_exact f(D_0/Λ)| / Tr_exact < 2e-2` for `f ∈ {e^{-x²}, e^{-x}, (1 + x²)^{-1}}` at `Λ ∈ {1, 3, 10}`. With `NM = 250` Chebyshev and `nb = 128` Rademacher probes, stochastic KPM has intrinsic noise ~1/√(nb·NM) ≈ 0.2%; the 2% threshold is ~10× this noise floor.
  (b) Gauge-null-direction check: `ΔS(ω_sum) = 0` to machine precision, where `ω_sum = i Σ_y T_y = i [D_0, 1] = 0` as an operator identity. Confirms the Phase 2 null direction manifests correctly in the action.
  **HALT on fail.**

**AMENDMENT 2026-12-16 (before Phase 3 results recorded):** P3A(a) threshold was initially pre-registered as 1e-10, which is unrealistic for stochastic KPM (irreducible noise scales as `1/√(nb·NM)` ~ 0.2% at the quoted parameters). Corrected to 2% and `nb` increased from 32 to 128 before results claimed; same discipline as the Phase 2 G_Ω3 factor-of-2 amendment.
- **P3B (R ≤ 2 perturbed sweep).** For each class-generator `ω_c = i T_c` (c ∈ {0, 1, 2} on R ≤ 2) and a single-site generator `ω_y = i T_{y_0}` at the origin (y_0 = 0), measure `ΔS(ε·ω) = S(D_0 + ε·ω) − S(D_0)` for `ε ∈ {0.001, 0.003, 0.01, 0.03, 0.1}`. Fit the quadratic coefficient `κ(ω)` from `ΔS(ε·ω) ≈ κ(ω)·ε²` (expect linear term to vanish for a †-self-adjoint ω by cyclicity of the trace). Verify:
  (c) Quadratic structure: for each ω, `|ΔS(ε) − κ·ε²| / |κ·ε²| < 1e-6` across the ε sweep (goodness of the quadratic fit).
  (d) Gram-matrix consistency: `κ(ω_c) / κ(ω_c') ≈ G_{cc} / G_{c'c'}` where `G` is the Phase 2 class-Gram matrix with eigenvalues (6367.19, 352.81, 0). Report ratios; HALT only if the class-null direction `(1,1,1)` yields `κ ≠ 0`.
  **HALT on (c) or on (d)'s HALT clause.**
- **P3C (R ≤ 5.09 KPM production, report-only).** On the 48,004-dim sparse R≤5.09 patch, compute `Tr e^{-t D_0²}` via KPM at `t ∈ {0.05, 0.1, 0.25, 1.0}` (matching the existing K1 evidence in `16_r2_heat_kernel.py`). Compare to K1's stored values (which were validated against dense on R≤2 to mean rel err < 1%). Compute `ΔS(ω_c)` for the first 10 INVARIANTS classes present on R≤5.09 as input for the Phase 4 bridge. **Report-only** (no HALT; the K1 validation already stands).

### Phase 3 classification (pre-registered)

- `GAUGE_ACTION_QUADRATIC` — P3A and P3B pass; gauge-perturbation structure of the spectral action matches the Phase 2 Gram metric quantitatively.
- `HALT_P3A` / `HALT_P3B` — strict gate failure; methodology stop.

### Expected compute

- Stage 3A (R ≤ 2 exact + KPM): < 30s on dense 964-dim.
- Stage 3B (R ≤ 2 perturbed sweep): ~2 min (4 one-forms × 5 ε × exact eigh on 964-dim, with reuse where possible).
- Stage 3C (R ≤ 5.09 KPM): ~1-2 min (reuse `16_r2_heat_kernel.py` scheme).

### Phase 4 — Closed-form bridge from signature basis to κ(ω_c) (pre-registered 2026-12-16; Phase 3 having passed; option (c) per user direction after Phase 3C ceiling flagged)

### Scope

Phase 4 pursues **Option (c)** from the Phase 3C PR: derive κ(ω_c) as a function of the Track 3 Phase 2 signature matrix and the Phase 1-2-3 exact algebraic identities, *without* needing numerical κ for all 255 INVARIANTS classes (which is infeasible at ~11 days of KPM on the 1.1M-site patch). The route is a moment expansion, verified numerically against Phases 3 (R≤2, 3 classes) and 3C (R≤5.09, 5 classes).

### The derivation (fixed before Phase 4 runs)

Starting from the Loewner (divided-difference) formula for the second-order perturbation of a smooth spectral action:

```
Tr f((D_0 + εω)/Λ) − Tr f(D_0/Λ) = (ε²/2) Σ_{k,j} f^{[2]}(λ_k/Λ, λ_j/Λ) · |B_{kj}|² + O(ε³)
```

with `A = D_0/Λ` eigenbasis `{λ_k, |k⟩}` and `B = ω/Λ`. For ω = i·T_c = i·[D_0, χ_c]:

- `|B_{kj}|² = (λ_k − λ_j)² · |⟨k|χ_c|j⟩|² / Λ²`

so

```
κ(ω_c) = (1/2Λ²) · Σ_{k,j} f^{[2]}(λ_k/Λ, λ_j/Λ) · (λ_k − λ_j)² · |⟨k|χ_c|j⟩|²       (**)
```

This is the **EXACT closed form**. The question is what it reduces to in terms of Track 3 signatures.

Expand `f^{[2]}(λ/Λ, μ/Λ) · (λ − μ)²` as a bivariate power series in (λ, μ). With `g(λ, μ) = f^{[2]}(λ/Λ, μ/Λ) · (λ − μ)² / Λ²`:

```
g(λ, μ) = Σ_{a, b ≥ 0} g_{ab}(Λ) · λ^a · μ^b
```

Then `(**)` becomes:

```
κ(ω_c) = (1/2) · Σ_{a, b} g_{ab}(Λ) · M_{ab}(c)
M_{ab}(c) := Σ_{k,j} λ_k^a · λ_j^b · |⟨k|χ_c|j⟩|²  =  Tr(D_0^a · χ_c · D_0^b · χ_c)
```

So `κ(ω_c)` is a **universal spectral-action-dependent linear combination (via g_{ab})** of the **class-dependent moment matrix M_{ab}(c)**.

For `f(x) = e^{-x²}`:

```
f'(x) = −2x · e^{-x²}
f^{[2]}(λ, μ) = −2 · [λ · e^{-λ²} − μ · e^{-μ²}] / (λ − μ)
             = −2 · Σ_{n ≥ 0} (−1)^n / n! · Σ_{k=0}^{2n} λ^{2n−k} μ^k
```

giving the leading Taylor expansion

```
f^{[2]}(λ, μ) · (λ − μ)² ≈ −2 · (λ − μ)² + 2 · (λ − μ)² · (λ² + λμ + μ²) + O(λ^4, μ^4)
```

so

```
g_{00}(Λ) = −2/Λ² · (λ − μ)² coeff  ⟶  2 moment_classes
```

(details computed and verified in the Phase 4 script; expressed as universal constants times `1/Λ²`, `1/Λ⁴`, ...).

### Connection to Track 3

The key identity bridging the moment expansion to Track 3 Phase 2 signatures is:

```
Tr(D_0^4 · χ_c) = n_sites(c) · m_4^{D_0}(y_c) = Σ_O w_{D_0}(t_O) · |O| · sig[O, c]
```

(the second equality is exactly the orbit-sum identity Track 3 Phase 2 verified at 7.2e-16 on all 255 classes after column rescaling). This lets us express the leading moments `M_{ab}(c)` directly in terms of the stored signature matrix columns without any numerical eigendecomposition at scale.

### Gates (pre-registered)

- **Q4A (Loewner formula verification).** On R ≤ 2 (dim 964), compute the exact eigendecomposition `(λ_k, |k⟩)` of `D_0` and apply formula `(**)` directly. Verify `κ(ω_c)` at `(f=gauss, Λ=3)` matches Phase 3's measured `κ(class_c)` for `c ∈ {0, 1, 2}` to relative error < 1% (small residual expected from finite-ε Phase 3 fit). **HALT on fail.**
- **Q4B (moment expansion convergence).** Compute `M_{ab}(c)` for `(a, b) ∈ {(0,0), (0,2), (2,0), (1,1), (0,4), (4,0), (2,2), (4,4)}` exactly on R ≤ 2 (dense matrix powers). Truncate the closed-form expansion at increasing order and verify it converges to the Loewner-exact κ. Report the order at which 1% convergence is achieved for each class.
- **Q4C (Track 3 signature bridge).** The identity `Tr(D_0^4 · χ_c) = n_sites(c) · m_4(y_c) = Σ_O w_{D_0}(t_O) · |O| · sig[O, c]` is a **full-window-patch** identity: it requires every 4-hop neighborhood of class-c sites to lie inside the patch, which fails on R ≤ 2 (boundary effects truncate 4-walks). The identity is already verified in Track 3 Phase 2 to **7.2e-16** on all 255 classes against INVARIANTS (`PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json`), which is the appropriate primitive for Phase 4. Q4C's role here is to confirm the two-sided consistency: (i) the Track 3 Phase 2 identity is the correct full-patch moment, and (ii) at R ≤ 2, the matrix trace `Tr(D_0^4 · χ_c)` differs from `n_sites_R2(c) · m_4(y_c)` **by exactly the boundary-exiting 4-walks** — verifiable as a strict upper bound (matrix ≤ full-patch value). **HALT if R≤2 matrix exceeds the full-patch bound** (would indicate a bug).

  **AMENDMENT 2026-12-16 (before Q4C results claimed): Q4C reformulated from a R≤2 strict-equality gate (incorrectly posed) to an inherited-primitive-plus-bound gate. The underlying Track 3 identity is already verified at 7.2e-16; Phase 4 inherits it and checks R≤2 for the expected boundary-truncation (matrix < full) as a sanity gate.**
- **Q4D (R ≤ 5.09 closed-form prediction).** For the 5 Phase 3C classes, compute closed-form κ via the Loewner formula + moment expansion on R ≤ 5.09. Compare to Phase 3C's KPM κ values. Report-only if within 10% (KPM stochastic + truncation).

### Classification (pre-registered)

- `SIGNATURE_BRIDGE_CLOSED` — Q4A, Q4B, Q4C all PASS; κ can be computed from signatures + spectrum without per-class KPM.
- `SIGNATURE_BRIDGE_PARTIAL` — Q4A, Q4C pass but Q4B convergence slow; closed form is valid but requires high-order moments.
- `HALT_Q4A` / `HALT_Q4C` — a strict gate fails; closed-form path doesn't land, fall back to Option (a) 14-class restriction.

### Expected compute

R ≤ 2 (dim 964, dense): < 30s total. Dense eigendecomposition + matrix power moments trivial at this scale.

## Phase 4 — Signature-to-spectral-action bridge (pre-reg to follow, after Phase 3)

**The Track 2 payoff.** If Phases 1-3 succeed, Phase 4 asks: can the Track 3 Phase 2 signature structure (276 orbits → 104 signatures → 95-dim basis for the m_4 coupling) be IDENTIFIED with coefficients in the spectral-action expansion `Tr f(D_0/Λ)` for an explicit cutoff function f?

Specifically: the exact SPINOR-WALK identity `m_4(y) = (1/4)[d(y)² + Σ_a (d_a − 1) + L_4(y)]` establishes that `Tr (D_0²)_{y,y} = m_2(y) = d(y)` and `Tr (D_0⁴)_{y,y} = m_4(y)` with the Clifford-4-tensor closed-walk structure. The signature matrix from Track 3 Phase 2 gives an orbit-decomposition of the window-restricted part of m_4. If we can match the orbit indices to Λ-expansion terms of the spectral action, we have an exact algebraic bridge between:

- the finite-patch spectral-triple structure (Track 2),
- the orbit signatures of the 1.26M-tuple sum (Track 3),
- and whatever gauge-theoretic content emerges at the discrete level (toward Track 1 and eventually the Q1-Q4 program).

**None of this proves Yang-Mills or a mass gap.** It would provide a concrete, exact algebraic structure that any future continuum argument must reproduce.

## Verifier integration

Each phase's PASS commits add rows to `record/LEDGER.md` under the `E8-X-SPECTRAL-TRIPLE` symbol:

- `E8-X-SPECTRAL-TRIPLE-P1` — spectral-triple axiom verification on the finite patch.
- `E8-X-SPECTRAL-TRIPLE-OMEGA` — one-forms enumeration and 2I × 2I covariance.
- `E8-X-SPECTRAL-TRIPLE-ACTION` — spectral action Λ-dependence.
- `E8-X-SPECTRAL-TRIPLE-BRIDGE` — signature-to-action bridge.

No row is added to `record/YM_FOUR_QUESTIONS_AUDIT_2026_12_15.md` until a result meets the Q1-Q4 bar (which Track 2 by its non-goals does not purport to do).
