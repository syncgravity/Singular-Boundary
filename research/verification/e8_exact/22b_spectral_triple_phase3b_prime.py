"""E8-X-SPECTRAL-TRIPLE Phase 3B': full 3x3 kappa matrix on R <= 2 via polarization.

SCOPE.  Phase 3B measured only diagonal kappa(omega_c) for c = 0, 1, 2 at R <= 2.
This amendment computes the off-diagonal kappa(omega_c, omega_c') via polarization:
  kappa(omega_c, omega_c') = [kappa(omega_c + omega_c') - kappa(omega_c - omega_c')] / 4
Measuring kappa(omega_c +/- omega_c') for the three class pairs (0,1), (0,2), (1,2)
gives six additional perturbation sweeps.  Combined with the three diagonals already
in Phase 3B evidence, the full 3x3 symmetric kappa matrix is assembled and
eigendecomposed.  See Amendment Phase 3B' in record/SPECTRAL_TRIPLE_GAUGE_SECTOR_PROGRAM_2026_12_16.md.

NON-GOALS.  No continuum, no Yang-Mills, no mass gap.  Produces one 3x3 matrix
and its eigenvalues on R <= 2.

PRE-REGISTERED GATES (Phase 3B').
  (a) Hermiticity of mixed perturbations:  ||omega_c +/- omega_c' - h.c.||_1 / dim < 1e-12
  (b) Quadratic consistency: log-log slope of |Delta S| vs |eps| in [1.95, 2.05] across eps in {0.001, 0.003, 0.01}
  (c) Polarization null: kappa(omega_0 + omega_1 + omega_2) = 0 (classes partition R<=2)

Usage:
  python3 22b_spectral_triple_phase3b_prime.py
Outputs:
  PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_<DATE>.json
  PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_<DATE>.log

Sign convention locked in this amendment: m^2(omega) := -kappa(omega).
The script stores kappa as measured (negative for f = e^{-x^2}); downstream
code reads m^2 = -kappa.
"""
import json, time, os, sys, importlib.util
import numpy as np
import scipy.sparse as sps

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.normpath(os.path.join(HERE, "..", "..", "evidence"))

def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(HERE, f))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def f_gauss(x):
    return np.exp(-x * x)


