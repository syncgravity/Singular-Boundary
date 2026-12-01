# Current state: 1 December 2026

**Bottom line:** the continuum Yang-Mills existence and mass-gap problem is open here. All of P0-P5 and PF-G0 to PF-G5 are open. There are real partial results, listed below. The [30 November audit](AUDIT_2026-11-30.md) found no closed gate on any branch. The repository is private until a proof is completed (author's decision, 29 November).

## Do these first: evidence at risk

1. **Archive the CI artifacts before 15 February 2027.** 826 artifacts (about 386 MB) are the only stored copy of many branch certificates. Run `bash record/tools/archive_ci_artifacts.sh <folder>` on your computer. [Inventory](ci-artifacts.csv).
2. **Keep the research branches.** 389 files exist only off `main` ([list](offmain-files.csv)). Do not delete or prune these branches.
3. **Pin the local data.** Run `record/tools/local_manifest.py` on `YangMills/` and commit the CSV.
4. **Add `paper6_extend_local.py`** (SHA-256 starts `86ce0bf4`). Without it PF-I9, I10, I11, I13 and I15 cannot be re-run from the repository.

## Tracks

| Track | Where it stands | Next step | Ledger |
|---|---|---|---|
| PF-I16 path cumulants | Many all-orders classes proved (15-16 Nov and 29 Nov), none independently reviewed: bounded incidence, complete overlap, path blocks, and every fixed order. Open: an exponential constant when sparse supports repeat without bound. | Read CUM-DEADENDS and CUM-PROJMT, then the three-support-type test case | CUM-PROJMT, CUM-REGEN, CUM-LOWINC, **CUM-GINC** |
| PF-I16 interacting | **New:** a volume-uniform gap and vacuum Hessian bound for b/a <= 3/(128 D), proved directly (AI-reviewed only). It does not use equation (3.2) or Hall. Strong coupling only. The cumulant route (DR-3, DR-4) is not needed for this gap. | Human review of the proof. The open problem is now behaviour as b/a grows | **VAC-GAP**, DR-3, DR-4, DR-QCT |
| Multivalued-pi Hall | Finite at n = 6, 8, 10. All-orders results exist for single fibres and for sibling diamonds at port-tree level. Collisions between fibres are uncontrolled. Its purpose is the weighted interval-tree conjecture (CUM-INTERVAL), a possible route to CUM-GINC. | Export the order-6 parent path edges and test child path lifting; then capacity transport | HALL-LIFT, HALL-CAP, HALL-DEADENDS |
| Incidence lift L1-L8 | L1-L7 finite at n = 4, 6 (re-run). Source deletion diamonds at all orders. Geometric L8 open. | Explicit collapse maps for the 64 graph-5 rows: 56 order-agreeing first, then 8 | L8-FIN, L8-GEO |
| Helical observer | Kinematic. No source-derived map from reverse marks to Z5 displacements. This is where the author's helical-lift hypothesis has to be made precise. | State the map, or a property it must have, from the source geometry | HELIX, HELIX-LIFT |
| 3D regulator | The compact-torus quotient fails. Under the literal Paper 2 equal-time assignment there is no 3D equal-time lattice. | Decide: a coupled spacetime graph with its own transfer structure, or a labelled model revision | GEO-QUOT, GEO-EQT, PF-G |
| Constitutive fidelity | **New (1 Dec):** the observations (16.7% suppression at zeta(-1/2), stability over sizes and phasons, R = B x O x V x D) are re-run from the author's code at N_grid = 7, 10, 12. A gate F1-F5 says what a regulator must keep, including u compact and Im z2 = ict as time. The P0-H3D set deviates (u extended, strip window, no links) and is not yet the model. | Choose the CH-faithful spacetime graph (the coupled graph read as a graph on 4D points) and define its faces and action; or list each deviation with the observation it affects | P0-CH, P0-FID, P0-H3D-DEV |
| R3-IR (cubic control) | 5-6 Nov finite chain is on `main`. The latest result, a conditional finite open-strip Hessian decay with lambda > 0.4955, is only on PR #106. | Independent check of its analytic inputs before any reuse | R3-TUBE, R3-FRONTIER, R3-GAP |
| Dissertation and papers | Geometry and scalar spectra; no gauge-theory gap theorem. Paper 4 section 15 needs correction. | See [SOURCES.md](SOURCES.md) | SRC-SCOPE, SRC-P4-ZETA |

## How the tracks connect

No implication from any one track to the mass gap is proved. In particular Hall does not give the cumulant bound (3.2), (3.2) for the reference process does not control the interacting vacuum, and graph spectra do not give a Yang-Mills mass gap. See `does_not_imply` in the ledger.

## What this reorganization did not cover

- The 775 theorem files were indexed, not audited. The ledger holds the claims on the current PF-I16, Hall, lift and geometry frontier.
- Most older R3-IR files, P2 strip, stage-simulation and gravity material has no ledger row yet. The older `research/claims/CLAIM_LEDGER.csv` and the Proof Atlas still hold it, including 246 claim IDs that the history reports as conflicting.
- Rows marked `status-line-read` or `reported` need their proofs read before anything is built on them.

## Suggested next session

Keep the constitutive hypothesis fixed: u = Re z2 compact, Im z2 = ict as time. Before more estimates, use the gate in `research/geometry/PF_P0_CONSTITUTIVE_FIDELITY_GATE_2026_12_01.md`. The first concrete step is to build the coupled graph as a spacetime graph on 4D points, find which Z^5 unit squares are its two-cells (are they only the rhombi of SU2-I11, or also cross-direction squares?), and read off the face and link counts that the vacuum-gap theorem (VAC-GAP) needs. Then reproduce the missing items O2 (the 20 phason offsets), O4 (B, O, V separately) and O5 (the 3+1 product value) from the author's code. The small-coupling gap does not need the cumulant or Hall programs; its obstacle is that b/a grows under refinement (SC-1). Load `record/STATE.md` and only the rows you need.
