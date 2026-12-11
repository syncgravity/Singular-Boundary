# qc_boundary_interior: amendment A1 and re-validation at R = 2.0 and phi^2 (10 Dec 2026)

Status: numerical, run once under the amended docstring. New docstring SHA-256 `48b01438cf9912313825b951c60cb41c99ad4e74fe37c3de560264e03bd06ef0` (original `1364d1eb...fa07`). Script `research/verification/qc_boundary_interior/00_qc_dW_ratio_test.py`.

Scope: zero-field single-particle spectral test on finite open E8-model-set patches. It does NOT establish continuum Yang-Mills existence, rotational/translational restoration, OS positivity, SC-1 refinement or a mass gap.

## What A1 changed (user-directed, before any other radius was run)
Primary sectors by window-depth residual after OLS removal of degree; raw-depth ratio R_raw reported; control replaced by a size-matched random partition (primary), with residual permutation and the old exact-degree shuffle report-only. G1-G5, 30% sectors, t-tilde, NM, NV, M, verdict thresholds, Z4 comparators and the scope guardrail unchanged. The amendment was written after seeing the old-control results at R = 2.0 and phi^2; those results (ledger E8-DW-G1, files PF_QC_DW_*.json) are superseded and kept.

## Re-validation (new hash)
- G1: KPM vs dense 0.085% (R = 2.0) and 0.127% (R = phi^2) worst error; all 12 comparisons pass (limit 0.2%), t-tilde = 4 kept. G3, G4 pass; sector sizes 73 and 289 as before.
- Primary control non-degenerate: sd_ctrl = 0.0060, 0.0060, 0.0064 at R = 2.0 and 0.0046, 0.0074, 0.0128 at phi^2 (t-tilde = 0.25, 1, 4); control means 1.000.

| radius | t-tilde | R_res (primary) | R_raw | control mean (sd) | Z4 C1 | Z4 C2 |
|---|---|---|---|---|---|---|
| 2.0 | 0.25 / 1 / 4 | 0.9417 / 0.9461 / 0.9298 | identical | 1.000 (0.006) | 0.792 / 0.387 / 0.091 | 0.879 / 0.755 / 0.641 |
| phi^2 | 0.25 / 1 / 4 | 1.0240 / 1.0456 / 1.1199 | 1.110 / 1.196 / 1.328 | 1.000 (0.005 / 0.007 / 0.013) | 0.847 / 0.509 / 0.091 | 0.858 / 0.681 / 0.462 |

## What the re-run shows, including what the amendment did not fix
1. At R = 2.0 the residual sectors are the same sets as the raw-depth sectors (mean degree 46.0 / 26.3, TV 1.0, R_res = R_raw). The linear removal takes out the degree-conditional mean of depth but the residual spread differs strongly between the two degree groups, so the extremes of the residual are still degree-disjoint. The degree confound is NOT removed at R = 2.0.
2. At R = phi^2 the residual sectors have mean degree 41.0 / 45.1 (TV 0.419, from 29.0 / 57.1 and 0.834) and R falls from 1.11-1.33 to 1.02-1.12. So at this radius a large part of the raw ratio was degree.
3. The report-only residual-permutation control is degenerate on E8 (sd = 0) because the sectors are degree-disjoint or nearly so; the old exact-degree shuffle remains degenerate (sd = 0). They are reported, not used.
4. The primary random-partition control is non-degenerate, but it does not test degree: any two degree-disjoint sectors differ from two random sectors. At R = 2.0, |R_res - ctrl| = 0.06 (more than 3 sd = 0.018 and the 0.03 floor), so CONTROL BROKEN would be met there even though the difference is explained by degree. A verdict relying on it alone could read as "structure" for a reason this control cannot separate.
5. The stability pattern is unchanged in kind: R_res moves from 0.93-0.95 (R = 2.0) to 1.02-1.12 (phi^2), a 8-20% change, above the 5% STABLE threshold; the sign of (R - 1) changes at t-tilde = 0.25 and 1 relative to R = 2.0.
6. Report-only: E8 radial-sector ratios (0.935 - 0.753) differ from both depth ratios.

## Status
Held for sign-off, as directed: no radius other than 2.0 and phi^2 has been run (remaining: 2/phi, phi, 3.236, 4.236) and no verdict has been computed. Items 1 and 4 are decision points for the user (whether to amend the sector definition further, for example matching on degree explicitly, or to accept A1 as is and treat the degree confound as a reported limitation); nothing was changed or run for either.
