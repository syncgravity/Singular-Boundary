# P0: the dissertation's pathway to physical extension (Paper 4, section 14.2), with reproduction status

**2 December 2026. Written by Claude at the author's request. AI-agent work only, no human review.** This note records what the source states and what the repository or the Project files let us reproduce. It proves nothing about Yang-Mills. CH is unproven and not assumed here.

Source: `Sharpe_Paper4_Conformal_Boundary_CC.pdf` in the Project (cited internally as the conformal-boundary paper; numbering of the Project file names does not match internal citations, so cite by title), sections 7.3, 9, 13, 14.2, 15. Paper on the J-operator: `Sharpe_Paper3_J_Operator_Hidden_Domain.pdf`, sections 5, 7. Both were read in full on 2 December.

## 1. The chain as stated (section 14.2, steps 8 to 12)

| Step | Stated | Status here |
|---|---|---|
| 8 | Position-dependent Lambda/3 = NaNa on the conformal boundary, CV about 78%, mean about 0.70 | Not reproduced: no code for NaNa in the repository or the Project. The paper gives two definitions of NaNa that differ by a factor of about 5 (section 9, Remark 5) |
| 9 | T^2-universality, sigma/mu = 1.5%, protected by Tr(M^2) = 3 | Tr(M^2) = phi^2 + phi^-2 = 3 exactly (checked). The 1.5% is for the mean of NaNa over 20 phason samples (section 9.2), not for the one-loop ratio, which the paper gives as 0.05% to 0.06% (section 7.3). The one-loop ratio over phasons is reproduced in E-FID (12 offsets at N_grid = 10: 0.83210 +- 0.00021). The NaNa figure is not reproduced. "Protected by Tr(M^2) = 3" is an identity about the number 3; no derivation of the protection is given |
| 10 | Cosmological-constant premise dissolved | Interpretation of step 8. Paper 3 of the J-operator series states the 10^122 problem is not addressed (section 8) |
| 11 | Connes spectral triple, no Weyl pole, zeta_D'(0) = 3.0068 convergent as 1/n^3, one-loop finiteness | The printed value is wrong (SRC-P4-ZETA, re-derived: closed form -6 ln phi = -2.8873; the printed 3.0068 comes from equation (21) with an extra 1/omega). The 1/n^3 decay is a property of that extra factor; the ordinary residue decays as 1/n^2. zeta_D is still regular at s = 0. The link from the Dirac zeta of a fractal string to the lattice one-loop action is asserted (equation 25), not derived |
| 12 | Finiteness mechanism "Re(omega) > 0 from the Moran equation" at every level Z^2, Z^5, Z^6, Z^8 | The Moran equation phi^-w + phi^-2w = 1 also has the root u = -phi, a pole family at Re w = -1 (SRC-P4-ZETA). What finiteness at s = 0 needs is only that w = 0 is not a root, which holds because the contraction ratios are not all 1. Z^6 and Z^8 are not reproduced in the repository |

## 2. Two points that bear on the proof program

- **The Z^8 step changes the model.** Section 15.6 says the natural (3+1)-dimensional spacetime is "not the Z^5 embedding of Paper 3" but the Elser-Sloane E8 quasicrystal, with a 4D physical space and a 4D polytope window. That point set is extended in all four directions (relatively dense in R^4), unlike the coupled-Z^5 set, which is bounded in (u, v) and extended only in (x, y). Whether CH (Im z2 = ict time, Re z2 compact) carries over to that level is not stated in the source and is open. It is not the graph for which the 16.7% observation was made.
- **The finiteness chain is about a different object than the gauge proof.** The spectral-triple argument concerns the one-loop gravitational zeta function of a Dirac operator whose spectrum is the inverse gap lengths of the 1D Fibonacci Hamiltonian. It does not supply a gauge action, two-cells or a Hamiltonian for SU(2) (see `PF_P0_COUPLED_SPACETIME_TWO_CELLS_2026_12_01.md`).

## 3. The 3D icosahedral finiteness test in the Project

`README_finiteness.md`, `finiteness_test_run_verdict.json` and `paper67_icosahedral_finiteness_v2.py` are a test run (N = 139 to 1,185, sizes 4 to 7) that reports delta-gamma(-1/2) = -0.031 +- 0.005 and the verdict "finiteness indicated". The README itself calls the sizes too small (mean degree about 2.3, needs at least 4; the 2D case needed N above 3,000) and the full run (up to 32 GB, 6 to 12 hours) has not been done. The 2D value in the README is delta-gamma of about 0.0005. This is recorded as an unreproduced preliminary result; the script was not run here.

## 4. What this record does not do

It does not show the dissertation's pathway is wrong. It records which numbers are reproduced, which are corrected, and which points depend on a model (Z^8/E8) that the repository does not contain.
