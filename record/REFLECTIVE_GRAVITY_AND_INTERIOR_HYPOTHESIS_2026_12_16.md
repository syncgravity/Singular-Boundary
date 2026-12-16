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

## Distinguishing observables — candidate tests, not committed work

*What observable would distinguish "interior / perpendicular stress-energy"
from a pure static projection window-boundary effect?* The question admits
concrete partial answers from the record and three candidate sharper tests
below. **Each test is a specification, not committed work.** The record
has shown a specific failure mode (E8-X-GRAV: window depth, degree and
orbit shell are collinear, so any depth effect is confounded with degree)
and the p5 campaign has already exercised much of this machinery; any new
test here must respect those controls.

### Already answered partially (by p5)

- A quenched phason ensemble *is* the static-window-boundary scenario
  (only the geometric selection of which `Z^n` points fall inside the
  tiling window varies). It gave spectral shifts **< 0.4%**.
- A linear-response measurement with the pre-registered `N_act` rule
  captured first-order back-reaction. It gave **0.6 – 1.4%**.
- The *difference* between these two numbers, if real and not a
  methodological artifact (~0.2 – 1.0%), is the back-reaction amplitude
  above the static-window floor at R = 2.0.

### Scope guards that apply to every T-test below (mandatory)

Any T-test in this family, pre-registered or run, must carry these
guards in its docstring **before** the first run:

1. **No continuum or Yang-Mills claim.** The test reads on
   "interior back-reaction vs static window geometry" only. It does
   **not** address Q1-Q4 of [YM_FOUR_QUESTIONS.md](YM_FOUR_QUESTIONS.md);
   those stay `open` regardless of the outcome. In particular, no
   positive result is a claim of R^4 Yang-Mills existence, a continuum
   limit, reflection positivity, or a mass gap.
2. **Degree- and static-window-matched baseline.** Every observable
   reported is the raw value **and** the shift against (a) a
   degree-matched null (sites with the same vertex-degree spectrum,
   different `y`), and (b) the quenched-phason / static-window baseline
   of E8-P5-QUENCH. Raw uncalibrated shifts do not count: E8-X-GRAV
   showed that `Ω` and degree are collinear on this patch, so any depth
   signal is ambiguous without a degree-matched comparator.
3. **Finite-patch scope.** Domain is a finite open E8 patch; no
   thermodynamic-limit claim is made. The patch radius and site count
   are stated with the result.
4. **Pre-registration.** The observable, the baseline, the sensitivity
   threshold and the stop rule are written into the script docstring
   before the first run, in the style of rg_inflation_m2 and p5. Changes
   after the first run are recorded as amendments; gates that a change
   would move are re-run.

### T1 — R-scaling of the back-reaction amplitude

- **Observable.** The back-reaction amplitude `A(R)` from the p5
  linear-response protocol repeated at R ∈ {2.0, φ², φ³} with the
  same `N_act` rule and the same observable normalisation.
- **Static-window baseline.** `A_quench(R)` from E8-P5-QUENCH style
  at the same radii.
- **Degree control.** Reported with the degree distribution at each R;
  the "excess back-reaction" `ΔA(R) = A(R) − A_quench(R)` is reported
  net of the degree shift between the quenched and linear-response
  samples.
- **Discrimination.** Static boundary effects scale with boundary
  fraction `∝ 1/R`. A stress-energy source should scale with `R^k`
  for some `k` set by the dimension of the hypothesised interior field.
  The two scalings separate at larger R.
- **Falsification gate.** If `ΔA(R) / A_quench(R)` stays within ±50%
  of a 1/R law across the three radii, record as "consistent with
  static-window effect, no evidence of stress-energy scaling."
  If it tracks a distinctly different power with the three-point fit
  ruling out 1/R at a stated confidence, record as "positive-signal
  candidate" and queue the next R for confirmation.
- **Known hazard.** φ³ is where E8-X-EXTRAMODES found the tuned
  28-mode crossing; the test must note the extra modes explicitly
  and not conflate them with back-reaction.

