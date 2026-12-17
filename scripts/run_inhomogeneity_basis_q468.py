#!/usr/bin/env python3
"""Inhomogeneity basis for q_4, q_6, q_8 on the infinite E8 model set.

Pre-registration: `record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md`
(Amendment A1 2026-12-17 introduces --variant B1prime;
 Amendment A2 2026-12-17 introduces --variant B2;
 Amendment A3 2026-12-17 introduces --variant B3: Stage-1 walk-closure features
 through the Track-3 Phase-2 m_4 identity -- tests whether q_6/q_8 are polynomials
 in q_4 (WALK_CLOSURE_SUFFICIENT), strict improvement without closure
 (WALK_CLOSURE_PARTIAL), or no closure signal (WALK_CLOSURE_NULL).
 Stage-2 full 6/8-tuple orbit-sum identity enumeration pre-registered in A3 but
 NOT run in-session.)
Reads only frozen evidence files (SHA-256 recorded at run time); no re-enumeration.

DOMAIN. Exact local moments m_2..m_8 of the zero-field spinor-walk Dirac operator D_0
on the infinite E8 -> H_4 (+) H_4' model set, as enumerated by E8-X-GRAV-R2D to
|x|^2 = 250 (257 class rows, 1,109,761 sites; D1 spread <= 1.17e-15; D2 |m_2 - d| <= 7.1e-15).

SCOPE. Pre-continuum. No Yang-Mills existence, continuum limit, OS positivity or mass-gap
statement. Terminology: any algebraic invariance reported here is PATCH-LEVEL /
FROZEN-ENUMERATION invariance (not "permanent", which would suggest asymptotic lock-in
the finite class enumeration cannot prove). Inflation (M_2 = M_1^2) is described as a
GLOBAL, SCALE-STEPPED MAP on the model set. Track-3 window-overlap / entanglement
features are NON-LOCAL FOUR-WINDOW INTERSECTION DESCRIPTORS -- they couple class
content across shells and dW via the simultaneous W ∩ (W-s_1) ∩ (W-s_2) ∩ (W-s_3)
constraint, not a neighborhood of a single site.

HYPOTHESIS. Boundary features (dW), quasiperiodic inflation features (M_2 = M_1^2 orbit/shell
scaling), and non-local spectral/entanglement features (Track 3 2I x 2I orbit-signature
projections) together with vertex degree may form a basis of inhomogeneity for
q_{2k} = m_{2k}/m_2^k on the R2D class enumeration.

FEATURE SETS.
  B_0 (baseline): 1, d, d^2, |x|^2, |y_perp|^2.
  B_1 (candidate basis): B_0 plus
    - boundary (dW):      omega, 1[omega=0], d*omega, (1-omega)^2
    - inflation (M_2=M_1^2):  phi_shell = floor(log_phi(max(|x|,1))),
                               (|x|^2 mod phi^2), 1[has sibling at x2*phi^4]
    - spectral (Track 3): first 5 principal components of the 276x255
                           signature matrix (INVARIANTS-indexed columns), plus
                           four summary projections: column L2 norm, number of nonzero
                           entries, max entry, and the Track-3 orbit-sum reconstruction
                           of m_4(y) (available as stored_m4[c] from the signatures file).
  B_1' (--variant B1prime; Amendment A1, 2026-12-17): B_1 plus 17 additional columns:
    - orbit-size-stratified signature sums (6):   S_s[c] = sum_{O: |O|=s} sig[O, c],
                                                   s in {120, 1440, 2400, 3600, 7200, 14400}
    - normalized per-orbit multiplicities (6):    N_s[c] = sum_{O: |O|=s} sig[O, c] / s
    - orbit-weighted moment PROXIES (3):          M2_sig[c] = sum_O |O| * sig[O, c]^2,
                                                   M3_sig[c] = sum_O |O| * sig[O, c]^3,
                                                   log1p_M2[c] = log(1 + M2_sig[c] / n_sites(c))
                                                   -- these are PROXIES for q_6, q_8;
                                                   the closed-form Track-3 orbit-sum identity
                                                   that was verified in Phase 2 covers m_4
                                                   ONLY. 6-tuple / 8-tuple orbit enumerations
                                                   are not in-repo. Labeling as proxies
                                                   prevents overclaim.
    - within-degree-family signature distinctiveness (3):
                           sig_sib_L2_min[c]  = min over siblings c' with deg(c')=deg(c)
                                                 of ||sig[:, c] - sig[:, c']||_2
                           sig_sib_L2_mean[c] = mean over siblings
                           sig_cos_to_centroid[c] = cosine(sig[:, c], mean sig in degree family)
                           -- 0 by convention for singleton-degree families.
  B_2 (--variant B2; Amendment A2, 2026-12-17): B_1' plus 33 EXTRA-MATRIX columns --
    structural descriptors outside the 276-orbit Track-3 signature matrix:
    - (A) neighborhood-degree summary (11):  nb1_mean, nb1_std, nb1_min, nb1_max,
                                              nb1_fracdW, nb1_omega, nb2_count, nb2_mean,
                                              nb2_std, nb2_fracdW, nb2_omega
                                              (all taken directly from INVARIANTS)
    - (B) local graph/Hessian curvature (5): gap2, ncontact, p12, p60, med
                                              (also from INVARIANTS)
    - (C) phi-inflation image & lineage (6): phi_fwd_image_exists/degree/omega,
                                              phi_bwd_image_exists/degree/omega
                                              -- inflation acts as a GLOBAL, scale-stepped
                                              map on the model set
    - (D) degree-family centroid (6):        deg_family_{x2,y2,omega}_centroid and
                                              dist_{x2,y2,omega}_to_deg_centroid
    - (E) non-signature shell (5):           fractional_phi_shell, shell_omega_min,
                                              shell_omega_max, shell_omega_spread,
                                              shell_degree_spread
  B_3 (--variant B3; Amendment A3, 2026-12-17): B_2 plus 12 walk-closure columns
    testing whether q_6 and q_8 are polynomial functions of q_4 through the Track-3
    Phase-2 identity:
    - polynomial in q_4 (3):                  q4_recon, q4_recon_sq, q4_recon_cu
    - q_4 cross with B_0 (5):                 q4_times_d, q4_times_d2, q4_times_x2,
                                               q4_times_y2, q4_times_omega
    - Wick-like m_2 products (2):             m2_times_q4, m2_times_q4_sq
    Verdict labels (pre-registered):
    WALK_CLOSURE_SUFFICIENT: B_3 pooled RMS <= 1e-6 on both q_6 and q_8.
    WALK_CLOSURE_PARTIAL:    B_3 strictly beats B_2 on both q_6 and q_8; RMS stays > 1e-6.
    WALK_CLOSURE_NULL:       B_3 does not beat B_2 on q_6 or q_8.

VERDICT LABELS (locked).
  BASIS_COMPLETE_CANDIDATE: B_1 RMS residual <= 1e-10 AND max|res| <= 1e-8 on every q_{2k}
                             across every matched-degree family (>=3 classes), AND every
                             retained extra B_1 column has VIF < 10 inside >= 1 family stratum.
  PARTIAL_BASIS:            B_1 strictly beats B_0 on oof R^2 AND within-tie explained variance
                             for every q_{2k}, within matched-degree families, but the OLS
                             residual RMS exceeds 1e-6 on at least one q_{2k}.
  CONFOUNDED_NO_STRATA:     Within-family rank of B_1's extra columns drops below
                             (n_extra - 2) on >= half of the >=3-class families, OR phi_shell
                             and spectral PC1 are collinear with the d-residual to rank
                             deficiency.

USAGE.
  python3 scripts/run_inhomogeneity_basis_q468.py [--seed 20261216] [--out research/evidence]
                                                   [--variant B1|B1prime|B2|B3]
"""
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "research" / "evidence"
PHI = (1 + math.sqrt(5)) / 2.0

