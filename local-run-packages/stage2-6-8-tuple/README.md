# Stage 2 local-run package — 6-tuple and 8-tuple Track-3 orbit-sum identities

## What this is

Stage 2 of Amendment A3 (Step 2, Option 1) of the inhomogeneity-basis program.
Pre-registered in `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`.

The question: do closed-form Track-3 orbit-sum identities exist for `m_6` and `m_8`
analogous to the Phase-2 identity for `m_4`, and if so, do they close the residual
on `q_6` and `q_8` that B_3 could not reach?

The ansatz:

```
m_{2k}(y_c) = (1 / n_sites(c)) · Σ_O  w_k(t_O) · |O| · sig_k[O, c]
```

- `t_O` = orbit representative of sum-zero (2k)-tuples `(α_1, ..., α_{2k})`
  with `Σ α_i = 0`, under 2I × 2I simultaneous action.
- `w_k(t_O)` = Clifford (2k)-tensor weight, computed numerically as
  `tr(γ·v_1 × γ·v_2 × … × γ·v_{2k}) / 4`.
- `sig_k[O, c]` = count of class-c sites `y′` satisfying
  `y′ + s_j ∈ W` for `j = 1, …, 2k−1`, where `s_j = (α_1 + … + α_j)_⊥`.

## Pre-registered gates

- **P1 (count match).** The orbit enumeration finds every sum-zero (2k)-tuple
  exactly once (checksum against brute-force count on a sample).
- **P2 (identity).** The orbit-sum reconstructs the stored `m_{2k}(y_c)` to
  relative error ≤ 10⁻¹⁴ on all 255 classes (matching Phase-2 `m_4` precision).
- **P3 (signature-collapse count).** Distinct-signature-row count reported,
  analogous to the m_4 Phase-2 collapse to 104 signatures.

## Verdict labels

- **M6_IDENTITY_VERIFIED / M8_IDENTITY_VERIFIED** — all three gates pass at the
  above thresholds.
- **M6_IDENTITY_PARTIAL / M8_IDENTITY_PARTIAL** — P1 passes, P2 passes on
  ≥ 90 % of classes but < 100 %. Report the failing classes.
- **M6_IDENTITY_NULL / M8_IDENTITY_NULL** — P1 or P2 fails on > 10 % of classes.

## Scripts

- `scripts/stage2_sixtuple_enumerate.py` — 6-tuple enumeration, m_6 identity test.
- `scripts/stage2_eighttuple_enumerate.py` — 8-tuple enumeration, m_8 identity test.
- `scripts/stage2_verify_mk_identity.py` — standalone verifier (reads the
  output JSONL and re-checks P2 on a given m_{2k} stored moment).

## Inputs

- `inputs/e8_r2d_inputs.json` — the 240 E8 roots, 1200 window facets, inradius,
  gamma matrices. Copy of `scripts/e8_r2d_inputs.json` from the main repo.
- `inputs/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl` — 257 class rows with
  moments. Needed to (a) know the class representatives and their m_6, m_8
  targets, (b) compute sig_k[O, c] per class.

Both are copies of frozen evidence. SHA-256 checked at run time.

## Compute budget and plan

### 6-tuple (stage 2a)
- Sum-zero 6-tuple count estimate: `~10⁹` (brute force bound; actual may be
  smaller once windowed to roots in the lattice-consistent subspace).
- Enumeration strategy: nested 4-root loop (240⁴ ≈ 3.3 × 10⁹ outer iterations)
  × hashed pair lookup for the remaining two roots. With the outer loop
  parallelized across 8+ cores, estimate **2–6 hours**.
- Orbit grouping: canonical form (sorted tuple under the 14,400-element
  group action). Estimate **1–3 hours** for the 6-tuple set.
- Identity verification against stored m_6: **~10 minutes** per class.
- **Total estimate: 4–10 hours. Overnight-feasible on 8+ cores.**

### 8-tuple (stage 2b)
- Sum-zero 8-tuple count: ~10¹¹ estimated. **Likely too large for overnight**
  on a laptop. Script provided but defers to 2a's verdict first:
  - If M6_IDENTITY_VERIFIED: run 2b.
  - If M6_IDENTITY_NULL: stop; the orbit-sum ansatz itself does not close q_6
    at the class level, and an 8-tuple run adds no information.
- Suggested 2b strategy: shard the outer-6-root loop across machines or defer
  to a workstation run.

### Memory
- Sum-zero 6-tuple list: ~10⁹ × 6 × 2 bytes = 12 GB. Checkpoint to disk every
  10⁷ tuples.
- Signature matrix at class level: 255 classes × ~10⁵ orbits × 8 bytes = ~200 MB.
  Manageable.

## How to run

```bash
# One time: verify inputs' SHA-256
python3 scripts/stage2_verify_mk_identity.py --check-inputs-only

# Stage 2a (6-tuple) — overnight
python3 scripts/stage2_sixtuple_enumerate.py \
    --workers 8 \
    --checkpoint-dir stage2_6tuple_run \
    --time-limit-sec 36000 \
    --target-class-indices all

# (Resume after a pause/crash)
python3 scripts/stage2_sixtuple_enumerate.py \
    --workers 8 \
    --checkpoint-dir stage2_6tuple_run \
    --resume

# Final verification + verdict (reads checkpointed output)
python3 scripts/stage2_verify_mk_identity.py \
    --checkpoint-dir stage2_6tuple_run \
    --k 3 \
    --emit-evidence research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_STAGE2_M6_<DATE>.json

# Stage 2b (8-tuple) — only after 2a VERIFIED
python3 scripts/stage2_eighttuple_enumerate.py \
    --workers 16 \
    --checkpoint-dir stage2_8tuple_run \
    --time-limit-sec 86400
```

## What to send back

When 2a completes, send back:
- `stage2_6tuple_run/state.json` (progress and gate values)
- `stage2_6tuple_run/orbit_sums.jsonl` (per-orbit record: canonical form,
  orbit size, Clifford weight, sig_6 per class)
- `research/evidence/PF_E8X_INHOMOGENEITY_BASIS_Q468_STAGE2_M6_<DATE>.json`
- Approximate wall-clock and machine specs

I will pick up from there: add the ledger row, run the three verifiers, commit
and PR comment, and set Stage 2b direction depending on the P2 result.

## Scope / guardrails (carried forward from A1 / A2 / A3 / A4)

- Pre-continuum: no Yang-Mills existence, continuum limit, OS positivity, or
  mass-gap claim.
- Patch-level / frozen-enumeration invariance; not "permanent".
- Inflation M_2 = M_1² is a global, scale-stepped map; not "local".
- Track-3 features are non-local four-window intersection descriptors; not
  "local".
- The m_6 / m_8 orbit-sum identities, if VERIFIED, remain exact algebraic
  identities on the frozen E8-X-GRAV-R2D class enumeration — not statements
  about any continuum limit.

## Follow-up plan status at this hand-off

- ✅ Step 1 (Option 2) — extra-matrix features (A2)
- ✅ Step 2 Stage 1 (Option 1) — walk-closure polynomial test (A3)
- ✅ Step 3 (Option 3) — rank-2 ceiling verification: refuted on the patch;
  the empirical ceiling was a feature-engineering artifact (A4)
- ⏳ Step 2 Stage 2 (Option 1) — 6- and 8-tuple orbit-sum identity enumeration
  (this package; local-run overnight)
