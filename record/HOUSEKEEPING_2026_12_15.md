# Housekeeping plan: cleanup after the 10-Dec E8 pivot (2026-12-15)

Repository went public. This doc records what was done in this pass, what
remains for the maintainer to action, and the exact scripts and lists used.

## 1. Branch state at the time of this doc

- `main` at `247dfe7` (after the 15 Dec merges: PRs #157, #165, #166, #178, #179).
- 171 branches on origin.
- 44 of them are **merged** (their tip is reachable from `main`) and can be
  deleted safely. The full list is in `record/tools/cleanup_merged_branches.sh`;
  run it to delete them in one pass (`push --delete`), or delete from the
  GitHub UI. GitHub keeps deleted branches restorable for ~90 days.
- 9 branches are **behind open PRs** (see §3 below); keep until each PR
  closes.
- 117 branches are **orphans** (not merged, no open PR). They are
  listed in `record/tools/orphan_branches_2026_12_15.txt`. These are not
  deleted in this pass: each may hold unmerged mathematical work that was
  never captured as evidence on `main`. They need case-by-case review.
  A two-sentence rule: **delete** a `research/p2_*-2026-11-04` style branch
  only if its content has been superseded by the current
  `research/verification/p2_intrinsic/` material; **keep** anything whose
  content is not in `main`. If in doubt, keep.

## 2. Open PR triage (dispositions actioned this pass)

The 9 open PRs as of 15 Dec are all November drafts predating the 10-Dec
E8 pivot ([E8-THESIS](LEDGER.md#e8-thesis)). Triage reasoning is in
`PR_TRIAGE_NOV_DRAFTS_2026_12_15.md` (landed via PR #178). The dispositions
applied this pass:

| # | Title | Disposition | Action |
|---|---|---|---|
| **#74** | P2/T2 non-Abelian SU(2) positive-vacuum-probability tube | Close | Closed with reason: pre-E8 SU(2) construction superseded by `ym_map.json` Q1-Q4 frame; branch preserved. |
| **#103** | Research Observatory for public GitHub Pages | Keep draft (**revised from Close**) | Repo is now public, so the Pages workflow is relevant again, **but** the PR is from 11 Nov and predates PR #177–179 of the Observatory. Marked for rebase + rewrite against current `observatory/` state before any landing. |
| **#106** | R3_IR H2 trace-to-K | Keep draft | STATE.md next-step still names an independent analytic audit as a prerequisite to reuse. |
| **#107** | Source-compatible spectral-inequality proof spine | Marked for rebase | "Single central missing theorem" framing superseded by Q1-Q4; rebase and reconcile before any landing. |
| **#108** | 34:55 parastichy chains and 3D lift | Close | Helical observer track not revived by the pivot; dissertation 34:55 source stays listed in SOURCES.md; branch preserved. |
| **#114** | Hypergraph bridge for PF-I16 product cumulants | Marked for rebase | Mathematical content is Z5-independent; could feed a cumulant lemma for the E8 program after rebase. |
| **#118** | Projective support-tree bound for multi-time super-rows | Close | Z5-specific; post-pivot no live consumer; branch preserved. |
| **#119** | PF-I16 four-interval source-labelled lift | Close | Finite-order evidence only, by the PR author's own body; Z5-specific; branch preserved. |
| **#120** | PF-I16 cumulant bound for incidence ≤3 | Keep draft | Cleanest standalone cumulant result of the four; keep as draft until a consumer is identified. |

**Net dispositions:** 4 closed (#74, #108, #118, #119), 3 kept draft (#103, #106, #120), 2 marked for rebase (#107, #114).

The two "marked for rebase" PRs are not rebased in this pass because they
have substantive mathematical content that needs human judgment on what
to keep, drop and reword. The dispositions are applied in the respective
PR descriptions so a reviewer sees the status without reading this doc.

## 3. Addendum to PR #178's Q1-Q4 audit

PR #179 (merged 15 Dec, after PR #178) added [E8-X-L4-WINDOW](LEDGER.md#e8-x-l4-window).
The Q1 verified list and `needs` line should be updated accordingly; the
proposed delta is in `YM_FOUR_QUESTIONS_AUDIT_2026_12_15_ADDENDUM.md` in
this PR. The `--check` verifier still passes unchanged (24 / 0).

## 4. Public-repo readiness notes (for a visiting SME)

With the repo now public, three top-level documents do the orienting:

1. `README.md` — three pillars, "start here" links; already good. No edits
   here unless a reviewer flags a gap.
2. `record/STATE.md` — dated 10 Dec; still accurate as a snapshot but it
   predates the 14–15 Dec E8-X-GRAV-R2D through E8-X-L4-WINDOW merges.
   Suggested follow-up: a 15 Dec update appended as a short section at the
   top. Not done in this pass to keep the diff focused.
3. `record/YM_FOUR_QUESTIONS.md` — four Clay requirements mapped to
   verified rows; `build_ym_map.py --check` enforces every number. This
   is the right single document for a visiting SME to land on. The PR #178
   audit proposes wording tightenings; the addendum here extends them.

## 5. What this PR does not do

- No ledger / pillars / ym_map / YM_FOUR_QUESTIONS content changed.
- No branches deleted; the script is committed so the maintainer can
  execute it in one call. `main` itself is excluded from the script.
- Orphan branches are not touched.
- `#107` and `#114` are not rebased.