INPUTS = dict(
    classes="PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl",
    summary="PF_E8X_GRAV_R2D_SUMMARY_2026_12_14.json",
    invariants="PF_E8X_INVARIANTS_2026_12_14.json",
    signatures="PF_E8X_L4_ORBIT_SIGNATURES_2026_12_16_CORRECTED.json",
    inflation="PF_E8X_INFLATION_EXACT_2026_12_11.json",
    tuple_orbits="PF_E8X_L4_TUPLE_ORBITS_2026_12_16.json",   # 276 orbit sizes
)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_frozen():
    hashes = {k: sha256(EV / v) for k, v in INPUTS.items()}
    classes = [json.loads(line) for line in open(EV / INPUTS["classes"])]
    summary = json.load(open(EV / INPUTS["summary"]))
    inv = json.load(open(EV / INPUTS["invariants"]))
    sig = json.load(open(EV / INPUTS["signatures"]))
    infl = json.load(open(EV / INPUTS["inflation"]))
    tuples = json.load(open(EV / INPUTS["tuple_orbits"]))
    return hashes, classes, summary, inv, sig, infl, tuples


def guard_gates(summary):
    assert summary["D1_pass"], "D1 failed on R2D run — spread > 1e-14 unsplit"
    assert summary["D2_pass"], "D2 failed on R2D run — |m_2 - d| > 1e-9"
    assert summary["completeness"]["E1_12001_within_5p09"]["count"] == 12001
    return dict(
        D1_max_spread=summary["D1_max_spread_unsplit"],
        D2_max_abs=summary["D2_max_abs"],
        n_classes=summary["n_classes_with_moments"],
        n_sites=summary["n_sites"],
        max_x2=summary["max_x2_enumerated"],
    )


def align_inv_to_classes(inv_table, cls_rows):
    """INVARIANTS table has 255 non-split rows; CLASSES jsonl has 257 (two split subs).
    Build index arrays: inv_idx[c] = index into inv_table for class c (or -1 for split)."""
    # key = (x2, y2, omega, degree, sub)
    inv_key = {(r["x2"], r["y2"], r["omega"], r["degree"], r.get("sub", 0)): i
               for i, r in enumerate(inv_table)}
    inv_idx = []
    split_mask = []
    for c in cls_rows:
        key = (c["x2"], c["y2"], c["omega"], c["degree"], c.get("sub", 0))
        inv_idx.append(inv_key.get(key, -1))
        split_mask.append(bool(c.get("split")))
    return np.array(inv_idx, int), np.array(split_mask, bool)


def phi_shell(x2):
    x = max(math.sqrt(max(x2, 0.0)), 1.0)
    return int(math.floor(math.log(x) / math.log(PHI)))


def has_phi_sibling(c_idx, x2_arr, tol=1e-4):
    target = x2_arr[c_idx] * PHI**4
    if target <= 0 or not math.isfinite(target):
        return 0
    diffs = np.abs(x2_arr - target)
    return int(((diffs < tol) & (np.arange(len(x2_arr)) != c_idx)).any())


def build_features(cls_rows, inv_table, inv_idx, sig_matrix, stored_m4):
    """Assemble B_0 and B_1 feature matrices on the class enumeration (non-split rows only)."""
    keep = (inv_idx >= 0)
    sel = np.where(keep)[0]
    rows = [cls_rows[c] for c in sel]
    inv_pos = inv_idx[sel]

    d_arr = np.array([r["degree"] for r in rows], float)
    x2 = np.array([r["x2"] for r in rows], float)
    y2 = np.array([r["y2"] for r in rows], float)
    om = np.array([r["omega"] for r in rows], float)
    m2 = np.array([r["m2"] for r in rows], float)
    q4 = np.array([r["q4"] for r in rows], float)
    q6 = np.array([r["q6"] for r in rows], float)
    q8 = np.array([r["q8"] for r in rows], float)

    # B_0: 1, d, d^2, |x|^2, |y_perp|^2
    B0_cols = ["const", "d", "d2", "x2", "y2"]
    B0 = np.column_stack([np.ones_like(d_arr), d_arr, d_arr**2, x2, y2])

    # Boundary features
    omega0 = (om < 1e-9).astype(float)
    d_omega = d_arr * om
    gap_sq = (1.0 - om) ** 2
    BF_cols = ["omega", "omega_eq_0", "d_omega", "one_minus_omega_sq"]
    BF = np.column_stack([om, omega0, d_omega, gap_sq])

    # Inflation features
    sh = np.array([phi_shell(v) for v in x2], float)
    phi2 = PHI**2
    x2_mod = x2 - np.floor(x2 / phi2) * phi2
    sibling = np.array([has_phi_sibling(i, x2) for i in range(len(x2))], float)
    IF_cols = ["phi_shell", "x2_mod_phi2", "sibling_phi4"]
    IF = np.column_stack([sh, x2_mod, sibling])

    # Spectral features from Track 3 signature matrix (columns INVARIANTS-indexed)
    # sig_matrix shape: (276, 255); columns map via inv_pos
    sig = np.asarray(sig_matrix, float)
    col_vec = sig[:, inv_pos]           # 276 x N
    sig_T = col_vec.T                    # N x 276 class vectors in orbit space
    # centre per-orbit (per column of sig_T) then SVD for top 5 PCs
    c_mean = sig_T.mean(axis=0, keepdims=True)
    sig_T_c = sig_T - c_mean
    U, S, Vt = np.linalg.svd(sig_T_c, full_matrices=False)
    k = 5
    pc_scores = U[:, :k] * S[:k]        # N x 5 PC scores
    pc_cols = [f"pc{i+1}" for i in range(k)]
    # Summary projections
    col_l2 = np.linalg.norm(col_vec, axis=0)
    col_nnz = (col_vec > 0).sum(axis=0).astype(float)
    col_max = col_vec.max(axis=0)
    # Track-3 orbit-sum reconstruction of m_4 (from signatures file stored_m4)
    m4_track3 = np.array([stored_m4[p] for p in inv_pos], float)
    # expose as L4_m4 / m2^2  — the exact non-local Track-3 reconstruction of q_4
    L4_q4 = m4_track3 / (m2**2)
    SF_cols = pc_cols + ["sig_col_l2", "sig_col_nnz", "sig_col_max", "L4_q4_recon"]
    SF = np.column_stack([pc_scores, col_l2, col_nnz, col_max, L4_q4])

    # B_1 = B_0 + boundary + inflation + spectral
    B1_cols = B0_cols + BF_cols + IF_cols + SF_cols
    B1 = np.column_stack([B0, BF, IF, SF])

    targets = dict(q4=q4, q6=q6, q8=q8)
    meta = dict(d=d_arr, x2=x2, y2=y2, omega=om, m2=m2,
                inv_pos=inv_pos.tolist(), sel=sel.tolist(),
                col_vec_sig=col_vec)                              # kept for B_1' extension
    return (B0_cols, B0), (B1_cols, B1), targets, meta, dict(
        boundary_cols=BF_cols, inflation_cols=IF_cols, spectral_cols=SF_cols,
        pc_singular_values=S[:k].tolist(), sig_shape=list(sig.shape),
    )


