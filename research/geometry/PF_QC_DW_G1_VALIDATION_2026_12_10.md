# qc_boundary_interior: G1 validation and dense-radius jobs at R = 2.0 and phi^2 (10 Dec 2026)

Status: numerical, run once. Script `research/verification/qc_boundary_interior/00_qc_dW_ratio_test.py`, docstring SHA-256 `1364d1eb425f056ea5ee2bdc6f95615afb5b2155472b5c682ccb3e379515fa07` (approved by the user 10 Dec 18:44 MT). No threshold or parameter was changed.

Scope: zero-field single-particle spectral test on finite open E8-model-set patches. It does NOT establish continuum Yang-Mills existence, rotational/translational restoration, OS positivity, SC-1 refinement or a mass gap.

Gate names follow the script docstring: G1 KPM-vs-dense (<= 0.2%), G2 KPM standard error (KPM radii only), G3 window depth >= -1e-9, G4 sector size >= 30, G5 7200 s wall clock. (The 10 Dec reassessment text used a different G1-G5 labelling; the docstring governs.)

## Gate results at R = 2.0 (N = 241) and R = phi^2 (N = 961)
| Gate | Result |
|---|---|
| G1, NV = 1600, NM = 400, 12 comparisons (k_dW and k_W0 at 3 t-tilde, 2 radii) | all pass; largest relative error 0.123% (R = phi^2, t-tilde = 4, W0 sector); t-tilde = 4 is therefore NOT dropped |
| G2 | not applicable (dense radii, SE = 0) |
| G3 | pass at both radii |
| G4 | pass: N_dW = N_W0 = 73 (R = 2.0), 289 (R = phi^2) |
| G5 | jobs took 15 s and 45 s; validation total under 7 min |

## Ratios R = k_dW / k_W0 (dense, exact)
| radius | t-tilde | R | degree-shuffle control | Z4 C1 (radial) | Z4 C2 (radial) | E8 radial (report-only) |
|---|---|---|---|---|---|---|
| 2.0 | 0.25 | 0.9417 | 0.9417 (sd 0) | 0.7924 | 0.8793 | 0.9354 |
| 2.0 | 1 | 0.9461 | 0.9461 (sd 0) | 0.3872 | 0.7550 | 0.9377 |
| 2.0 | 4 | 0.9298 | 0.9298 (sd 0) | 0.0912 | 0.6414 | 0.9276 |
| phi^2 | 0.25 | 1.1100 | 1.1100 (sd 0) | 0.8470 | 0.8584 | 0.9009 |
| phi^2 | 1 | 1.1958 | 1.1958 (sd 0) | 0.5089 | 0.6814 | 0.8362 |
| phi^2 | 4 | 1.3275 | 1.3275 (sd 0) | 0.0914 | 0.4619 | 0.7533 |

Patch sizes: Z4 balls N = 233 and 873 (size mismatch 3.3% and 9.2%). Sector mean degrees (dW / W0): R = 2.0: 46.0 / 26.3; R = phi^2: 29.0 / 57.1. Degree-histogram total-variation distance between the sectors: 1.0 and 0.834. Window-depth edges of the sectors: [0.217, 0.484] at R = 2.0 and [0.0587, 0.0769] at R = phi^2. Report-only low-mode weight ratio dW/W0: 0.601 and 1.281; zero-mode weight ratio 0.054 and 0.544 (4 exact zero modes in both).

## What this shows
1. The KPM solver reproduces the dense per-site heat diagonal to 0.12% at the validation radii. This is a validation of the solver at N = 241 and 961 only.
2. **The degree-stratified shuffle control is degenerate on these patches.** At R = 2.0 the two sectors share no degree value (TV = 1.0), so every degree stratum holds a single label and the shuffle is the identity (control = R, sd = 0). At R = phi^2 the overlap is small (TV = 0.834) and the control still equals R to 4 digits. Under the locked criteria CONTROL BROKEN can then never be met, and the locked REFUTED-BOUNDED branch (control reproduces R at >= 2 of 3 points) would fire. That outcome would reflect the control design, not a measured absence of window structure: in these open patches window depth is almost completely confounded with degree, so the control cannot separate them. Not tuned or worked around here.
3. The sign of the depth-degree relation reverses between the two radii (dW sector has the higher mean degree at R = 2.0, the lower at R = phi^2), and R moves from 0.93-0.95 to 1.11-1.33 (a 17-43% change on the M1 step). Under the locked STABLE rule these two points differ by far more than the 5% (and 15%) thresholds. Two points of a six-point ladder; no verdict is formed.
4. The Z4 comparators are not near the E8 values at either radius. C1 has 228 and 284 exact zero modes and a different coordination, so differences cannot be attributed to window structure.

## Open (needs the user's decision; nothing run)
- The control design (item 2). Possible amendments, each to be approved before any further run: a coarser degree binning, a depth-residual-after-degree sector definition, or a control that randomises sector membership at fixed size only (reporting the degree confound separately). None has been run.
- The remaining ladder points (R = 1.236/1.618, 3.236, 4.236) have not been run. No verdict has been computed (the `verdict` mode is a stub).