### T2 — Correlation length of phason flips under linear response

- **Observable.** Two-point correlation `C(r)` of phason flips in the
  linear-response sample, where `r` is the parallel-space distance
  between flip sites.
- **Static-window baseline.** `C_quench(r)` from the quenched
  phason ensemble.
- **Degree control.** Both correlations computed separately by
  vertex-degree class (3, 4, 5) and site-weighted to match the shared
  degree distribution before comparison.
- **Discrimination.** p5 Stage 1 found "no collective boundary
  response," interpreted here as `C(1)/C(0) < 1/e` (the implicit
  threshold already used in E8-P5-QUENCH). A back-reacting gravitating
  sector should exhibit a correlation length `ℓ_c > 1` tile spacing.
- **Falsification gate.** If `C(r) / C_quench(r)` stays within ±20%
  for `r ≤ 3` tile spacings, record as "no collective back-reaction."
  If it rises above threshold at `r ≤ 3`, record as "positive-signal
  candidate" and queue a larger-R repeat for confirmation.
- **Known hazard.** p5 Stage 2's smooth-weighted HMC stopped at
  validation (E8-P5-S2); any annealed extension must specify a
  computational scope that fits the compute budget.

### T3 — Localized observable-space source, perpendicular response

- **Observable.** The perpendicular-space response at site `y` to a
  localized observable-space perturbation (a point defect or a weighted
  link at a single site), as a function of parallel distance between
  perturbation and response site. Reports `R(d)` for `d ∈ {1, …, d_max}`
  tile spacings.
- **Static-window baseline.** The same measurement with no perturbation
  (gives the static noise floor).
- **Degree control.** Response measured separately by the vertex-degree
  class of the responding site and the perturbed site; a ratio to the
  degree-weighted null is reported.
- **Discrimination.** A stress-energy source should give a decaying
  correlated response with a characteristic length. A static window
  effect should give only a local change at sites whose `y` sits near
  ∂W; no `d`-dependence beyond the first tile.
- **Falsification gate.** If `R(d) − R_null(d) < 2σ_null` for all
  `d ≥ 2`, record as "no propagating response." If a decay with
  characteristic length `ℓ_R ≥ 2` tile spacings is resolved at stated
  confidence, record as "positive-signal candidate."
- **Known hazard.** Localised perturbations can break the `2I × 2I`
  equivariance (E8-X-ZEROMODES); the test must either preserve the
  equivariance explicitly or quantify the equivariance-breaking
  contribution separately.

### Recommended standing: not a work queue

T1, T2, T3 are **candidate specifications only**. Running all three
blindly would not sharpen the question beyond what one well-chosen test
would achieve. Two roads:

- **Road A — Close as framing.** Merge this doc as a boundary marker:
  the thesis commits to reading (1) at the model-set level, the p5
  campaign gives the current bound on interior stress-energy, and T1-T3
  are *available* specifications for any future sharpening. No new
  compute, no new scripts. The record is cleaner for a reader; the
  dissertation can cite a bounded and separated state.

- **Road B — Pick one and specify in script.** Write a pre-registered
  script for one test (candidate first: a small-N
  annealed-vs-quenched back-reaction run that extends p5 with a
  scope that fits the compute budget), with the four scope guards
  above, and either (i) stop at the specification as a pre-registered
  gate for later, or (ii) run it after local review of the compute
  requirements.

The author decides between A and B; this doc does not pre-empt that
choice.

### Road B executed — scope-probe verdict (2026-12-16)

Road B was taken at R ∈ {2.0, φ²} via
[`research/verification/p5_dynamical_phason/04_r_scaling_scope_probe.py`](../research/verification/p5_dynamical_phason/04_r_scaling_scope_probe.py).

**Overall verdict: `REPORT_ONLY`** (G6 stop rule triggered). Full
narrative and per-cell tables:
[`research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT.md`](../research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT.md).
Payload and applied-gates verdict JSON:
[`research/evidence/PF_E8X_P5_RSCALING_PROBE_phi2.json`](../research/evidence/PF_E8X_P5_RSCALING_PROBE_phi2.json),
[`research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2.json`](../research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2.json).

