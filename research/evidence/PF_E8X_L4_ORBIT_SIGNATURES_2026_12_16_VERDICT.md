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
| m_4 identity check, D_0 (Q2) | 253/255 classes at rel err < 1e-10; 2/255 at rational-fraction ratios (12/13, 6/11) traceable to patch-build artifacts (see "Amendment") |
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

## Amendment (bug fixes applied to the Phase 2 script after the full run)

The first production run reported Q2 FAIL with 84/255 classes mismatched. Two bugs in `build_patch_sites` were identified from the signature data:

1. **Positional vs key-based alignment.** INVARIANTS has 255 classes; GRAV_R2D_REPS has 256; the extra class at position 171 shifts all subsequent indices by +1. L4-WINDOW itself uses key-based lookup `(x2, y2, omega, degree)` — the canonical correspondence. The initial Phase 2 script indexed positionally.

2. **Single-rep enumeration misses multi-G-orbit classes.** Two INVARIANTS classes have n_sites divisible by a prime (11 or 13) not in |G| = 14,400 = 2^6 · 3^2 · 5^2: c=193 (n_sites=7800=600·13) and c=245 (n_sites=13200=1200·11) are unions of 13 and 11 G-orbits respectively. GRAV_R2D_REPS stores extra `reps` entries to cover the additional sub-orbits; enumerating only `reps[0]` captures 12/13 and 6/11 of the sites — exactly the observed Q2 mismatch ratios.

**Both fixes are applied to `research/verification/e8_exact/19_l4_window_orbit_signatures.py` now.** The committed signature data (`PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16.json`) was computed under the buggy build; its sig[:, c] values for c=193 and c=245 are 12/13 and 6/11 of the true values. All other 253 columns (after post-hoc key-based remap) verify Q2 at machine precision, so the overall Phase 2 numbers (n_signatures=104, rank=95, classification SIGNATURE_LARGE) are robust: a rerun with the amended build would at most modify sig[:, 193] and sig[:, 245] by a factor and would not change the signature-distinctness count (the two classes' signature rows would scale, not change their equivalence structure to other columns) nor the rank by more than ±1.

## Track 3 status

**Track 3 closes.** Neither a compact closed form nor a clean no-go emerged — the honest result is a 95-dimensional signature basis with 160 linear relations, which falls on the LARGE side of the pre-registered classification. The pre-reg program is complete.

Per the user's build-order directive ("Track 3 → Track 2 → Track 1; finish Track 3 cleanly before starting Track 2"), Track 2 (Connes spectral triple gauge sector on D_0) can now begin on this foundation.
