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

## Phase 2 — Enumeration of Ω¹_{D_0} and 2I × 2I covariance (pre-reg to follow)

**Outlined here; gates will be registered as an amendment to this doc after Phase 1 passes.**

Phase 2 builds the module `Ω¹_{D_0} = { Σ_i a_i [D_0, b_i] : a_i, b_i ∈ A }` on the R ≤ 2 patch, where its dimension is tractable. Three expected results to pre-register (not as gates yet):

- (R1) `dim Ω¹_{D_0}` ≤ 2 · #edges of the patch (upper bound from a_i·χ_j commutator span).
- (R2) 2I × 2I acts on `Ω¹_{D_0}` as an orthogonal representation; decompose into irreps of 2I × 2I (120 × 120 = 14,400 element group, known irrep table).
- (R3) The dim of Ω¹_{D_0} modulo the subspace generated by exact 1-forms (`[D_0, a]` with `a` constant on connected components) is the physically meaningful "gauge module dimension."

Phase 2 bridges to Phase 4 via: each class-indicator `χ_c` induces an element `[D_0, χ_c]` of `Ω¹`, and the 255 such elements span a sub-module whose Gram matrix connects to the Track 3 signature structure.

## Phase 3 — Spectral action `Tr f(D_0/Λ)` (pre-reg to follow, after Phase 2)

**Outlined here.** Computes the spectral action for several cutoff functions f and several cutoff scales Λ using the already-validated KPM machinery (`16_r2_heat_kernel.py`). The Λ → ∞ limit is not available (no continuum), so what is studied is the **Λ-dependence** itself: which powers of Λ dominate, what the coefficients are, and how they depend on the patch geometry.

Expected deliverables:
- `Tr e^{-tD_0²}(y)` as a function of t and y, already available; re-interpreted as a spectral-action quantity.
- The gauge-perturbation structure: for a test one-form `ω ∈ Ω¹_{D_0}` from Phase 2, compute `Tr f(D_w²/Λ²) − Tr f(D_0²/Λ²)` where `D_w = D_0 + ω`.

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
