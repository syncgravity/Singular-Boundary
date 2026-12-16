# L4-WINDOW minimal reduction program (Track 3, pre-registered 2026-12-16)

Date: 2026-12-16. Pre-registered program, not a result. Phase 1 planned to
run before Phase 2 / 3 are defined.

## Scope

[E8-X-L4-WINDOW](LEDGER.md#e8-x-l4-window) established that `m_4^X(y)` is an
**exact** weighted sum of indicators of 4-window intersections, over
**1,260,720** sum-zero root 4-tuples, to 1e-14 on all 255 classes, for
three operator variants (`D_0` with unit parallel link vectors, parallel-
`α_par`, perpendicular-`α_perp`). The identity is subsumed by the
[Galois walk-sum decomposition](LEDGER.md#e8-x-galois-walk) at the 4-tuple
level: `m_4^P = a + b√5` and `m_4^G = a − b√5` with rational `a, b`.

**Question of this program.** What is the **minimum-cardinality** subset
`S ⊂ {sum-zero 4-tuples}` and the smallest fixed set of coefficients
(ideally with a closed form in `φ`) such that the restricted sum still
reproduces `m_4^P` and `m_4^G` exactly on all 255 classes?

**Why this matters, honestly.** This is Track 3 of the follow-up program
set out in the previous session's closure of the back-reaction chain.
It is the **algebraic foundation** step: an exact reduction of `m_4` in
window-overlap terms establishes a *non-Euclidean* algebraic basis on
the model set — one that any later NC-geometry (Track 2) or Lorentzian-
lift (Track 1) construction can be built on. Without this, the "continuum"
in a derived-continuum program would be defined on top of an opaque
1.26M-term identity. With it, the continuum sits on a compact algebraic
base in `Q(φ)` / `Q(√5)`.

**Non-goals (hard):**
- No Yang–Mills existence claim.
- No continuum or `R^4` limit claim.
- No mass gap claim.
- No OS positivity claim.
- No reflection positivity claim.
- Q1–Q4 of `YM_FOUR_QUESTIONS.md` **unchanged** by this program whatever
  the outcome. If the minimal reduction succeeds, the record gains a
  new ledger row stating exactly what was reduced; it does not promote
  any of Q1–Q4 from `open`.

## Three-phase plan (phase gates pre-registered; later phases may be
skipped or amended with their own pre-reg)

### Phase 1 — Orbit structure of the 1.26M 4-tuples under 2I × 2I

**Script:** `research/verification/e8_exact/18_l4_window_tuple_orbits.py`.

**Observables (JSON output):**
- `n_tuples_total` (should equal 1,260,720 per E8-X-L4-WINDOW).
- `n_orbits` under the 2I × 2I = 14,400-element action on roots
  (componentwise on 4-tuples, after canonicalisation by sorting the
  tuple as an unordered multiset).
- `orbit_size_histogram`: counts per orbit size.
- `stabilizer_order_histogram`: counts per stabilizer order; orbit-
  stabilizer identity `|orbit| × |stabilizer| = 14,400` checked per
  orbit.
- `orbit_representatives`: canonical tuple representative per orbit.

**Gates (pre-registered; P3 amended — see below):**
- **P1 (partition).** Every sum-zero 4-tuple belongs to exactly one
  orbit; the orbit sizes sum to 1,260,720. **Fails → HALT.**
- **P2 (orbit-stabilizer identity).** For every orbit, `|orbit| ×
  |stabilizer| = 14,400`. Max rel err ≤ 0. **Fails → HALT.**
- **~~P3 (orbit-sum = full sum at fixed y).~~ WITHDRAWN 2026-12-16** — mis-specified.
  For fixed non-G-fixed `y`, `w_X(T)` is G-invariant but `1[y ∈ W_T]` differs
  across `T` in the same orbit because `s_i` transforms under G. The correct
  identity is G-orbit-averaged and belongs to Phase 2. See the
  [Phase 1 script docstring](../research/verification/e8_exact/18_l4_window_tuple_orbits.py)
  for the amendment text.
- **P3' (amended, origin consistency).** At `y = 0` (the unique G-fixed
  point in the model set), `1[0 ∈ W_T]` is G-invariant, so orbit-sum = full-sum
  exactly. Verified to within 1e-12. Substituted for the withdrawn P3.

**Expected compute:** ~30 s on 2 cores (vectorized orbit-stabilizer
enumeration with hashed canonical form).

**Classification for Phase 1 outcome:**
- `ORBIT_STRUCTURE_RESOLVED` — P1, P2, P3' all pass; table emitted.
- Any gate fails → `HALT_PHASE1`, no phase 2.

### Phase 1 result (2026-12-16, run on user's M1 locally after cloud verify)

Status: **`ORBIT_STRUCTURE_RESOLVED`**. All amended gates pass.
Evidence: [`research/evidence/PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json`](../research/evidence/PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json).

Compression: **1,260,720 tuples → 276 orbits** (4,567×).

Orbit-size spectrum (with stabilizer orders `|stab| = 14,400 / |O|`):

| orbit size | stab | # orbits | tuples |
|---:|---:|---:|---:|
| 120 | 120 | 18 | 2,160 |
| 1,440 | 10 | 84 | 120,960 |
| 2,400 | 6 | 24 | 57,600 |
| 3,600 | 4 | 12 | 43,200 |
| **7,200** | **2** | **132** | **950,400** |
| 14,400 | 1 | 6 | 86,400 |

