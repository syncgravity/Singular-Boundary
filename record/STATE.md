# Current state: 29-30 November 2026

**Bottom line:** the continuum Yang-Mills existence and mass-gap problem is open here. All of P0-P5 and PF-G0 to PF-G5 are open. There are real partial results, listed below. The repository is private until a proof is completed (author's decision, 29 November).

## Do these first: evidence at risk

1. **Archive the CI artifacts before 15 February 2027.** 826 artifacts (about 386 MB) are the only stored copy of many branch certificates. Run `bash record/tools/archive_ci_artifacts.sh <folder>` on your computer. [Inventory](ci-artifacts.csv).
2. **Keep the research branches.** 389 files exist only off `main` ([list](offmain-files.csv)). Do not delete or prune these branches.
3. **Pin the local data.** Run `record/tools/local_manifest.py` on `YangMills/` and commit the CSV.
4. **Add `paper6_extend_local.py`** (SHA-256 starts `86ce0bf4`). Without it PF-I9, I10, I11, I13 and I15 cannot be re-run from the repository.

## Tracks

| Track | Where it stands | Next step | Ledger |
|---|---|---|---|
| PF-I16 path cumulants | Equation (3.2) has written, unreviewed proofs at every fixed order and for bounded incidence. Open for unbounded incidence. | Independent review of sections 1-3 of the proof; then the three-support-type test case | CUM-LPA, CUM-LPB, **CUM-GINC** |
| PF-I16 interacting | Third and fourth order conditional spatial tree bounds. No all-orders quantum cluster theorem. | Depends on CUM-GINC and a much smaller constant | DR-3, DR-4, DR-QCT, CUM-ACT |
| Multivalued-pi Hall | Finite at n = 6, 8, 10. All-orders local results exist for single fibres. Collisions between fibres are uncontrolled. | Export the order-6 parent path edges and test child path lifting; then capacity transport | HALL-LIFT, HALL-CAP |
| Incidence lift L1-L8 | L1-L7 finite at n = 4, 6 (re-run). Source deletion diamonds at all orders. Geometric L8 open. | Explicit collapse maps for the 64 graph-5 rows: 56 order-agreeing first, then 8 | L8-FIN, L8-GEO |
| Helical observer | Kinematic. No source-derived map from reverse marks to Z5 displacements. This is where the author's helical-lift hypothesis has to be made precise. | State the map, or a property it must have, from the source geometry | HELIX, HELIX-LIFT |
| 3D regulator | The compact-torus quotient fails. Under the literal Paper 2 equal-time assignment there is no 3D equal-time lattice. | Decide: a coupled spacetime graph with its own transfer structure, or a labelled model revision | GEO-QUOT, GEO-EQT, PF-G |
| R3-IR (cubic control) | Large body of cubic and strip results in `research/theorems/`. Not reviewed in this reorganization. | None assigned | not yet in the ledger |

## How the tracks connect

No implication from any one track to the mass gap is proved. In particular Hall does not give the cumulant bound (3.2), (3.2) for the reference process does not control the interacting vacuum, and graph spectra do not give a Yang-Mills mass gap. See `does_not_imply` in the ledger.

## What this reorganization did not cover

- The 774 theorem files were indexed, not audited. The ledger holds the claims on the current PF-I16, Hall, lift and geometry frontier.
- Most R3-IR, P2 strip, stage-simulation and gravity material has no ledger row yet. The older `research/claims/CLAIM_LEDGER.csv` and the Proof Atlas still hold it, including 246 claim IDs that the history reports as conflicting.
- Rows marked `status-line-read` or `reported` need their proofs read before anything is built on them.

## Suggested next session

Take **one** of: (a) CUM-GINC test case, (b) HALL-LIFT edge export, (c) formulate HELIX-LIFT. Load `record/STATE.md` and only that track's rows.