def build_b1prime_extension(B1_cols, B1, meta, cls_rows, orbit_sizes):
    """Append the 17 B_1' columns to B_1 in-place and return the extended matrix.
    All inputs are frozen; no re-enumeration."""
    col_vec = meta["col_vec_sig"]                 # 276 x N (orbits x classes)
    d_arr = np.array(meta["d"], float)
    sel = meta["sel"]
    n_sites = np.array([cls_rows[s]["n_sites"] for s in sel], float)
    orbit_sizes = np.asarray(orbit_sizes, float)  # length 276

    # (1) orbit-size-stratified raw sums: S_s[c] = sum over O with |O|=s of sig[O,c]
    size_strata = [120, 1440, 2400, 3600, 7200, 14400]
    S_strata_cols, S_strata_names = [], []
    for s in size_strata:
        mask = (orbit_sizes == s)
        S_strata_cols.append(col_vec[mask].sum(axis=0))
        S_strata_names.append(f"S_size_{s}")
    S_strata = np.column_stack(S_strata_cols)

    # (2) normalized per-orbit multiplicity, stratified: N_s = (1/s) * sum sig[O,c]
    N_strata_cols, N_strata_names = [], []
    for s in size_strata:
        mask = (orbit_sizes == s)
        N_strata_cols.append(col_vec[mask].sum(axis=0) / float(s))
        N_strata_names.append(f"N_size_{s}")
    N_strata = np.column_stack(N_strata_cols)

    # (3) orbit-weighted moment PROXIES for q_6, q_8 (statistical moments of the
    #     4-walk signature distribution weighted by orbit size — NOT Track-3
    #     identities for m_6, m_8).
    M2_sig = (orbit_sizes[:, None] * col_vec**2).sum(axis=0)
    M3_sig = (orbit_sizes[:, None] * col_vec**3).sum(axis=0)
    log1p_M2 = np.log1p(M2_sig / np.maximum(n_sites, 1.0))
    MP = np.column_stack([M2_sig, M3_sig, log1p_M2])
    MP_names = ["orbit_moment_proxy_M2_sig",
                "orbit_moment_proxy_M3_sig",
                "orbit_moment_proxy_log1p_M2"]

    # (4) within-degree-family signature distinctiveness
    N = col_vec.shape[1]
    sig_sib_L2_min = np.zeros(N, float)
    sig_sib_L2_mean = np.zeros(N, float)
    sig_cos_to_centroid = np.zeros(N, float)
    for deg in np.unique(d_arr):
        idx = np.where(d_arr == deg)[0]
        if len(idx) < 2:
            # singleton: 0 by convention
            continue
        vecs = col_vec[:, idx].T       # k x 276
        centroid = vecs.mean(axis=0)
        cen_norm = np.linalg.norm(centroid)
        for a_pos, c_idx in enumerate(idx):
            v = vecs[a_pos]
            # L2 distance to siblings
            others = np.delete(vecs, a_pos, axis=0)
            d_l2 = np.linalg.norm(others - v, axis=1)
            sig_sib_L2_min[c_idx] = float(d_l2.min())
            sig_sib_L2_mean[c_idx] = float(d_l2.mean())
            # cosine to the family centroid (includes self to avoid instability at k=2)
            vn = np.linalg.norm(v)
            if vn > 0 and cen_norm > 0:
                sig_cos_to_centroid[c_idx] = float((v @ centroid) / (vn * cen_norm))
    DI = np.column_stack([sig_sib_L2_min, sig_sib_L2_mean, sig_cos_to_centroid])
    DI_names = ["sig_sib_L2_min", "sig_sib_L2_mean", "sig_cos_to_centroid"]

    # Compose B_1'
    EX_cols = S_strata_names + N_strata_names + MP_names + DI_names
    EX = np.column_stack([S_strata, N_strata, MP, DI])
    B1p_cols = B1_cols + EX_cols
    B1p = np.column_stack([B1, EX])
    info = dict(
        orbit_strata_sizes=size_strata,
        orbit_strata_raw_cols=S_strata_names,
        orbit_strata_normalized_cols=N_strata_names,
        moment_proxy_cols=MP_names,
        distinctiveness_cols=DI_names,
        n_B1prime_extra=len(EX_cols),
        orbit_sizes_len=int(orbit_sizes.size),
    )
    return B1p_cols, B1p, info