P3' at origin: full-sum count = orbit-sum count = **160,440** (tuples T
with 0 ∈ W_T). Exact match.

### Phase 2 — Window-overlap signatures and the orbit-sum identity (pre-registered 2026-12-16, Phase 1 having passed)

Phase 2 computes, for each of the 276 orbit representatives `t_O` and
each of the 255 class representatives `y_c`, the integer
`n(O, c) = #{T ∈ O : y_c ∈ W_T}` (the number of tuples in orbit `O` for
which the class rep `y_c` falls in the 4-window intersection `W_T`).

**The orbit-sum identity (exact, G-invariant):**

`m_4^X(y_c) = Σ_O w_X(t_O) · n(O, c)`

`m_4^X(y_c)` is the stored class-rep value in
`research/evidence/PF_E8X_INVARIANTS_2026_12_14.json` (per-class `m4`
with weight `X = D_0` for unit parallel link vectors; `P` and `G`
variants are in L4-WINDOW's `L4_means`).

Computation of `n(O, c)`: for each orbit rep `t_O` compute
`(s_1, s_2, s_3)_perp`; for each class c enumerate the orbit of `y_c`
under 2I × 2I in perpendicular space; count sites that satisfy
`y + s_i ∈ W` for `i = 1, 2, 3` (and `y ∈ W` by construction, since the
sites are in the model set); multiply by `|stab(y_c)| / |stab(t_O)|` to
convert class-site counts to orbit-member counts.

**Gates (pre-registered):**

- **Q1 (shape and non-negativity).** The signature matrix is a (276, 255)
  integer matrix. All entries ≥ 0; all ≤ |O_max| = 14,400. **HALT on fail.**
- **Q2 (m_4 identity, D_0).** Σ_O w_{D_0}(t_O) · n(O, c) = stored m_4(c)
  on all 255 classes to within relative error 1e-10. **HALT on fail.**
- **Q3 (signature collapse).** Group orbits by identical signature vectors.
  Report `n_signatures ≤ 276`. Report the collapse ratio
  `276 / n_signatures`.
- **Q4 (rank over Q).** Compute rank of the `n_signatures × 255` signature
  matrix over `Q`. Report rank; implications for minimal-basis dimension.

**Classification (pre-registered):**

- `SIGNATURE_COMPACT` — `n_signatures ≤ 20` AND rank ≤ 10 → compact
  algebraic basis; promote to Phase 3 (closed-form test).
- `SIGNATURE_MODERATE` — `20 < n_signatures ≤ 50` → small algebraic basis;
  Phase 3 may yield a partial closed form.
- `SIGNATURE_LARGE` — `n_signatures > 50` → no compact algebraic basis;
  close Phase 2 with the bound as the result.
- `HALT_Q*` — any gate fails → methodology stop.

**Expected compute:** ~2 h on 3 cores (276 orbit reps × ~25 s per orbit;
each orbit requires per-site in-W_T testing on the ~1.1M-site patch).

### Phase 3 — Closed-form test (specified only after Phase 2 passes)

If Phase 2 yields a small basis (`< 20` signature classes, say),
attempt to express each basis element's contribution as a monomial in
`φ` or a linear combination thereof. If a closed form exists, state it
with symbolic (sympy) verification.

Pre-registered outcomes (if Phase 3 runs):
- **D1** — Minimal basis has closed form in `φ`. Window pair-term
  overlaps fully reconstruct `m_4^P, m_4^G`; the Galois-walk bridge is
  closed with an explicit formula.
- **D2** — Minimal basis is small (`< 20`) but no closed form.
  Explicit algebraic bridge with a finite small number of free
  parameters.
- **D3** — Minimal basis is comparable to the orbit count. No compact
  algebraic bridge; the tuple structure is irreducible.
- **D4** — Algorithm fails to converge or terminates with ambiguous
  state. Methodology stop; recorded as attempted.

## What this program does and does not do

**Does:**
- Give a compact, exact algebraic basis for `m_4^P, m_4^G` on the E8
  model set, suitable as the foundation for Track 2 (Connes spectral
  triple gauge sector on `D_0`) and Track 1 (Wick-rotated Lorentzian
  lift of `2I × 2I`).
- Provide (if D1 or D2) an answer to the open question Paper 3 §3.2
  flagged: whether `q_4 / q_2 = cos 36°` can be derived algebraically
  from `τ : ω → ω²`, now adapted to the E8 / H_4⊕H_4' setting.

**Does not:**
- Change the `open` status of Q1–Q4.
- Make any continuum, Yang–Mills, OS or mass-gap claim.
- Replace or diminish the earlier L4-WINDOW identity; it refines it.
- Imply anything about the two HMC-hard regimes (k=5, k=0.5 m=64) of
  the Move C scope probe; Move C remains bounded, not falsified, as
  established.

## Chain status going forward

- Track 3 (this program) runs first — exact algebraic, non-Euclidean,
  no methodology risk.
- Track 2 (Connes triple gauge sector) runs on the Track 3 basis
  once Phase 3 closes.
- Track 1 (Lorentzian lift of `2I × 2I` via J-operator Wick rotation)
  runs last, on the Euclidean algebraic structure that Tracks 3 and 2
  will have established.
