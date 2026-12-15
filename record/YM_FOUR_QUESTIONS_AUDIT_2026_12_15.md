# Audit: Q1-Q4 framing against the papers, the symbol audit, and the live ledger

Date: 2026-12-15. Scope: `record/YM_FOUR_QUESTIONS.md` and `record/ym_map.json`
as merged at commit `89ddd1d` (PR #177). No numerics are re-run here; the
underlying evidence files are unchanged and the map's self-check still passes
(`record/tools/build_ym_map.py --check` = 24 facts, 0 errors).

This is an audit of wording and scope. It flags (A) a documented symbol
collision the map currently glosses over; (B) one bullet in Q1 that was
overtaken by the SPINOR-WALK / GALOIS-WALK merges; (C) vague "needs" lines
that do not state a falsifier the repo can test; (D) one Q2 obstruction row
(E8-X-NONCRYST) that belongs in the map but isn't cited. Proposed edits are
in diff form; applying them is a separate step.

## Preamble to add at the top of `YM_FOUR_QUESTIONS.md`

> These four questions are the four requirements of the Clay quantum
> Yang-Mills existence-and-mass-gap problem, not of the dissertation or of
> this record. The record characterizes the E8 cut-and-project geometry as
> it bears on each; it does **not** supply an action, a scaling limit, a
> reflection-positivity argument, or a gap theorem. The external committee
> statement [SRC-YM](LEDGER.md#src-ym) concerns a different lattice model
> and is source-asserted; nothing below depends on it.
>
> **Symbol note.** In this map, `q_{2k}` denotes the moment ratio
> `m_{2k}/m_2^k` of the zero-field operator `D_0` on the E8 model set
> (repo convention since E8-X-INVARIANTS). The Sharpe papers (Paper 4 §4.3)
> use `q_k` for fractional failure-band overlap areas, a different quantity.
> The collision is deliberate and documented in
> `SYMBOL_REFERENCE_AUDIT_2026_12_15`; read `q` by context.

## Q1. A gauge action on an inhomogeneous point set

### Edit E1-Q1 (requirement — keep as is)
The current requirement line is correct and crisp.

### Edit E2-Q1 (verified list — one bullet is now out of date; two new facts to add)
The bullet reading "Multi-hop walk counts and directional invariants raise
the within-group variance of q4 explained to W = 0.99" is still correct, but
the two subsequent bullets (SPINOR-WALK, GALOIS-WALK) now go further.
Re-order so the statistical fit is followed immediately by the exact
identities, and make the reader see the gap:

> - Multi-hop walk counts and directional invariants raise the within-group
>   variance of q4 explained to W = 0.99 (q6 0.93, q8 0.83), a
>   cross-validated **statistical** fit. [E8-X-WALK-PROBE]
> - One class key (|x|² = 243.64, degree 71) is three G-orbits of sizes
>   7,200, 2,400, 3,600 whose q4 differs by 1.9%: a necessary condition for
>   q4 not being a function of G-invariants of the orbit alone.
>   [E8-X-WALK-PROBE]
> - `m_4 = (1/4)[d² + Σ_{a ~ o}(d_a − 1) + L_4]` is an **exact identity**
>   on D_0, verified to 1.03e-14 on all 255 classes. L_4 is the
>   Clifford-weighted sum over oriented 4-cycles through the origin.
>   [E8-X-SPINOR-WALK]
> - The closed-4-walk sums on the parallel and perpendicular link blocks
>   are **Galois conjugates** `a ± b√5` with rational `a, b`
>   (denominators in {1, 2, 5, 10}) on all 255 classes; `corr(b√5/a, q4) =
>   −0.967`. [E8-X-GALOIS-WALK/A1,A2]
> - The window pair-overlap prediction of the first and second moments of
>   `(a, b√5)` across classes misses the patch average by 1.51% and 3.09%
>   respectively: the pair-level bridge from window overlaps to walk sums
>   is **not established**. [E8-X-GALOIS-WALK/B1]

### Edit E3-Q1 (not_determined — now partly stale)
Current: "...no closed form or exact identity is found." This is overtaken
by SPINOR-WALK. Replace with:

> No gauge action is constructed in the record. An **exact identity** is
> now known for `m_4` in `(degree, L_4)` and for the Galois split `a ± b√5`
> of walk-4 sums, but no exact closed form is known for `m_6, m_8`, and no
> exact bridge is known from window pair-term counts to the `(a, b)` of the
> Galois split (measured residuals: 1.5%, 3.1%).

### Edit E4-Q1 (needs — too vague; add a falsifier the repo can test)
Current "needs" names no observable. Replace with:

> (F1) Exhibit integer linear combinations of window pair-term overlap
> classes on `∂W` that equal `(a, b)` of the Galois decomposition exactly
> on all 255 classes, or produce a proved obstruction (the 1.5% / 3.1%
> residuals of E8-X-GALOIS-WALK/B1 are the thresholds to beat). (F2) If
> (F1) holds, state the lattice gauge action whose local link weight is
> the resulting pair of window counts, and the local statistic it depends
> on.

## Q2. A defined scaling or continuum limit

### Edit E1-Q2 (verified — one critical exact obstruction is missing)
E8-X-NONCRYST establishes an **exact** no-go for a rank-4 invariant lattice
under 2I: the icosian traces include `2φ, 2/φ`, which are irrational.
This is the sharpest Q2 fact the record owns and it currently isn't cited.
Add:

> - The 4-dimensional action of the binary icosahedral group `2I` has
>   traces `±2φ, ±2/φ` (irrational), so no rank-4 lattice is invariant
>   under `2I` or under `2I × 2I`; a crystallographic `R^4` limit is
>   therefore ruled out by symmetry alone. [E8-X-NONCRYST]

Also tighten the inflation bullet: `diag(φ, −1/φ)` maps the model set into
itself (E8-X-SYMMETRY/S6), but only 26.7% of sites have a site preimage —
the map is not surjective on the model set, so it is not a lattice
refinement. State that explicitly.

### Edit E2-Q2 (not_determined — keep)
Correct as written.

### Edit E3-Q2 (needs — point at E8-X-SCALING-CRITERIA concretely)
The ym_map already names E8-X-SCALING-CRITERIA. Spell out what each of its
four criteria would require, so a reader sees what a Q2 pass actually looks
like:

> (F1) Fix the scale parameter: a sequence of patches `{W_n}` (e.g.,
> `|x| ≤ R_n` or iterated inflation `M_1^n`) with a stated rate.
> (F2) Fix the object: name which observables are to have a limit
> (local moment distribution of `D_0` over orbit classes, `N(R)/R^4`,
> or a chosen correlation function).
> (F3) **For existence**: convergence of the chosen observable in `n`
> with a rate (e.g., `N(R_n)/R_n^4 → c ∈ (0, ∞)` within 1.5% over four
> consecutive blocks beyond `|x|² ≤ 250`, plus an independent
> completeness audit). (F4) **For absence**: a proved obstruction — e.g.,
> log-periodic oscillation of `N(R)/R^4` derivable from the Lapidus
> complex dimensions of the gap string (Paper 2 §6; `ω_n = 1 + 2inπ/lnφ`),
> or a quantitative version of the E8-X-NONCRYST no-go that transfers to
> a candidate observable.

## Q3. Reflection positivity

### Edit E1-Q3 (verified — identify "the 60 reflections" more precisely)
The verified list says "60 reflections" without specifying which Coxeter
structure. Add a half-line so a future reader can check: the block-diagonal
symmetry group of order 14,400 is `|2I|² = 120²`, and the 60 reflections
are the `H_4` Coxeter reflections acting equally on the parallel and
perpendicular factors.

### Edit E2-Q3 (not_determined — keep)
"Only the textbook argument for translation-covariant lattices with no
crossing links is shown to be unavailable" is accurate given the 2.0%
crossing-link finding.

### Edit E3-Q3 (needs — add falsifiers that a verifier could check)
Current "needs" is a direction, not a target. Replace with:

> (F1) For the bond-midplane reflection that maps 42.7% of sites to sites,
> classify the 57.3% non-image sites by window-depth, and construct a
> finite OS Gram for a candidate two-face kernel (SU(2) heat kernel
> `K_t(AB^{-1})` with `t` to be fixed, cf. PF-I12 positive-gluing
> comparison) that is invariant under one of the 60 reflections. (F2) Or
> produce a formal no-go that rules out link kernels in a defined class
> (e.g., gauge-invariant nearest-neighbour character expansions) under
> all 60 reflections.

## Q4. A mass gap

### Edit E1-Q4 (verified — add a one-line framing clarifier at the top)
The four verified bullets are structural facts about the **fermionic**
operator `D_0` (E8-X-ZEROMODES, E8-X-FIBINPUT, E8-X-EXTRAMODES, E8-X-SLICE),
not partial progress on the requirement itself. Add this clarifier line
before the bullets:

> The verified items below concern the zero-field spinor walk operator
> `D_0` (equivariance under `2I × 2I`, an index-protected zero-mode
> count, and the Z5 slice relation). They are **not** partial progress
> on a gauge-theory Hamiltonian gap: `D_0` is a fermionic walk operator,
> not an SU(N) transfer matrix, and its zero modes are not a mass gap.
> The symbol audit documents the distinction from the "Dirac operator"
> of Paper 4 §15 (a fractal-string operator on 1D gap lengths).

### Edit E2-Q4 (not_determined — keep; the SRC-YM pointer is correct)

### Edit E3-Q4 (needs — add concrete falsifiers)

> (F1) Define an SU(2) electric-only Hamiltonian `H_el = ε · Σ_e C_e` on
> the E8 patch with Fibonacci-class-weighted coefficients (short-root
> weight `t`, long-root weight `1`) and state the exact gap in terms of
> the shortest cycle length `g(G)` on the enumerated patch; this is a
> finite reference gap, not a Yang-Mills claim. (F2) Add a Wilson
> plaquette term with class-dependent coupling `λ_f` and show either
> that the electric gap persists uniformly as the patch grows, or that
> it closes at some `λ_f = λ_c`. (F3) Separately, prove or refute `dim
> ker D_0 = 4` for all `R` (currently observed at 8 radii, stated as
> **open** in E8-X-ZEROMODES).

## Cross-cutting

- **Symbol `W` is overloaded** across the bullets of Q1-Q3 and Q4: the
  acceptance window `W` (E8-X-WINDOW) and the within-tie variance-explained
  score `W` (E8-X-INVARIANTS, E8-X-TIE-ABLATION, E8-X-WALK-PROBE). The
  preamble above names this; no edit elsewhere needed.
- **"The E8 Voronoi cell" wording** (Paper 4 §15.6) describes an
  8-dimensional object. The ledger's `W` is the 4-dimensional perpendicular
  projection window (1200 facets, 720 vertices, `r_in = 0.909`). The ym_map
  avoids this pitfall; keep it that way.
- **Cite by content, not by paper number.** The symbol audit documents a
  four-way numbering collision across the five source PDFs (`Paper 2` file
  is cited inside the series as "Paper 3", etc.). The ym_map already does
  not cite the papers by number; preserve that.

## What this audit does not do

- It does not run any numerics; the `--check` verifier passes unchanged.
- It does not land the proposed edits; it records them for review.
- It does not change the `status: open` on any of Q1-Q4.
- It does not alter `pillars.json` or the ledger. The pillars already carry
  the rows cited above; the map is the only document whose wording needs
  the tightenings here.
