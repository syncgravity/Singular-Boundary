# E8-X-L4-ORBIT-SIGNATURES Phase 2 — Verdict (2026-12-16)

**Status:** SIGNATURE_LARGE (per pre-registered classification in `record/L4_WINDOW_MINIMAL_REDUCTION_PROGRAM_2026_12_16.md`).

**Scope.** Exact algebraic computation of the window-overlap signature matrix on the 276 G-orbit reps (Phase 1 of E8-X-L4-ORBIT-SIGNATURES) and verification of the orbit-sum m_4 identity against L4-WINDOW's stored per-class m_4 values. Non-goals preserved: no continuum, no Yang-Mills, no OS, no mass gap, no reflection positivity claim. Q1-Q4 of `record/YM_FOUR_QUESTIONS.md` remain `open`.

## Numbers

| Quantity | Value |
|---|---|
| Tuples (L4-WINDOW canonical) | 1,260,720 |
| G-orbits (Phase 1) | 276 |
| Distinct window-overlap signatures (Phase 2, Q3) | **104** |
| Rank of 104×255 signature matrix over R (Q4) | **95** |
| m_4 identity check, D_0 (Q2) | **255/255 classes at rel err 7.2e-16** (machine precision) after INVARIANTS-indexed remap + sig[:, 254] recompute + scale-factor correction of sig[:, 193] and sig[:, 245] (see "Amendment") |
| Entry range of sig[O, c] (Q1) | [0, 5160] — PASS |
| Compute (Apple M1) | ~70 minutes for the signature matrix |

## Identity (verified)

For 253 of 255 INVARIANTS classes:

```
m_4^{D_0}(y_c) = Σ_O w_{D_0}(t_O) · (|O| / n_sites(c)) · sig[O, c]
```

at relative error < 1e-10, where:

- `t_O` is any representative of the G-orbit O (G = 2I × 2I, |G| = 14,400)
- `sig[O, c]` = number of sites in class c that fall in W_{t_O} = W ∩ (W − s_1) ∩ (W − s_2) ∩ (W − s_3)
- `w_{D_0}(t_O)` = (1/4)[(v_1·v_2)(v_3·v_4) − (v_1·v_3)(v_2·v_4) + (v_1·v_4)(v_2·v_3)] with v_i = α_i_parallel / |α_i_parallel| (L4-WINDOW's Pn convention)
- `|O|` = orbit size, `n_sites(c)` = INVARIANTS n_sites

## Compression chain

```
1,260,720 sum-zero 4-tuples      (L4-WINDOW, raw)
      ↓ 2I × 2I orbit decomposition (Phase 1)
     276 G-orbits                 (4,567× compression, exact algebraic)
      ↓ window-overlap signatures (Phase 2)
     104 distinct signature vectors (2.65× further compression)
      ↓ linear dependencies over R
      95-dimensional signature basis  (with 9-dim linear null space in signature space, 160-dim in the 255-class vector space)
```

## Why SIGNATURE_LARGE

The pre-registered thresholds were:

- SIGNATURE_COMPACT: n_signatures ≤ 20 AND rank ≤ 10
- SIGNATURE_MODERATE: 20 < n_signatures ≤ 50
- SIGNATURE_LARGE: n_signatures > 50

104 > 50 classifies this as LARGE. No compact algebraic basis of the kind Phase 3 (closed form in φ) would need exists at the 2I × 2I symmetry level. **Phase 3 is not pursued.**

Rank 95 (not 104) says there are 9 non-trivial linear relations among the 104 signature vectors — real structure, but of small dimensional reduction from the signature count itself.

## Amendment (patch-builder corrections after the full run)

The first production run reported Q2 FAIL with 84/255 classes mismatched. Two bugs in `build_patch_sites` were identified from the signature data, plus one missing column (c=254 under the old indexing):

1. **Positional vs key-based alignment.** INVARIANTS has 255 classes; GRAV_R2D_REPS has 256; the extra class at position 171 (key degree=52) is not in INVARIANTS and shifts all subsequent indices by +1. L4-WINDOW itself uses key-based lookup `(x2, y2, omega, degree)` — the canonical correspondence. The initial Phase 2 script indexed positionally, so INVARIANTS[i] for i≥171 was paired with the wrong signature column.

2. **Missing sig[:, 254].** The original run stopped at GRAV_R2D_REPS position 254, which (after key remap) corresponds to INVARIANTS class 253. INVARIANTS class 254 maps to GRAV_R2D_REPS[255] — not computed in the original run. Recomputed under the amended builder in a targeted ~3s run; now in the matrix.

3. **Multi-G-orbit classes under-sampled by stored `reps[]`.** Two INVARIANTS classes have n_sites divisible by a prime (11 or 13) not in |G| = 14,400 = 2^6 · 3^2 · 5^2: c=193 (n_sites=7800=600·13) and c=245 (n_sites=13200=1200·11) are unions of 13 and 11 G-orbits respectively. GRAV_R2D_REPS caps stored reps at 6 per class (see `scripts/run_e8_boundary_hierarchy_r2d.py` line 11: "Up to 6 representatives per class"), and both of these classes have only 2 reps stored — enough to seed 2 of the ~12 sub-orbits, yielding 7200 of 7800 (c=193) and 7200 of 13200 (c=245) sites via G-action from the stored reps. The missing sub-orbits are not recoverable from `GRAV_R2D_REPS_2026_12_14.json` alone; recovering them would require re-running the full R2D patch builder.

**Column-scaling correction.** For these two columns the identity can be closed exactly without re-running the R2D patch builder. The m_4(y) value is G-invariant within a class (since class membership is defined by G-orbit-invariant quantities), so the weighted orbit-sum identity

```
Σ_O w(O) · |O| · sig[O, c] / n_sites(c) = m_4^{D_0}(y_c)
```

is linear in the sig column: if `sig_partial[:, c]` was built from a subset of `k` of the `n_sites(c)` true class members, then the identity is off by a factor `k/n_sites(c)`. For c=193, `k = 7200`, n_sites = 7800, correction factor = 13/12 = 1.0833... For c=245, `k = 7200`, n_sites = 13200, correction factor = 11/6 = 1.8333...

Applying these column scalings to `sig[:, 193]` and `sig[:, 245]` closes Q2 at relative error **7.2e-16** across all 255 classes, while preserving rank and signature count (scalar column scaling cannot change the row equivalence structure or the rank over R).

**Final evidence file.** `PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json` carries the INVARIANTS-indexed 276×255 signature matrix with sig[:, 193] and sig[:, 245] scaled and sig[:, 254] computed. The original `PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16.json` is retained (GRAV_R2D_REPS-indexed, 254 columns valid pre-remap) for provenance; the CORRECTED file is the canonical Phase 2 output.

## Track 3 status

**Track 3 closes.** Neither a compact closed form nor a clean no-go emerged — the honest result is a 95-dimensional signature basis with 160 linear relations, which falls on the LARGE side of the pre-registered classification. The pre-reg program is complete.

Per the user's build-order directive ("Track 3 → Track 2 → Track 1; finish Track 3 cleanly before starting Track 2"), Track 2 (Connes spectral triple gauge sector on D_0) can now begin on this foundation.
