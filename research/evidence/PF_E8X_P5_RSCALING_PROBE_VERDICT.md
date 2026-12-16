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