- G0 PASSED at R = φ² (`N_patch_exact = N_patch_proxy = 961`,
  `disagree = 0`, `grad_rel_err = 6.7 × 10⁻⁷`).
- G6 STOP: **0 of 3 regimes gate-grade** at R = φ² (HMC acc = 0.493,
  0.077, 0.233 — eps inherited from R = 2.0 is too large for the larger
  phase space). By pre-registered rule the probe is REPORT_ONLY and no
  gate-grade verdict is emitted.
- Taking numbers at face value anyway, on the intensive functional
  (T/N_act, the right surface per Stage 1's amendment): 1 of 9 cells is
  POSITIVE_CANDIDATE and is carried by the k = 5 regime whose acc = 0.077
  is the worst; 3 of 9 are STATIC_CONSISTENT; 5 of 9 are INCONCLUSIVE
  with error bars often larger than the signal. No pattern consistent
  with positive back-reaction survives the gate failure.
- Primary-extensive N_act is uniformly above band; per Stage 1's own
  amendment this is volume bookkeeping, not dynamics.

**Consequence for this doc.** Move C (interior stress-energy) remains
**bounded, not falsified**: the R = 2.0 Stage 1 bound of 0.6–1.4% stands,
and one R = φ² data point under the same methodology is now on record as
REPORT_ONLY. No existing bound is loosened; no new bound is established;
Q1–Q4 of `YM_FOUR_QUESTIONS.md` unchanged.

**Amendment A1 (analytic eps rescale, 04b, 2026-12-16).** HMC step size
rescaled by `(241/961)^(1/4) = 0.70766`. 1/3 regimes gate-grade
(k0.5_m256.0 at acc = 0.60). The one gate-grade result on the intensive
C1/C0 surface: `r = 0.096 ± 0.159`, **2.76σ below** the static-window
±30% band — suggestive (not strong) that back-reaction decays faster
than 1/R with R. Pre-rescale A0 hint of "possibly growing Move C" did
not survive the cleaner sampling.

**Amendment A2 (targeted empirical pilot tune, 04c, 2026-12-16).** Both
targeted regimes (k5.0_m256.0 and k0.5_m64.0) TUNE_FAILED after 4 pilot
iterations. Acc plateaued at 0.22-0.48 (k=5) and 0.12-0.48 (k=0.5,
m=64) with non-monotone behavior: in several iterations acc *fell* when
eps was reduced, inconsistent with smooth log-concave HMC. These two
targets are HMC-hard at R=φ² under Stage 1's fixed L=10 leapfrog. A
methodology redesign (different L, NUTS, per-regime preconditioner)
would be needed — outside the current pre-registration chain.

**R-scaling probe chain closed.** 04 → 04b/A1 → 04c/A2 all point to the
same reading: Move C remains **bounded, not falsified**, with one clean
R = φ² data point suggesting back-reaction bounds tighter than 1/R. The
pattern is consistent with "small, bounded back-reaction, not runaway or
dominant." See `research/evidence/PF_E8X_P5_RSCALING_PROBE_VERDICT.md`
for the full chain narrative.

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
  rows record the current quantitative constraint. T1-T3 are candidate
  specifications for a future sharper test, not committed work; each
  must carry the four scope guards above.
- Q1-Q4 Yang-Mills gap: **unchanged by any of A, B, C alone**.

## What this document does not do

- Does not change the status of GOAL, Q1-Q4, or any ledger row.
- Does not run numerics; `--check` passes unchanged.
- Does not commit to T1, T2, or T3 as next work; names them as
  candidate specifications, each with mandatory scope guards and
  degree-matched baselines.
- Does not decide between Road A (close as framing) and Road B (pick
  one and pre-register); that is the author's call.
- Does not resolve whether a derived continuum exists; that is the
  question of
  [CONTINUUM_AND_GAP_FROM_NONCONTINUUM](CONTINUUM_AND_GAP_FROM_NONCONTINUUM_2026_12_16.md).