def main():
    t0 = time.time(); log = []
    def P(msg):
        print(msg, flush=True); log.append(msg)

    P("=" * 72)
    P("E8-X-SPECTRAL-TRIPLE Phase 3B': full 3x3 kappa matrix via polarization (R <= 2)")
    P("=" * 72)

    # ------------------------------------------------------------------
    # [1/6] Rebuild R<=2 patch + D_0 (same as 22_spectral_triple_phase3.py)
    # ------------------------------------------------------------------
    P("\n[1/6] loading R<=2 sub-patch, building D_0 (same construction as Phase 3) ...")
    GC = imp("gc", "12_grav_common.py")
    # Bypass the 02_zero_modes_symmetry.py chain (needs cand.npy in cwd).
    # Load GAMMA directly from p1_chiral/01_dirac_e8_counter_rotating.py.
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
    X, I, J, N = D["X"], D["I"], D["J"], D["N"]
    xr = np.linalg.norm(X, axis=1)
    sub = np.where(xr <= 2.0 + 1e-7)[0]
    N_sub = len(sub); pos = -np.ones(N, int); pos[sub] = np.arange(N_sub)
    edge_mask = (pos[I] >= 0) & (pos[J] >= 0)
    I_sub = pos[I[edge_mask]]; J_sub = pos[J[edge_mask]]
    n_edges = len(I_sub)
    H_sparse = Hmat(X[sub], I_sub, J_sub, np.ones(n_edges))
    H_dense = H_sparse.toarray()
    dim = H_dense.shape[0]
    P(f"  N = {N_sub}, dim = {dim}, edges = {n_edges}")

    # ------------------------------------------------------------------
    # [2/6] Build class projectors and class-generator one-forms
    # ------------------------------------------------------------------
    P("\n[2/6] building class projectors and class-generator one-forms ...")
    Yf = D["Y"]; om_full = D["omega"]
    X_sub, Y_sub, om_sub = X[sub], Yf[sub], om_full[sub]
    x2_sub = np.round((X_sub ** 2).sum(axis=1), 4)
    y2_sub = np.round((Y_sub ** 2).sum(axis=1), 4)
    om_sub_r = np.round(om_sub, 6)
    inv = json.load(open(os.path.join(EV, "PF_E8X_INVARIANTS_2026_12_14.json")))
    table = inv["table"]
    cls_by_key = {}
    for ci, r in enumerate(table):
        cls_by_key.setdefault((round(r["x2"], 4), round(r["y2"], 4), round(r["omega"], 6)), []).append(ci)
    site_class = np.full(N_sub, -1, int)
    for i in range(N_sub):
        key = (float(x2_sub[i]), float(y2_sub[i]), float(om_sub_r[i]))
        site_class[i] = cls_by_key.get(key, [-1])[0]
    classes_in_r2 = sorted(set(site_class.tolist()) - {-1})
    P(f"  Classes on R<=2: {classes_in_r2}")

    def build_chi_c(sites_in_c):
        diag_data = np.zeros(dim)
        for y in sites_in_c:
            diag_data[4*y:4*(y+1)] = 1.0
        return sps.diags(diag_data).tocsr()

    omegas_sp = {}  # sparse
    omegas_dense = {}
    for c in classes_in_r2:
        sites_c = np.where(site_class == c)[0]
        chi_c = build_chi_c(sites_c)
        T_c = H_sparse @ chi_c - chi_c @ H_sparse
        omega_c_sp = 1j * T_c
        omegas_sp[c] = omega_c_sp
        omegas_dense[c] = omega_c_sp.toarray()
        hs2 = float((np.abs(omegas_dense[c]) ** 2).sum())
        P(f"  class_{c}: {len(sites_c)} sites, ||omega||_HS^2 = {hs2:.4e}")

    # ------------------------------------------------------------------
    # [3/6] Load Phase 3 diagonals for use in polarization
    # ------------------------------------------------------------------
    P("\n[3/6] loading Phase 3B diagonals from evidence ...")
    phase3 = json.load(open(os.path.join(EV, "PF_E8X_SPECTRAL_TRIPLE_PHASE3_2026_12_16.json")))
    class_kappas_diag = phase3["p3b"]["class_kappas"]
    kappa_diag = {}
    for c in classes_in_r2:
        kappa_diag[c] = class_kappas_diag[f"class_{c}"]
        P(f"  kappa(omega_{c}) = {kappa_diag[c]:+.6e}")

    # ------------------------------------------------------------------
    # [4/6] Measure kappa on 6 mixed perturbations: omega_c +/- omega_c' for pairs (0,1), (0,2), (1,2)
    # ------------------------------------------------------------------
    P("\n[4/6] measuring kappa on 6 mixed perturbations (R <= 2, exact eigh, f=gauss, Lambda=3) ...")
    f_use, Lambda_use = f_gauss, 3.0
    eigvals_D0 = np.linalg.eigvalsh(H_dense)
    S_D0 = float(f_use(eigvals_D0 / Lambda_use).sum())
    P(f"  S(D_0) = {S_D0:.6e}  (from exact eigh at Lambda={Lambda_use})")

    pairs = [(0, 1), (0, 2), (1, 2)]
    EPS = [0.001, 0.003, 0.01]  # Three eps for log-log slope check; smallest for best quadratic
    EPS_SMALL = 0.001

    mixed_results = {}
    p3bprime_a_results = {}  # Hermiticity
    for (c1, c2) in pairs:
        for sign, sign_label in [(1, "plus"), (-1, "minus")]:
            om_mixed = omegas_dense[c1] + sign * omegas_dense[c2]
            # P3B'(a): Hermiticity check
            herm_1norm = float(np.abs(om_mixed - om_mixed.conj().T).sum()) / dim
            p3bprime_a_results[f"omega_{c1}{sign_label}{c2}"] = herm_1norm
            # Sweep three eps for log-log slope
            ds_values = []
            for eps in EPS:
                D_pert = H_dense + eps * om_mixed
                eig_pert = np.linalg.eigvalsh(D_pert)
                S_pert = float(f_use(eig_pert / Lambda_use).sum())
                ds_values.append(S_pert - S_D0)
            ds_arr = np.array(ds_values); eps_arr = np.array(EPS)
            kappas = ds_arr / (eps_arr ** 2)
            with np.errstate(divide='ignore', invalid='ignore'):
                log_eps = np.log(np.abs(eps_arr))
                log_ds = np.log(np.abs(ds_arr))
                mask = np.isfinite(log_ds)
                slope, intercept = np.polyfit(log_eps[mask], log_ds[mask], 1) if mask.sum() >= 2 else (float('nan'), float('nan'))
            kappa_best = float(kappas[0])
            mixed_results[f"omega_{c1}{sign_label}{c2}"] = dict(
                pair=(c1, c2), sign=sign_label,
                ds=ds_arr.tolist(), kappas=kappas.tolist(),
                log_log_slope=float(slope),
                kappa_best=kappa_best,
                rel_dev_across_eps=float(np.abs(kappas - kappa_best).max() / abs(kappa_best)) if abs(kappa_best) > 1e-14 else 0.0,
                herm_1norm=herm_1norm,
            )
            P(f"  omega_{c1}{sign_label}{c2}: kappa = {kappa_best:+.6e}, log-log slope = {slope:.4f}, herm = {herm_1norm:.2e}")

    # ------------------------------------------------------------------
    # [5/6] Polarize: kappa(omega_c, omega_c') = [kappa(+) - kappa(-)] / 4
    # ------------------------------------------------------------------
    P("\n[5/6] polarization -> off-diagonal entries of K ...")
    K = np.zeros((3, 3))
    for c in classes_in_r2:
        K[c, c] = kappa_diag[c]
    for (c1, c2) in pairs:
        kp = mixed_results[f"omega_{c1}plus{c2}"]["kappa_best"]
        km = mixed_results[f"omega_{c1}minus{c2}"]["kappa_best"]
        K[c1, c2] = (kp - km) / 4.0
        K[c2, c1] = K[c1, c2]
        P(f"  K[{c1}, {c2}] = [kappa(+) - kappa(-)] / 4 = ({kp:+.4e} - {km:+.4e}) / 4 = {K[c1, c2]:+.6e}")

    # P3B'(b): Quadratic consistency gate (worst slope deviation from 2.0 across all 6 mixed)
    worst_slope_dev = max(abs(v["log_log_slope"] - 2.0) for v in mixed_results.values())
    p3bprime_b = worst_slope_dev < 0.05
    P(f"\n  P3B'(b) Quadratic consistency: worst |log-log slope - 2| = {worst_slope_dev:.3e}  (threshold 0.05)  {'PASS' if p3bprime_b else 'FAIL'}")

    # P3B'(a): Hermiticity gate
    worst_herm = max(p3bprime_a_results.values())
    p3bprime_a = worst_herm < 1e-12
    P(f"  P3B'(a) Hermiticity of mixed: worst ||om - h.c.||_1 / dim = {worst_herm:.3e}  (threshold 1e-12)  {'PASS' if p3bprime_a else 'FAIL'}")

    # P3B'(c): Polarization null check on omega_sum_classes
    omega_sum_classes_dense = sum(omegas_dense[c] for c in classes_in_r2)
    # Compute ||omega_sum||_1 to verify operator identity (should be ~0 since classes partition R<=2)
    sum_op_1norm = float(np.abs(omega_sum_classes_dense).sum())
    P(f"  ||omega_0 + omega_1 + omega_2||_1 = {sum_op_1norm:.3e}  (expected 0; classes partition R<=2)")
    # If operator is zero, no need to compute dS, but we do it anyway for the gate
    eps_null = 0.001
    D_pert_null = H_dense + eps_null * omega_sum_classes_dense
    eig_pert_null = np.linalg.eigvalsh(D_pert_null)
    S_pert_null = float(f_use(eig_pert_null / Lambda_use).sum())
    ds_null = S_pert_null - S_D0
    ds_null_normalized = abs(ds_null) / abs(S_D0)
    p3bprime_c = ds_null_normalized < 1e-10
    P(f"  P3B'(c) Polarization null: |DeltaS(eps*omega_sum)| / S(D_0) = {ds_null_normalized:.3e}  (threshold 1e-10)  {'PASS' if p3bprime_c else 'FAIL'}")

    all_pass = p3bprime_a and p3bprime_b and p3bprime_c

    # ------------------------------------------------------------------
    # [6/6] Eigendecomposition and report
    # ------------------------------------------------------------------
    P("\n[6/6] eigendecomposition of K = full 3x3 kappa matrix on class basis ...")
    P(f"  K =")
    for row in K:
        P(f"    [{row[0]:+.6e}, {row[1]:+.6e}, {row[2]:+.6e}]")
    # Eigendecompose
    evals, evecs = np.linalg.eigh(K)
    # Sort ascending (default behavior)
    P(f"\n  eigenvalues (ascending): nu_1 = {evals[0]:+.6e},  nu_2 = {evals[1]:+.6e},  nu_3 = {evals[2]:+.6e}")
    P(f"  eigenvectors (columns):")
    for i in range(3):
        P(f"    v_{i+1} = [{evecs[0, i]:+.4f}, {evecs[1, i]:+.4f}, {evecs[2, i]:+.4f}]  for nu_{i+1} = {evals[i]:+.4e}")

    # Sign convention: m^2 = -kappa.  So m^2 eigenvalues = -nu (reversed order).
    # The null eigenvalue (~0) comes from v_null = (1,1,1)/sqrt(3) (classes partition R<=2).
    # The non-null nu's give m^2_eigs = (-nu_1, -nu_2) after removing the null one.
    # nu_3 (least negative = closest to zero after removing null) corresponds to smallest m^2 = -nu_3 > 0.
    # Identify the null direction: eigenvector closest to (1,1,1)/sqrt(3)
    v_null_target = np.ones(3) / np.sqrt(3)
    overlaps = np.abs(evecs.T @ v_null_target)  # |<v_i | v_null_target>|
    i_null = int(np.argmax(overlaps))
    P(f"\n  null-direction eigenvector index: {i_null} (overlap with (1,1,1)/sqrt(3) = {overlaps[i_null]:.6f})")
    P(f"  null eigenvalue (should be ~0): nu_{i_null+1} = {evals[i_null]:+.4e}")
    nonnull_idx = [i for i in range(3) if i != i_null]
    nu_nonnull = evals[nonnull_idx]
    m2_nonnull = -nu_nonnull  # sign convention
    m2_min = float(m2_nonnull.min())
    m2_max = float(m2_nonnull.max())
    P(f"\n  non-null kappa eigenvalues: {nu_nonnull.tolist()}")
    P(f"  m^2 = -kappa eigenvalues on gauge-nontrivial subspace: {m2_nonnull.tolist()}")
    P(f"  m^2_min (lowest mass^2 on gauge-nontrivial subspace at R<=2) = {m2_min:+.6e}")

    # Comparison to diagonal minimum
    m2_min_diagonal = -max(kappa_diag[c] for c in classes_in_r2)  # Most-positive kappa -> smallest m^2 before polarization
    shift = m2_min - m2_min_diagonal
    P(f"\n  m^2_min_diagonal (from Phase 3B alone, pre-polarization) = {m2_min_diagonal:+.6e}")
    P(f"  m^2_min_matrix   (from full K after polarization)        = {m2_min:+.6e}")
    P(f"  shift                                                   = {shift:+.6e}  ({shift / abs(m2_min_diagonal) * 100:+.2f} %)")

    # Sign-definiteness classification
    if all_pass:
        if m2_nonnull.min() > 0 and m2_nonnull.max() > 0:
            kappa_sign_class = "KAPPA_MATRIX_SIGN_DEFINITE"
            sign_note = "Both non-null kappa eigenvalues same sign (negative); m^2 = -kappa positive-definite on gauge-nontrivial subspace."
        elif m2_nonnull.min() < 0 < m2_nonnull.max():
            kappa_sign_class = "KAPPA_MATRIX_INDEFINITE"
            sign_note = "Non-null kappa eigenvalues have mixed sign; m^2 = -kappa indefinite. Interpretation needs refinement."
        else:
            kappa_sign_class = "KAPPA_MATRIX_SIGN_FLIPPED"
            sign_note = "Non-null kappa eigenvalues both positive (unexpected under concave cutoff); m^2 negative. Sign convention may need re-examination."
    else:
        kappa_sign_class = "HALT_P3B_PRIME"
        sign_note = "One or more P3B' gates failed; classification deferred."

    P(f"\n  Classification: {kappa_sign_class}")
    P(f"  {sign_note}")

    # ------------------------------------------------------------------
    # Write evidence
    # ------------------------------------------------------------------
    out = dict(
        schema="E8-X-SPECTRAL-TRIPLE/phase3b_prime/1",
        status=kappa_sign_class,
        sign_convention="m^2(omega) := -kappa(omega); raw kappa stored",
        patch=dict(R_cut=2.0, N=N_sub, dim=dim),
        cutoff=dict(f="gauss", Lambda=float(Lambda_use)),
        eps_grid=EPS,
        eps_used_for_offdiag=EPS_SMALL,
        pairs=[list(p) for p in pairs],
        kappa_diag_from_phase3=kappa_diag,
        kappa_matrix=K.tolist(),
        eigenvalues_kappa=evals.tolist(),
        eigenvectors_kappa=evecs.tolist(),
        null_eigenvalue_index=i_null,
        null_eigenvalue_overlap_111=float(overlaps[i_null]),
        nu_null=float(evals[i_null]),
        nu_nonnull=nu_nonnull.tolist(),
        m2_nonnull=m2_nonnull.tolist(),
        m2_min=m2_min,
        m2_max=m2_max,
        m2_min_diagonal=m2_min_diagonal,
        shift_from_diagonal=shift,
        shift_pct=shift / abs(m2_min_diagonal) * 100,
        mixed_perturbations=mixed_results,
        gates=dict(
            p3bprime_a=dict(pass_=bool(p3bprime_a), worst_herm_1norm=worst_herm,
                            per_perturbation=p3bprime_a_results),
            p3bprime_b=dict(pass_=bool(p3bprime_b), worst_slope_dev=worst_slope_dev),
            p3bprime_c=dict(pass_=bool(p3bprime_c), ds_null_normalized=ds_null_normalized,
                            omega_sum_1norm=sum_op_1norm),
        ),
        all_pass=bool(all_pass),
        seconds=round(time.time() - t0, 2),
    )
    _write(out, log, t0)

    # Suggest downstream action
    P("")
    if kappa_sign_class == "KAPPA_MATRIX_SIGN_DEFINITE":
        P("  DOWNSTREAM: Proceed to Phase 4+ with m^2_min(R<=2) = {:.4e}; Stage 2 role is to".format(m2_min))
        P("              extend Loewner closed-form to 1/Lambda^6 and 1/Lambda^8 via sig_6, sig_8.")
    elif kappa_sign_class == "KAPPA_MATRIX_INDEFINITE":
        P("  DOWNSTREAM: Sign convention needs refinement before Stage 2 commits.")
        P("              Options: (i) project kappa onto PSD part; (ii) try different cutoff f;")
        P("              (iii) re-ground m^2 interpretation on the positive-m^2 subspace alone.")
    elif kappa_sign_class == "KAPPA_MATRIX_SIGN_FLIPPED":
        P("  DOWNSTREAM: Unexpected: concave cutoff gave positive kappa non-null eigenvalues.")
        P("              Re-examine Clifford/sign convention in D_0 construction.")


def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_{date}.json"
    lp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3B_PRIME_{date}.log"
    with open(jp, "w") as f: json.dump(out, f, indent=1, default=float)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print(f"wrote {jp} and {lp}")


if __name__ == "__main__":
    main()
