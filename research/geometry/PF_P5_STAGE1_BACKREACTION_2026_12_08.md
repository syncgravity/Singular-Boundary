# P5 Stage 1 — quenched reweighting + linear response for annealed spectral back-reaction (2026-12-08)
Script `research/verification/p5_dynamical_phason/02_backreaction_linear_response.py` (gates and an amendment committed BEFORE the full run: commits "gates pre-registered" then "intensive companion"); evidence `research/evidence/PF_P5_STAGE1_BACKREACTION_LINEAR_RESPONSE.json` (+ `.log`). Branch cut from main at 5db10f4 (PR #138 merged).
**Scope:** quenched R=2.0 sampler re-scored with exp(−λT), T=Tr exp(−4D²). Reweighting cannot reach phases the quenched run never visited; one radius says nothing about scale refinement. No continuum Yang–Mills / mass-gap claim.
Setup: same regimes, g and eps as the recorded ensemble, 1000 trajectories, 500 saved configurations per regime (φ configs saved in the working dir, not committed); λ=c/σ_T, c∈{0.1,0.3,1.0}; σ from block bootstrap (blocks of 10 configs). Runtime ≈ 6 min per regime (log: 340 s at trajectory 750 for (0.5,64)).
Amendment (before the full run, after a 30-config smoke run): T is extensive (≈4·N_act·k(4)) so its covariance with N_act is partly volume bookkeeping; the intensive companion T/N_act was added with identical rules.

## Per-observable shifts at c=1.0 (extensive T; quenched value in brackets)
| regime (acc) | ESS | ΔN_act [255.2 / 246.4] | z | ΔC(1)/C(0) [0.208 / 0.335] | z | Δ⟨A²⟩ [0.0104] | z |
|---|---|---|---|---|---|---|---|
| (0.5,256) (0.82) | 0.58 | −2.64 (−1.0%) | −15.7 | −0.013 | −0.7 | −1.4e-4 (−1.3%) | −5.2 |
| (5,256) (0.70) | 0.62 | −1.57 (−0.6%) | −12.5 | −0.117 (LR −0.027) | −2.2 | −4e-5 | −1.1 |
| (0.5,64) (0.49, report-only) | 0.44 | −6.38 | −9.7 | −0.002 | −0.3 | −3.2e-4 | −5.6 |
Linear response (−λ cov) agrees with the reweighted shift in sign at all entries and in size at c≤0.3; at c=1 it overshoots by ~1.3× for N_act and disagrees by ~4× for C(1)/C(0) at (5,256) (curvature/heavy tails; flagged).
Intensive T/N_act: ESS at c=1 is 0.22 for (0.5,256) (fails the 30% gate) and 0.34 for (5,256). At the largest c with ESS≥30%: (0.5,256) c=0.3: ΔN_act −0.17, z −3.4, others |z|≈1; (5,256) c=1: ΔN_act +1.88, z +10.5, ΔC ratio z −0.3, ΔA² z +1.9. The intensive N_act shift has OPPOSITE sign at the two stiffness points.

## Classification (pre-registered rule, applied to the two gate-grade regimes)
Both regimes: TRIGGERED, for the extensive and the intensive functional. Note: the script's classifier checks any c with ESS≥30%, the docstring says the largest such c; recomputing with the docstring rule from the JSON gives the same classes (values above).
Pattern, not flattened: the trigger is carried by ⟨N_act⟩ in all four classifications; ⟨A²⟩ adds a 5σ shift at (0.5,256) extensive only (−1.3%); ⟨C(1)/C(0)⟩ does not reach 3σ anywhere (−2.2σ at (5,256) with a linear-response mismatch). Per the amendment this is not a pure 'volume-only' case (the intensive trigger survives) but the intensive N_act shift is sign-inconsistent across stiffness and ≤1 active site out of ~250.
## What this does and does not say
First-order back-reaction exists and is statistically resolved, but small: at λσ_T=1 the active count moves by ≲1% and the link-phase variance by ≲1.4%, with no resolved change in boundary correlation. λσ_T=1 is an arbitrary scale; Stage 1 cannot say what natural λ is. Stage 2 (smooth-weighted annealed HMC) is therefore formally warranted by the pre-registered rule; whether it is worth running is the user's decision.

## Disposition (2026-12-08, user decision pending on Stage 2; recorded recommendation)
p5 is recorded as a BOUNDED result: statistically resolved first-order back-reaction of ~0.6–1.4% (N_act −1.0%/−0.6%, ⟨A²⟩ −1.3% at (0.5,256) only) with no resolved collective boundary response (C(1)/C(0) z −0.7, −2.2; no domain walls from p5 script 01). Scope unchanged: quenched configurations reweighted by exp(−λT) at R=2.0, N≈241–275; (0.5,64) (acc 0.49) report-only; classifier docstring-vs-code note above (recomputation matches).
Stage 2 (smooth-weighted √(n_i n_j) annealed HMC) is NOT run. Reasons: (i) it changes the operator definition, so it would test a new model; (ii) λ has no physical scale from Stage 1, so any Stage 2 result is conditional on an arbitrary λσ_T; (iii) Stage 1 already bounds the effect at the ~1% level. If run later: validate the smooth-weighted stiff limit against the static spectrum first, run (0.5,256) and (5,256) only, pre-register pass/null criteria and a physically motivated λ before sampling.
Open frontier left as a separate campaign: multi-radius inflation/RG scale refinement (M₂=M₁²).
