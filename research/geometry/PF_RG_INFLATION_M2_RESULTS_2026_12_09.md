# rg_inflation_m2 — multi-radius φ-inflation ladder: results (2026-12-09)
Plan: `research/verification/rg_inflation_m2/00_rg_inflation_plan.py` (merged, PR #141, parameters unchanged: t̃∈{0.25,1,4}, interior |x|≤R/φ², 2% / half-step / monotone-sign criteria). Scripts 01 (library), 02 (Stage A), 03 (Stage B KPM job), 04 (verdicts), 05 (table printer). Evidence: `research/evidence/PF_RG_INFLATION_M2_*` (Stage A JSON/log, six KPM job JSONs, flow-table JSON/MD, verdict listing).
**Scope guardrail:** spectral scale refinement of zero-field single-particle observables on finite patches. It does not establish a continuum Yang–Mills limit, OS positivity or a non-perturbative mass gap; three-point ladders are weak evidence and the labels are not extrapolations.

## Exact patch counts (fixes the R=3.236 estimate; exact φ-ladder radii, tolerance 1e-7)
| R | N | links | mean degree | N_P (|x|≤R/φ²) |
|---|---|---|---|---|
| 2/φ²=0.764, 1.0 | 1 | 0 | – | 1 |
| 2/φ=1.236, φ=1.618 (same graph) | 121 | 2040 | 33.72 | 1 |
| 2.0 | 241 | 4320 | 35.85 | 1 |
| φ²=2.618 | 961 | 18000 | 37.46 | 1 |
| 2φ=3.236 | **1681** (estimate was ~2243) | 39960 | 47.54 | 121 |
| φ³=4.236 | 7561 | 188400 | 49.83 | 121 |
Series A = {1.618, 2.618, 4.236}: N = 121, 961, 7561. Series B = {1.236, 2.0, 3.236}: N = 121, 241, 1681. The interior set is quantized in |x_par|: it is the single origin site for every radius below 3.236 and the 121-site first shell+origin at 3.236 and 4.236, so the interior region changes its population within both series (flag P_SET_CHANGES on every k_P verdict).
Z⁴ comparators are the integer-radius balls closest in N: size mismatch 13.2% (N=121→137), 3.3% (241→233), 9.2% (961→873), 3.3% (1681→1737), 2.6% (7561→7361); the ratios Q are flagged accordingly. Comparator C1 (degree 8) has 164–284 exact zero modes at the dense radii (versus 4 for E8 and for C2).

## Stage A: KPM validation gate (Jackson, NM=400, NV=1600; interior by exact unit-vector probes)
E8 relative error vs dense eigh, k_tot / k_P (%): R=2.0: t̃=0.25 0.002/0.010, t̃=1 0.023/0.042, t̃=4 0.021/**0.286**; R=φ²: 0.011/0.011, 0.033/0.008, 0.059/**0.289**. **t̃=4 fails the 0.2% gate on k_P at both radii and is therefore dropped for the KPM radii (3.236, 4.236) by the pre-registered rule**; every t̃=4 verdict is INDETERMINATE for that reason (dense values at t̃=4 are in the JSON, unused). Report-only comparator validation at R=φ²: C1 0.004/0.001, 0.015/0.013, 0.009/0.098; C2 0.004/0.003, 0.007/0.001, 0.014/0.114 (all inside 0.2%).
Stage B KPM jobs (NV set so that the Hutchinson estimate sqrt(2/(NV·dim·0.1)) ≤ 0.15%; all finished inside the 7200 s stop rule): E8 3.236 NV 1322, 752 s; E8 4.236 NV 294, 1723 s; C1 105 s / 289 s; C2 313 s / 946 s. No radius was undetermined.

## Flow tables, t̃ = 0.25 and 1 (full unpooled tables incl. shell, comparators and Q ratios in `PF_RG_INFLATION_M2_FLOW_TABLES.md`)
| observable | series | R | values | series label |
|---|---|---|---|---|
| k_tot(0.25) E8 | A | 1.618, 2.618, 4.236 | 0.84628, 0.83759, 0.84033 | OSCILLATING |
| k_tot(0.25) E8 | B | 1.236, 2.0, 3.236 | 0.84628, 0.84726, 0.84263 | OSCILLATING |
| k_tot(1) E8 | A | 1.618, 2.618, 4.236 | 0.69195, 0.65464, 0.66099 | OSCILLATING |
| k_tot(1) E8 | B | 1.236, 2.0, 3.236 | 0.69195, 0.67555, 0.66776 | CANDIDATE |
| Q(k_tot(0.25)) E8/C1 | A / B | – | 1.0667, 1.0668, 1.0720 / 1.0667, 1.0727, 1.0739 | INDETERMINATE / CANDIDATE |
| Q(k_tot(1)) E8/C1 | A / B | – | 1.414, 1.559, 1.612 / 1.414, 1.463, 1.604 | INDETERMINATE / DRIFTING |
| Q(k_tot(1)) E8/C2 | A / B | – | 1.241, 1.196, 1.230 / 1.241, 1.240, 1.231 | OSCILLATING / INDETERMINATE |

## Verdicts (per observable, t̃, region; no pooling; 45 non-report-only combined entries)
Combined labels: CANDIDATE 0; DRIFTING 1 (k_P(t̃=1) of the C2 comparator, both series; interior-set change flagged); OSCILLATING 10; SERIES DISAGREE 19; INDETERMINATE 15 (all of t̃=4 plus entries missing a point or in the two unnamed same-sign cases). For E8 itself: k_tot(0.25) OSCILLATING (both series), k_tot(1) SERIES DISAGREE (A oscillating, B candidate), shell k(0.25) OSCILLATING, shell k(1) SERIES DISAGREE, k_P(1) OSCILLATING. The coordination-controlled ratios Q for the whole patch and the shell are OSCILLATING (C2, t̃=0.25) or SERIES DISAGREE/INDETERMINATE (C1).
**No observable is a scale-invariance candidate in both series.** The one both-series DRIFTING entry belongs to a comparator, not to E8.
Report-only fixed-region quantity (return amplitude at the origin, k_O): t̃=1 E8 0.610, 0.441, 0.476 (A) and 0.610, 0.457, 0.468 (B), OSCILLATING in both; at t̃=0.25 A DRIFTING, B OSCILLATING.

## Reading, and what not to read into it
- Magnitudes matter: the whole-patch E8 k(0.25) varies by ≤1.0% over the ladder and k(1) by ≤5.4%, so 'OSCILLATING' at t̃=0.25 is a sign pattern of sub-percent steps, not large swings; the plan's rule labels sign alternation regardless of size.
- The non-monotone steps coincide with the quantized shell structure (the N jump 121→961→7561 and the mean degree jump 37.5→47.5→49.8 between R=2.618 and 3.236, i.e. between series A's second point and B's third point), which is the 'oscillating (discrete shell counts)' case the plan anticipated; the interior sample is the single origin site for most radii, so the interior verdicts are of little discriminating value on this ladder.
- Series A and B disagree in most E8 entries, so the ladder does not support a scale-invariance claim; it also does not exclude one beyond three or four radii. N=1 radii are trivial and R=1.236 and 1.618 are the same graph, so each series has only three usable points.
- Disclosed implementation choices (not plan changes): exact φ-ladder radii instead of the plan's rounded decimals (the rounded 2.618 shifted R/φ² by 1e-5 and dropped sites sitting exactly on the cut; first Stage A attempt discarded); KPM doubling identity and exact-trace interior probes; the Stage B jobs were relaunched once after a container pause killed them (no results were used from the interrupted runs). Not computed: the Papers 2/3 spectral-zeta ratio (report-only in the plan).
