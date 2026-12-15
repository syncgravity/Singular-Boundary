# The Singular Boundary

A research program on Yang-Mills existence and mass gap that asks what a cut-and-project quasicrystal does differently from the hypercubic lattice Z^4. The working model is the E8 icosian lattice projected to H4 + H4' over Z[phi], with an acceptance window W of 720 vertices and 1,200 facets.

## The program in three pillars

Every result in the record sits in one pillar. The same grouping organises the observatory, the Record Atlas and the Proof Atlas (knowledge graph).

| Pillar | Question | Where it stands |
|---|---|---|
| 1. Reflective gravitational field and conformal boundary | Does the distance to the window boundary act as a conformal or curvature field on the point set? | Depth is exactly G-invariant, with 2,400 sites on the boundary. Refuted: scaled edge metrics, Euclidean Delaunay/Regge, the reference N_aN^a profile. At fixed degree all three moment ratios fall with depth, but depth is nearly collinear with the perpendicular radius and the cross-degree test leans to the radius (E8-X-GRAV-R2D, MIXED); q is not a function of the perpendicular radius alone (E8-X-GRAV-R2E). |
| 2. Window, degree and symmetry/index mechanisms | What exact algebra governs the model set? | M1 in SL8(Z) with M1^2 = M1 + I; the window and N = 12,001 completeness; dim ker D0 >= 4 from the equivariant index; the 28-mode crossing at t = phi^2; [E8 : A4+A4] = 5 and the Z5 slice. |
| 3. Non-continuum spectral structure and epistemic boundaries | Why were smooth R^4 limits retired, and what does the finite-patch evidence bound? | E8-THESIS; 2I has irrational traces on R^4 so no rank-4 lattice carries this symmetry (E8-X-NONCRYST); null and bounded finite-patch ladders; E8-X-SCALING-CRITERIA states what a proof either way would need. Open: whether the model has any scaling limit, and whether it corresponds to any E8 structure beyond this record (E8-X-MTHEORY-LINK). |

External claims about Yang-Mills existence are kept apart as labelled sources (for example SRC-YM, source-asserted and unverified). No result here depends on them.

## Start here

**[record/README.md](record/README.md)**, then **[record/STATE.md](record/STATE.md)**.

| Research | Go to |
|---|---|
| The three pillars, arc and open items | [observatory/dissertation-map.html](observatory/dissertation-map.html) |
| Where things stand and what to do next | [record/STATE.md](record/STATE.md) |
| What is claimed, exactly, and from which file | [record/LEDGER.md](record/LEDGER.md) |
| Four Yang–Mills questions mapped to verified rows | [record/YM_FOUR_QUESTIONS.md](record/YM_FOUR_QUESTIONS.md) |
| Where a number came from and how to re-run it | [record/EVIDENCE.md](record/EVIDENCE.md) |
| Work that is not on `main`; pull requests | [record/BRANCHES.md](record/BRANCHES.md) |
| Decisions, corrections, dead ends | [record/HISTORY.md](record/HISTORY.md) |
| What a label means | [record/GLOSSARY.md](record/GLOSSARY.md) |
| The same, interactively | [observatory/record.html](observatory/record.html) (filter by pillar), [observatory/graph.html](observatory/graph.html) (three-pillar view) |

> **Time-limited:** 826 GitHub Actions artifacts holding branch certificates begin to expire on **15 February 2027**. See [record/STATE.md](record/STATE.md).

## Check and re-run

```
python3 record/tools/build_record.py --check          # ledger, pillars, evidence links, over-claim checks
python3 observatory/tools/verify_knowledge_graph.py   # nodes, edges, pillar tags, goal status
python3 observatory/tools/verify_local_links.py       # local links
```
Pillar membership is set in `record/pillars.json`; `build_record.py` and the graph tool both read it. To extend the boundary hierarchy on your own machine, see [scripts/README_E8_GRAV_R2D.md](scripts/README_E8_GRAV_R2D.md) (checkpointed, resumable; first full run recorded as E8-X-GRAV-R2D).

## Layout

| Folder | Contents |
|---|---|
| `record/` | Current record: ledger, pillars, evidence index, state, run logs, tools |
| `research/verification/e8_exact/` | Exact E8 scripts (inflation, window, zero modes, slice, gravity tests, symmetry group) |
| `research/theorems/`, `research/audits/`, `research/geometry/` | Source mathematics and the earlier coupled-Z5 audit line (gates P0-P5), preserved in place |
| `research/scripts/`, `research/verification/`, `scripts/` | Verifiers and builders |
| `research/evidence/` | Machine-readable evidence and checksum manifests |
| `data/` | Research data (Git LFS) |
| `sources/` | Original and historical source material |
| `observatory/` | Web pages: landing page, pillar map, Record Atlas, Proof Atlas |
| `docs/` | Earlier navigation and status layers; `docs/archive/` holds the previous front page |

File-handling rules and claim labels are in [GOVERNANCE.md](GOVERNANCE.md).
