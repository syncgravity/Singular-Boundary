"""E8-X-SPECTRAL-TRIPLE Phase 3B'' (3-B-double-prime): full 14x14 kappa matrix on R <= 5.09 via polarization + correlated-sampling KPM.

SCOPE.  Extend Phase 3B' (R <= 2, dense eigh, 3x3 K) to R <= 5.09 (sparse KPM, 14x14 K).
Uses correlated-sampling KPM machinery from Phase 3C (shared Rademacher probes V reused for
D_0 and each D_pert = D_0 + eps*omega, so stochastic variance cancels in DeltaS).

Polarization identity (same as Phase 3B'):
  kappa(omega_c, omega_c') = [kappa(omega_c + omega_c') - kappa(omega_c) - kappa(omega_c')] / 2

Needs: 14 diagonals + 91 "plus" perturbations = 105 kappa measurements.  Each is 1 KPM call
on D_pert (the D_0 baseline is shared).  At nb=64, NM=250, ~90s per KPM on 48004-dim ->
~2.5 hours total.

NON-GOALS.  No continuum, no Yang-Mills, no mass gap.  Produces one 14x14 matrix and its
eigendecomposition.

PRE-REGISTERED GATES (Phase 3B'').
  (a) KPM calibration against stored Phase 3C diagonals: for c in {0, 1, 2, 3, 4}, our
      Stage-1 kappa(omega_c) must match Phase 3C's stored value to within |relative error|
      < 1e-2.  HALT on fail.
  (b) Hermiticity of mixed perturbations: ||omega_c + omega_c' - h.c.||_1 / dim < 1e-12 for
      every pair.  HALT on fail.
  (c) Polarization null: kappa(sum_c omega_c) ~ 0 (classes partition R <= 5.09 so Sum T_c
      = 0 as operator identity).  HALT on fail.
  (d) 14x14 K matrix has one eigenvalue ~ 0 along (1,...,1)/sqrt(14) direction (the null
      direction).  Report overlap.

OUTPUT.  14x14 K matrix, 14 eigenvalues, m^2_min(R<=5.09) = -max(nu_non-null).  Sign
convention follows Phase 3B' (locked 2026-12-17): m^2(omega) := -kappa(omega).

USAGE.
  python3 22d_spectral_triple_phase3b_prime_prime.py
    [--diagonals-only]  # Stage 1 only (14 diagonals)
    [--pairs all|first-N|list]
Default: run all 14 diagonals + all 91 off-diagonal polarization pairs.
"""
import json, time, os, sys, importlib.util
import numpy as np
import scipy.sparse as sps
import scipy.sparse.linalg as sla

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.normpath(os.path.join(HERE, "..", "..", "evidence"))


def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(HERE, f))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def kpm_cheb_moments(H_scaled, V, NM):
    """Chebyshev moments Tr T_k(H_scaled) via Rademacher probes V (dim x nb)."""
    n, nb = V.shape
    mu = np.zeros(NM)
    v0 = V.copy(); v1 = H_scaled @ v0
    mu[0] = float(np.real((V.conj() * v0).sum()) / nb)
    mu[1] = float(np.real((V.conj() * v1).sum()) / nb)
    for k in range(2, NM):
        v2 = 2 * (H_scaled @ v1) - v0
        mu[k] = float(np.real((V.conj() * v2).sum()) / nb)
        v0, v1 = v1, v2
    return mu


def cheb_coeffs(f, scale, Lambda, NM):
    """Chebyshev coeffs of f(scale*y/Lambda) over y in [-1, 1] with Jackson damping."""
    kk = np.arange(NM)
    g = ((NM - kk + 1) * np.cos(np.pi * kk / (NM + 1)) + np.sin(np.pi * kk / (NM + 1)) / np.tan(np.pi / (NM + 1))) / (NM + 1)
    Nq = 4 * NM
    theta = np.pi * (np.arange(Nq) + 0.5) / Nq
    y_nodes = np.cos(theta)
    fvals = f(scale * y_nodes / Lambda)
    a = np.zeros(NM)
    a[0] = fvals.mean()
    for k in range(1, NM):
        a[k] = 2.0 * (fvals * np.cos(k * theta)).mean()
    return a * g


