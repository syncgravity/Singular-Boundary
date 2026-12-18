"""E8-X-M1-CLASS-PERMUTATION: compute the M_1-induced permutation on the 255 INVARIANTS classes.

M_1 is the Elser-Sloane phi-inflation of the E8 lattice (characteristic
polynomial (x^2 - x - 1)^4).  It acts on the parallel/perpendicular split as
multiplication by phi (parallel) and -1/phi (perpendicular).  Consequently:

  |x_||^2  ->  phi^2 * |x_||^2   = (phi + 1) * |x_||^2
  |x_perp|^2  ->  (1/phi^2) * |x_perp|^2 = (2 - phi) * |x_perp|^2

For each of the 255 INVARIANTS classes, this script computes the M_1-image
invariants (x2', y2') = ((phi+1)*x2, (2-phi)*y2) and finds the class with
matching invariants (within a numerical tolerance).  The result is a
dictionary sigma: c -> sigma(c) on the subset of classes whose M_1-image
is also in the 255-class table.

No decision is made about how omega transforms; we match on (x2, y2) alone
and report whether the matched class's omega is consistent with an
M_1-invariant window.

NON-GOALS: no mass gap, no continuum, no Yang-Mills.  Pure algebraic
transformation of INVARIANTS tuples.

USAGE: python3 compute_m1_class_permutation.py
OUTPUT: PF_E8X_M1_CLASS_PERMUTATION_<DATE>.json, .log
"""
import json, os, sys, time
import numpy as np


HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.normpath(os.path.join(HERE, "..", "research", "evidence"))


