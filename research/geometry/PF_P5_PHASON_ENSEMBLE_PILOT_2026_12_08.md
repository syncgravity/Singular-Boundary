# P5 — quenched dynamical phason-window pilot ensemble (2026-12-08)
Script `research/verification/p5_dynamical_phason/01_phason_ensemble.py`; evidence `research/evidence/PF_P5_PHASON_ENSEMBLE_PILOT.json` (+ `.log`). Regimes, coupling convention (A_ij = g y_mid^T Ω (φ_j−φ_i), Ω=e12+e34: C5-invariant, zero for uniform φ) and protocol notes approved by the user 2026-12-07 22:48 MT and fixed in the script docstring before the run.
**Scope boundary:** quenched phason-window pilot at R=2.0 only. No back-reaction of the Dirac spectrum on φ. No continuum Yang–Mills, mass-gap or OS claim.
Runtimes (from log): 246 s, 233 s, 291 s per regime (T=600 trajectories, 120 measurements each, 2-core container).

## Calibration notes
- g-linearity (regime 1, one configuration): Δk(4) = −4.09e-11 at g=1e-3, −4.09e-9 at g=1e-2; ratio 100.0 ⇒ quadratic (perturbative) response. Closes the D3 note.
- Production g chosen so rms(A)≈0.10 rad on the first 10 configurations: g=2.36 (0.5,256), 3.16 (5,256), 1.19 (0.5,64). Measured rms A over production: 0.102, 0.101, 0.100.
- Step size retuned in 150-trajectory burn-in (adaptation 0.8/1.15 every 20 trajectories).
- Null: same sampled active masks (so ⟨N_act⟩ matched exactly), A_ij iid Gaussian with the pooled production ⟨A²⟩.

## Results
| (κ,m²) | eps | acceptance | N_act | τ_int(N_act) | C(1)/C(0) at ∂W |
|---|---|---|---|---|---|
| (0.5,256) | 0.0067 | 0.81 | 255.0±3.5 | 1.3 | 0.19 |
| (5,256) | 0.0023 | 0.73 | 246.1±2.1 | 8.6 | 0.29 |
| (0.5,64) | 0.0035 | 0.45 | 274.8±7.0 | 16.1 | 0.016 |

k(4) differences (σ from paired per-configuration differences, τ-corrected):
| regime | real − null | σ | real − noA (A=0, same set) | σ |
|---|---|---|---|---|
| (0.5,256) | −7.4e-4 | −32.5 | −7.1e-5 | −3.6 |
| (5,256) | −9.8e-4 | −32.7 | −5.5e-4 | −17.0 |
| (0.5,64) | +7.1e-4 | +25.2 | −5.3e-4 | −21.8 |

## Gates (pre-registered) and verdicts
- Sampler (acceptance in [0.60,0.95]): PASS for (0.5,256) and (5,256); FAIL for (0.5,64) (0.45; retune insufficient; its numbers are reported but not gate-grade).
- Collective flips (ξ_∂W > 1 link, i.e. C(1)/C(0) > 1/e): FAIL at all three regimes (0.19, 0.29, 0.016). No evidence of collective boundary flips.
- Claim gate (k(4) differs from the variance-matched null by ≥3σ at both stiffness points): formally MET (−32.5σ, −32.7σ).
## Interpretation (kept narrow)
The formal gate is met, but it does not support a dynamical-phason claim. The real A is smooth in φ (gradient-like, near pure-gauge), so it shifts the spectrum less than iid link noise of equal variance; the large σ is mainly the difference between structured and white phase noise, which the pre-registered null does not separate from any genuine window-dynamics effect. Versus A=0 on the same sets the k(4) effect is small (−7e-5 to −5.5e-4, i.e. <0.4% of k(4)). The sign of real−null flips at (0.5,64), where the sampler gate failed.
Not pre-registered, so NOT run: a link-shuffled-A null (permute the real A values among active links, preserving their distribution but destroying spatial structure) would isolate the structure effect. Proposed as the next pre-registered step, together with a retuned (0.5,64) run (smaller eps, longer burn-in).
Status: bounded; a quenched pilot result, not evidence for or against the E8 Yang–Mills program.
