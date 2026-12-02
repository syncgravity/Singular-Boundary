# P0 consistency gate: what a candidate regulator is tested against (constitutive hypothesis and observations)

**1 December 2026. Written by Claude at the author's request. AI-agent work only, no human review.** **The constitutive hypothesis (CH) is unproven. It is not assumed and not fixed here; it is a target of the proof.** This record states CH as the source states it, lists the observations that came from it, and sets consistency checks for candidate regulators: a candidate is tested for consistency with CH and with the observations, and a failure is recorded as a deviation, not as a refutation of CH or of the candidate. It proves nothing about Yang-Mills. All of P0-P5 and PF-G0 to PF-G5 remain open.

**Source discipline.** The observations come from the paper "The Gravitational Path Integral on the Penrose Lattice: From Z^5 to Minkowski Spacetime via Lapidus Complex Dimensions" (Project file `Sharpe_Paper2_Z5_Minkowski_Lapidus.pdf`; file numbers do not match the papers' internal citations, so cite by title) and from "The Complex Structure of Quasicrystalline Spacetime: The J-Operator and the Hidden Domain" (`Sharpe_Paper3_J_Operator_Hidden_Domain.pdf`). Both were read in full on 1 December. The code is the author's, kept byte-for-byte in `sources/originals/session-2026-12-01/` with `SHA256SUMS`: `paper3_coupled_compute.py`, `paper3_compute.py` and the author's summary `paper3_coupled_summary.json`.

## 1. The constitutive hypothesis (CH), as stated in the source (unproven)

Write z1 = sum m_j w^j (w = e^{2 pi i/5}), z2 = sum m_j w^{2j}, z1 = x + iy, z2 = u + iv.

- **CH-1.** (x, y) = Re, Im z1 is the extended two-dimensional Penrose plane.
- **CH-2.** u = Re z2 is a compact third spatial dimension. At N_grid = 25 it takes 476 distinct values in [-phi, phi], with exactly 10 distinct spacings (integer combinations of two lengths in ratio phi). The Paper 2 text puts R_KK = phi lP.
- **CH-3.** v = Im z2 = ict is imaginary time. It takes 346 values with extent about 3.04 and 3 spacing types, so Euclidean time is compact too. The text gives the uniqueness argument in section 3.4 (assignments Im z1 = ict and "both spatial" are excluded).
- **CH-4.** Metric ds^2 = dx^2 + dy^2 + du^2 + dv^2 on R^4_eff; every Z^5 basis edge has 4D length exactly sqrt 2; C5 acts as a 72 degree rotation on z1 and a 144 degree rotation (a boost in (u, ct)) on z2. The text calls this (3+1)-dimensional with "two extended spatial dimensions (x, y), one compact spatial dimension u, and time t".
- **CH-5.** The object on which the spectral observations are computed is the coupled-Z^5 graph. Vertices are Z^5 labels with height sum 1 to 4 and phason offset gamma. Edges join labels differing by +-e_j in any of the five directions. Hopping is Fibonacci, t_A/t_B = phi^2. The comparator is a finite triangular patch with floor(sqrt N)^2 sites and uniform hopping t_avg. The graph is a graph on points of R^4_eff: each vertex carries all four coordinates.

Already-recorded obstructions to the literal reading are kept, not resolved here: GEO-QUOT (R^2_perp / pi_perp(Z^5) is not a compact torus), GEO-EQT (equal-time integer displacements have no y component under the literal assignment), HELIX (the helical observer is kinematic).

## 2. The observations and what was re-run

| ID | Observation (source value) | Status here |
|---|---|---|
| O1 | zeta(-1/2) ratio 0.8332 +- 0.0018 over eight sizes N = 1,550 to 19,260, so 16.7 +- 0.2% suppression; zeta(-1) ratio 0.7371 +- 0.0025 | Sizes 7, 10, 12 recomputed from the original code and equal the author's stored values to 1e-9. Sizes 15 to 25 are the author's stored values, not recomputed. The stored eight-size mean and std are internally consistent. |
| O2 | Stability over the configuration space: 20 offsets give 0.8326 +- 0.0010 (CV 0.124%) | Not reproduced (the 20 offsets are not in the repository). New measurement: 12 offsets from the original script's sampling rule at N_grid = 10 give 0.83210 +- 0.00021 (range 0.83183 to 0.83249). That rule samples an amplitude-0.3 disc, not all of the parameter space. |
| O3 | Degree factor D_eff(-1/2) = 0.801, mean degree 3.9 against 6 | Reproduced: D_eff = 0.80104 at N_grid = 12 (0.80534, 0.80008, 0.80104 at 7, 10, 12). Mean degree 3.893 to 3.917. |
| O4 | R = B x O x V x D with "zero residual" | Verified: R = H_eff x D_eff exactly (residual below 1e-12), and the stated product B x O x V = 1.085 x 0.952 x 1.010 = 1.0432 equals the measured H_eff = 1.04297 at N_grid = 12. **Not reproduced:** B, O and V separately (the text does not fix their normalisation fully, and the single-chain code is not in the repository). |
| O5 | (3+1)D product suppression 11.9% (0.881 at N_grid = 25) | Not run. It is a spectral product of the 2D Laplacian with a 1D chain on the u levels, sampled at 500 x 200 eigenvalue pairs, and needs the author's stored u-chain data. |
| O6 | The degree deficit comes from the failure-band geometry of the window | Not re-run here. See GEO-I10, SRC-P4-DEGREE (the band width differs between the two papers: about 0.098 R_W against 0.062 R_W). |

Reproduce with `python3 research/verification/verify_pf_p0_paper3_baseline_2026_12_01.py` (numpy, scipy; 1 to 2 minutes). Output: `research/evidence/PF_P0_PAPER3_BASELINE_2026_12_01.json`. Scalar spectral observations only.

## 3. The consistency checks

A candidate regulator is reported against each of these. Passing all of them makes it consistent with CH and with the observations, which is not a proof of CH. A failure is recorded as a deviation with the observation it affects.

- **F1.** It contains the coupled-Z^5 graph of CH-5 unchanged (same vertices, edges and weights) as a subgraph or projection.
- **F2.** With its own matched comparator it reproduces O1 and O2 (ratio near 0.833 at s = -1/2 and near 0.737 at s = -1, stable over sizes and phason offsets).
- **F3.** It reproduces the degree deficit O3.
- **F4.** The split R = H_eff x D_eff and the stated factor values of O4 hold.
- **F5.** Consistency with CH-2 and CH-3 (u compact, Im z2 = ict as time) is reported as holding, failing or undetermined. Replacing time by a conventional lattice time direction is a deviation to be listed, not a silent choice.

## 4. Deviation register

| ID | Candidate | Deviation from CH | Observations affected |
|---|---|---|---|
| DV-H3D-1 | P0-H3D set (research/audits/P0_H3D_*) | Re z2 is extended physical space (the sample reaches |Re z2| / sqrt(2/5) = 35). CH-2 says compact, within [-phi, phi]. | O1 to O5 untested |
| DV-H3D-2 | same | The window is the strip |Im z2| <= phi, not the decagon in z2. | O3, O6 |
| DV-H3D-3 | same | Lattice is the sum-zero A4, not the height 1 to 4 slice. A4 contains no basis step e_j, so CH-5 adjacency does not carry over. | F1 fails as stated |
| DV-H3D-4 | same | No links, weights or comparator are defined. | F2 to F4 cannot be evaluated |
| DV-VAC-1 | The Voronoi-dual count D = 6, r <= 4 (1 December) | The Voronoi dual is a choice made here, not Paper 2's adjacency. | The count is a fact about that complex only, and says nothing about the model |

The P0-H3D record is accurate about itself. This register says only that it is not yet the constitutive model.

## 5. The coupled graph on 4D points

Built and tested on 1 December: see `PF_P0_COUPLED_SPACETIME_TWO_CELLS_2026_12_01.md` (ledger P0-2CELL). Result in one line: with Z^5 unit squares as two-cells, the two-cells are exactly the Penrose rhombi, so no space-time plaquette exists.

## 6. What this record does not do

It does not prove a gate, define an action, or test the 3+1 product construction. It does not reproduce B, O, V separately or the 20-offset configuration sample. Values 15 to 25 in O1 are the author's stored numbers.
