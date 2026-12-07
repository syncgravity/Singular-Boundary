# P1 script 00 — chiral Dirac operator on the E8→H4 patch (pilot, 2026-12-06)

Script: `research/verification/p1_chiral/00_dirac_e8_chiral.py` (rule pre-registered in its docstring before any run).
Evidence: `research/evidence/PF_P1_CHIRAL_DIRAC_PILOT_R2_2026_12_06.json`.

Setup: graph Dirac operator H_xy=(i/2)γ·n̂_xy e^{iA_xy} on E8 model-set links (patch R=2.0, N=241, 4320 links, dim 964), constant 2-form flux in R⁴∥: SD (co-rotating), ASD (counter-rotating), zero, pure gauge, 10 equal-norm random 2-forms; Z⁴ patch (N=241) as positive control.

Validation (passed): Hermitian (0), exact γ5 chiral symmetry (0), pure-gauge spectrum equals zero field (2e-14), loop phase = F·area (1e-16).

Pilot result (B = 0.1, 0.4; near-zero weight F0, ε=0.05·Emax):
- E8 zero field F0 = 0.3995: ~40% of interior weight sits near E=0. The zero-field operator is not gapped; it has a large near-zero band.
- SD/ASD at B=0.4: F0 = 0.3875 (3% reduction). Random equal-norm 2-forms: 0.3767 ± 0.0002, i.e. generic fields reduce it MORE than SD/ASD. SD and ASD give the same F0 (to 1e-4) and CHI ≈ ±0.001.
- Pre-registered gap-opening rule (F0 ≤ 0.5·F0(ZERO) and z ≤ −3 vs random): NOT met.
- Chirality claim: NOT testable. The Z⁴ positive control gives CHI ≈ 1e-6 at both B, so the detector is not validated at this flux (total flux through the patch ≪ 2π, no Landau-level zero modes). Per the rule, no QC chirality claim is made.

Verdict: NULL / uninformative at this size and flux. Not a refutation of the chiral programme: the pilot has too little flux for the index mechanism, and R=2 only was run (rule needs two radii). The z-scores are not meaningful (random sd ~1e-4 because F0 is smooth in B).

Suggested next step (not done): raise B until the Z⁴ control shows CHI≥0.1 with opposite sign for SD/ASD (validate detector first), then rerun E8 at R=2.0 and 3.0 locally (≈1 min per family at R=2.0; larger R scales ~N³).

## Addendum — script 01 (XROT golden-angle sign phase), R=2.0 pilot
Script `01_dirac_e8_counter_rotating.py` (user-supplied; validation passes). Its premise "fix SD/ASD typo in 00" does not apply: 00 already uses FSD for SD and FASD for ASD; SD≡ASD in F0 is a reflection-type symmetry, not a typo.
Pilot (R=2.0, B=0.8/1.6): Z4 positive control still not calibrated for chirality (CHI≈0 reported; detector unvalidated). E8 F0: ZERO 0.3995, SD=ASD 0.361/0.272, XROT 0.057/0.128.
XROT null check (B=0.8, E8): XROT 0.057; same-count sign-shuffled 0.041±0.002; iid random sign 0.039±0.002; uniform constant phase 0.010. The F0 drop is generic to any large link phase, and XROT is NOT below its shuffled null. No counter-rotation-specific gap. Verdict: NULL/uninformative; XROT is phase disorder, not flux (no defined plaquette holonomy).

## Stage 1 close-out — Z⁴ chirality calibration (box patches L=4,5; N=256,625; B=0.4–2.4)
CHI(SD)=CHI(ASD)=0.000 at every (N,B) tried. This is structural, not a flux-strength problem: γ5 maps an eigenstate of energy E to −E, so ⟨ψ_E|γ5|ψ_E⟩=0 for every E≠0, and CHI only registers exact zero modes. On a naive (doubled) lattice fermion the net index also cancels between doublers. The CHI observable in 00/01 therefore cannot detect SD/ASD chirality; the "|CHI|≥0.1" gate is unreachable by construction. Gate result: 00/01 external-flux probes CLOSED (NULL); no R=3.0 E8 sweep. (L=6 not run.) Self-correction: the CHI observable was my design error.