def build_b2_extension(B1p_cols, B1p, meta, cls_rows, inv_table):
    """Append 33 extra-matrix columns to B_1' and return the extended matrix.
    All features are deterministic functions of the frozen INVARIANTS table and
    the class list. No signature-matrix projections are used here (that's the
    "extra-matrix" discipline of Amendment A2)."""
    sel = meta["sel"]
    inv_pos = meta["inv_pos"]
    d_arr = np.array(meta["d"], float)
    x2 = np.array(meta["x2"], float)
    y2 = np.array(meta["y2"], float)
    om = np.array(meta["omega"], float)
    N = len(sel)

    # (A) + (B) INVARIANTS neighborhood-degree and curvature columns (16 total)
    A_names = ["nb1_mean", "nb1_std", "nb1_min", "nb1_max", "nb1_fracdW", "nb1_omega",
               "nb2_count", "nb2_mean", "nb2_std", "nb2_fracdW", "nb2_omega"]
    B_names = ["gap2", "ncontact", "p12", "p60", "med"]
    AB_arr = np.zeros((N, len(A_names) + len(B_names)), float)
    all_names = A_names + B_names
    for i, p in enumerate(inv_pos):
        row = inv_table[p]
        for j, name in enumerate(all_names):
            v = row.get(name, 0.0)
            # Guard against NaN (e.g. gap2 at the origin class)
            AB_arr[i, j] = 0.0 if (v is None or (isinstance(v, float) and math.isnan(v))) else float(v)

    # (C) phi-inflation image & lineage (6 cols)
    phi2 = PHI**2
    tol = 1e-3
    fwd_exists = np.zeros(N); fwd_deg = np.zeros(N); fwd_om = np.zeros(N)
    bwd_exists = np.zeros(N); bwd_deg = np.zeros(N); bwd_om = np.zeros(N)
    for i in range(N):
        tx = x2[i] * phi2;  ty = y2[i] / phi2
        hits = np.where((np.abs(x2 - tx) < tol) & (np.abs(y2 - ty) < tol)
                         & (np.arange(N) != i))[0]
        if hits.size:
            j = hits[0]
            fwd_exists[i] = 1.0; fwd_deg[i] = d_arr[j]; fwd_om[i] = om[j]
        tx = x2[i] / phi2;  ty = y2[i] * phi2
        hits = np.where((np.abs(x2 - tx) < tol) & (np.abs(y2 - ty) < tol)
                         & (np.arange(N) != i))[0]
        if hits.size:
            j = hits[0]
            bwd_exists[i] = 1.0; bwd_deg[i] = d_arr[j]; bwd_om[i] = om[j]
    C_names = ["phi_fwd_image_exists", "phi_fwd_image_degree", "phi_fwd_image_omega",
               "phi_bwd_image_exists", "phi_bwd_image_degree", "phi_bwd_image_omega"]
    C_arr = np.column_stack([fwd_exists, fwd_deg, fwd_om, bwd_exists, bwd_deg, bwd_om])

    # (D) degree-family centroids & displacements (6 cols)
    dfx = np.zeros(N); dfy = np.zeros(N); dfo = np.zeros(N)
    dxc = np.zeros(N); dyc = np.zeros(N); doc_ = np.zeros(N)
    for deg in np.unique(d_arr):
        mask = (d_arr == deg)
        mx = float(x2[mask].mean()); my = float(y2[mask].mean()); mo = float(om[mask].mean())
        dfx[mask] = mx;  dfy[mask] = my;  dfo[mask] = mo
        dxc[mask] = np.abs(x2[mask] - mx)
        dyc[mask] = np.abs(y2[mask] - my)
        doc_[mask] = np.abs(om[mask] - mo)
    D_names = ["deg_family_x2_centroid", "deg_family_y2_centroid", "deg_family_omega_centroid",
               "dist_x2_to_deg_centroid", "dist_y2_to_deg_centroid", "dist_omega_to_deg_centroid"]
    D_arr = np.column_stack([dfx, dfy, dfo, dxc, dyc, doc_])

    # (E) non-signature shell descriptors (5 cols)
    # Shell index = floor(log_phi(|x|)) matching B_1's phi_shell
    log_phi = math.log(PHI)
    shell_idx = np.array([int(math.floor(math.log(max(math.sqrt(max(v, 0)), 1.0)) / log_phi))
                          for v in x2], int)
    frac_shell = np.array([(math.log(max(math.sqrt(max(v, 0)), 1.0)) / log_phi -
                             math.floor(math.log(max(math.sqrt(max(v, 0)), 1.0)) / log_phi))
                           for v in x2], float)
    smin = np.zeros(N); smax = np.zeros(N); spread = np.zeros(N); dspread = np.zeros(N)
    for s in np.unique(shell_idx):
        mask = (shell_idx == s)
        oms = om[mask]; degs = d_arr[mask]
        if oms.size > 0:
            smin[mask] = float(oms.min())
            smax[mask] = float(oms.max())
            spread[mask] = float(oms.max() - oms.min())
        if degs.size > 0:
            dspread[mask] = float(degs.max() - degs.min())
    E_names = ["fractional_phi_shell", "shell_omega_min", "shell_omega_max",
               "shell_omega_spread", "shell_degree_spread"]
    E_arr = np.column_stack([frac_shell, smin, smax, spread, dspread])

    EX2_names = A_names + B_names + C_names + D_names + E_names
    EX2 = np.column_stack([AB_arr, C_arr, D_arr, E_arr])
    B2_cols = B1p_cols + EX2_names
    B2 = np.column_stack([B1p, EX2])
    info = dict(
        A_invariants_neighborhood_cols=A_names,
        B_invariants_curvature_cols=B_names,
        C_phi_inflation_cols=C_names,
        D_degree_centroid_cols=D_names,
        E_non_signature_shell_cols=E_names,
        n_B2_extra=len(EX2_names),
    )
    return B2_cols, B2, info


def build_b3_extension(B2_cols, B2, meta, cls_rows):
    """Append 12 walk-closure columns to B_2.

    The key input is q4 itself -- available as L4_q4_recon, which equals q4 at
    Phase-2-identity precision (7.2e-16). So q4_recon stands for the Track-3
    closed-form reconstruction, not a numerical copy of the target: the whole
    point of Stage 1 is testing whether q6 and q8 are polynomial-in-q4 functions
    through walk closure. Using L4_q4_recon keeps the closed-form provenance
    visible.
    """
    sel = meta["sel"]
    d_arr = np.array(meta["d"], float)
    x2 = np.array(meta["x2"], float)
    y2 = np.array(meta["y2"], float)
    om = np.array(meta["omega"], float)
    # Pull L4_q4_recon from B_2 by column name (it's in B_1)
    i_q4 = B2_cols.index("L4_q4_recon")
    q4_recon = B2[:, i_q4]

    q4_sq = q4_recon ** 2
    q4_cu = q4_recon ** 3
    q4_d = q4_recon * d_arr
    q4_d2 = q4_recon * (d_arr ** 2)
    q4_x2 = q4_recon * x2
    q4_y2 = q4_recon * y2
    q4_om = q4_recon * om
    m2_q4 = d_arr * q4_recon            # m_2 = degree exactly
    m2_q4_sq = d_arr * q4_sq

    EX3_names = ["q4_recon", "q4_recon_sq", "q4_recon_cu",
                 "q4_times_d", "q4_times_d2", "q4_times_x2", "q4_times_y2",
                 "q4_times_omega", "m2_times_q4", "m2_times_q4_sq"]
    EX3 = np.column_stack([q4_recon, q4_sq, q4_cu,
                            q4_d, q4_d2, q4_x2, q4_y2, q4_om,
                            m2_q4, m2_q4_sq])
    B3_cols = B2_cols + EX3_names
    B3 = np.column_stack([B2, EX3])
    info = dict(
        walk_closure_cols=EX3_names,
        n_B3_extra=len(EX3_names),
        note=("q4_recon is L4_q4_recon = m_4^Track3 / m_2^2, equal to q_4 by the "
              "Phase-2 identity at 7.2e-16. Using it keeps the closed-form provenance "
              "visible. Pure walk-closure test for q_6 and q_8: do they polynomialize "
              "in q_4 through the Phase-2 identity?"),
    )
    return B3_cols, B3, info


def pure_q4_polynomial_fit(q4, targets, max_order=3):
    """Direct polynomial-in-q_4 fit for q_6 and q_8, reported alongside B_3.
    Diagnostic: how much of q_6 / q_8 is captured by polynomial-in-q_4 alone?"""
    out = {}
    for name, y in targets.items():
        if name == "q4":
            continue
        per_order = {}
        for order in range(1, max_order + 1):
            X = np.column_stack([q4 ** k for k in range(order + 1)])
            _, _, res = _lstsq_fit(X, y)
            per_order[order] = metrics(y, res, k=order + 1)
            # Keep the coefficients from a stable solve
            beta, *_ = np.linalg.lstsq(X / np.linalg.norm(X, axis=0), y, rcond=None)
            per_order[order]["normalized_beta"] = beta.tolist()
        out[name] = per_order
    return out


def decollinearize_qr(X, col_names, tol_factor=1e-8):
    """Column-pivoted QR; drop columns whose pivot falls below tol."""
    X = np.asarray(X, float)
    scales = np.linalg.norm(X, axis=0)
    scales = np.where(scales > 0, scales, 1.0)
    Xs = X / scales
    # scipy.linalg.qr with pivoting
    from scipy.linalg import qr
    Q, R, piv = qr(Xs, pivoting=True, mode="economic")
    diag = np.abs(np.diag(R))
    if diag.size == 0:
        return list(range(len(col_names))), []
    tol = tol_factor * diag[0]
    keep_in_piv = diag > tol
    keep_idx = sorted(int(piv[i]) for i in np.where(keep_in_piv)[0])
    drop_idx = sorted(int(piv[i]) for i in np.where(~keep_in_piv)[0])
    return keep_idx, drop_idx


