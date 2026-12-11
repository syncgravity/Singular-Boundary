# qc_boundary_interior: full ladder under amendment A1 (10 Dec 2026)

Status: numerical, run once. Docstring SHA-256 `48b01438cf9912313825b951c60cb41c99ad4e74fe37c3de560264e03bd06ef0` (A1, signed off by the user 10 Dec 19:39 MT; unchanged for this run). Script `research/verification/qc_boundary_interior/00_qc_dW_ratio_test.py` (the verdict code was added after sign-off; the docstring and all criteria were not changed). No gate, threshold or definition was altered.

Scope: zero-field single-particle spectral test on finite open E8-model-set patches. It does NOT establish continuum Yang-Mills existence, rotational/translational restoration, OS positivity, SC-1 refinement or a mass gap.

Ladder: series A = phi, phi^2, phi^3 (N = 121, 961, 7561); series B = 2/phi, 2, 2 phi (N = 121, 241, 1681). 2/phi and phi give the same N = 121 graph (identical numbers). The requested radius list contained phi^3 and 4.236 (the same radius), so four new radii were run: 1.236, 1.618, 3.236, 4.236. G1 (validated at R = 2.0 and phi^2, worst 0.127%) covers all t-tilde; G2 passed at both KPM radii (worst SE/R 0.10% at t-tilde = 4); G3, G4 passed everywhere. Job times: E8 3.236 332 s, E8 4.236 573 s.

## Verdicts (locked criteria, per t-tilde, no pooling)
| t-tilde | verdict | locked reason |
|---|---|---|
| 0.25 | Refuted-Bounded | control reproduces R at 3/3 (A) and 2/3 (B) points |
| 1 | Refuted-Bounded | control reproduces R at 2/3 (A) and 2/3 (B) points |
| 4 | Refuted-Bounded | series A: M1 step 20.6% (> 15%) |

("Control reproduces R" means |R_res - R_ctrl| < max(3 sd, 0.03).)

## R_res = k_dW,res / k_W0,res and diagnostics
| point | N | R_res (t-tilde 0.25 / 1 / 4) | R_raw | mean degree dW / W0 (res) | TV deg (res) | corr(depth, degree) |
|---|---|---|---|---|---|---|
| 1.236 = 1.618 | 121 | 1.000 / 1.000 / 1.000 | 1.006 / 1.003 / 0.992 | 33.0 / 33.0 | 0.000 | 0.9999 |
| 2.0 | 241 | 0.942 / 0.946 / 0.930 | same | 46.0 / 26.3 | 1.000 | -0.74 |
| 2.618 | 961 | 1.024 / 1.046 / 1.120 | 1.110 / 1.196 / 1.328 | 41.0 / 45.1 | 0.419 | 0.94 |
| 3.236 | 1681 | 1.014 / 1.025 / 1.055 | same | 46.0 / 50.9 | 1.000 | 0.15 |
| 4.236 | 7561 | 0.984 / 0.955 / 0.890 | 1.070 / 1.117 / 1.164 | 52.9 / 47.3 | 1.000 | 0.75 |

Random-partition control: mean 1.000 with sd 0.001 to 0.013 everywhere (non-degenerate). Z4 comparators C1 / C2 (t-tilde 0.25, 1, 4): R = 0.75-0.89 / 0.31-0.62 / 0.07-0.15 and 0.87-0.90 / 0.72-0.76 / 0.46-0.64, all differing from R_res by more than 5%. Residual-permutation control: sd about 1e-16 at N <= 961 (degenerate, report-only) and 7e-5 to 6e-4 at 3.236 and 4.236; exact-degree shuffle degenerate (report-only).

## Flags (degree confound, as directed)
- Degree-disjoint residual sectors (TV = 1.000): R = 2.0, 3.236, 4.236. Any separation from the random-partition control there may be a degree effect, not window depth. The three radii where the control is "broken" at t-tilde = 4 (B: 2.0 and 3.236; A: 4.236 only) are exactly these.
- N = 121 (1.236 = 1.618): window depth is 99.99% a function of degree (residual of order 4e-4), so the residual sectors carry no independent depth information and R_res = 1.000 reflects that, not a measured null of window structure. Both series use this point as their first point.

## What this supports and what it does not
Supported: with the linear degree trend removed, the boundary-over-interior heat-kernel ratio on these finite open patches stays within about -11% to +12% of 1 (0.890 to 1.120), changes sign of (R - 1) across the ladder, is not stable under the phi-inflation steps at t-tilde = 4 (series A steps 12.0%, 20.6%), and mostly sits within 0.03 of a same-size random-partition value. The raw-depth ratios (up to 1.33) are largely a degree effect: at phi^2 the linear degree removal cuts R from 1.33 to 1.12 at t-tilde = 4.
Not supported / not tested: Refuted-Bounded is the pre-registered label for this observable under these sector and control definitions on three-point ladders with two degree-confounded or uninformative radii (N = 121 and the TV = 1 patches). It is not evidence about the quasicrystalline foundation as such, nor about continuum Yang-Mills, OS positivity or a mass gap. The A1 control cannot separate degree from window depth (see the amendment note), and no second amendment was made.