def tr_f_kpm_correlated(H, Lambda, f, V, NM, scale):
    """Correlated-sampling KPM trace: uses pre-set probes V and pre-set scale."""
    Hs = (H / scale).tocsr()
    mu = kpm_cheb_moments(Hs, V, NM)
    a = cheb_coeffs(f, scale, Lambda, NM)
    return float((a * mu).sum())


def build_omega_c(H_sparse, dim, sites_c):
    """Hermitian one-form omega_c = i * [D_0, chi_c] where chi_c projects onto class-c sites."""
    diag_data = np.zeros(dim)
    for y in sites_c:
        diag_data[4*y:4*(y+1)] = 1.0
    chi_c = sps.diags(diag_data).tocsr()
    T_c = H_sparse @ chi_c - chi_c @ H_sparse
    return (1j * T_c).tocsr()


def main():
    diagonals_only = "--diagonals-only" in sys.argv
    pairs_mode = "all"
    if "--pairs" in sys.argv:
        pairs_mode = sys.argv[sys.argv.index("--pairs") + 1]

    t0 = time.time(); log = []
    def P(msg): print(msg, flush=True); log.append(msg)

    P("=" * 72)
    P("E8-X-SPECTRAL-TRIPLE Phase 3B'': 14x14 kappa matrix via polarization (R<=5.09, KPM)")
    P("=" * 72)
    P(f"\n  diagonals_only = {diagonals_only}, pairs = {pairs_mode}")

    # ------------------------------------------------------------------
    # [1/6] load R<=5.09 patch, build D_0 (same as Phase 3C)
    # ------------------------------------------------------------------
    P("\n[1/6] loading R<=5.09 patch, building D_0 ...")
    GC = imp("gc", "12_grav_common.py")
    # Load GAMMA directly (bypass 02_zero_modes_symmetry.py import chain, which depends on cand.npy in cwd).
    s_p1 = importlib.util.spec_from_file_location(
        "dirac_cr",
        os.path.normpath(os.path.join(HERE, "..", "p1_chiral", "01_dirac_e8_counter_rotating.py"))
    )
    m_p1 = importlib.util.module_from_spec(s_p1); s_p1.loader.exec_module(m_p1)
    GAM = np.array(m_p1.GAMMA)

    def Hmat(Xs, I_, J_, w):
        d = Xs[J_] - Xs[I_]; n = d / np.linalg.norm(d, axis=1)[:, None]
        blk = 0.5j * w[:, None, None] * np.einsum("kc,cab->kab", n, GAM)
        ar = np.arange(4); Ns = len(Xs)
        rows = np.concatenate([(4*I_[:, None, None] + ar[None, :, None] + 0*ar[None, None, :]).ravel(),
                               (4*J_[:, None, None] + ar[None, :, None] + 0*ar[None, None, :]).ravel()])
        cols = np.concatenate([(4*J_[:, None, None] + 0*ar[None, :, None] + ar[None, None, :]).ravel(),
                               (4*I_[:, None, None] + 0*ar[None, :, None] + ar[None, None, :]).ravel()])
        return sps.csr_matrix((np.concatenate([blk.ravel(), blk.conj().transpose(0, 2, 1).ravel()]),
                               (rows, cols)), shape=(4*Ns, 4*Ns))

    D = GC.load()
    X, Y, I, J, N, om = D["X"], D["Y"], D["I"], D["J"], D["N"], D["omega"]
    n_edges = len(I)
    H = Hmat(X, I, J, np.ones(n_edges))
    dim = H.shape[0]
    P(f"  N = {N}, edges = {n_edges}, dim = {dim}, nnz = {H.nnz}")

    # ------------------------------------------------------------------
    # [2/6] Spectral bound + shared Rademacher probes (correlated KPM)
    # ------------------------------------------------------------------
    P("\n[2/6] spectral bound + shared Rademacher probes ...")
    t_e = time.time()
    Em = float(abs(sla.eigsh(H, k=1, which="LA", return_eigenvectors=False, tol=1e-6)[0]))
    scale = 1.05 * Em
    P(f"  ||D_0||_op ~ {Em:.4f};  KPM scale = {scale:.4f};  (eigsh in {time.time() - t_e:.1f}s)")

    NM = 250; nb = 64  # same as Phase 3C
    rng = np.random.default_rng(20261216)  # same seed as Phase 3C
    V = rng.choice([-1., 1.], (dim, nb)).astype(complex)
    P(f"  Shared probes: nb = {nb}, NM = {NM}, seed = 20261216 (same as Phase 3C)")

    Lambda = 3.0
    def f_gauss(x): return np.exp(-x * x)
    f = f_gauss

    # Baseline Tr f(D_0 / Lambda) via correlated KPM
    t_b = time.time()
    tr_f_D0 = tr_f_kpm_correlated(H, Lambda, f, V, NM, scale)
    P(f"  Baseline Tr f(D_0 / Lambda={Lambda}) = {tr_f_D0:.6e}  (KPM in {time.time() - t_b:.1f}s)")

    # ------------------------------------------------------------------
    # [3/6] Identify classes present on R <= 5.09, build generators
    # ------------------------------------------------------------------
    P("\n[3/6] identifying classes + building omega_c generators ...")
    x2 = np.round((X ** 2).sum(axis=1), 4)
    y2 = np.round((Y ** 2).sum(axis=1), 4)
    om_r = np.round(om, 6)
    inv = json.load(open(os.path.join(EV, "PF_E8X_INVARIANTS_2026_12_14.json")))
    table = inv["table"]
    cls_by_key = {}
    for ci, r in enumerate(table):
        cls_by_key.setdefault((round(r["x2"], 4), round(r["y2"], 4), round(r["omega"], 6)), []).append(ci)
    site_class = np.full(N, -1, int)
    for i in range(N):
        key = (float(x2[i]), float(y2[i]), float(om_r[i]))
        site_class[i] = cls_by_key.get(key, [-1])[0]
    unmatched = int((site_class == -1).sum())
    P(f"  Site assignment: {N - unmatched} / {N} assigned (unmatched: {unmatched})")
    classes_in_r5 = sorted(set(site_class.tolist()) - {-1})
    nC = len(classes_in_r5)
    P(f"  Classes present on R<=5.09: {nC} / 255 total; class ids: {classes_in_r5}")

    # Build omega_c for each class
    t_om = time.time()
    omegas = {}
    for c in classes_in_r5:
        sites_c = np.where(site_class == c)[0]
        omegas[c] = build_omega_c(H, dim, sites_c)
    P(f"  Built {nC} omega_c sparse matrices in {time.time() - t_om:.1f}s")

    # ------------------------------------------------------------------
    # [4/6] Stage 1: 14 diagonals kappa(omega_c)
    # ------------------------------------------------------------------
    P(f"\n[4/6] Stage 1: {nC} diagonal kappa(omega_c) via correlated-sampling KPM ...")
    EPS = 0.01  # single eps; log-log slope already confirmed at R<=2 and R<=5.09 in Phase 3C
    kappa_diag = {}
    t_diag_sweep = time.time()
    for ci, c in enumerate(classes_in_r5):
        om_c = omegas[c]
        H_pert = H + EPS * om_c
        t_k = time.time()
        tr_f_pert = tr_f_kpm_correlated(H_pert, Lambda, f, V, NM, scale)
        ds = tr_f_pert - tr_f_D0
        kappa = float(ds / (EPS ** 2))
        kappa_diag[c] = kappa
        P(f"  c={c:3d}  deg={table[c]['degree']:3d}  n_sites(R5)={int(np.sum(site_class == c)):5d}  kappa={kappa:+.4e}  ({time.time() - t_k:.1f}s)")
    P(f"  Stage 1 sweep done in {time.time() - t_diag_sweep:.1f}s")

    # Gate (a): KPM calibration against stored Phase 3C diagonals
    phase3c_path = os.path.join(EV, "PF_E8X_SPECTRAL_TRIPLE_PHASE3C_2026_12_16.json")
    p3c = json.load(open(phase3c_path))
    p3c_kappas = {int(c): v["kappa_best"] for c, v in p3c["p3c_c"]["kappas"].items()}
    cal_results = {}
    for c in [0, 1, 2, 3, 4]:
        if c in p3c_kappas and c in kappa_diag:
            k_new = kappa_diag[c]; k_old = p3c_kappas[c]
            rel = abs(k_new - k_old) / abs(k_old) if abs(k_old) > 1e-14 else 0.0
            cal_results[c] = dict(new=k_new, p3c=k_old, rel_err=rel)
            P(f"  calibration c={c}: new={k_new:+.4e} vs Phase3C={k_old:+.4e} rel_err={rel:.3e}")
    worst_cal = max(v["rel_err"] for v in cal_results.values()) if cal_results else 0.0
    gate_a = worst_cal < 1e-2
    P(f"  P3B''(a) KPM calibration: worst rel_err = {worst_cal:.3e}  (threshold 1e-2)  {'PASS' if gate_a else 'FAIL'}")

    # Summarize diagonal result
    m2_diag_candidates = [-k for k in kappa_diag.values()]
    m2_min_diag = float(min(m2_diag_candidates))
    m2_max_diag = float(max(m2_diag_candidates))
    P(f"\n  m^2 = -kappa on diagonals: min = {m2_min_diag:+.4e}, max = {m2_max_diag:+.4e}")
    P(f"  m^2_min_diagonal(R<=5.09) = {m2_min_diag:+.4e}")

    if diagonals_only:
        P("\n  --diagonals-only set: skipping Stage 2 (off-diagonals via polarization)")
        K = None; evals = None; evecs = None; p3bpp_b = None; p3bpp_c = None; p3bpp_d = None
        status = "PHASE3BPP_STAGE1_ONLY"
    else:
        # ------------------------------------------------------------------
        # [5/6] Stage 2: 91 off-diagonal polarization kappa(omega_c + omega_c')
        # ------------------------------------------------------------------
        import itertools
        all_pairs = list(itertools.combinations(classes_in_r5, 2))
        P(f"\n[5/6] Stage 2: {len(all_pairs)} off-diagonal polarizations via correlated-sampling KPM ...")

        # Hermiticity gate (a is diagonals; here is b for mixed)
        t_herm = time.time()
        p3bpp_b_results = {}
        for (c1, c2) in all_pairs:
            om_sum_sp = omegas[c1] + omegas[c2]
            herm = om_sum_sp - om_sum_sp.conj().T
            nn = float(np.abs(herm.data).sum()) / dim if herm.nnz > 0 else 0.0
            p3bpp_b_results[(c1, c2)] = nn
        worst_herm = max(p3bpp_b_results.values())
        p3bpp_b = worst_herm < 1e-12
        P(f"  P3B''(b) Hermiticity (all {len(all_pairs)} pairs): worst ||om+ - h.c.||_1/dim = {worst_herm:.3e}  {'PASS' if p3bpp_b else 'FAIL'}  ({time.time() - t_herm:.1f}s)")

        # Off-diagonal kappa measurements with per-pair JSONL checkpoint.
        # Resume support: read any pair already written to the checkpoint file.
        checkpoint_path = "phase3bpp_stage2_checkpoint.jsonl"
        kappa_pair = {}
        if os.path.exists(checkpoint_path):
            with open(checkpoint_path) as cf:
                for line in cf:
                    d = json.loads(line)
                    kappa_pair[(int(d["c1"]), int(d["c2"]))] = float(d["kappa_sum"])
            P(f"  Resuming from checkpoint: {len(kappa_pair)}/{len(all_pairs)} pairs already done")
        pairs_remaining = [p for p in all_pairs if p not in kappa_pair]
        P(f"  Pairs to compute: {len(pairs_remaining)}")
        t_off_sweep = time.time()
        for i_pair, (c1, c2) in enumerate(pairs_remaining):
            om_sum_sp = omegas[c1] + omegas[c2]
            H_pert = H + EPS * om_sum_sp
            t_k = time.time()
            tr_f_pert = tr_f_kpm_correlated(H_pert, Lambda, f, V, NM, scale)
            ds = tr_f_pert - tr_f_D0
            kappa_sum = float(ds / (EPS ** 2))
            kappa_pair[(c1, c2)] = kappa_sum
            # Per-pair checkpoint: append to JSONL after each successful measurement
            with open(checkpoint_path, "a") as cf:
                cf.write(json.dumps(dict(c1=c1, c2=c2, kappa_sum=kappa_sum, elapsed=round(time.time() - t_k, 2))) + "\n")
            if (i_pair + 1) % 10 == 0 or i_pair == 0 or i_pair == len(all_pairs) - 1:
                elapsed = time.time() - t_off_sweep
                eta = elapsed * (len(all_pairs) - i_pair - 1) / max(i_pair + 1, 1)
                P(f"  pair {i_pair + 1:3d}/{len(all_pairs)}: ({c1:3d},{c2:3d}) kappa(+)={kappa_sum:+.4e} ({time.time() - t_k:.1f}s, ETA {eta:.0f}s)")
        P(f"  Stage 2 sweep done in {time.time() - t_off_sweep:.1f}s")

        # Polarize: K[c1, c2] = (kappa(om_c1 + om_c2) - kappa(om_c1) - kappa(om_c2)) / 2
        P(f"\n[6/6] polarization -> 14x14 K matrix + eigendecomposition ...")
        K = np.zeros((nC, nC))
        c_to_idx = {c: i for i, c in enumerate(classes_in_r5)}
        for c in classes_in_r5:
            K[c_to_idx[c], c_to_idx[c]] = kappa_diag[c]
        for (c1, c2) in all_pairs:
            k_off = (kappa_pair[(c1, c2)] - kappa_diag[c1] - kappa_diag[c2]) / 2.0
            K[c_to_idx[c1], c_to_idx[c2]] = k_off
            K[c_to_idx[c2], c_to_idx[c1]] = k_off

        # Polarization-null gate (c): check kappa(sum_c omega_c) ~ 0
        om_sum_all = sum(omegas[c] for c in classes_in_r5)
        om_sum_all_1norm = float(np.abs(om_sum_all.data).sum()) if om_sum_all.nnz > 0 else 0.0
        H_pert_sum = H + EPS * om_sum_all
        tr_f_pert_sum = tr_f_kpm_correlated(H_pert_sum, Lambda, f, V, NM, scale)
        ds_sum = tr_f_pert_sum - tr_f_D0
        kappa_sum_all = float(ds_sum / (EPS ** 2))
        # Expected: sum_c T_c = 0 on R<=5.09 since classes partition
        kappa_sum_all_normalized = abs(kappa_sum_all) / abs(tr_f_D0) if abs(tr_f_D0) > 1e-14 else 0.0
        p3bpp_c = kappa_sum_all_normalized < 1e-6  # Looser than R<=2's 1e-10 since KPM noise
        P(f"  P3B''(c) Polarization null: ||sum_c om_c||_1 = {om_sum_all_1norm:.3e}  (expect 0)")
        P(f"                              kappa(sum_c om_c) = {kappa_sum_all:.3e}; normalized = {kappa_sum_all_normalized:.3e}  (threshold 1e-6)  {'PASS' if p3bpp_c else 'FAIL'}")

        # Eigendecompose K
        evals, evecs = np.linalg.eigh(K)
        P(f"\n  K matrix:")
        for i in range(min(nC, 6)):
            row_str = ", ".join(f"{K[i, j]:+8.2e}" for j in range(nC))
            P(f"    [{row_str}]")
        if nC > 6:
            P(f"    ... ({nC - 6} more rows)")
        P(f"\n  eigenvalues (ascending): {[f'{e:+.3e}' for e in evals]}")

        # Identify null eigenvector: closest to (1,1,...,1)/sqrt(nC)
        v_null_target = np.ones(nC) / np.sqrt(nC)
        overlaps = np.abs(evecs.T @ v_null_target)
        i_null = int(np.argmax(overlaps))
        P(f"\n  Null-direction eigenvector: index {i_null}, overlap with (1,...,1)/sqrt({nC}) = {overlaps[i_null]:.4f}")
        p3bpp_d = overlaps[i_null] > 0.90 and abs(evals[i_null]) < 0.01 * abs(evals[-1])  # overlap > 0.9 and nu_null tiny
        P(f"  P3B''(d) Null direction: {'PASS' if p3bpp_d else 'FAIL'}  (null_eig = {evals[i_null]:+.3e}, largest_eig = {evals[-1]:+.3e})")

        nonnull_idx = [i for i in range(nC) if i != i_null]
        nu_nonnull = evals[nonnull_idx]
        m2_nonnull = -nu_nonnull  # sign convention m^2 := -kappa
        m2_min_matrix = float(m2_nonnull.min())
        m2_max_matrix = float(m2_nonnull.max())
        m2_sign_pattern = "ALL_POSITIVE" if m2_nonnull.min() > 0 else ("ALL_NEGATIVE" if m2_nonnull.max() < 0 else "MIXED")
        P(f"\n  Non-null kappa eigenvalues (sorted): {sorted(nu_nonnull.tolist())[:5]}...")
        P(f"  m^2 = -kappa on gauge-nontrivial subspace: min = {m2_min_matrix:+.4e}, max = {m2_max_matrix:+.4e}")
        P(f"  m^2 sign pattern: {m2_sign_pattern}")
        P(f"\n  m^2_min_matrix(R<=5.09)   = {m2_min_matrix:+.4e}")
        P(f"  m^2_min_diagonal(R<=5.09) = {m2_min_diag:+.4e}")
        shift = m2_min_matrix - m2_min_diag
        P(f"  shift from diagonals      = {shift:+.4e}  ({shift / abs(m2_min_diag) * 100:+.2f} %)")

        # Comparison to R <= 2 result
        P(f"\n  Comparison to R <= 2 (from Phase 3B'):")
        P(f"    m^2_min(R <= 2.00) = +1.2515e+00")
        P(f"    m^2_min(R <= 5.09) = {m2_min_matrix:+.4e}")
        ratio = m2_min_matrix / 1.2515
        P(f"    ratio R5.09 / R2 = {ratio:.3f}  (>1 means gap grew with patch size; <1 means shrank)")

        # Classification
        if gate_a and p3bpp_b and p3bpp_c and p3bpp_d:
            if m2_sign_pattern == "ALL_POSITIVE":
                status = "KAPPA_MATRIX_SIGN_DEFINITE_R509"
            elif m2_sign_pattern == "MIXED":
                status = "KAPPA_MATRIX_INDEFINITE_R509"
            else:
                status = "KAPPA_MATRIX_SIGN_FLIPPED_R509"
        else:
            status = "HALT_P3B_DOUBLE_PRIME"

        P(f"\n  Classification: {status}")

    # ------------------------------------------------------------------
    # Write evidence
    # ------------------------------------------------------------------
    out = dict(
        schema="E8-X-SPECTRAL-TRIPLE/phase3b_prime_prime/1",
        status=status,
        sign_convention="m^2(omega) := -kappa(omega); raw kappa stored (follows Phase 3B' lock 2026-12-17)",
        patch=dict(R_cut=5.09, N=N, n_edges=n_edges, dim=dim, nnz=H.nnz),
        cutoff=dict(f="gauss", Lambda=float(Lambda)),
        kpm=dict(NM=NM, nb=nb, scale=scale, Em=Em, seed=20261216,
                 note="Correlated-sampling KPM: shared Rademacher probes V reused for D_0 and each D_pert"),
        eps=EPS,
        n_classes=nC,
        classes_in_r5=classes_in_r5,
        tr_f_D0=tr_f_D0,
        kappa_diag=kappa_diag,
        m2_min_diagonal=m2_min_diag,
        m2_max_diagonal=m2_max_diag,
        gate_a_calibration=dict(results=cal_results, worst_rel_err=worst_cal, pass_=bool(gate_a)),
    )
    if not diagonals_only:
        out.update(dict(
            kappa_pair={f"{c1},{c2}": v for (c1, c2), v in kappa_pair.items()},
            K_matrix=K.tolist(),
            eigenvalues=evals.tolist(),
            eigenvectors=evecs.tolist(),
            null_eigenvalue_index=i_null,
            null_eigenvalue_overlap=float(overlaps[i_null]),
            nu_null=float(evals[i_null]),
            m2_min_matrix=m2_min_matrix,
            m2_max_matrix=m2_max_matrix,
            m2_sign_pattern=m2_sign_pattern,
            shift_from_diagonal=float(m2_min_matrix - m2_min_diag),
            ratio_R509_over_R2=float(m2_min_matrix / 1.2515),
            gate_b_hermiticity=dict(worst_1norm=worst_herm, pass_=bool(p3bpp_b)),
            gate_c_polarization_null=dict(om_sum_1norm=om_sum_all_1norm,
                                           kappa_sum_normalized=kappa_sum_all_normalized,
                                           pass_=bool(p3bpp_c)),
            gate_d_null_direction=dict(index=i_null, overlap=float(overlaps[i_null]),
                                        null_eig=float(evals[i_null]),
                                        largest_eig=float(evals[-1]),
                                        pass_=bool(p3bpp_d)),
        ))
    out["seconds"] = round(time.time() - t0, 2)
    _write(out, log, t0)


def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_{date}.json"
    lp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3B_DOUBLE_PRIME_{date}.log"
    with open(jp, "w") as f: json.dump(out, f, indent=1, default=float)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print(f"wrote {jp} and {lp}")


if __name__ == "__main__":
    main()