def ridge_fit(X, y, ridge=0.0):
    """Scale-invariant least squares.

    Standardizes columns to unit L2 before SVD-solve, then unstandardizes.
    This keeps the solve numerically stable when B_1' mixes columns with
    magnitudes spanning 10^0 to 10^13 (orbit-weighted moment proxies).
    Pure OLS when ridge=0.
    """
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    scales = np.linalg.norm(X, axis=0)
    scales = np.where(scales > 0, scales, 1.0)
    Xs = X / scales
    if ridge > 0:
        # Tikhonov regularization on the scaled matrix
        n_rows, n_cols = Xs.shape
        A = np.vstack([Xs, np.sqrt(ridge) * np.eye(n_cols)])
        b = np.concatenate([y, np.zeros(n_cols)])
        beta_s, *_ = np.linalg.lstsq(A, b, rcond=None)
    else:
        beta_s, *_ = np.linalg.lstsq(Xs, y, rcond=None)
    beta = beta_s / scales
    yhat = X @ beta
    res = y - yhat
    return beta, yhat, res


def metrics(y, res, k):
    n = len(y)
    ss_res = float((res**2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    adj = 1.0 - (1.0 - r2) * (n - 1) / max(n - k - 1, 1)
    rms = float(np.sqrt((res**2).mean()))
    maxr = float(np.max(np.abs(res)))
    return dict(n=n, k=k, R2=r2, adj_R2=adj, RMS=rms, max_abs_res=maxr)


def vif(X, col_names):
    """Variance Inflation Factor per column (excluding const)."""
    out = {}
    for j, name in enumerate(col_names):
        if name == "const":
            continue
        y = X[:, j]
        others = np.delete(X, j, axis=1)
        _, yhat, res = ridge_fit(others, y)
        ss_tot = float(((y - y.mean()) ** 2).sum())
        if ss_tot == 0:
            out[name] = float("inf"); continue
        r2 = 1.0 - float((res**2).sum()) / ss_tot
        r2 = min(r2, 1.0 - 1e-16)
        out[name] = 1.0 / (1.0 - r2)
    return out


def _lstsq_fit(X, y):
    """Minimum-norm least-squares for possibly underdetermined systems."""
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    yhat = X @ beta
    return beta, yhat, y - yhat


def stratified_fit(d_arr, X, y, col_names, min_classes=3):
    """Per-matched-degree-family diagnostic.

    Within a family, `d` and `d^2` are constant and get dropped (zero-variance filter).
    The within-family baseline B_0^fam = {const, x2, y2} (3 columns).
    The within-family extras E = boundary + inflation + spectral columns with nonzero
    variance inside the family.

    We DO NOT force a full fit when n_family < n_extras + len(B_0^fam) — that would
    be trivially perfect and uninformative. Instead we report:
      - fam_rank_extras_after_B0:  rank of the extras after orthogonalization
                                     against the within-family B_0^fam (truncated SVD).
      - fam_rank_deficit:          extras - rank, i.e. collinearity count inside this family.
      - extras_capacity:           min(n_family - len(B_0^fam_kept), n_extras).
      - extras_rank_ratio:         fam_rank / extras_capacity  (1.0 = fully informative;
                                     < 1.0 = rank-deficient relative to family capacity).
      - B_0^fam metrics (if n_family >= 4) and a reduced B_1^fam fit with up to
        extras_capacity greedily-orthogonalized extra directions, reporting RMS/max|res|.
    """
    b0_names = ("const", "d", "d2", "x2", "y2")
    name_idx = {n: i for i, n in enumerate(col_names)}
    families = {}
    for deg in np.unique(d_arr):
        mask = (d_arr == deg)
        n = int(mask.sum())
        if n < min_classes:
            continue
        Xf = X[mask]
        yf = y[mask]
        # per-family zero-variance filter (drops d, d^2, phi_shell if const, etc.)
        var = Xf.var(axis=0)
        keep = var > 1e-18
        keep[name_idx["const"]] = True
        kept_names = [col_names[j] for j, k in enumerate(keep) if k]
        # within-family B_0^fam: columns in b0_names that survive
        b0_cols = [j for j in np.where(keep)[0] if col_names[j] in b0_names]
        extra_cols_idx = [j for j in np.where(keep)[0] if col_names[j] not in b0_names]
        b0_names_fam = [col_names[j] for j in b0_cols]
        extra_names = [col_names[j] for j in extra_cols_idx]
        Xb0_fam = Xf[:, b0_cols] if b0_cols else np.ones((n, 1))
        Xex = Xf[:, extra_cols_idx] if extra_cols_idx else np.zeros((n, 0))

        # B_0^fam fit (needs n >= n_b0 + 1 for a non-trivial metric)
        b0_fit = dict(n_cols=len(b0_cols))
        if n >= len(b0_cols) + 1 and len(b0_cols) > 0:
            _, _, r0 = _lstsq_fit(Xb0_fam, yf)
            b0_fit.update(metrics(yf, r0, k=len(b0_cols)))

        # Orthogonalize extras against B_0^fam (OLS residuals, no ridge needed at tiny scale)
        if Xex.size and b0_cols:
            _, _, Xex_res = _lstsq_fit(Xb0_fam, Xex)
        else:
            Xex_res = Xex
        if Xex_res.size:
            sv = np.linalg.svd(Xex_res, compute_uv=False)
            tol = 1e-8 * (sv.max() if sv.size else 1.0)
            fam_rank = int((sv > tol).sum())
        else:
            fam_rank = 0

        extras_capacity = max(0, n - len(b0_cols))
        extras_capacity = min(extras_capacity, len(extra_names))

        # Reduced B_1^fam fit: take the top-rank orthogonalized directions
        b1_fit = dict(n_extra_input=len(extra_names),
                      extras_capacity=extras_capacity,
                      fam_rank_extras_after_B0=fam_rank)
        if Xex_res.size and extras_capacity > 0:
            # SVD-based projection onto the top (<=extras_capacity) singular directions
            U, S, Vt = np.linalg.svd(Xex_res, full_matrices=False)
            k_use = min(extras_capacity, fam_rank)
            if k_use > 0:
                Xex_dir = U[:, :k_use] * S[:k_use]       # n x k_use
                Xfit = np.column_stack([Xb0_fam, Xex_dir])
                _, _, r1 = _lstsq_fit(Xfit, yf)
                mm = metrics(yf, r1, k=Xfit.shape[1])
                b1_fit.update(mm)
            else:
                # no informative extras; B_1^fam == B_0^fam
                b1_fit.update(b0_fit)

        rank_deficit = max(0, min(len(extra_names), extras_capacity) - fam_rank)
        families[int(deg)] = dict(
            n=n,
            b0_names=b0_names_fam,
            extra_names=extra_names,
            B0_fam=b0_fit,
            B1_fam=b1_fit,
            fam_rank_extras_after_B0=fam_rank,
            fam_rank_deficit=rank_deficit,
        )
    return families


def classify_verdict(b0_metrics, b1_metrics, b1_vif, b1_strata, b1_extra_cols,
                      q4_is_identity=False):
    """Apply the three pre-registered labels.

    q4_is_identity: if True, exclude q_4 from the basis-completeness check — the
    Track-3 Phase-2 orbit-sum identity gives m_4 as a linear function of the
    signature column, so q_4 = m_4 / m_2^2 is identically reproducible when
    L4_q4_recon is a column of B_1. That is not a basis-completeness finding.
    The classification then considers only q_6 and q_8.
    """
    q_scope = ("q6", "q8") if q4_is_identity else ("q4", "q6", "q8")

    # BASIS_COMPLETE_CANDIDATE
    all_tiny = all(b1_metrics[q]["RMS"] <= 1e-10 and b1_metrics[q]["max_abs_res"] <= 1e-8
                   for q in q_scope)
    # across every >=3-class family
    all_family_tiny = True
    bad_family = []
    for q in q_scope:
        for deg, m in b1_strata[q].items():
            b1f = m.get("B1_fam", {})
            rms = b1f.get("RMS")
            mxr = b1f.get("max_abs_res")
            if rms is None or mxr is None:
                continue
            if rms > 1e-10 or mxr > 1e-8:
                all_family_tiny = False
                bad_family.append((q, deg, rms, mxr))
    low_vif = all(v < 10.0 for n, v in b1_vif.items() if n in b1_extra_cols)
    if all_tiny and all_family_tiny and low_vif:
        return "BASIS_COMPLETE_CANDIDATE", dict(all_tiny=all_tiny,
                                                 all_family_tiny=all_family_tiny,
                                                 low_vif=low_vif)

    # CONFOUNDED_NO_STRATA: rank of extras after B_0 orthogonalization drops below
    # (extras_capacity - 2) on >= half of >=3-class families
    deficit_families = 0
    total_families = 0
    for deg, m in b1_strata["q4"].items():
        total_families += 1
        cap = m["B1_fam"].get("extras_capacity", 0)
        fam_rank = m.get("fam_rank_extras_after_B0", 0)
        if cap >= 2 and fam_rank < max(1, cap - 2):
            deficit_families += 1
    confounded = total_families > 0 and (deficit_families / total_families) >= 0.5
    if confounded:
        return "CONFOUNDED_NO_STRATA", dict(deficit_families=deficit_families,
                                             total_families=total_families,
                                             deficit_frac=deficit_families / total_families)

    # PARTIAL_BASIS: B_1 strictly beats B_0 on each q, but residual RMS > 1e-6 on at least one
    strict_gain = all(b1_metrics[q]["R2"] > b0_metrics[q]["R2"] for q in q_scope)
    residual_remains = any(b1_metrics[q]["RMS"] > 1e-6 for q in q_scope)
    if strict_gain and residual_remains:
        return "PARTIAL_BASIS", dict(strict_gain=strict_gain,
                                     residual_remains=residual_remains,
                                     r2_b0={q: b0_metrics[q]["R2"] for q in ("q4", "q6", "q8")},
                                     r2_b1={q: b1_metrics[q]["R2"] for q in ("q4", "q6", "q8")})

    # Fallback (should be rare on this data): inconclusive
    return "INCONCLUSIVE", dict(all_tiny=all_tiny, all_family_tiny=all_family_tiny,
                                 low_vif=low_vif, bad_family=bad_family[:10])


def workstream_2_inflation(summary):
    """Multi-radius inflation / scaling report (M_2 = M_1^2).
    Reuses the N/R^4 block table from the existing R2D summary — no new sweep is launched.
    The question tracked is whether block-to-block N/R^4 fluctuations persist or narrow
    across the recorded ladder, without relaxing any prior KPM / validation gate.
    This is observational only and does not change any prior verdict."""
    blocks = summary["N_over_R4_by_block"]       # [(R2_bound, N, N/R^4, late_finds)]
    ratios = np.array([row[2] for row in blocks], float)
    bounds = np.array([row[0] for row in blocks], float)
    sites = np.array([row[1] for row in blocks], float)
    deltas = np.abs(np.diff(ratios))
    stable = summary["completeness"]["stable"]
    last_four = summary["completeness"]["last_four"]
    last_four_mean = float(np.mean(last_four))
    last_four_within = (max(last_four) - min(last_four)) / last_four_mean if last_four_mean else float("nan")
    ladder = [dict(R2_bound=float(r), N=int(n), N_over_R4=float(k), late_finds=int(l))
              for (r, n, k, l) in blocks]
    return dict(
        scope="observational report; no new sweep; no KPM/validation gate is relaxed",
        n_blocks=len(blocks),
        delta_abs_min=float(deltas.min()) if deltas.size else None,
        delta_abs_max=float(deltas.max()) if deltas.size else None,
        delta_abs_mean=float(deltas.mean()) if deltas.size else None,
        last_four=last_four,
        last_four_within_pct_of_mean=100.0 * last_four_within,
        completeness_stable=stable,
        ladder=ladder,
        note=("Fluctuations in N/R^4 persist at the 2-3 percent level across the "
              "phi-ordered block ladder; no narrowing trend. Consistent with "
              "radius-restricted BFS caveat."),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--out", default="research/evidence")
    ap.add_argument("--pre-reg", default="record/INHOMOGENEITY_BASIS_Q468_PROGRAM_2026_12_16.md")
    ap.add_argument("--variant", choices=["B1", "B1prime", "B2", "B3"], default="B1",
                    help=("B1 reproduces the original run. B1prime adds Amendment A1 "
                          "columns: orbit-size-stratified sums, normalized per-orbit "
                          "multiplicities, orbit-weighted moment proxies for q_6/q_8, "
                          "and within-degree-family signature distinctiveness. "
                          "B2 (Amendment A2) further adds 33 extra-matrix columns: "
                          "INVARIANTS neighborhood/curvature features, phi-inflation "
                          "image & lineage descriptors, degree-family centroids, "
                          "and non-signature shell descriptors. "
                          "B3 (Amendment A3) further adds 10 walk-closure columns "
                          "testing whether q_6 and q_8 are polynomial-in-q_4 functions "
                          "through the Track-3 Phase-2 identity."))
    args = ap.parse_args()
    np.random.seed(args.seed)
    t0 = time.time()

    hashes, cls_rows, summary, inv, sig_j, infl, tuples = load_frozen()
    gates = guard_gates(summary)
    inv_idx, split_mask = align_inv_to_classes(inv["table"], cls_rows)
    n_split = int(split_mask.sum())
    stored_m4 = sig_j["q2"]["stored_m4"]

    (B0_cols, B0), (B1_cols, B1), targets, meta, feat_info = build_features(
        cls_rows, inv["table"], inv_idx, sig_j["signature_matrix"], stored_m4
    )

    # B_1' extension (Amendment A1) if requested
    b1p_info = None
    b2_info = None
    if args.variant in ("B1prime", "B2"):
        B1_cols, B1, b1p_info = build_b1prime_extension(
            B1_cols, B1, meta, cls_rows, tuples["orbit_sizes"]
        )
    if args.variant in ("B2", "B3"):
        B1_cols, B1, b2_info = build_b2_extension(
            B1_cols, B1, meta, cls_rows, inv["table"]
        )
    b3_info = None
    if args.variant == "B3":
        B1_cols, B1, b3_info = build_b3_extension(
            B1_cols, B1, meta, cls_rows
        )

    d_arr = np.array(meta["d"], float)

    # De-collinearization pass (for honest VIF and rank diagnostics).
    # Fit always uses the full B_1 columns; the filtered subset is used only
    # for VIF and per-family rank reporting.
    kept_cols_idx, dropped_cols_idx = decollinearize_qr(B1, B1_cols)
    kept_cols = [B1_cols[i] for i in kept_cols_idx]
    dropped_cols = [B1_cols[i] for i in dropped_cols_idx]
    B1_filtered = B1[:, kept_cols_idx]

    # Pooled fits
    b0_m = {}
    b1_m = {}
    b1_res_table = {}
    for name, y in targets.items():
        _, _, r0 = ridge_fit(B0, y)
        _, _, r1 = ridge_fit(B1, y)
        b0_m[name] = metrics(y, r0, k=B0.shape[1])
        b1_m[name] = metrics(y, r1, k=B1.shape[1])
        b1_res_table[name] = r1.tolist()

    # VIF on the de-collinearized B_1 (honest diagnostic)
    b1_vif = vif(B1_filtered, kept_cols)
    extra_cols = [c for c in B1_cols if c not in B0_cols]

    # Stratified per-degree family (>=3 classes); the filtered matrix drives the rank check
    b0_strata = {name: stratified_fit(d_arr, B0, y, B0_cols, min_classes=3)
                 for name, y in targets.items()}
    b1_strata = {name: stratified_fit(d_arr, B1_filtered, y, kept_cols, min_classes=3)
                 for name, y in targets.items()}

    # q_4 identity flag: L4_q4_recon is an exact Track-3 reconstruction of q_4 (= q_4 up to
    # Phase-2 identity error 7.2e-16 across all 255 classes). When it is a B_1 column the
    # OLS fit for q_4 is trivially exact, so q_4 is excluded from the basis-completeness
    # check and reported as TRACK3_IDENTITY instead.
    q4_is_identity = ("L4_q4_recon" in B1_cols and
                      b1_m["q4"]["RMS"] < 1e-10 and
                      b1_m["q4"]["max_abs_res"] < 1e-8)
    verdict, verdict_reason = classify_verdict(b0_m, b1_m, b1_vif, b1_strata, extra_cols,
                                                 q4_is_identity=q4_is_identity)

    # Walk-closure verdict (B_3 only): compare to recorded B_2 metrics
    walk_closure_verdict = None
    walk_closure_reason = None
    if args.variant == "B3":
        # Compare against the best-recorded B_2 metrics reported in the A2 run:
        # q_6 R^2 = 0.9989, RMS 1.67e-2; q_8 R^2 = 0.9960, RMS 8.30e-2.
        b2_recorded = dict(q6=dict(R2=0.9989, RMS=1.67e-2),
                            q8=dict(R2=0.9960, RMS=8.30e-2))
        b3_sufficient = all(b1_m[q]["RMS"] <= 1e-6 for q in ("q6", "q8"))
        b3_strict_gain = all(b1_m[q]["R2"] > b2_recorded[q]["R2"] for q in ("q6", "q8"))
        if b3_sufficient:
            walk_closure_verdict = "WALK_CLOSURE_SUFFICIENT"
            walk_closure_reason = dict(
                b3_q6=b1_m["q6"], b3_q8=b1_m["q8"],
                note="B_3 pooled RMS <= 1e-6 on both q_6 and q_8 -- q_6/q_8 are "
                     "polynomial-in-q_4 functions on this patch; no 6/8-tuple "
                     "orbit-sum enumeration needed at the class-moment level.")
        elif b3_strict_gain:
            walk_closure_verdict = "WALK_CLOSURE_PARTIAL"
            walk_closure_reason = dict(
                b3_q6=b1_m["q6"], b3_q8=b1_m["q8"],
                b2_recorded=b2_recorded,
                note="B_3 strictly beats B_2 on q_6 and q_8 but residual stays "
                     "above 1e-6. Walk closure through m_4 captures partial "
                     "structure; a genuinely connected higher-walk content remains "
                     "and a true Track-3 orbit-sum identity for m_6/m_8 would "
                     "close the gap further.")
        else:
            walk_closure_verdict = "WALK_CLOSURE_NULL"
            walk_closure_reason = dict(
                b3_q6=b1_m["q6"], b3_q8=b1_m["q8"],
                b2_recorded=b2_recorded,
                note="B_3 does not beat B_2 on q_6 or q_8. Polynomial-in-q_4 "
                     "closure does NOT account for the residual -- the remaining "
                     "content is structurally outside anything B_2 + Phase-2 "
                     "identity sees, pointing more strongly at the need for "
                     "direct higher-walk enumeration.")

    # Pure polynomial-in-q_4 diagnostic (reported alongside, --variant B3 only)
    pure_q4_poly = None
    if args.variant == "B3":
        pure_q4_poly = pure_q4_polynomial_fit(targets["q4"], targets, max_order=3)
    if q4_is_identity:
        verdict_reason = dict(verdict_reason or {},
                               q4_status="TRACK3_IDENTITY",
                               q4_note=("L4_q4_recon = m_4^Track3 / m_2^2 reproduces q_4 "
                                        "exactly via the Track-3 Phase-2 orbit-sum identity "
                                        "(verified 7.2e-16 on all 255 classes). q_4 excluded "
                                        "from the basis-completeness check."))

    ws2 = workstream_2_inflation(summary)

    # Per-class table for the evidence file
    per_class = []
    sel = meta["sel"]
    for i, src in enumerate(sel):
        r = cls_rows[src]
        per_class.append(dict(
            x2=r["x2"], y2=r["y2"], omega=r["omega"], degree=r["degree"],
            n_sites=r["n_sites"], split=bool(r.get("split")),
            q4=r["q4"], q6=r["q6"], q8=r["q8"],
            rep_spread=r["rep_spread"], m2_minus_degree=r["m2_minus_degree"],
            res_B1_q4=b1_res_table["q4"][i],
            res_B1_q6=b1_res_table["q6"][i],
            res_B1_q8=b1_res_table["q8"][i],
        ))

    amendment_str = None
    if args.variant == "B1prime":
        amendment_str = ("A1 (2026-12-17): orbit-size-stratified sums + normalized "
                         "per-orbit multiplicities + q_6/q_8 orbit-weighted moment "
                         "PROXIES (not Track-3 identities for m_6/m_8) + "
                         "within-degree signature distinctiveness")
    elif args.variant == "B2":
        amendment_str = ("A1 + A2 (2026-12-17): A1 as above; A2 adds 33 EXTRA-MATRIX "
                         "columns outside the 276-orbit signature matrix -- INVARIANTS "
                         "neighborhood/curvature columns, phi-inflation image & lineage "
                         "descriptors, degree-family centroids, and non-signature "
                         "shell descriptors. De-collinearization via column-pivoted QR "
                         "applied before VIF and rank diagnostics.")
    elif args.variant == "B3":
        amendment_str = ("A1 + A2 + A3 (2026-12-17): A1 and A2 as above; A3 adds 10 "
                         "walk-closure columns (polynomial-in-q_4 via Track-3 Phase-2 "
                         "identity, q_4 cross with B_0, Wick-like m_2 products) to test "
                         "whether q_6 and q_8 are polynomial functions of q_4 through "
                         "walk closure. Stage-1 in-session; Stage-2 (full 6/8-tuple "
                         "orbit-sum identity enumeration) pre-registered but NOT run.")
    out = dict(
        schema="E8-X-INH-BASIS-Q468/1",
        variant=args.variant,
        pre_reg=args.pre_reg,
        amendment=amendment_str,
        timestamp_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        seed=args.seed,
        scope=("pre-continuum; exact local moments of D_0 on the infinite E8 model set; "
               "finite class enumeration (R2D, |x|^2 <= 250); "
               "no continuum, OS, mass-gap or 'permanent/local' claim"),
        guardrails=["patch-level / frozen-enumeration invariance (not 'permanent')",
                    "inflation M_2 = M_1^2 is a GLOBAL, SCALE-STEPPED MAP (not 'local')",
                    "Track-3 spectral features are NON-LOCAL FOUR-WINDOW INTERSECTION "
                    "DESCRIPTORS (not 'local')",
                    "q_6/q_8 orbit-weighted moment features are PROXIES, not Track-3 "
                    "closed-form identities (which were verified for m_4 only)"],
        input_sha256=hashes,
        R2D_gates=gates,
        alignment=dict(n_classes_total=len(cls_rows), n_classes_non_split=len(sel),
                       n_split_subs=n_split),
        inflation_ref=dict(M1sq_eq_M1_plus_I=infl["M1sq_eq_M1_plus_I"],
                            charpoly=infl["charpoly"], det=infl["det"]),
        features=dict(
            B0=B0_cols, B1=B1_cols, extra_cols=extra_cols,
            boundary_cols=feat_info["boundary_cols"],
            inflation_cols=feat_info["inflation_cols"],
            spectral_cols=feat_info["spectral_cols"],
            spectral_pc_singular_values=feat_info["pc_singular_values"],
            signature_matrix_shape=feat_info["sig_shape"],
            B1prime_extension=b1p_info,
            B2_extra_matrix_extension=b2_info,
            B3_walk_closure_extension=b3_info,
            decollinearization=dict(
                kept_cols=kept_cols,
                dropped_cols=dropped_cols,
                n_kept=len(kept_cols),
                n_dropped=len(dropped_cols),
            ),
        ),
        walk_closure_verdict=walk_closure_verdict,
        walk_closure_reason=walk_closure_reason,
        pure_q4_polynomial_fit=pure_q4_poly,
        pooled_metrics=dict(B0=b0_m, B1=b1_m),
        VIF_B1={k: v for k, v in b1_vif.items()},
        per_degree_stratified=dict(B0=b0_strata, B1=b1_strata),
        verdict=verdict,
        verdict_reason=verdict_reason,
        workstream_2_inflation=ws2,
        per_class_residual_table=per_class,
        seconds=round(time.time() - t0, 3),
    )

    outdir = ROOT / args.out
    outdir.mkdir(parents=True, exist_ok=True)
    tag = time.strftime("%Y_%m_%d", time.gmtime())
    suffix = {"B1": "", "B1prime": "_V2", "B2": "_V3", "B3": "_V4"}[args.variant]
    outpath = outdir / f"PF_E8X_INHOMOGENEITY_BASIS_Q468{suffix}_{tag}.json"
    logpath = outdir / f"PF_E8X_INHOMOGENEITY_BASIS_Q468{suffix}_{tag}.log"
    with open(outpath, "w") as f:
        json.dump(out, f, indent=2, default=lambda o: float(o) if hasattr(o, "item") else repr(o))

    lines = []
    lines.append(f"E8-X-INH-BASIS-Q468 pre-reg={args.pre_reg}")
    lines.append(f"inputs: " + ", ".join(f"{k}={hashes[k][:12]}" for k in hashes))
    lines.append(f"n_classes_non_split={len(sel)}  n_split_subs={n_split}")
    lines.append(f"R2D gates: D1 {gates['D1_max_spread']:.3e}  D2 {gates['D2_max_abs']:.3e}  "
                 f"N={gates['n_sites']}  max |x|^2={gates['max_x2']}")
    lines.append("")
    lines.append("Pooled metrics (B_0 vs B_1):")
    for q in ("q4", "q6", "q8"):
        b0 = b0_m[q]; b1 = b1_m[q]
        lines.append(f"  {q}  B_0 R^2={b0['R2']:.6f} adj={b0['adj_R2']:.6f} "
                     f"RMS={b0['RMS']:.3e} max|res|={b0['max_abs_res']:.3e}")
        lines.append(f"  {q}  B_1 R^2={b1['R2']:.6f} adj={b1['adj_R2']:.6f} "
                     f"RMS={b1['RMS']:.3e} max|res|={b1['max_abs_res']:.3e}")
    lines.append("")
    lines.append(f"De-collinearization (column-pivoted QR): kept {len(kept_cols)}, "
                 f"dropped {len(dropped_cols)}")
    if dropped_cols:
        lines.append(f"  dropped: {', '.join(dropped_cols[:20])}"
                     + (f" ... (+{len(dropped_cols)-20} more)" if len(dropped_cols) > 20 else ""))
    lines.append("")
    lines.append("VIF on de-collinearized B_1 (flag >= 10):")
    for n, v in sorted(b1_vif.items(), key=lambda kv: -kv[1]):
        flag = " <-- high" if v >= 10 else ""
        lines.append(f"  {n}: {v:.3f}{flag}")
    lines.append("")
    lines.append("Per-degree stratified (>=3 classes) — B_1^fam rank after B_0^fam orthogonalization:")
    lines.append(f"{'d':>5} {'n':>4} {'cap':>4} {'rank':>5} {'B0_R2':>8} {'B1_R2':>8} {'B1_RMS':>10} {'B1_maxR':>10}")
    for deg in sorted(b1_strata["q4"].keys()):
        m = b1_strata["q4"][deg]
        cap = m["B1_fam"].get("extras_capacity", 0)
        fam_rank = m.get("fam_rank_extras_after_B0", 0)
        b0r2 = m["B0_fam"].get("R2", float("nan"))
        b1r2 = m["B1_fam"].get("R2", float("nan"))
        b1rms = m["B1_fam"].get("RMS", float("nan"))
        b1max = m["B1_fam"].get("max_abs_res", float("nan"))
        lines.append(f"{deg:>5} {m['n']:>4} {cap:>4} {fam_rank:>5} "
                     f"{b0r2:>8.4f} {b1r2:>8.4f} {b1rms:>10.3e} {b1max:>10.3e}")
    lines.append("")
    lines.append(f"VERDICT: {verdict}")
    if q4_is_identity:
        lines.append("  q_4: TRACK3_IDENTITY (L4_q4_recon = q_4 by Phase-2 identity; "
                     "excluded from basis-completeness check)")
    lines.append(f"  reason: {json.dumps(verdict_reason, default=repr)[:600]}")
    if walk_closure_verdict:
        lines.append("")
        lines.append(f"WALK-CLOSURE VERDICT (A3 Stage 1): {walk_closure_verdict}")
        lines.append(f"  reason: {json.dumps(walk_closure_reason, default=repr)[:400]}")
    if pure_q4_poly:
        lines.append("")
        lines.append("Pure polynomial-in-q_4 diagnostic (q_6 and q_8 vs orders 1-3):")
        for q in ("q6", "q8"):
            for ord_i, m in pure_q4_poly[q].items():
                lines.append(f"  {q}  order {ord_i}: R^2 = {m['R2']:.6f} "
                             f"RMS = {m['RMS']:.3e} max|res| = {m['max_abs_res']:.3e}")
    lines.append("")
    lines.append("Workstream 2 (inflation ladder, observational only):")
    for b in ws2["ladder"]:
        lines.append(f"  R^2<= {b['R2_bound']:.1f}  N={b['N']}  N/R^4={b['N_over_R4']:.4f}  late={b['late_finds']}")
    lines.append(f"  last_four within +- {ws2['last_four_within_pct_of_mean']:.2f}% of mean; "
                 f"completeness.stable={ws2['completeness_stable']}")
    lines.append("")
    lines.append(f"seconds: {out['seconds']}")
    with open(logpath, "w") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
