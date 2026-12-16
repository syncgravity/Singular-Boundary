# Three moves, three roles: Penrose 𝒥, reflective gravity, interior stress-energy

Date: 2026-12-16. A framing document, not a result. Follows
[CONTINUUM_AND_GAP_FROM_NONCONTINUUM](CONTINUUM_AND_GAP_FROM_NONCONTINUUM_2026_12_16.md)
(PR #181). Introduces no numerics and changes no claims; `--check` passes
unchanged.

## Why these three are separate

Three different mathematical moves have been mixed together in some of the
record's own prose (Paper 3 §4.1, Paper 4 §9, Pillar 1 wording). Making
them distinct sharpens what has been tested, what is open, and what it
would take to close each.

### Move A — Penrose conformal infinity 𝒥 (Chapter 9)

A rescaling `ĝ_ab = Ω² g_ab` of a continuum metric on a smooth
manifold-with-boundary `ℳ̄ = ℳ ∪ 𝒥`, with `Ω → 0`, `∇_a Ω ≠ 0` on 𝒥
(Penrose–Rindler Definition 9.6.11). Designed for conformally invariant
structure — massless fields, null cones, the Weyl tensor, BMS asymptotic
symmetry. Mass is **not** conformally invariant; Ω rescaling scrubs it.
Requires a smooth manifold; a discrete model set does not satisfy the
definition. The record's import is **one defining property only**
(Ω → 0 on ∂W), as Paper 3 §4.1 explicitly states.

### Move B — Reflective gravity (symmetry / projection coupling)

Intrinsic structural coupling between parallel and perpendicular sectors
of the projection. Concretely: the `|2I|² = 14,400` block-diagonal
symmetry group with `det A = det B` for every element, the 60 `H_4`
reflections, the Galois swap `τ: ω → ω²`, the conformal-factor /
boundary-depth variable `Ω` as a G-invariant on the perpendicular
coordinate. No field equations, no stress-energy — only the algebraic
consequences of the model set's own structure.

### Move C — Interior stress-energy (dynamical back-reaction)

Hypothesis that the perpendicular / interior sector carries effective
stress-energy or back-reaction that curves or constrains the observable
geometry. A dynamical, field-equation claim that goes beyond either A
(mathematical rescaling) or B (algebraic coupling). This is the
"hidden-domain-as-gravitating-sector" or (user terminology) "perpendicular
as dark matter" reading.

## What the record bounds, per move

### On Move A (𝒥 import)

[E8-X-GRAV](LEDGER.md#e8-x-grav) is the direct test of whether the
Penrose-style `Ω` extends beyond its defining property to a usable
metric structure on the discrete set.

- **Verified:** `Ω(y) = d(y, ∂W)/r_in` is G-invariant on the perpendicular
  coordinate. ✓
- **Refuted:** `Ω`-scaled edge lengths are **not** a metric;
  Ollivier–Ricci and the local heat kernel fall with depth only through
  vertex degree.
- **Refuted:** The reference non-constant `N_a N^a` profile of Paper 4 §9
  is **not reproduced** on the exact E8 point set
  ([E8-X-GRAV-R2](LEDGER.md#e8-x-grav-r2) gates G4, G5 fail). Euclidean
  Delaunay/Regge on the E8 set fails.

**Reading.** The 𝒥 analogy on ∂W is formal: one defining property matches;
the surrounding machinery (metric rescaling, continuity on
manifold-with-boundary, peeling behavior, BMS group) does not transfer to
the discrete set and has in parts been refuted when attempted literally.
This matches the thesis commitment to reading (1) at the model-set level.

### On Move B (reflective gravity)

[E8-X-SYMMETRY](LEDGER.md#e8-x-symmetry) is the exact algebraic content.

- **Verified:** block-diagonal symmetry group has 14,400 elements with
  `det A = det B` on every element; 60 reflections; the window `W` is
  preserved by all 14,400; inflation is a semigroup.
- **Verified** ([E8-X-NONCRYST](LEDGER.md#e8-x-noncryst)): the group's
  traces are irrational, so no rank-4 periodic lattice is invariant under
  it.
- **Verified** ([E8-X-GRAV-R2E](LEDGER.md#e8-x-grav-r2e)): the local
  moment ratios `q_4, q_6, q_8` of `D_0` are not functions of `|y|²` or
  `(|y|², Ω)` alone, so "reflective gravity" is **not** reducible to a
  local function of the perpendicular radius or boundary depth.

**Reading.** Move B is substantive and exact at the symmetry level. It
is *not* the classical general-relativistic curvature reading (that was
refuted under Move A). It is the finding that parallel and perpendicular
sectors are coupled by exact algebraic relations — in particular, every
reflection on one factor is accompanied by a specific reflection on the
other, with equal determinant.

### On Move C (interior stress-energy / back-reaction)

The `p5` quenched dynamical-phason campaign is the direct test of
whether the interior sector back-reacts on observables beyond fixed
window-boundary geometry.

- [E8-P5-QUENCH](LEDGER.md#e8-p5-quench): quenched phason ensemble on
  ∂W, bounded NULL; no collective flips; spectral shifts **under 0.4%**.
- [E8-P5-S1](LEDGER.md#e8-p5-s1): linear-response Stage 1 triggered by
  the pre-registered `N_act` rule; back-reaction shifts **0.6 – 1.4%**;
  no collective boundary ordering. The smallest detectable back-reaction
  at R = 2.0 under the pilot's conditions.
- [E8-P5-S2](LEDGER.md#e8-p5-s2): Stage 2 annealed smooth-weight HMC
  stopped at validation (model/computational stop, not a physics result;
  R = 2.0, dim 3,364, static-limit rel dev 1.11).

**Reading.** The "interior as gravitating sector with its own
back-reaction" hypothesis has been tested on finite patches and is
**bounded**, not falsified: any back-reaction that exists at R = 2.0 is
at the 0.6 – 1.4% level and shows no collective boundary response.
That is a quantitative constraint, not evidence for a gravitating
interior sector. A stronger regime would be needed to detect a positive
signal above the noise floor.

## Separation from the Q1-Q4 Yang-Mills gap

None of A, B, C is a route to a 4-D continuum Yang-Mills mass gap by
itself. Specifically:

- **A alone** supplies no gap: Ω rescaling is conformal, mass is not
  conformally invariant.
- **B alone** supplies no gap: algebraic coupling between sectors gives
  structure to observables but does not define a gauge-invariant
  Hamiltonian or a spectral gap for one.
- **C with a positive signal** could conceivably supply an energy scale
  (the back-reaction amplitude), but a mass gap is a spectral statement
  about a specified operator, and p5 did not define such an operator —
  only observables sensitive to back-reaction. The current bound is
  evidence that if a gap comes from C, its amplitude at R = 2.0 is at
  the 0.6-1.4% scale.

Q1-Q4 of [YM_FOUR_QUESTIONS.md](YM_FOUR_QUESTIONS.md) remain open as
stated. This document does not change their status.

## Distinguishing observables for a next pass

The user's sharp question — *what observable would distinguish
"interior/perpendicular stress-energy" from a pure static projection
window-boundary effect?* — admits concrete partial answers given the
record.

### Already answered partially (by p5):

- A quenched phason ensemble *is* the static window-boundary scenario
  (only the geometric selection of which `Z^n` points fall inside the
  tiling window varies). It gave spectral shifts **< 0.4%**.
- A linear-response measurement with the pre-registered `N_act` rule
  captures first-order back-reaction. It gave **0.6 – 1.4%**.
- The *difference* between these two numbers, if it is real and not a
  methodological artifact (~0.2 – 1.0%), is the back-reaction amplitude
  above the static-window floor at R = 2.0.

### Would further discriminate:

- **(T1) R-scaling test.** If a back-reaction amplitude at R = 2.0 is
  ~1%, run the same probe at R = φ², φ³. A stress-energy source should
  scale predictably with `N` (or with `R^k` for some `k` set by the
  dimension of the hypothesized interior field). A static window effect
  should scale with boundary-fraction ∝ 1/R. The two scalings separate
  at larger R.
- **(T2) Collective-mode test.** p5 Stage 1 found "no collective
  boundary response." A back-reacting gravitating sector should exhibit
  **coordinated** flips (a correlation length greater than one tile
  spacing); a static window effect should not. The correlation length
  of phason flips under linear response is the distinguisher.
- **(T3) Localized source.** Place a localized perturbation in
  observable space (a point defect or a weighted link on a single site)
  and measure the perpendicular-space response at increasing distance.
  A stress-energy source should give a decaying correlated response with
  a characteristic length; a static window effect should give only a
  local change at sites whose `y` sits near ∂W.

None of T1-T3 is in the current record; each is a specific extension of
the p5 methodology.

## Recommended standing in the record

- The 𝒥 analogy on ∂W: **settled** as symbolic (one defining property
  imported). The surrounding Chapter 9 machinery does not transfer to
  the discrete set and the attempts under Move A's reading are
  refuted. No further "𝒥 on ∂W" claims should be made in the record
  without first establishing a derived continuum in which 𝒥 can live
  (Mechanisms I/II/IV of [CONTINUUM_AND_GAP_FROM_NONCONTINUUM](CONTINUUM_AND_GAP_FROM_NONCONTINUUM_2026_12_16.md)).
- Reflective gravity (Move B): **substantive and exact at the symmetry
  level**, as recorded in E8-X-SYMMETRY, E8-X-NONCRYST, E8-X-GRAV-R2E.
  Not a classical metric effect (refuted under A).
- Interior stress-energy (Move C): **bounded, not falsified**. The p5
  rows record the current quantitative constraint. Further tests
  T1-T3 would discriminate within the bound.
- Q1-Q4 Yang-Mills gap: **unchanged by any of A, B, C alone**.

## What this document does not do

- Does not change the status of GOAL, Q1-Q4, or any ledger row.
- Does not run numerics; `--check` passes unchanged.
- Does not commit to T1, T2, or T3 as next work; names them so the
  distinguishing-test question has a concrete shape.
- Does not resolve whether a derived continuum exists; that is the
  question of
  [CONTINUUM_AND_GAP_FROM_NONCONTINUUM](CONTINUUM_AND_GAP_FROM_NONCONTINUUM_2026_12_16.md).
