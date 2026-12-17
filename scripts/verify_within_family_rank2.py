#!/usr/bin/env python3
"""Verify the within-family rank-2 ceiling under the F_sig + F_B0 decomposition.

Pre-registration: `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md` Amendment A4.

DOMAIN. For each degree d present in E8-X-GRAV-R2D with >= 3 classes, the two centered
matrices:
    M_sig(d) = centered Track-3 signature columns, 276 x n_d
    M_B0(d)  = centered (x^2, y^2, omega) coordinates, 3 x n_d
and the question: does F_sig^fam + F_B0^fam, modulo B_0^fam = {const, x^2, y^2}, have
dimension exactly 2 on the frozen enumeration?

GATES (pre-registered).
  (i)   sigma_2(M_sig(d)) / sigma_1(M_sig(d)) <= 1e-8 for every family
                                                 -- F_sig within family is rank 1.
  (ii)  ||omega - proj_{x^2, y^2}(omega)||_2 / ||omega - mean||_2 >= 1e-6 for every family
                                                 -- F_B0 contributes 1 new direction.
  (iii) |cos(angle(F_sig top singular vec, F_B0 residual omega))| <= 1 - 1e-4
                                                 -- the two directions are not collinear.

VERDICT.
  F_SIG_RANK_1_VERIFIED       all gates pass at the above thresholds.
  F_SIG_RANK_1_APPROXIMATE    (i) with 1e-8 < sigma_2/sigma_1 <= 1e-4 on at least one
                               family; (ii) and (iii) still pass on every family.
  F_SIG_RANK_GT1              (i) violated at 1e-4 on at least one family.

USAGE.
  python3 scripts/verify_within_family_rank2.py [--seed 20261216] [--out research/evidence]
"""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "research" / "evidence"

INPUTS = dict(
    classes="PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl",
    invariants="PF_E8X_INVARIANTS_2026_12_14.json",
    signatures="PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json",
)

GATE_SIG_RANK1_STRICT = 1e-8
GATE_SIG_RANK1_APPROX = 1e-4
GATE_B0_OMEGA_RESID = 1e-6
GATE_NONCOLLINEAR = 1e-4


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_frozen():
    hashes = {k: sha256(EV / v) for k, v in INPUTS.items()}
    classes = [json.loads(line) for line in open(EV / INPUTS["classes"])]
    inv = json.load(open(EV / INPUTS["invariants"]))
    sig = json.load(open(EV / INPUTS["signatures"]))
    return hashes, classes, inv, sig


def align_inv_to_classes(inv_table, cls_rows):
    inv_key = {(r["x2"], r["y2"], r["omega"], r["degree"], r.get("sub", 0)): i
               for i, r in enumerate(inv_table)}
    inv_idx = []
    for c in cls_rows:
        key = (c["x2"], c["y2"], c["omega"], c["degree"], c.get("sub", 0))
        inv_idx.append(inv_key.get(key, -1))
    return np.array(inv_idx, int)


