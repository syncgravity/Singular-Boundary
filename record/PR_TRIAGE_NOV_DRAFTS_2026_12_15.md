# PR triage: Nov draft PRs on `syncgravity/Singular-Boundary` (2026-12-15)

Scope: the nine open PRs opened in November, before the 10 Dec E8-pivot
(ledger [E8-THESIS](LEDGER.md#e8-thesis)). One-line verdict per PR; no PR is
merged or closed in this pass. Verdicts are Keep (hold open as active
work), Rebase (re-target onto current main before any landing), or Close
(preserve on branch, do not pursue).

| # | Title | Track | Verdict | One-line reason |
|---|---|---|---|---|
| **#74** | P2/T2 finite non-Abelian SU(2) positive-vacuum-probability tube and complete theorem index | PF SU(2) pre-E8 | Close | Conditional cubic/strip result predating the E8 pivot; the "theorem index" has been superseded by the current `research/claims` + `ym_map.json` structure; the 30 Nov audit found no closed gate on this branch. |
| **#103** | Prepare Research Observatory for public GitHub Pages | Infrastructure | Close | Repository was made **private** on 2026-11-29 (user decision, SRC note in `AUDIT_2026-11-30.md`). A public-Pages workflow is a direct contradiction of the current privacy posture; preserve on branch so the config can be revived if the repo is re-opened. |
| **#106** | R3_IR H2 trace-to-K calculation and Observatory audit | R3-IR control | Keep (as draft) | STATE.md still names the R3-IR cubic-control result on this PR as the next step pending independent analytic audit; do not close until that audit is scheduled or declined. Rebase if #107 moves. |
| **#107** | Establish one source-compatible spectral-inequality proof spine | R3-IR architecture | Rebase | The "single central missing theorem" framing was written before the E8 pivot; the proof target is still potentially useful as a control lane, but Q1-Q4 are now the record's organizing frame. Rebase onto current main, reconcile the "central missing theorem" wording with `YM_FOUR_QUESTIONS.md`, then decide Keep or Close. |
| **#108** | Certify the finite 34:55 parastichy chains and explicit 3D lift | Helical observer | Close | Helical observer track is marked "Kinematic. No source-derived map from reverse marks to Z5 displacements" in STATE.md and was not revived by the 10 Dec pivot; preserve the 34:55 chain certification on branch. The dissertation's 34:55 double-spiral remains a listed source (SOURCES.md) and can be re-opened if a source-derived map appears. |
| **#114** | Add exact link-coloured hypergraph bridge for PF-I16 product cumulants | PF-I16 Z5 | Rebase | Mathematical content (Leonov-Shiryaev identity rewrite) is Z5-independent and could support any future lattice gauge-theory build on the E8 geometry. Rebase onto main, retarget the ledger citation from PF-I16 Z5-only to a cumulant lemma applicable anywhere, then land. |
| **#118** | Prove projective support-tree bound for multi-time super-rows | PF-I16 Z5 | Close | Draft since 15 Nov; the subjective-HGR tree bound was never independently reviewed, and the E8 pivot has removed the context that motivated it (interacting-vacuum estimates on the Z5 complex). Preserve on branch. |
| **#119** | PF-I16 four-interval source-labelled lift and coherence audit | PF-I16 Z5 | Close | Explicit finite-port embeddings on `Ngrid=12`; the author's own PR body calls it "finite-order evidence only; does not close geometric L8 or the all-orders Hall inequality". Z5-specific and post-pivot it has no live consumer. Preserve on branch. |
| **#120** | Record all-orders PF-I16 cumulant bound for incidence ≤3 | PF-I16 Z5 | Keep (as draft) | Of the four PF-I16 drafts this is the cleanest standalone combinatorial result (pairwise-incidence cumulant identity, explicit constant `C_3 = (2e)^8 · 6^4`). It is independent of the Z5 physics and could feed Q1 via class-dependent coupling analysis. Keep draft; promote once a consumer is identified or the ledger cumulant row is reopened. |

## Overall counts

- **Keep draft:** 2 (#106, #120)
- **Rebase:** 2 (#107, #114)
- **Close (preserve on branch):** 5 (#74, #103, #108, #118, #119)

## Housekeeping notes (not actions in this pass)

- None of these PRs land on `main` from this audit.
- The two December PRs that look like routine back-merges (#165, #166) and
  the R2D local script (#157) were NOT in the scope of this triage.
- Branches named above remain in place; closing a PR does not delete its
  branch and all the evidence/scripts stay reachable by branch name.
- The STATE.md "Do these first: evidence at risk" items (CI artifact
  archive, local manifest, missing `paper6_extend_local.py`) are
  independent of this triage and still open.
