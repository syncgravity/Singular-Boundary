# E8-X P5 R-scaling scope probe — verdict (2026-12-16)

**Overall verdict: REPORT_ONLY** (G6 stop rule triggered).

Evidence:
- `PF_E8X_P5_RSCALING_PROBE_phi2.json` — raw payload from
  `04_r_scaling_scope_probe.py --probe` at R = φ² on the user's M1, 3 regimes,
  PROD = 300, SKIP = 2, 150 burn-in.
- `PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2.json` — the applied-gates verdict
  payload (G3–G5 tables + G6 gate report), produced by
  `04_r_scaling_scope_probe.py --verdict`.

## Why REPORT_ONLY

Pre-registered Stage 1 rule (02_backreaction_linear_response.py): a regime is
*gate-grade* only when HMC acceptance is in [0.60, 0.95]. Observed acceptance
at R = φ² with the eps inherited from R = 2.0:

| regime | acc R = 2.0 | acc R = φ² | R = 2.0 | R = φ² |
|---|---:|---:|:---:|:---:|
| k0.5_m256.0 | 0.820 | 0.493 | gate | fail |
| k5.0_m256.0 | 0.701 | 0.077 | gate | fail |
| k0.5_m64.0  | 0.460 | 0.233 | fail | fail |

0 of 3 regimes are gate-grade at R = φ². G6 therefore blocks promotion to any
of STATIC_CONSISTENT / POSITIVE_CANDIDATE / INCONCLUSIVE at the probe level.
The step size eps was tuned for R = 2.0 and is too large for the larger
phase space at R = φ² (dim-4N grows from 964 to 3844).

## What the numbers show anyway, with that caveat

`r_null = 2.0 / φ² = 0.764` (pre-registered analytic default for
boundary-fraction 1/R on a 4D ball). G4 band ±30%: [0.535, 0.993].

**Intensive surface (T / N_act — the surface Stage 1's amendment named as
the right one, since it removes extensive-volume bookkeeping):**

| regime | obs | r = A(φ²) / A(2.0) | σ_r | verdict |
|---|---|---:|---:|---|
| k0.5_m256.0 | N_act | 15.6  | 9.66 | INCONCLUSIVE (1.5σ above) |
| k0.5_m256.0 | C1/C0 |  0.31 | 0.21 | INCONCLUSIVE (1.1σ below) |
| k0.5_m256.0 | A2    | 14.8  | 85.6 | INCONCLUSIVE (0.2σ above) |
| k5.0_m256.0 | N_act |  2.52 | 0.66 | POSITIVE_CANDIDATE (2.3σ above) |
| k5.0_m256.0 | C1/C0 |  1.50 | 4.92 | INCONCLUSIVE |
| k5.0_m256.0 | A2    |  0.80 | 1.02 | STATIC_CONSISTENT |
| k0.5_m64.0  | N_act |  2.67 | 1.54 | INCONCLUSIVE (1.1σ above) |
| k0.5_m64.0  | C1/C0 |  0.87 | 1.77 | STATIC_CONSISTENT |
| k0.5_m64.0  | A2    |  0.64 | 0.47 | STATIC_CONSISTENT |

**Reading, honest:** 1 of 9 intensive cells is POSITIVE_CANDIDATE and is
carried by the k = 5 regime whose acc = 0.077 is the worst in the probe —
the sampler barely moves at that regime. Three cells are STATIC_CONSISTENT.
The remaining five are INCONCLUSIVE, several with error bars larger than
the signal. No pattern consistent with a positive back-reaction signal
across regimes survives the gate failure.

**Primary surface (extensive T)** shows uniformly-above-band N_act in all
three regimes (POSITIVE_CANDIDATE or INCONCLUSIVE above). Per Stage 1's own
amendment, this is a volume-bookkeeping artifact: T ≈ 4·N_act·k(4) is
extensive, so a regime with more sites has a larger T whatever the physics.
A signal carried only by extensive-N_act does not justify POSITIVE_CANDIDATE
status; the intensive table above is the right surface, and it shows
nothing clean.

## What this means for the framing doc