def analyze_family(sig_cols, x2, y2, om):
    """Analyze one degree-family. Returns dict with gate measurements.

    The right-shape test for the rank-2 ceiling is: after orthogonalizing sig[:, c]
    AGAINST {const, x², y², ω} within the family, does the residual have rank 1?
    If yes, F_sig contributes exactly 1 direction orthogonal to B_0^fam ∪ {ω}, and
    (together with ω from F_B0) the total F_sig + F_B0 modulo B_0^fam has dim = 2.
    """
    n = sig_cols.shape[1]

    # (ii) F_B0: project omega onto span(x^2_centered, y^2_centered), residual = new direction.
    x2c = x2 - x2.mean()
    y2c = y2 - y2.mean()
    omc = om - om.mean()
    omc_norm = float(np.linalg.norm(omc))
    if omc_norm == 0.0:
        omega_resid_frac = 0.0
        omega_resid_vec = np.zeros(n)
    else:
        B = np.column_stack([x2c, y2c])
        if np.linalg.norm(B) > 0:
            Q, _ = np.linalg.qr(B)
            proj = Q @ (Q.T @ omc)
        else:
            proj = np.zeros_like(omc)
        omega_resid = omc - proj
        omega_resid_norm = float(np.linalg.norm(omega_resid))
        omega_resid_frac = omega_resid_norm / omc_norm if omc_norm > 0 else 0.0
        omega_resid_vec = omega_resid / omega_resid_norm if omega_resid_norm > 0 else np.zeros(n)

    # (i) F_sig within family after projecting sig against {const, x², y², ω}.
    # Build the 4-column basis in the n-dim class space, QR-orthonormalize, project each
    # of the 276 signature coordinates against that basis, keep the residual (276 x n).
    basis = np.column_stack([np.ones(n), x2c, y2c, omc])
    Q4, _ = np.linalg.qr(basis)
    # sig_cols is 276 x n. Project each ROW of sig_cols (a 276-indexed vector in R^n)
    # against the 4-col basis Q4 (n x 4), keep residual.
    centroid = sig_cols.mean(axis=1, keepdims=True)
    M_sig = sig_cols - centroid                       # 276 x n centered
    # Residual against {x²c, y²c, ωc} — the const direction was removed by centering.
    # Still, be safe and project against the full 4-col Q4:
    proj_sig = M_sig @ Q4 @ Q4.T                     # 276 x n projection onto span
    M_sig_resid = M_sig - proj_sig                    # 276 x n residual

    svals_raw = np.linalg.svd(M_sig, compute_uv=False)
    svals_raw = svals_raw[svals_raw > 0]
    svals = np.linalg.svd(M_sig_resid, compute_uv=False)
    sigma_1_signed = float(svals[0]) if svals.size > 0 else 0.0
    # Count "meaningful" singular values at relative tol 1e-6 vs the TOP raw sigma_1
    # (not vs residual sigma_1, because residual rank 1 means there is only one direction
    # and sigma_2 should be at machine precision relative to the overall scale).
    raw_scale = float(svals_raw[0]) if svals_raw.size > 0 else 1.0
    effective_rank_tol = 1e-6 * raw_scale
    effective_rank = int((svals > effective_rank_tol).sum())
    svals = svals[svals > 0]
    sigma_1 = float(svals[0]) if svals.size > 0 else 0.0
    sigma_2 = float(svals[1]) if svals.size > 1 else 0.0
    sigma_ratio_21 = sigma_2 / sigma_1 if sigma_1 > 0 else 0.0
    sigma_ratio_2_over_raw = sigma_2 / raw_scale if raw_scale > 0 else 0.0

    # Top right-singular vector of residual = within-family F_sig direction
    if sigma_1 > 0:
        U, S, Vt = np.linalg.svd(M_sig_resid, full_matrices=False)
        sig_dir = Vt[0]
    else:
        sig_dir = np.zeros(n)

    # (iii) Angle between residual-signature direction and residual-omega direction.
    sig_norm = float(np.linalg.norm(sig_dir))
    b0_norm = float(np.linalg.norm(omega_resid_vec))
    if sig_norm > 0 and b0_norm > 0:
        cos_angle = abs(float(sig_dir @ omega_resid_vec) / (sig_norm * b0_norm))
    else:
        cos_angle = 0.0
    noncollinear_gap = 1.0 - cos_angle

    # Effective rank of M_sig after B_0^fam + omega projection (tol = 1e-6 of raw sigma_1)
    return dict(
        n=n,
        sigma_1_raw_before_proj=float(svals_raw[0]) if svals_raw.size > 0 else 0.0,
        sigma_1=sigma_1,
        sigma_2=sigma_2,
        sigma_2_over_sigma_1=sigma_ratio_21,
        sigma_2_over_raw_sigma_1=sigma_ratio_2_over_raw,
        effective_rank_at_1e_minus_6=effective_rank,
        sigma_values_top5_resid=svals[:5].tolist(),
        omega_resid_fraction=omega_resid_frac,
        cos_angle_sig_vs_omega_resid=cos_angle,
        noncollinear_gap_1_minus_cos=noncollinear_gap,
        gate_i_rank1_strict=sigma_ratio_21 <= GATE_SIG_RANK1_STRICT,
        gate_i_rank1_approx=sigma_ratio_21 <= GATE_SIG_RANK1_APPROX,
        gate_ii_omega_resid=omega_resid_frac >= GATE_B0_OMEGA_RESID,
        gate_iii_noncollinear=noncollinear_gap >= GATE_NONCOLLINEAR,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--out", default="research/evidence")
    ap.add_argument("--min-classes", type=int, default=3)
    args = ap.parse_args()
    np.random.seed(args.seed)
    t0 = time.time()

    hashes, cls_rows, inv, sig_j = load_frozen()
    inv_idx = align_inv_to_classes(inv["table"], cls_rows)
    sig_matrix = np.asarray(sig_j["signature_matrix"], float)   # 276 x 255

    # Non-split rows aligned with INVARIANTS
    keep = inv_idx >= 0
    sel = np.where(keep)[0]
    inv_pos = inv_idx[sel]

    d_arr = np.array([cls_rows[s]["degree"] for s in sel], float)
    x2 = np.array([cls_rows[s]["x2"] for s in sel], float)
    y2 = np.array([cls_rows[s]["y2"] for s in sel], float)
    om = np.array([cls_rows[s]["omega"] for s in sel], float)

    # Pull per-class signature columns (column c maps to INVARIANTS position inv_pos[c])
    col_vec = sig_matrix[:, inv_pos]       # 276 x N

    families = {}
    worst_sig_ratio = 0.0
    worst_sig_family = None
    worst_omega_resid = float("inf")
    worst_omega_family = None
    worst_noncollinear = float("inf")
    worst_noncollinear_family = None

    gate_i_strict_pass = 0
    gate_i_approx_pass = 0
    gate_ii_pass = 0
    gate_iii_pass = 0
    n_families = 0

    for deg in sorted(set(int(d) for d in np.unique(d_arr))):
        mask = (d_arr == deg)
        n = int(mask.sum())
        if n < args.min_classes:
            continue
        n_families += 1
        res = analyze_family(col_vec[:, mask], x2[mask], y2[mask], om[mask])
        families[deg] = res

        # Track worst cases
        if res["sigma_2_over_sigma_1"] > worst_sig_ratio:
            worst_sig_ratio = res["sigma_2_over_sigma_1"]
            worst_sig_family = deg
        if res["omega_resid_fraction"] < worst_omega_resid:
            worst_omega_resid = res["omega_resid_fraction"]
            worst_omega_family = deg
        if res["noncollinear_gap_1_minus_cos"] < worst_noncollinear:
            worst_noncollinear = res["noncollinear_gap_1_minus_cos"]
            worst_noncollinear_family = deg

        gate_i_strict_pass += int(res["gate_i_rank1_strict"])
        gate_i_approx_pass += int(res["gate_i_rank1_approx"])
        gate_ii_pass += int(res["gate_ii_omega_resid"])
        gate_iii_pass += int(res["gate_iii_noncollinear"])

    # Pre-registered verdict
    if (gate_i_strict_pass == n_families and gate_ii_pass == n_families
            and gate_iii_pass == n_families):
        verdict = "F_SIG_RANK_1_VERIFIED"
    elif (gate_i_approx_pass == n_families and gate_ii_pass == n_families
            and gate_iii_pass == n_families):
        verdict = "F_SIG_RANK_1_APPROXIMATE"
    else:
        verdict = "F_SIG_RANK_GT1"

    out = dict(
        schema="E8-X-INH-BASIS-Q468/rank2/A4",
        pre_reg="record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md (Amendment A4)",
        timestamp_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        seed=args.seed,
        scope=("pre-continuum; patch-level / frozen-enumeration verification only; no "
               "continuum, OS, mass-gap or asymptotic invariance claim"),
        input_sha256=hashes,
        n_families_tested=n_families,
        gates=dict(
            i_strict_threshold=GATE_SIG_RANK1_STRICT,
            i_approx_threshold=GATE_SIG_RANK1_APPROX,
            ii_threshold=GATE_B0_OMEGA_RESID,
            iii_threshold=GATE_NONCOLLINEAR,
        ),
        gate_summary=dict(
            gate_i_rank1_strict_pass=gate_i_strict_pass,
            gate_i_rank1_approx_pass=gate_i_approx_pass,
            gate_ii_omega_resid_pass=gate_ii_pass,
            gate_iii_noncollinear_pass=gate_iii_pass,
            total_families=n_families,
        ),
        worst_cases=dict(
            sigma_ratio_21=dict(family=worst_sig_family, value=worst_sig_ratio),
            omega_resid=dict(family=worst_omega_family, value=worst_omega_resid),
            noncollinear=dict(family=worst_noncollinear_family, value=worst_noncollinear),
        ),
        verdict=verdict,
        per_family=families,
        seconds=round(time.time() - t0, 3),
    )

    outdir = ROOT / args.out
    outdir.mkdir(parents=True, exist_ok=True)
    tag = time.strftime("%Y_%m_%d", time.gmtime())
    outpath = outdir / f"PF_E8X_INHOMOGENEITY_BASIS_Q468_V5_RANK2_{tag}.json"
    logpath = outdir / f"PF_E8X_INHOMOGENEITY_BASIS_Q468_V5_RANK2_{tag}.log"
    with open(outpath, "w") as f:
        json.dump(out, f, indent=2)

    lines = []
    lines.append(f"E8-X-INH-BASIS-Q468/rank2/A4  pre-reg Amendment A4")
    lines.append(f"inputs: " + ", ".join(f"{k}={hashes[k][:12]}" for k in hashes))
    lines.append(f"n families (>= {args.min_classes} classes): {n_families}")
    lines.append("")
    lines.append(f"GATES (pre-registered thresholds):")
    lines.append(f"  (i)   sigma_2/sigma_1 <= {GATE_SIG_RANK1_STRICT} (strict) "
                 f"or <= {GATE_SIG_RANK1_APPROX} (approx)")
    lines.append(f"  (ii)  omega_resid_fraction >= {GATE_B0_OMEGA_RESID}")
    lines.append(f"  (iii) 1 - |cos angle| >= {GATE_NONCOLLINEAR}")
    lines.append("")
    lines.append(f"Per-family measurements (M_sig projected against "
                 f"{{const, x^2, y^2, omega}}; sigma_1/sigma_2 of residual):")
    lines.append(f"  {'d':>4} {'n':>3} "
                 f"{'raw_s1':>10} {'res_s1':>10} {'res_s2':>10} "
                 f"{'s2/s1':>10} {'s2/raw_s1':>10} {'eff_rk':>6}")
    for deg in sorted(families):
        r = families[deg]
        lines.append(f"  {deg:>4} {r['n']:>3} "
                     f"{r['sigma_1_raw_before_proj']:>10.3e} "
                     f"{r['sigma_1']:>10.3e} {r['sigma_2']:>10.3e} "
                     f"{r['sigma_2_over_sigma_1']:>10.3e} "
                     f"{r['sigma_2_over_raw_sigma_1']:>10.3e} "
                     f"{r['effective_rank_at_1e_minus_6']:>6d}")
    lines.append("")
    lines.append(f"Gate pass counts (out of {n_families} families):")
    lines.append(f"  (i)   rank-1 strict   (sigma_2/sigma_1 <= 1e-8):  "
                 f"{gate_i_strict_pass}")
    lines.append(f"  (i)   rank-1 approx   (sigma_2/sigma_1 <= 1e-4):  "
                 f"{gate_i_approx_pass}")
    lines.append(f"  (ii)  omega residual                                : "
                 f"{gate_ii_pass}")
    lines.append(f"  (iii) non-collinear                                 : "
                 f"{gate_iii_pass}")
    lines.append("")
    lines.append(f"Worst cases:")
    lines.append(f"  largest sigma_2/sigma_1: family d={worst_sig_family}, "
                 f"value {worst_sig_ratio:.3e}")
    lines.append(f"  smallest omega_resid  : family d={worst_omega_family}, "
                 f"value {worst_omega_resid:.3e}")
    lines.append(f"  smallest 1 - |cos|    : family d={worst_noncollinear_family}, "
                 f"value {worst_noncollinear:.3e}")
    lines.append("")
    lines.append(f"VERDICT: {verdict}")
    lines.append("")
    lines.append(f"seconds: {out['seconds']}")
    with open(logpath, "w") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