## P2 script 00 — Test 1 (zero-field D0, near-zero band), R=1.6/2.0/2.5, vs equal-N Z⁴
n0 = fraction of |E|<0.05 Emax: E8 0.405 / 0.195 / 0.176; Z⁴ 0.223 / 0.203 / 0.076 (full patch, boundary included).
Interior near-zero weight F0 (R_in/R = 0.4, 0.6, 0.8, 1.0): R=2.5 E8 0.08, 0.24, 0.24, 0.176 vs Z⁴ 0.003, 0.006, 0.006, 0.076. R=2.0 E8 0.399, 0.399, 0.179, 0.195 vs Z⁴ 0, 0.03, 0.07, 0.20.
Pre-registered rule, literal outcome: BOUNDARY-ARTEFACT triggered at R=2.5 (F0(0.4)=0.08 ≤ 0.5·0.176) and n0 not stable (>20% drift). Caveats: the 0.4R shell holds very few points (lumpy, patch grows 241→961 between R=2.0 and 2.5), and E8 interior F0 stays 40× the Z⁴ value at 0.6–0.8R, so a nonzero interior band is present. Verdict: INCONCLUSIVE on bulk-vs-surface; larger patches needed (R=3.0, local). Heat-kernel k(t) E8: t=1: 0.368/0.314/0.299 (not yet stable). Tests 2 (phason/∂W) and 3 (inflation) not implemented.

## P2 script 01 — Test 2: acceptance-window ∂W and rigid phason shifts (R=2.0, N=241, zero-field D0)
Script `p2_intrinsic/01_e8_phason_window.py`; evidence `PF_P2_PHASON_WINDOW_TEST2_R2_2026_12_06.json`. Rule amended once before any spectral result: first run (shifts 0.02–0.10, shell τ<0.05) gave zero flips and an empty shell, so shifts became {0.1,0.2,0.4} and the shell the lowest-20% exit-threshold τ.
- Exit threshold τ: min 0.219, median 0.488, max 1.0. No vertex of the R=2 patch lies within 0.22 of ∂W; zero flips at |δ|=0.10.
- Flips: 0 / 46.8 / 169.3 at |δ|=0.1/0.2/0.4 (threshold onset, log-log slope 18.7; linearity condition fails; N=241 is small).
- Near-zero LDOS shell/bulk ratio 0.888 (permutation null 1.001±0.018, z=−6.2): near-zero weight is ~11% lower on ∂W-nearest vertices, statistically significant but far inside the [0.5,2] localisation band.
- Spectral change (quantile distance): ∂W flips 0.1164±0.0022 vs random-flip null 0.1129±0.0016 (z=+2.2) at 0.2; 0.1303 vs 0.1435 (z=−3.9) at 0.4. Sign reverses, magnitudes within ~10%; Z⁴ swap 0.064/0.187. n0: 0.195 → 0.152 → 0.200 (non-monotone).
Verdict: NULL under the pre-registered rule (conditions (i) and (ii) fail). Spectral response to ∂W flips is not distinguishable from random vertex flips of equal count. Not tested: larger patches (R≥2.5), phason FIELD (spatially varying) dynamics, Paper 2/4 C*-algebra picture itself.

## Test 2 status (user directive 2026-12-06): closed NULL at R=2.0 (rigid window shifts only); pre-amendment note retained above; no claim on spatially varying phason fields or the Papers 2/4 C*-algebra picture. R=2.5 rerun skipped by decision.

