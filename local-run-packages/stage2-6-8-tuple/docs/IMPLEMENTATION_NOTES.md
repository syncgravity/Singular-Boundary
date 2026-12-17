# Implementation notes — Stage 2 6/8-tuple enumeration

This document names the known gaps in the shipped scripts that a reviewer or
local operator should be aware of before kicking off the overnight run. The
scripts are intentionally honest about what they contain vs. what they stub.

## What the scripts currently do

- Load the frozen E8 inputs (SHA-256-checked).
- Build a pair-sum hash table (fast; 240² = 57,600 pairs, ~9,000 distinct sums).
- Enumerate sum-zero (2k)-tuples via nested loops with hashed inner lookup.
- Compute a 2I × 2I-invariant fingerprint per tuple (sorted off-diagonal Gram
  matrices in parallel and perpendicular spaces at round(10)).
- Compute the Clifford (2k)-tensor weight numerically as
  `tr(G_1 · G_2 · … · G_{2k}) / 4` where `G_i = v_i^μ γ_μ` is the Clifford
  contraction of the i-th unit edge-direction with the four γ-matrices.
- Group tuples by fingerprint, accumulate orbit size and per-class
  `sig_k[O, c]` counts.
- Emit per-orbit records to `orbit_sums.jsonl`.
- `stage2_verify_mk_identity.py` re-runs gate P2 by reconstructing
  `m_{2k}(y_c) = (1/n_sites(c)) · Σ_O w · count · sig[O, c]` and comparing to
  the stored `m_{2k}` on all 255 non-split classes.

## What the scripts stub (need to be filled before P2 passes)

**`build_class_sites_dict(classes, inputs)`** in both enumerators returns an
empty per-class site dict. This is the one real infrastructure step the
overnight operator needs to fill. The reason it's stubbed:

Computing `sig_k[O, c]` requires, for each class c, the **full list of parallel-
space sites** `y'` whose perpendicular projection `y'_⊥` lies in class c on the
E8-X-GRAV-R2D patch (|x|² ≤ 250, ~1.1M total sites, up to several thousand per
class). The main repo's `scripts/run_e8_boundary_hierarchy_r2d.py` enumerates
these sites via a BFS from the origin under the window rule; it writes blocks
of `(sites, class_table)` to a checkpoint directory `R2D_RUN/blocks/*.npz`.

**Two options to fill the stub.**

(a) **Recommended.** Run the main repo's R2D script once to generate the
    `R2D_RUN/blocks/` checkpoint directory (this is the same run the author
    executed 14 Dec 2026 to produce `PF_E8X_GRAV_R2D_SUMMARY_2026_12_14.json`;
    ~75 minutes on 6 cores, bounded to |x|² ≤ 250). Then in
    `build_class_sites_dict`, load each `block_XXXX.npz`, read its `sites`
    array and `class_id` array, and group sites by class into
    `{c_idx: np.ndarray((n_sites_c, 4))}`.

(b) **Alternative.** Add a BFS enumeration directly to this script. The BFS
    is straightforward — start from origin, apply the neighbour rule
    `y → y + α_⊥` for each of the 240 root perpendicular projections, keep
    only y ∈ W — but takes the same ~75 minutes once, so option (a) wins
    unless you want the local package truly self-contained.

Once the stub is filled, `sig_k[O, c]` evaluates correctly on every orbit
representative, and gate P2 can fire.

## Memory expectations

Per orbit record: ~2 KB (canonical tuple + Clifford weight + sig dict). At
~10⁵ orbits for 6-tuples, that's ~200 MB. At ~10⁸ orbits for 8-tuples, that's
~200 GB — the 8-tuple run needs streamed shard output and periodic shard
merges, not an in-memory dict. Add that extension when 8-tuple is launched.

## Clifford weight correctness check (a quick self-test)

Before launching the full 6-tuple enumeration, do a 4-tuple sanity check:

```python
# Load the same inputs and verify w_2 matches the Phase-2 m_4 formula
# w_2(T) = (1/4) * [(v1·v2)(v3·v4) - (v1·v3)(v2·v4) + (v1·v4)(v2·v3)]
# vs the numerical tr(G_1 G_2 G_3 G_4) / 4
```

If the numerical weight matches the analytic 4-tensor formula on a few sample
tuples, the 6- and 8-tensor code is almost certainly correct too (same
Clifford product structure, just more factors).

## Orbit fingerprint caveat

The current fingerprint (sorted off-diagonal Grams in parallel and
perpendicular) is **2I × 2I invariant** (because 2I acts by orthogonal
transformations preserving both Grams). It is NOT invariant under the
symmetric group S_{2k} permuting the tuple indices. Track-3 Phase 1 counted
**ordered** 4-tuples (1.26M), so the ordered convention is correct here too.
If a later revision wants to reduce further by S_{2k}, that's a separate
collapse to apply on the ordered-orbit table.

A rare edge case: fingerprint collisions (two distinct orbits sharing Grams)
are possible in principle, though Track-3 Phase 1 verified exact G-orbit
partitioning of the 4-tuple set without collision. For 6/8 tuples, the
verifier gate P1 catches this via the ordered-tuple count check (compare
`total_tuples` from each worker's shard against brute-force sum-zero count).

## What success looks like

- Stage 2a VERIFIED: a closed-form orbit-sum identity for `m_6` exists on
  this patch. Install the identity, add the orbit-sum reconstruction
  `L4_q6_recon` as a feature analogous to `L4_q4_recon`, and re-run B_3 with
  it included. If q_6 fits to machine precision, that part of the q_6
  content is **fully structural** (Track-3 identity), analogous to the
  q_4 = TRACK3_IDENTITY result.

- Stage 2a NULL: the ansatz does not hold for `m_6` at the class-moment
  level on this patch. That itself is a sharp result — it would say the
  m_6 structure is *genuinely* beyond Track-3 Phase-2's orbit-sum shape
  and would force a different structural ansatz (e.g. non-polynomial
  weight, or a different group action).
