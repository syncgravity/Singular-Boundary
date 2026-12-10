# Branches and pull requests

Snapshot of 29 November 2026, with `main` at `ccac423`. Compared using a complete clone.

**Correction to an earlier statement in this review:** several branches first appeared to share no history with `main`. That was caused by a shallow clone. The Hall, lift and archive branches do branch from `main` (merge bases on 15 and 17 November).

**389 file paths hold content that never appeared on `main`** ([offmain-files.csv](offmain-files.csv), with blob hashes and pinned commits). Fetch any of them with `git show <commit>:<path>`.

**Limit of that list (added 30 November):** it covers paths never on `main`. It misses unmerged edits to files that are on `main`: 32 files, 72 versions. See the [audit](AUDIT_2026-11-30.md#repository-sweep).

**Closed but merged in substance:** the heads of closed PRs #64-#73 and #75 are all ancestors of `main`.

## Where to read each line of work

| Read this branch | For |
|---|---|
| `research/pf-i16-four-interval-diamond-2026-11-19` (`522bd755`, PR #119) | Active geometric L8 lane: four-support diagrams and collapse switches |
| `research/pf-i16-parent-fiber-exchange-2026-11-23` (`1895c346`) | Latest Hall records: parent-fibre exchange program, cross-source census, path projections |
| `research/pf-i16-z5-incidence-lift-2026-11-18` (`3ed37063`) | Incidence lift L1-L7 and its clean replay, deletion diamonds |
| `research/three-deliverable-proof-program-2026-11-24` (`076d8af5`) | Latest statement of the three open obligations; Paper 2 equal-time lemma |
| `research/pf-i7-canonical-z6-window-2026-11-24` (`9aaceb84`) | Canonical Z6 window certificate |
| `research/pf-i16-pairwise-incidence-cumulant-2026-11-22` (`4b8bbc9b`, PR #120) | Incidence at most three |

## Branches holding off-main content

Counts overlap because branches share commits.

| Branch | Head | Off-main paths | Commits ahead / behind main |
|---|---|---:|---|
| `research/pf-i16-z5-incidence-lift-2026-11-18` | `3ed37063` | 257 | 713 / 50 |
| `research/pf-i16-parent-fiber-exchange-2026-11-23` | `1895c346` | 241 | 699 / 50 |
| `research/pf-i16-direct-mixed-hall-2026-11-18` | `72c7b0fd` | 229 | 659 / 50 |
| `research/pf-i16-retained-grandparent-exact-2026-11-18` | `fad52bc9` | 210 | 611 / 50 |
| `research/pf-i16-admissible-exchange-2026-11-16` | `eacc190e` | 207 | 605 / 50 |
| `research/pf-i16-superrow-cut-covariance-2026-11-15` | `eacc190e` | 207 | 605 / 50 |
| `archive/pre-rollback-2026-11-17-b72ebf7` | `b72ebf76` | 175 | 525 / 50 |
| `research/pf-i16-four-interval-diamond-2026-11-19` | `522bd755` | 54 | 232 / 38 |
| `audit/r3-ir-h2-trace-to-k-2026-11-10` | `12995f4e` | 19 | 64 / 592 |
| `research/34-55-parastichy-lift-correction-2026-11-12` | `1181077b` | 16 | 59 / 412 |
| `audit/2026-11-06-nonabelian-tube-complete-theorem-index` | `447dcea7` | 7 | 21 / 1108 |
| `architecture/source-compatible-spectral-spine-2026-11-11` | `6e48d007` | 7 | 81 / 582 |
| `audit/2026-11-06-nonabelian-homogeneous-and-theorem-index` | `adbb56f6` | 6 | 26 / 1108 |
| `audit/2026-11-05-p0-refinement-p4-source-visible` | `dadb7c65` | 3 | 6 / 1345 |
| `research/pf-i16-pairwise-incidence-cumulant-2026-11-22` | `4b8bbc9b` | 2 | 9 / 9 |
| `research/pf-i16-product-cumulant-hypergraph-bridge` | `52ddf77f` | 2 | 7 / 238 |
| `research/pf-i7-canonical-z6-window-2026-11-24` | `9aaceb84` | 2 | 2 / 9 |
| `pages-public-ready` | `53c608a3` | 1 | 7 / 719 |
| `research/three-deliverable-proof-program-2026-11-24` | `076d8af5` | 1 | 1 / 9 |
| `audit/2026-11-06-vacuum-flow-entropy-force` | `d40f14de` | 1 | 2 / 1053 |
| `audit/2026-11-06-cubic-vacuum-to-flow-mean-defect` | `a44bed7f` | 1 | 2 / 1053 |
| `audit/2026-11-04-quantitative-local-fsum` | `19465931` | 1 | 2 / 1345 |
| `audit/2026-11-06-signed-center-hessian-flow-instability` | `0985ffee` | 1 | 3 / 1053 |

`archive/pre-rollback-2026-11-17-b72ebf7` preserves an earlier line from 17 November. The admissible-exchange and superrow-cut-covariance branches point to the same commit.

## Open pull requests and the merge strategy

Strategy as given by the author (29 November). Nothing was merged or closed in this reorganization.

| PR | Subject | Disposition |
|---|---|---|
| #107 | Source-compatible spectral spine | Architectural anchor |
| #106 | Stacked on #107 (draft) | Stays stacked behind #107 |
| #74 | Nonabelian tube (draft) | Preserves unique finite-regulator evidence |
| #118 | Superrow cut covariance (draft) | Selective reconciliation, no wholesale merge |
| #114 | Product-cumulant hypergraph bridge | Selective reconciliation, no wholesale merge |
| #108 | 34:55 parastichy (draft) | Selective reconciliation, no wholesale merge |
| #103 | Pages public-ready | Publishing decision. With the repository now private, leave unmerged unless you decide to publish |
| #119 | Four-interval diamond (draft) | Active research lane |
| #120 | Pairwise and incidence-three cumulants (draft) | Not in the earlier list. Compare with ledger row CUM-LPB before deciding |

The `retire-merged-branches` workflow is manual. Do not use it, or any pruning, on the branches above.

## Update of 10 December 2026 (E8 line)

Merged on `main` since the snapshot above (first-parent, newest first): #141 rg-inflation-m2-plan, #140 p5-stage2, #139 p5-stage1, #138 p5-dynamical-phason, #137 p4b, #136 p4, #135 p3, #134 p1/p2, #133 p1, #131/#132 p0-z8-photon-r8, #128-#130 p0-z8-product, #127 p0-z8.

Not merged: `record/rg-inflation-m2-run` (`ae1519df`, 2 commits ahead of `main`: scripts 01-05, evidence and results note for rg_inflation_m2). `record/integrate-p0-p5-rg-2026-12-10` is cut from it, so merging this record branch also brings those two commits. `record/p5-stage2-annealed-smooth` is kept as merged (PR #140). The branch counts above are from 29 November and were not recomputed.