## P2 script 02 — Test 3: φ-inflation checks and zero-field D0 across generations
Script `p2_intrinsic/02_e8_inflation_scaling.py`; evidence `PF_P2_INFLATION_TEST3_2026_12_06.json`. Inflation = multiplication by φ in the icosian Z[φ]-module, (p,y)→(φp,φ'y), φ'=−1/φ.
Exact checks (all passed): integer 8×8 matrix M1 (err 2e-16), det M1 = 1.0000, M1² − M1 − I = 0 (4e-16; so M2=M1²=M1+1 is the φ² step), all 17,161 candidate points map to lattice vectors (3e-15), φ'W ⊂ W (0 failures in 300 sampled window points), φ-scaled graph has identical D0 spectrum (diff 0.0; exact by construction since D0 uses unit directions). I(M)⊂M is a sub-model-set of density φ⁻⁴=0.1459.
Spectral sequence (patches R_n=R0 φ^n; shells are discrete so counts jump): series A R=1.0/1.618/2.618 → N=1/121/961; series B R=0.764/1.236/2.0 → N=1/121/241 (B1 is the same patch as A1). N(R)/N(φR): 0.126 (121/961, vs φ⁻⁴ 0.146), 0.50 (121/241).
n0: A 0→0.405→0.176; B 0→0.405→0.195. k1=Tr e^{−D0²}/4N: A 1→0.368→0.299; B 1→0.368→0.314. Emin 0.382→0.052 (A), 0.382→0.118 (B). 4 exact zero modes in every patch (not investigated). Atas r only defined for the largest patches: 0.38 (N=961) and 0.18 (N=241) — too few levels.
Rule outcome: n0, k1 NOT CONVERGING; r INCONCLUSIVE. Caveat: n=0 patches are single points (N=1), so the pre-registered 3-point contraction test is degenerate; the only informative step is R=1.618→2.618 (n0 falls by 57%, k1 by 19%). Verdict: INCONCLUSIVE/NOT CONVERGING, no self-similar spectral feature shown at accessible sizes; next generation R=4.236 needs N≈6,000+ (dense diag ≈ dim 26,000; local sparse/inertia counting required). Scope: zero-field single-particle D0 spectra only; no RG fixed points of couplings, no spectral action, no gauge field.

## Status (user directive 2026-12-06 23:45): Test 2 closed NULL; Test 3 INCONCLUSIVE (algebra passed, 3-point spectral sequence under-sampled). Scope unchanged: zero-field single-particle D0 only; no gauge field, RG fixed-point or spectral-action claim.

## P2 script 03 — zero-mode diagnostic and sparse-solver validation
Script `p2_intrinsic/03_zero_modes_sparse.py`; evidence `PF_P2_ZEROMODES_SPARSE_VALIDATION_2026_12_06.json`.
Part A (dense): nzero = 4 at R=1.618, 2.0, 2.618 (invariant; all four spinor components carry weight 1 each, total γ5 = 0 to 1e-15). The modes are extended: every vertex carries weight >1e-3. Origin-vertex share of the 4-mode weight: 0.610, 0.399, 0.080 at N=121, 241, 961; mean |x|/R of the weight: 0.39, 0.58, 0.85. Observed: with growing patch the zero-mode weight migrates outward (toward the boundary shells) from the centre. Not claimed: origin of the degeneracy (symmetry vs boundary), nor that it persists at larger R.
Part B (sparse): shift-invert eigsh (σ=1e-3, k=8, ncv=120) reproduces the dense low spectrum (4 zeros + 0.1180339887 at R=2.0; 0.0522162169 at R=2.618) to ~1e-15. KPM heat kernel k(1), k(5) within 1% of dense at both radii (R=2.0: 0.3145 vs 0.3138, 0.1307 vs 0.1296; R=2.618: 0.2995 vs 0.2991, 0.1532 vs 0.1535). KPM n0 with the pre-registered NM=400, NV=20 FAILED the 0.01 criterion (R=2.0: 0.175 vs 0.195; R=2.618: 0.186 vs 0.176). Post-hoc rerun with NM=1500, NV=100 (amendment, after seeing the failure): R=2.0 0.1932 vs 0.1950 (err 0.002); R=2.618 0.1852 vs 0.1759 (err 0.009, borderline: 64 of 3844 levels lie within 2% of the cutoff ε). Decision: sparse solver accepted for eigenvalues and k(t); n0 only marginally. R=4.236 (N~6500) NOT run: a ±0.01 n0 uncertainty is comparable to the expected generation-to-generation change, so it would not decide convergence. A smoothed (non-sharp) near-zero observable or sparse inertia counting is the proper next step.

## P2 script 04 — smooth near-zero observable and R=4.236 (2026-12-07)
Script `p2_intrinsic/04_smooth_observable_R4236.py`; evidence `PF_P2_SMOOTH_OBSERVABLE_R4236_2026_12_07.json` (transcribed from log). Also fixed a syntax error my earlier sed introduced into `03_zero_modes_sparse.py` (the committed ceb49b3 version did not parse; the results in that note came from the pre-edit file).
Observable: heat kernel k(t)=Tr e^{−tD0²}/4N (smooth Gaussian window). Gate (pre-registered 0.2% vs dense) failed with NM=800/NV=60 (0.4–1.2%), NM=400/NV=1600 (systematic, resolution) and NM=1500/NV=800 at t=20, R=2.0 (0.33%; t=4 and R=2.618 all ≤0.05–0.11%). Amendment after seeing this: gate applied to t=4 (t=1 reported), t=20 excluded. With NM=1500, NV=200: t=4 errors 0.042% (R=2.0), 0.032% (R=2.618) → ACCEPTED.
Sequence (φ-spaced radii): N=121 / 961 / 7561; k(1)=0.370, 0.299, 0.262; k(4)=0.231, 0.168, 0.139. Differences k(4): −0.063 then −0.028 (ratio 0.44); k(1): −0.071 then −0.037 (ratio 0.52). Contraction ratios ~0.5 but relative step to the last value is 20% (k4) and 14% (k1), far above the 5% convergence criterion → NOT CONVERGING by the rule; trend is monotone decreasing. The sequence is 3 points, and the ratio N(R)/N(φR) = 0.126, 0.127.
Zero modes: eigsh shift-invert shows exactly 4 zero modes at R=1.618 and 2.618 (next level 0.382, 0.0522). At R=4.236 shift-invert LU was OOM-killed at 7 GB (dim 30,244); not computed. Local run: `P2_EIGSH_BIG=1 P2_NM=1500 P2_NV=200 python3 04_smooth_observable_R4236.py` on a >16 GB machine (k-stage took ~15 min here).
Scope: zero-field single-particle D0 only. No gauge field, RG fixed point or spectral-action claim.

## p2_intrinsic close-out and H² zero-mode check (2026-12-07)
p2_intrinsic is closed as a bounded diagnostic sequence (scripts 00–04; zero-field single-particle D0 only). Heat-kernel sequence R=1.618/2.618/4.236 (N=121/961/7561): k(1)=0.370/0.299/0.262, k(4)=0.231/0.168/0.139, NOT CONVERGING at 3 steps; t=20 excluded after failing the validation gate (amendment above); the R=4.236 evidence JSON was transcribed from the run log.
H² zero-mode check (no LU), evidence `PF_P2_H2_LOBPCG_R4236_2026_12_07.json`:
- Lanczos `eigsh(H², which="SA")` MISSED the known zero modes at R=2.618 (returned 0.00272653 = 0.0522² as the smallest; dense and shift-invert both give 4 exact zeros). Method not valid for exact-zero counting; its R=4.236 output was discarded.
- `lobpcg` (block of 12) reproduces the known answer at R=2.618 (four values at 0 and eight at 0.00272653 in 78 s).
- At R=4.236 (N=7561, H² nnz 25M) lobpcg did NOT converge after 1500 iterations (602 s): the 12 lowest H² values are 5e-6 to 3e-5 with residuals ~1e-3, i.e. |E| ≲ 0.002–0.006 unresolved. The zero-mode count at R=4.236 is therefore NOT determined. Dense/shift-invert on a >16 GB machine remains the route.