def main():
    t0 = time.time()
    log = []
    def P(msg): print(msg, flush=True); log.append(msg)

    P("=" * 72)
    P("E8-X-M1-CLASS-PERMUTATION: M_1-induced permutation on 255 INVARIANTS classes")
    P("=" * 72)

    # Load INVARIANTS
    inv = json.load(open(os.path.join(EV, "PF_E8X_INVARIANTS_2026_12_14.json")))
    table = inv["table"]
    nC = len(table)
    P(f"\n  Loaded {nC} INVARIANTS classes from PF_E8X_INVARIANTS_2026_12_14.json")

    phi = (1 + np.sqrt(5)) / 2
    scale_x = phi + 1  # = phi^2
    scale_y = 2 - phi  # = 1/phi^2
    P(f"\n  Scaling factors: (phi+1) = {scale_x:.6f}, (2-phi) = {scale_y:.6f}")

    # Build array of (x2, y2) for all classes
    xy = np.array([(r["x2"], r["y2"]) for r in table])

    # For each class, compute M_1-image invariants and find nearest match within tolerance
    P(f"\n[1/3] Computing M_1-image for each class (approximate matching, tol=0.005) ...")
    tol_xy = 0.005  # Looser than 1e-4 to accommodate rounding in the stored INVARIANTS
    sigma = {}   # c -> sigma(c)  (if found in table)
    sigma_candidates = {}  # c -> list of candidates (multiple matches at this tolerance)
    unmapped = []  # c with no match in table (M_1-image outside the 255-class patch)
    for ci, r in enumerate(table):
        x2p = scale_x * r["x2"]
        y2p = scale_y * r["y2"]
        # Find all classes within tol
        dx = np.abs(xy[:, 0] - x2p)
        dy = np.abs(xy[:, 1] - y2p)
        candidates = list(np.where((dx < tol_xy) & (dy < tol_xy))[0])
        if len(candidates) == 0:
            unmapped.append(ci)
        elif len(candidates) == 1:
            sigma[ci] = int(candidates[0])
        else:
            sigma_candidates[ci] = [int(c) for c in candidates]

    P(f"\n  Direct matches (1 candidate): {len(sigma)}/{nC}")
    P(f"  Multiple candidates (degenerate x2, y2 pair): {len(sigma_candidates)}/{nC}")
    P(f"  Unmapped (M_1-image outside 255-class table): {len(unmapped)}/{nC}")

    # Resolve degenerate matches by also matching omega (modulo a possible sign flip)
    P(f"\n[2/3] Resolving {len(sigma_candidates)} degenerate matches by omega ...")
    for ci, candidates in sigma_candidates.items():
        r = table[ci]
        # omega transformation guess: omega may be invariant OR mapped by a specific symmetry
        # Try omega -> omega first (window invariance under y -> -y/phi suggests depth preserved)
        best_c = None
        best_diff = 1e18
        for cj in candidates:
            s = table[cj]
            diff = abs(s["omega"] - r["omega"])
            if diff < best_diff:
                best_diff = diff
                best_c = cj
        sigma[ci] = best_c
        if best_diff > 1e-3:
            P(f"  c={ci}: omega mismatch {r['omega']:.4f} vs {table[best_c]['omega']:.4f} (diff {best_diff:.2e}) in degeneracy of {candidates}")

    P(f"  After degeneracy resolution: sigma defined for {len(sigma)}/{nC} classes")

    # Analysis: which classes map into R<=2 or R<=5.09 subsets?
    P(f"\n[3/3] Analysis of sigma restricted to relevant patches ...")
    # Load patch-class assignments from existing data
    # R <= 2 classes: from Phase 3 we know they are [0, 1, 2]
    # R <= 5.09 classes: from Phase 3B'' Stage 1 we know they are [0, 1, 2, ..., 13]
    r2_classes = [0, 1, 2]
    r5_classes = list(range(14))

    P(f"\n  R <= 2.00 (3 classes): {r2_classes}")
    P(f"  R <= 5.09 (14 classes): {r5_classes}")

    # For each R<=2 class, where does M_1 send it?
    P(f"\n  M_1 action on R <= 2 classes:")
    r2_to_image = {}
    for c in r2_classes:
        img = sigma.get(c, None)
        if img is None:
            r2_to_image[c] = "unmapped (outside 255-class table)"
            P(f"    c={c} (x2={table[c]['x2']:.4f}, y2={table[c]['y2']:.4f}) -> OUTSIDE 255-class table")
        else:
            img_x2 = table[img]["x2"]; img_y2 = table[img]["y2"]
            img_deg = table[img]["degree"]; img_nsites = table[img]["n_sites"]
            in_r5 = "YES (in R<=5.09)" if img in r5_classes else "NO"
            r2_to_image[c] = dict(sigma_c=img, in_r5=img in r5_classes, invariants=(img_x2, img_y2, table[img]['omega']))
            P(f"    c={c} (x2={table[c]['x2']:.4f}, y2={table[c]['y2']:.4f}, deg={table[c]['degree']}) -> sigma(c)={img} (x2={img_x2:.4f}, y2={img_y2:.4f}, deg={img_deg}, n_sites={img_nsites}); in R<=5.09? {in_r5}")

    # For each R<=5.09 class, which R<=2 class maps to it (if any)?
    P(f"\n  Preimages of R <= 5.09 classes under sigma (if in R <= 2):")
    r5_preimages = {}
    for c in r5_classes:
        # Find pre-images among all 255 classes
        preimgs = [ci for ci, sc in sigma.items() if sc == c]
        preimgs_in_r2 = [pi for pi in preimgs if pi in r2_classes]
        r5_preimages[c] = dict(all_preimages=preimgs, preimages_in_r2=preimgs_in_r2)
        if preimgs_in_r2:
            P(f"    c={c} (x2={table[c]['x2']:.4f}, deg={table[c]['degree']}) <- sigma preimage in R<=2: {preimgs_in_r2}")

    # Summary: which R <= 5.09 classes are M_1-images of R <= 2 classes?
    P(f"\n  Summary — R<=2 classes with M_1-image in R<=5.09:")
    overlap = [c for c in r2_classes if isinstance(r2_to_image.get(c, ""), dict) and r2_to_image[c].get("in_r5")]
    P(f"    {overlap}")

    # Fixed points of sigma (M_1-invariant classes)
    fixed_points = [c for c in sigma if sigma[c] == c]
    P(f"\n  Fixed points of sigma (M_1-invariant classes): {len(fixed_points)}")
    if fixed_points:
        P(f"    First few: {fixed_points[:10]}")
        for c in fixed_points[:5]:
            P(f"    c={c}: x2={table[c]['x2']:.4f}, y2={table[c]['y2']:.4f}, omega={table[c]['omega']:.4f}, deg={table[c]['degree']}")

    # Class-tracked kappa scaling: use sigma to match R<=2 kappa with sigma(c) kappa at R<=5.09
    P(f"\n  Class-tracked kappa scaling (sigma composes R<=2 with R<=5.09):")
    # Read R<=2 kappas from Phase 3B evidence
    phase3 = json.load(open(os.path.join(EV, "PF_E8X_SPECTRAL_TRIPLE_PHASE3_2026_12_16.json")))
    r2_kappas = {int(k.split("_")[1]): v for k, v in phase3["p3b"]["class_kappas"].items()}
    # Read R<=5.09 kappas from Phase 3B'' Stage 1 evidence
    phase3bpp = json.load(open(os.path.join(EV, "PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_2026_12_17.json")))
    r5_kappas = {int(c): v for c, v in phase3bpp["kappa_diag"].items()}
    P(f"    R<=2 kappas: {r2_kappas}")
    scaling_ratios = {}
    for c_r2, k_r2 in r2_kappas.items():
        img = sigma.get(c_r2)
        if img is None:
            P(f"    c={c_r2} (R<=2): sigma(c) unmapped, no scaling comparison")
            continue
        k_r5 = r5_kappas.get(img)
        if k_r5 is None:
            P(f"    c={c_r2} (R<=2) -> sigma(c)={img}, but img not in R<=5.09 kappas")
            continue
        ratio = k_r5 / k_r2
        scaling_ratios[c_r2] = dict(sigma_image=img, kappa_R2=k_r2, kappa_R5=k_r5, ratio=ratio)
        P(f"    c={c_r2} -> sigma(c)={img}: kappa(R<=2) = {k_r2:+.4f}, kappa(R<=5.09, sigma(c)) = {k_r5:+.4f}, ratio = {ratio:.3f}")

    # Cycles of sigma
    P(f"\n  Cycle structure of sigma (on the {len(sigma)} mapped classes):")
    visited = set()
    cycles = []
    for c in sigma:
        if c in visited: continue
        # Trace cycle starting at c
        cycle = [c]
        visited.add(c)
        nxt = sigma[c]
        while nxt not in visited and nxt in sigma:
            cycle.append(nxt)
            visited.add(nxt)
            nxt = sigma[nxt]
        cycles.append(cycle)
    cycle_lens = [len(c) for c in cycles]
    from collections import Counter
    cycle_counts = Counter(cycle_lens)
    P(f"    Total cycles: {len(cycles)}")
    P(f"    Cycle length distribution: {dict(sorted(cycle_counts.items()))}")

    # Write evidence
    out = dict(
        schema="E8-X-M1-CLASS-PERMUTATION/1",
        description="M_1-induced class permutation on 255 INVARIANTS classes via (|x_||^2, |x_perp|^2) -> ((phi+1)|x_||^2, (2-phi)|x_perp|^2); omega matched in degenerate cases.",
        n_classes=nC,
        sigma={str(c): sc for c, sc in sigma.items()},  # JSON keys must be strings
        n_sigma_defined=len(sigma),
        n_unmapped=len(unmapped),
        n_fixed_points=len(fixed_points),
        fixed_points=[int(c) for c in fixed_points],
        unmapped=[int(c) for c in unmapped],
        cycle_structure=dict(cycle_counts),
        r2_classes=r2_classes,
        r5_classes=r5_classes,
        r2_to_image={str(c): v for c, v in r2_to_image.items()},
        r5_preimages={str(c): v for c, v in r5_preimages.items()},
        r2_classes_with_image_in_r5=overlap,
        scaling_ratios_R2_to_R5_via_sigma=scaling_ratios,
        seconds=round(time.time() - t0, 2),
    )

    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = os.path.join(EV, f"PF_E8X_M1_CLASS_PERMUTATION_{date}.json")
    lp = os.path.join(EV, f"PF_E8X_M1_CLASS_PERMUTATION_{date}.log")
    with open(jp, "w") as f: json.dump(out, f, indent=1, default=str)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    P(f"\n  wrote {jp}")
    P(f"  wrote {lp}")
    P(f"\n  Total time: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
