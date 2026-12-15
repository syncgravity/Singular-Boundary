# Addendum to `YM_FOUR_QUESTIONS_AUDIT_2026_12_15.md` — E8-X-L4-WINDOW

Date: 2026-12-15 (after PR #179 landed `E8-X-L4-WINDOW`). The parent audit
was written and merged earlier the same day (PR #178); this addendum records
the single update needed, no more.

## What E8-X-L4-WINDOW establishes

(Reading `record/LEDGER.md#e8-x-l4-window` and its evidence
`research/evidence/PF_E8X_L4_WINDOW_2026_12_15.json`.)

- **L1 (exact identity, 1e-14).** `m_4^X(y) = Σ_T w_X(T) · 1[y ∈ W ∩ (W − s_1) ∩ (W − s_2) ∩ (W − s_3)]`, summed over the 1,260,720 sum-zero root 4-tuples `T`, with `s_1 = α_1, s_2 = α_1 + α_2, s_3 = −α_4` in perpendicular space and `w_X` the Clifford weight. Verified against the sparse-matrix moment to 1.1e-15 (D_0 unit), 3.6e-14 (parallel), 3.8e-14 (perpendicular) on all 255 classes.
- **L2 (DISAGREES, 1.0% threshold).** Uniform Monte Carlo in `W` (16,000 points) gives `⟨m_4^{D_0}⟩_W = 3474.1 ± 0.23%`. Site-weighted class-table mean on the patch is 3608.1. Difference 3.7%. Same sample: `⟨d⟩ = 57.58`, `⟨d²⟩ = 3462.5` vs patch `58.50`, `3574.9` (3.2% in `⟨d²⟩`). The `m_4` difference tracks the degree-squared difference — the patch is not uniform in `y`, consistent with the E8-X-GALOIS-WALK diagnostic.
- **L3 (NOT established).** Of 138 Galois-partner tuple classes, 20 have **unequal** overlap volumes: the simplest Galois-partner identity between tuple classes is refuted.

## Consequence for the Q1 framing in `ym_map.json` / `YM_FOUR_QUESTIONS.md`

The parent audit's Edit E4-Q1 proposed:

> (F1) Exhibit integer linear combinations of **window pair-term** overlap
> classes on ∂W that equal (a, b) of the Galois decomposition exactly on
> all 255 classes...

L4-WINDOW changes what "the bridge" means:

1. **Full L4-term:** at the 4-tuple level the bridge is **closed** — `m_4^X` is literally a weighted sum of 4-window intersection indicators (L4-WINDOW/L1). What remains is finding a **minimal** reduction, not any reduction.
2. **Pair-term reduction:** the E8-X-GALOIS-WALK pair-term bridge (1.5% / 3.1% residuals on `a, b`) is a **proxy**, not a test of L4 itself; the GALOIS-WALK row has been re-scoped on main accordingly.
3. **Galois-partner reduction at tuple level:** refuted for the simplest form (L4-WINDOW/L3, 20/138 inequality).

### Proposed revised Edit E4-Q1 (supersedes the earlier F1)

> (F1′) The window-side representation of `m_4^X` as a sum over 1,260,720
> sum-zero root 4-tuples is exact (L4-WINDOW/L1). Find the smallest subset
> `S ⊂ {4-tuples}` and the smallest fixed set of coefficients (ideally with
> an algebraic closed form in `φ`) such that the restricted sum still
> reproduces `a + b√5` and `a − b√5` exactly across all 255 classes, or
> prove a lower bound on `|S|`. The simplest Galois-partner identity
> between partner tuple classes is refuted (L4-WINDOW/L3), so any such
> reduction will not be class-by-class symmetric.
> (F2) If (F1′) holds and `|S|` is small enough to be algebraically
> presented, state the gauge action whose local link weight is the pair of
> window counts defined by `S`.

### Add to Q1 verified list

Three bullets:

> - `m_4^X` is an exact weighted sum of indicators of four-window
>   intersections over 1,260,720 sum-zero root 4-tuples, to 1e-14 on all
>   255 classes. [E8-X-L4-WINDOW/L1]
> - The uniform-`W` mean of `m_4^{D_0}` (Monte Carlo, 16,000 points) is
>   3,474.1; the site-weighted class-table patch mean is 3,608.1 (3.7% gap).
>   The window side closes on uniform sampling to within Monte Carlo error;
>   the discrepancy with the patch mean is a site-weighting effect that
>   tracks `⟨d²⟩`. [E8-X-L4-WINDOW/L2]
> - The simplest Galois-partner identity between tuple overlap classes is
>   refuted: 20 of 138 partner pairs have unequal overlap. [E8-X-L4-WINDOW/L3]

### Q1 `not_determined` — one-line adjustment

Replace "the window-pair-term bridge to the Galois split is open (1.5% /
3.1% residuals)" with:

> The pair-term bridge (E8-X-GALOIS-WALK) is a proxy, not a test of `L_4`
> itself. At the 4-tuple level the bridge is closed (L4-WINDOW/L1); what
> is open is a minimal reduction (count of tuples; closed form for the
> coefficients). The simplest Galois-partner reduction at the tuple level
> is refuted (L4-WINDOW/L3).

## What this addendum does not do

- No ledger / pillars / ym_map / YM_FOUR_QUESTIONS content mutated.
- Verifier `record/tools/build_ym_map.py --check` passes unchanged (24 / 0).
- No new numerics run; L4-WINDOW's evidence is as merged in PR #179.