The hypothesis under test ([Move C](../../record/REFLECTIVE_GRAVITY_AND_INTERIOR_HYPOTHESIS_2026_12_16.md#move-c-interior-stress-energy-dynamical-back-reaction):
interior-perpendicular stress-energy) remains **bounded, not falsified**,
and the R = 2.0 bound of 0.6–1.4% from E8-P5-S1 is now accompanied by one
R = φ² data point that is REPORT_ONLY because the sampler step size was
not re-tuned. The methodological stop is clean: no existing bound is
loosened, no new bound is established, no Yang–Mills claim is made.

## Amendment A1 run (2026-12-16): analytic eps rescale by 0.70766

Script: `research/verification/p5_dynamical_phason/04b_r_scaling_probe_eps_rescaled.py`.
Payload: [`PF_E8X_P5_RSCALING_PROBE_phi2_A1.json`](PF_E8X_P5_RSCALING_PROBE_phi2_A1.json).
Verdict JSON: [`PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A1.json`](PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A1.json).

**Gate status under A1:**

| regime | acc_R=2.0 | acc_R=φ² (A0) | acc_R=φ² (A1) | A1 gate |
|---|---:|---:|---:|:---:|
| k0.5_m256.0 | 0.820 | 0.493 | **0.600** | **PASS** |
| k5.0_m256.0 | 0.701 | 0.077 | 0.157 | fail |
| k0.5_m64.0  | 0.460 | 0.233 | 0.367 | fail |

**1 of 3 regimes gate-grade at R = φ² under A1** — the pre-registered
decision tree case B. Overall probe verdict remains `REPORT_ONLY` by G6
(any regime fail → REPORT_ONLY), but the one clean regime now gives a
defensible per-cell verdict.

**Gate-grade regime (k0.5_m256.0) — intensive surface (T/N_act) at c=1.0:**

| obs | r | σ_r | verdict (dist, side) |
|---|---:|---:|---|
| N_act | 28.50 | 17.42 | INCONCLUSIVE (1.58σ above) |
| C1/C0 | **0.096** | 0.159 | **POSITIVE_CANDIDATE (2.76σ _below_ band)** |
| A2    | 12.91 | 74.69 | INCONCLUSIVE (0.16σ above) |

**Direction reversal from the A0 reading.** Pre-rescale (A0) had a
single INCONCLUSIVE-above hint on the intensive surface that could be
read as "possibly growing Move C". After eps rescale with the one regime
that now clears the gate, the only POSITIVE_CANDIDATE in intensive is
**below** the band — i.e. the back-reaction in C1/C0 at R = φ² is
_smaller_ than the static-window 1/R prediction, not larger.
That would be consistent with "Move C decays faster than 1/R with R"
rather than "Move C grows with R". Caveats: it's a single regime, a
single observable, on a ratio with small denominators at both R, and
the signal is right at the 2σ threshold — not a strong rejection of
static-window.

**Primary-extensive table** (volume-bookkeeping caveat applies to
N_act): both C1/C0 at k0.5_m256.0 (POSITIVE_CANDIDATE 2.67σ _below_
band) and C1/C0 at k5.0_m256.0 (POSITIVE_CANDIDATE 5.75σ _below_ band)
point the same direction. k5.0_m256.0 is REPORT_ONLY (gate failure) so
only the k0.5_m256.0 row carries weight, but the pattern — C1/C0
_shrinking_ faster than 1/R — is consistent across the two regimes.

**Reading, honest.** The A1 run does **not** support the "growing
Move C" hint from A0. If anything, the one gate-grade data point is a
tighter upper bound on Move C than Stage 1 alone gave: on the intensive
C1/C0 surface the R-scaling of back-reaction is smaller than the
static-window null allows. Move C remains bounded, now with a
suggestive (but not strong) directional hint that it bounds tighter
than 1/R at R = φ².

**What A1 does NOT establish** (same non-goals as A0):
no Yang-Mills claim, no continuum claim, no mass gap, no OS positivity,
no change to Q1-Q4. Still a bounded scope probe.

## Amendment A2 run (2026-12-16): targeted empirical pilot tune — both regimes TUNE_FAILED

Script: `research/verification/p5_dynamical_phason/04c_r_scaling_probe_targeted_tune.py`.
Payloads: [`PF_E8X_P5_RSCALING_PROBE_phi2_A2.json`](PF_E8X_P5_RSCALING_PROBE_phi2_A2.json),
[`PF_E8X_P5_RSCALING_PROBE_phi2_A2_pilot.json`](PF_E8X_P5_RSCALING_PROBE_phi2_A2_pilot.json),
[`PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A2.json`](PF_E8X_P5_RSCALING_PROBE_VERDICT_phi2_A2.json).

**Pilot trajectories (50 trajectories per probe, max 4 probes per regime):**

k5.0_m256.0:

| iter | eps | acc |
|---:|---:|---:|
| 0 (A1) | 0.001648 | 0.157 |
| 1 | 0.000808 | 0.360 |
| 2 | 0.000560 | 0.220 |
| 3 | 0.000303 | 0.320 |
| 4 | 0.000198 | 0.340 |

k0.5_m64.0:

| iter | eps | acc |
|---:|---:|---:|
| 0 (A1) | 0.002494 | 0.367 |
| 1 | 0.001871 | 0.120 |
| 2 | 0.000749 | 0.420 |
| 3 | 0.000560 | 0.480 |
| 4 | 0.000448 | 0.480 |

**Both regimes TUNE_FAILED** — acc plateaus at 0.22–0.48 and 0.12–0.48 across the 4 pilot probes. Shrinking eps further does not reliably raise acc, and in several iterations (k=0.5 m=64 iter 1 and iter 2; k=5 iter 2) acc *falls* when eps is reduced. That is not standard HMC behaviour: for a smooth log-concave target, acc is monotone increasing as eps → 0. The plateau at a well-sub-gate acc, combined with the non-monotone trajectory, means these two targets are **HMC-hard at R=φ² under Stage 1's fixed L=10 leapfrog**. The analytic rescale (A1) didn't help; the empirical pilot (A2) can't find an in-band eps either. A methodology redesign (different L, a NUTS sampler, a target-adapted preconditioner) would be needed — that is outside the current pre-registration chain.

**Decision tree outcome: case F.** 0/2 targeted regimes gate-grade → the A1 state stands. Overall probe closes with A1 as the final gate-grade attempt.

## Final state of the R-scaling scope probe

- **Chain:** 04 (REPORT_ONLY, 0/3 gate-grade) → 04b / A1 (REPORT_ONLY, 1/3 gate-grade; k0.5_m256.0 clean) → 04c / A2 (both targeted regimes TUNE_FAILED; A1 stands).
- **Overall probe verdict:** `REPORT_ONLY`. One gate-grade data point at R=φ² (k0.5_m256.0 via A1). Two regimes unresolved under current methodology.
- **What the one gate-grade data point shows** (intensive C1/C0 at c=1.0, k0.5_m256.0): `r = A(φ²) / A(2.0) = 0.096 ± 0.159`, 2.76σ **below** the static-window 1/R band. Suggestive — not strong — that back-reaction decays with R faster than the static-window null predicts.
- **Move C status:** **bounded, not falsified**. Stage 1's R=2.0 bound (0.6–1.4%) stands. The R=φ² data point is on the "less back-reaction than static-window" side on the intensive C1/C0 surface, with the two other regimes HMC-hard under the current sampler setup.
- **Non-goals preserved throughout:** no Yang-Mills claim, no continuum claim, no mass gap, no OS positivity, no change to Q1-Q4. GOAL remains open in the Clay sense.

**What a defensible further pass would need** (not proposed here, listed for the record): a methodology redesign (different HMC inner steps L, NUTS sampler, per-regime target-adapted preconditioner) with its own pre-registration. Not a continuation of the current amendment chain, which is now closed.

## What a defensible follow-up would need

An independent pre-registration (a separate doc, not this probe's gates)
with:

1. eps re-tuning at R = φ² to achieve acc ∈ [0.60, 0.95] on at least two
   regimes. This is a methodology change that was not in the scope-probe
   spec and cannot be added post-hoc.
2. A pre-computed `r_null` from measured patch boundary-fractions (not the
   analytic 1/R default).
3. Independent seeds per regime for a block-bootstrap of the ratio
   uncertainty, not just rec-level bootstrap.

Those three items are a sensible spec for the next pass if the Move C
question is to be sharpened further. If not, this probe closes p5 at
R = 2.0 plus one bounded R = φ² data point, both with REPORT_ONLY labels
at R = φ², and the framing doc is the standing scope record.

## Non-goals (as always)

- Not a Yang–Mills existence claim.
- Not a continuum claim.
- Not a mass-gap claim.
- Not reflection positivity.
- Q1–Q4 of `YM_FOUR_QUESTIONS.md` unchanged.
