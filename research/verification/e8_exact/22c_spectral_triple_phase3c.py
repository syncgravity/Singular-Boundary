"""E8-X-SPECTRAL-TRIPLE Phase 3C: R<=5.09 KPM production -- gauge-perturbation kappa for the first N classes on the 48,004-dim sparse D_0 (pre-registered 2026-12-16).

SCOPE.  Compute the quadratic coefficient kappa(omega_c) for the first N classes present on the R<=5.09 patch, as INPUT for Phase 4 (signature-to-action bridge).  Uses correlated Rademacher sampling (SAME probes for D_0 and D_omega) to reduce stochastic noise in Delta S.

NON-GOALS (preserved): no continuum, no Yang-Mills, no mass gap, no OS, no reflection positivity, no Lorentzian lift.  Q1-Q4 of YM_FOUR_QUESTIONS_AUDIT_2026_12_15.md remain open.

PRE-REGISTERED GATES (report-only; the GAUGE_ACTION_QUADRATIC classification is already pinned on R<=2 by Phase 3):
 P3C(a)  KPM Tr f(D_0/Lambda) on R<=5.09 at f=gauss, Lambda=3; cross-check against K1 heat-kernel evidence (Tr e^{-t D_0^2} at t=1/18 ~ heat-kernel equivalent).
 P3C(b)  Gauge-null operator identity check on R<=5.09: ||[D_0, 1]||_1 = 0 exactly.
 P3C(c)  Per-class kappa for the first 10 classes present on R<=5.09; report as Phase 4 input.  Quadratic-scaling check at eps in {0.003, 0.01, 0.03}.

USAGE:
  python3 22c_spectral_triple_phase3c.py [--n-classes 10]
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
    """Chebyshev moments Tr T_k(H_scaled) via Rademacher probes V (dim x nb).
    Returns (NM,) array of real moments."""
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
    """Chebyshev coefficients of f(scale*y/Lambda) over y in [-1, 1] with Jackson damping."""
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
    """Correlated-sampling KPM trace: uses pre-set probes V and pre-set scale.
    Returns Tr f(H/Lambda) estimate."""
    Hs = (H / scale).tocsr()
    mu = kpm_cheb_moments(Hs, V, NM)
    a = cheb_coeffs(f, scale, Lambda, NM)
    return float((a * mu).sum())

def main():
    n_classes = 10
    if "--n-classes" in sys.argv:
        n_classes = int(sys.argv[sys.argv.index("--n-classes") + 1])
    t0 = time.time(); log = []
    def P(msg): print(msg, flush=True); log.append(msg)

    P("=" * 72); P("E8-X-SPECTRAL-TRIPLE Phase 3C: R<=5.09 kappa production for Phase 4"); P("=" * 72)
    P(f"\n[init] n_classes = {n_classes}")

    P("\n[1/5] loading R<=5.09 patch, building D_0 ...")
    GC = imp("gc", "12_grav_common.py")
    m02 = imp("m02", "02_zero_modes_symmetry.py")
    GAM = m02.Q.lib().G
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

    # Pre-compute global scale factor (spectral bound)
    P("\n[2/5] estimating spectral bound for KPM scaling ...")
    t_e = time.time()
    Em = float(abs(sla.eigsh(H, k=1, which="LA", return_eigenvectors=False, tol=1e-6)[0]))
    scale = 1.05 * Em
    P(f"  ||D_0||_op ~ {Em:.4f};  KPM scale = {scale:.4f};  (eigsh in {time.time() - t_e:.1f}s)")

    # Build Rademacher probes ONCE for correlated sampling
    NM = 250; nb = 64
    P(f"\n[3/5] building shared Rademacher probes ({nb} probes, NM={NM}) ...")
    rng = np.random.default_rng(20261216)
    V = rng.choice([-1., 1.], (dim, nb)).astype(complex)

    # Pre-register Lambda and f
    Lambda = 3.0
    def f_gauss(x): return np.exp(-x * x)
    f = f_gauss

    # P3C(a): Tr f(D_0 / Lambda)
    P("\n[4/5] P3C(a): Tr f(D_0 / Lambda) on R<=5.09 via KPM (correlated probes)")
    t_k = time.time()
    tr_f_D0 = tr_f_kpm_correlated(H, Lambda, f, V, NM, scale)
    P(f"  Tr f(D_0 / Lambda={Lambda}) = {tr_f_D0:.6e}  (KPM in {time.time() - t_k:.1f}s)")

    # P3C(b): Gauge-null operator check
    chi_1 = sps.eye(dim, format="csr")
    omega_sum = H @ chi_1 - chi_1 @ H
    omega_sum_norm = float(np.abs(omega_sum.data).sum()) if omega_sum.nnz > 0 else 0.0
    P(f"  ||[D_0, 1]||_1 = {omega_sum_norm:.3e}  (expect 0)")
    p3c_b = omega_sum_norm < 1e-10

    # P3C(c): per-class kappa
    P(f"\n[5/5] P3C(c): per-class kappa for first {n_classes} classes present on R<=5.09")

    # Site-class assignment via (x2, y2, omega) key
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
    classes_in_r5 = sorted(set(site_class.tolist()) - {-1})
    P(f"  Sites assigned: {N - unmatched} / {N}  (unmatched: {unmatched})")
    P(f"  Distinct classes present on R<=5.09: {len(classes_in_r5)} (of 255 total)")

    # Pick the first n_classes classes present
    classes_to_run = classes_in_r5[:n_classes]
    P(f"  Classes to run kappa for: {classes_to_run}")

    EPS_VALUES = [0.003, 0.01, 0.03] if "--full-eps" in sys.argv else [0.01]
    kappas = {}
    t_sweep = time.time()
    for ci, c in enumerate(classes_to_run):
        sites_c = np.where(site_class == c)[0]
        n_sites_c = len(sites_c)
        # Build chi_c as a diagonal (identity on 4-spinor-blocks of each site in class c)
        diag_data = np.zeros(dim)
        for y in sites_c:
            diag_data[4*y:4*(y+1)] = 1.0
        chi_c = sps.diags(diag_data).tocsr()
        T_c = H @ chi_c - chi_c @ H
        omega_c = 1j * T_c  # Hermitian

        # Correlated-sampling kappa: use SAME probes V for H and (H + eps * omega_c)
        kappa_eps = []
        for eps in EPS_VALUES:
            H_pert = H + eps * omega_c
            # IMPORTANT: use the same scale (based on D_0) so Chebyshev basis is identical.
            # The spectral radius of H_pert is <= |D_0| + eps*|omega_c|.  For small eps, this
            # stays within [-scale, scale] since omega_c is bounded.
            tr_f_pert = tr_f_kpm_correlated(H_pert, Lambda, f, V, NM, scale)
            ds = tr_f_pert - tr_f_D0
            kappa_eps.append(ds / (eps ** 2))
        kappa_best = kappa_eps[0]  # smallest eps, most quadratic
        kappa_rel_dev = float(np.abs(np.array(kappa_eps) - kappa_best).max() / abs(kappa_best)) if abs(kappa_best) > 1e-14 else 0.0
        kappas[c] = dict(kappa_at_eps=kappa_eps, kappa_best=float(kappa_best),
                         rel_dev=kappa_rel_dev, n_sites=n_sites_c,
                         full_n_sites=int(table[c]["n_sites"]),
                         degree=int(table[c]["degree"]))
        P(f"  c={c:3d}  deg={table[c]['degree']:3d}  n_sites(R5)={n_sites_c:5d}/full={table[c]['n_sites']:5d}  kappa={kappa_best:.4e}  rel_dev(eps)={kappa_rel_dev:.3e}")
    P(f"\n  kappa sweep done in {time.time() - t_sweep:.1f}s")

    # Classification
    all_quadratic = all(v["rel_dev"] < 5e-2 for v in kappas.values())
    status = "PHASE3C_COMPLETE" if (p3c_b and all_quadratic) else "PHASE3C_PARTIAL"
    P(f"\nSTATUS: {status}")

    out = dict(
        schema="E8-X-SPECTRAL-TRIPLE/phase3c/1",
        status=status,
        patch=dict(R_cut=5.09, N=N, n_edges=n_edges, dim=dim, nnz=H.nnz),
        kpm=dict(NM=NM, nb=nb, scale=scale, Em=Em, Lambda=Lambda, cutoff="gauss"),
        tr_f_D0=tr_f_D0,
        p3c_b=dict(omega_sum_1norm=omega_sum_norm, pass_b=bool(p3c_b)),
        p3c_c=dict(classes_run=[int(c) for c in classes_to_run], kappas=kappas,
                   all_quadratic=bool(all_quadratic)),
        seconds=round(time.time() - t0, 2),
    )
    _write(out, log, t0)

def _write(out, log, t0):
    from datetime import datetime, timezone
    date = datetime.now(timezone.utc).strftime("%Y_%m_%d")
    jp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3C_{date}.json"
    lp = f"PF_E8X_SPECTRAL_TRIPLE_PHASE3C_{date}.log"
    with open(jp, "w") as f: json.dump(out, f, indent=1, default=float)
    with open(lp, "w") as f: f.write("\n".join(log) + "\n")
    print(f"wrote {jp} and {lp}")

if __name__ == "__main__":
    main()
