# Continuum and mass gap in the non-continuum thesis

Date: 2026-12-16. A framing document, not a result. Introduces no numerics
and changes no claims; `--check` passes unchanged (`build_ym_map`: 25 / 0,
`build_record`: 129 claims / 59 evidence / 0 errors).

## Scope

The program thesis ([E8-THESIS](LEDGER.md#e8-thesis), 10 Dec 2026) is that
no standard `R^4` continuum Yang-Mills limit is to be sought from finite
E8 cut-and-project patches, and that the program is re-centred on exact
cut-and-project algebraic and spectral properties. Yang-Mills **existence**
is taken as a question that the Balaban RG programme addresses on
hypercubic lattices ([SRC-YM](LEDGER.md#src-ym), source-asserted; this
record does not depend on it).

The question this document frames: *given a non-continuum model set, what
would it mean for "a continuum" and "a mass gap" to arise from it, and how
do current record facts constrain each candidate?*

The purpose is to sharpen what the next round of work should target by
making explicit that `continuum` and `mass gap`, taken at face value, each
split into several inequivalent mathematical statements under this
thesis — and that any closure claim must fix which statement is meant.

## 1. "Continuum" — candidate meanings

### 1a. `R^4` continuum via lattice-spacing → 0

Standard sense, as in the Clay statement.

**Ruled out at the symmetry level.** E8-X-NONCRYST: the 4-dimensional
action of the binary icosahedral group `2I` has irrational traces
(`±2φ, ±2/φ`), so no rank-4 lattice is preserved by `2I` or `2I × 2I`.
There is therefore no hypercubic or other rank-4 periodic lattice
analogue of the E8 model set. This is not a general no-result; it is a
specific no-go for this candidate construction. Consequence: a continuum,
if it exists, is **not** of type 1a.

### 1b. φ-inflation RG fixed point

The inflation `M_1 = diag(φ, −1/φ)` maps the model set into itself
([E8-X-SYMMETRY/S6](LEDGER.md#e8-x-symmetry)), with **26.7%** of sites
having a site preimage. Iterating the inflation is a candidate scale
transformation; the "scale axis" is parameterised by the inflation step
rather than by a metric lattice spacing. The record carries the proposal
[E8-X-SCALING-CRITERIA](LEDGER.md#e8-x-scaling-criteria) with four
requirements: (i) scale parameter, (ii) observable, (iii) convergence
rate for existence, (iv) proved obstruction for absence.

**Present state.** `N(R)/R^4` oscillates at 3-8% up to `|x|² ≤ 100`
([E8-X-GRAV-R2C/E2 fails](LEDGER.md#e8-x-grav-r2c)); local moments depend
on depth at fixed degree (MIXED, [E8-X-GRAV-R2D](LEDGER.md#e8-x-grav-r2d),
[E8-X-GRAV-R2E](LEDGER.md#e8-x-grav-r2e)); the `rg_inflation_m2` campaign
(`M_2 = M_1²`, PR #141) found no scale-invariance candidate in either
series. No convergence is shown; no obstruction is proved.

### 1c. Connes spectral triple

The dissertation's stated pathway (Paper 4 §14.2 and §15): the "continuum"
is the noncommutative geometry defined by a spectral triple `(A, H, D)`,
where `A` is a C*-algebra of equivariant observables on the model set,
`H` is the spinor Hilbert space, and `D` is `D_0` (the equivariant Dirac
operator of [E8-X-ZEROMODES](LEDGER.md#e8-x-zeromodes)). The Moran-equation
complex dimensions `ω_n = 1 + 2πin/lnφ` (Paper 2 §6; the book's
`1 + iπn/lnφ` version is off by a factor 2 per the symbol audit) provide
the specific spectral signature. The spectral action `S = Tr f(D/Λ)`
descends to a finite one-loop action (Paper 4 §15) via the chain
`Fibonacci → Moran → complex dimensions with Re ω > 0 → convergent
residue sum`.

Under this reading, `R^4` does not appear at all; it is replaced by the
C*-algebra spectrum.

### 1d. Hull of the tiling

Standard construction for an aperiodic solid: the compact metrisable
dynamical system `Ω` of the model set under translations (Paper 2 §3.4,
Paper 4 §15.1) carries a crossed-product C*-algebra `C(Ω) ⋊ R^4`. This is
the classical "continuum" that applies to Penrose tilings. The record does
not test this reading directly.

### 1e. Equivariant smearing algebra (not in the record)

Candidate not currently named in the ledger: the algebra of
`2I × 2I`-equivariant Schwartz functions on `R^4` (or a weighted Hilbert
space on the model set). The "continuum" is the test-function space of a
distribution-valued QFT built on this algebra rather than on `S(R^4)`.

## 2. "Mass gap" — candidate meanings

### 2a. Standard: a spectral gap for a gauge-invariant Hamiltonian

The Clay statement: `spec(H) ⊂ {0} ∪ [Δ, ∞)` with `Δ > 0`, on a physical
Hilbert space of a `4D` quantum `SU(N)` gauge theory ([GOAL](LEDGER.md#goal)).
Open in the record (Q4 of [YM_FOUR_QUESTIONS.md](YM_FOUR_QUESTIONS.md));
no gauge-invariant Hamiltonian is yet constructed on the E8 model.

### 2b. Fermionic gap: smallest nonzero `|E|` of `D_0` above the index-protected zero modes

Measured. From [E8-X-ZEROMODES](LEDGER.md#e8-x-zeromodes):

| R | N | smallest nonzero `|E|` |
|---|---:|---:|
| 1.236 | 121 | 0.382 |
| 2.000 | 241 | 0.118 |
| 2.618 (φ²) | 961 | 0.0522 |
| 3.236 | 1,681 | 0.0467 |
| 4.236 (φ³) | 7,561 | 0.00125 |

The ratio from `R = φ²` to `R = φ³` is `0.0522 / 0.00125 ≈ 42`. For the
class-weighted `D_w` at `t = φ²` the parallel sequence is `0.382, 0.307,
0.0191, 0.00151` at `R = 1.236, 2.0, 2.618, 3.8`
([E8-X-EXTRAMODES](LEDGER.md#e8-x-extramodes)).

**Reading.** If the fermionic gap *is* "the mass gap", it **vanishes** as
`R` grows across the available patches. The vanishing is empirically
strong; it is not yet proved in any `R → ∞` sense. This reading does not
support a "massive non-continuum" interpretation of the model unless
(i) the trajectory stabilises above some threshold not yet probed, or
(ii) the gap vanishes in a metric `R → ∞` limit but is positive under a
different continuum notion (e.g., 1c spectral-triple sense).

### 2c. Spectral-triple gap of `D`

In a spectral triple `(A, H, D)` the relevant quantity is the lowest
nonzero singular value of `D` after projecting out its finite-dimensional
kernel. For the record's `D_0` on finite patches this coincides with
case 2b and shrinks with `R`. The spectral-action chain (Paper 4 §15)
establishes **finiteness** of the one-loop action, not a positive
spectral gap for `D` itself.

### 2d. Transfer-operator gap

The gap of the time-evolution transfer matrix for a gauge-invariant
Hamiltonian. Open; depends on Q4.

### 2e. Index-protected separation

The 4 index-protected zero modes of `D_0` are separated from the rest of
the spectrum by the smallest nonzero `|E|`, which is positive on every
finite patch by construction. Trajectory as in 2b.

### 2f. Fibonacci / Moran log-periodic structure

The imaginary parts `πn/lnφ` of the Moran complex dimensions produce
log-periodic structure with period `2 lnφ ≈ 0.96` in `ln(E/E_P)` (Paper 1
§12.2, dispersion relation (21)-(22)). This is oscillation on top of any
mass scale, not a mass gap.

## 3. How a continuum and a gap could jointly arise

Four candidate mechanisms, formed as pairs of (continuum sense, gap sense,
bridge). Each mechanism has a definite data trail and a definite open
piece.

### Mechanism I — Connes-triple continuum with gauge-sector spectral gap

**Continuum:** 1c. **Gap:** a statement about a gauge-sector operator
constructed from the triple (not about `D_0` itself).

- **In the record:** `D_0` with index-protected kernel ≥ 4; the finite
  spectral action chain for scalars; the Moran complex dimensions;
  equivariance under `2I × 2I`.
- **Open:** the gauge sector of the triple — the inner-fluctuation space
  `A → A + a`, `a ∈ Ω¹_D`, and the spectral action on it; a positivity
  or gap statement for that spectrum.
- **Falsifier:** exhibit a positive gap in the gauge-sector spectral
  action as `R` grows across the available patches, or prove it vanishes
  on a stated functional class.

### Mechanism II — φ-inflation RG fixed point with scaling-eigenvalue gap

**Continuum:** 1b. **Gap:** a scaling eigenvalue of the inflation map
restricted to gauge-invariant observables.

- **In the record:** `rg_inflation_m2` (PR #141); explicit observables;
  the finding that no scale-invariance candidate appeared in either
  series.
- **Open:** whether a *gauge-invariant* observable (not yet defined in
  this program) can be constructed whose inflation dimension is positive
  under `M_2 = M_1²`.
- **Falsifier:** extend `rg_inflation_m2` to a gauge-sector observable
  derived from `D_0` (for example `Tr f(D_w / Λ)` for class-weighted
  `D_w`) and find a positive dimension, or prove no such observable
  exists on a defined class.

### Mechanism III — Hull continuum with transfer-matrix gap

**Continuum:** 1d. **Gap:** the standard transfer-matrix gap for a
dynamics on `L²(Ω)`.

- **In the record:** nothing directly.
- **Open:** everything (defining the dynamics on the hull, the state
  space, the transfer matrix).
- **Not a first-lane candidate** here: the record carries no hull
  machinery and the lift would be substantial.

### Mechanism IV — Equivariant smearing continuum with OS mass gap

**Continuum:** 1e. **Gap:** the Osterwalder-Schrader mass gap for a
distribution-valued gauge field on the equivariant smearing algebra.

- **In the record:** the 60 `H_4` reflections of the block-diagonal
  symmetry group (E8-X-SYMMETRY); the parallel/perpendicular Galois
  swap; equivariant `D_0`; the 2.0% crossing-link count on the origin
  plane.
- **Open:** OS positivity of a specific two-face kernel under one of the
  60 reflections (PF-I12 positive-gluing style, now adapted to the E8
  patch); a defined distribution-valued field compatible with the
  equivariant smearing.
- **Falsifier:** build a positive two-face kernel invariant under one of
  the 60 reflections and show a positive mass gap, or produce a no-go
  on a defined class of kernels (gauge-invariant nearest-neighbour
  character expansions).

## 4. Closure claim this document proposes

**Claim.** A statement that "a mass gap arises from the non-continuum
thesis" must specify (a) which of the four continuum senses (1a-1e) is
meant, (b) which of the five gap senses (2a-2f) is meant, and (c) through
which bridge (one of I-IV, or a new one) the two are related. Any
"closure" that does not fix `(a, b, c)` is ambiguous between distinct
mathematical statements with different truth values.

**Consequence for the record.** The GOAL row (Clay statement) corresponds
to `(a) = 1a`, `(b) = 2a`. Under the record's own thesis, **1a is
excluded by E8-X-NONCRYST**, and no mechanism I-IV is a direct route to
(2a) on (1a). GOAL therefore remains `open` in the Clay sense and this
document does not change that. What this record *could* close is a
different gap statement, under a different `(a, b, c)` triple, and such a
closure must be stated as a separate ledger row with its own evidence,
not conflated with GOAL.

**Recommended first lane:** Mechanism I. Reasons: (i) it uses the
operator the record already carries (`D_0`) and the triple framework the
dissertation already names; (ii) it is low-compute and can begin inline
with a definition of the inner-fluctuation space `Ω¹_{D_0}` restricted to
the finite patch; (iii) its falsifier is sharp — a positive gap under `R`
scaling, or proof of vanishing — and testable on existing patch data.

**Recommended second lane:** Mechanism II. Reasons: (i) the
`rg_inflation_m2` infrastructure exists; (ii) a gauge-sector observable
`Tr f(D_w / Λ)` can be derived from E8-X-FIBINPUT; (iii) the scaling
question would either produce a positive-dimension candidate or
strengthen the "no scale-invariant observable" finding already in
STATE.md.

**Third lane (medium):** Mechanism IV. Reasons: the 60 reflections are
in hand; the PF-I12 positive-gluing construction is already in the
record's history and can be ported.

**Not recommended now:** Mechanism III.

## 5. What this document does not do

- Does not change the status of GOAL, Q1-Q4, or any ledger row.
- Does not run any numerics; `--check` passes unchanged.
- Does not claim a mass gap exists or fails to exist under any
  particular `(a, b, c)` triple.
- Does not clarify the relationship between the E8 model and the Balaban
  RG programme; that remains for SRC-YM to carry.

## 6. What a next pass could land

- A new ledger row `E8-X-CLOSURE-FRAME` recording `(a, b, c)` triples
  that the program considers in scope, and a one-line disposition for
  each (studied, under study, declined, out of scope).
- A `research/verification/e8_exact/` script that enumerates
  `Ω¹_{D_0}` on the `R ≤ 2.618` patch and gives its dimension (Mechanism
  I's first measurable).
- An extension of `rg_inflation_m2` to a class-weighted `Tr f(D_w / Λ)`
  observable (Mechanism II's first measurable).
