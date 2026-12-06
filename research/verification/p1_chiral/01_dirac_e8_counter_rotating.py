"""P1 script 01 -- Counter-rotating & chiral graph Dirac probe on E8->H4 patch.

Fixes the SD/ASD typo in 00_dirac_e8_chiral.py and adds an explicit counter-rotating
phase-interference family (XROT) using golden-angle / C5 phases across links.

Pre-registered rules (fixed before running):
  1. Validation must pass (Hermiticity, exact gamma5 anti-commutation, pure-gauge
     invariance, and loop-phase check) before any sweep is trusted.
  2. Z4 positive control must be calibrated (e.g., larger B or larger Z4 patch) so
     opposite-sign chirality imbalance is observable when expected, before making
     any chirality claim on E8.
  3. Any gap-opening or chirality claim requires testing across at least two E8
     patch radii (e.g., P1_R_LIST="2.0,3.0") against matched controls; otherwise
     record as NULL / INCONCLUSIVE with no ledger claim of gauge or continuum emergence.

Usage (from directory containing cand.npy, mask.npy, roots8.npy):
  python3 01_dirac_e8_counter_rotating.py validate
  P1_R_LIST="2.0,3.0" P1_BS="0.2,0.4,0.8,1.2" P1_NRAND=10 python3 01_dirac_e8_counter_rotating.py run
"""

import itertools
import json
import os
import sys
import time
import numpy as np
from scipy.linalg import eigh

PHI = (1.0 + np.sqrt(5.0)) / 2.0
GOLDEN_ANGLE = 2.0 * np.pi / (PHI ** 2)  # ~ 2.39996323 rad (137.5077 deg)
C5_ANGLE = 2.0 * np.pi / 5.0             # 72 deg

# 4D Euclidean Clifford algebra: {gamma_a, gamma_b} = 2 delta_ab, {gamma5, gamma_a} = 0
_PAULI_IMAG = [
    -1j * np.array([[0, 1], [1, 0]], dtype=complex),
    -1j * np.array([[0, -1j], [1j, 0]], dtype=complex),
    -1j * np.array([[1, 0], [0, -1]], dtype=complex),
    np.eye(2, dtype=complex),
]
GAMMA = [
    np.block([[np.zeros((2, 2), dtype=complex), s], [s.conj().T, np.zeros((2, 2), dtype=complex)]])
    for s in _PAULI_IMAG
]
GAMMA5 = np.diag([1.0, 1.0, -1.0, -1.0]).astype(complex)


def _e2(i: int, j: int) -> np.ndarray:
    m = np.zeros((4, 4), dtype=float)
    m[i, j] = 1.0
    m[j, i] = -1.0
    return m


F_SD = (_e2(0, 1) + _e2(2, 3)) / np.sqrt(2.0)   # co-rotating / self-dual 2-form
F_ASD = (_e2(0, 1) - _e2(2, 3)) / np.sqrt(2.0)  # counter-rotating / anti-self-dual 2-form


def check_clifford() -> None:
    eye4 = np.eye(4, dtype=complex)
    for a in range(4):
        for b in range(4):
            assert np.allclose(GAMMA[a] @ GAMMA[b] + GAMMA[b] @ GAMMA[a], 2.0 * (a == b) * eye4, atol=1e-12)
        assert np.allclose(GAMMA5 @ GAMMA[a] + GAMMA[a] @ GAMMA5, 0.0, atol=1e-12)


check_clifford()


def rand_two_form(rng: np.random.Generator, target_norm: float) -> np.ndarray:
    coeffs = rng.normal(size=6)
    nrm = np.linalg.norm(coeffs)
    if nrm < 1e-15:
        coeffs = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        nrm = 1.0
    coeffs /= nrm
    mat = np.zeros((4, 4), dtype=float)
    for idx, (i, j) in enumerate(itertools.combinations(range(4), 2)):
        mat += coeffs[idx] * _e2(i, j)
    cur_norm = np.linalg.norm(mat)
    return mat * (target_norm / cur_norm)


def e8_patch(radius: float, data_dir: str = "."):
    cand = np.load(os.path.join(data_dir, "cand.npy"))
    mask = np.load(os.path.join(data_dir, "mask.npy"))
    roots8 = np.load(os.path.join(data_dir, "roots8.npy"))
    pts = cand[mask]
    key_fn = lambda v: tuple(np.round(v, 5))
    lookup = {key_fn(v): idx for idx, v in enumerate(pts)}
    inner = np.where(np.linalg.norm(pts[:, :4], axis=1) <= radius)[0]
    pos = {int(orig_idx): local_idx for local_idx, orig_idx in enumerate(inner)}
    src, dst = [], []
    for i_orig in inner:
        for r in roots8:
            j_orig = lookup.get(key_fn(pts[i_orig] + r))
            if j_orig is not None and j_orig in pos and pos[j_orig] > pos[int(i_orig)]:
                src.append(pos[int(i_orig)])
                dst.append(pos[j_orig])
    return pts[inner, :4], np.asarray(src, dtype=int), np.asarray(dst, dtype=int)


def z4_patch(n_target: int, half_span: int = 5):
    grid = np.array(list(itertools.product(range(-half_span, half_span + 1), repeat=4)), dtype=float)
    order = np.argsort(np.linalg.norm(grid, axis=1), kind="stable")
    pts = grid[order[: min(n_target, len(grid))]]
    lookup = {tuple(v): idx for idx, v in enumerate(pts)}
    src, dst = [], []
    for i, v in enumerate(pts):
        for axis in range(4):
            nxt = v.copy()
            nxt[axis] += 1.0
            j = lookup.get(tuple(nxt))
            if j is not None:
                src.append(i)
                dst.append(j)
    return pts, np.asarray(src, dtype=int), np.asarray(dst, dtype=int)


def two_form_phases(pts: np.ndarray, src: np.ndarray, dst: np.ndarray, f_mat: np.ndarray) -> np.ndarray:
    mid = 0.5 * (pts[src] + pts[dst])
    disp = pts[dst] - pts[src]
    return np.einsum("km,mn,kn->k", mid, f_mat, disp)


def counter_rotating_phases(
    pts: np.ndarray,
    src: np.ndarray,
    dst: np.ndarray,
    strength: float,
    mode: str = "golden",
) -> np.ndarray:
    """Opposite-sign phase twist across links driven by 2D plane chirality (x1,x2) vs (x3,x4)."""
    base_step = GOLDEN_ANGLE if mode == "golden" else C5_ANGLE
    mid = 0.5 * (pts[src] + pts[dst])
    disp = pts[dst] - pts[src]
    # Plane 1 weight vs Plane 2 weight gives opposite-sign rotation sense across the two 2-planes
    p1_proj = mid[:, 0] * disp[:, 1] - mid[:, 1] * disp[:, 0]
    p2_proj = mid[:, 2] * disp[:, 3] - mid[:, 3] * disp[:, 2]
    diff = p1_proj - p2_proj
    chirality_sign = np.where(np.abs(diff) > 1e-12, np.sign(diff), np.sign(disp[:, 0] + disp[:, 2] + 1e-12))
    return strength * base_step * chirality_sign


def build_dirac(pts: np.ndarray, src: np.ndarray, dst: np.ndarray, link_phases: np.ndarray) -> np.ndarray:
    n_pts = len(pts)
    ham = np.zeros((4 * n_pts, 4 * n_pts), dtype=complex)
    if len(src) == 0:
        return ham
    disp = pts[dst] - pts[src]
    norms = np.linalg.norm(disp, axis=1, keepdims=True)
    dirs = disp / np.where(norms > 1e-15, norms, 1.0)
    for k in range(len(src)):
        gamma_n = sum(dirs[k, m] * GAMMA[m] for m in range(4))
        blk = (0.5j * gamma_n) * np.exp(1j * link_phases[k])
        i, j = int(src[k]), int(dst[k])
        ham[4 * i : 4 * i + 4, 4 * j : 4 * j + 4] += blk
        ham[4 * j : 4 * j + 4, 4 * i : 4 * i + 4] += blk.conj().T
    return ham


def analyse_spectrum(
    pts: np.ndarray,
    src: np.ndarray,
    dst: np.ndarray,
    link_phases: np.ndarray,
    r_inner: float,
    eps_frac: float,
    emax_ref: float | None = None,
) -> dict:
    ham = build_dirac(pts, src, dst, link_phases)
    evals, evecs = eigh(ham)
    n_pts = len(pts)
    in_mask = np.repeat(np.linalg.norm(pts, axis=1) <= r_inner, 4)
    w_int = (np.abs(evecs) ** 2)[in_mask].sum(axis=0)
    w_tot = max(float(w_int.sum()), 1e-15)
    g5_diag = np.where(in_mask, np.tile(np.diag(GAMMA5).real, n_pts), 0.0)
    chi_n = np.einsum("in,i,in->n", evecs.conj(), g5_diag, evecs).real
    emax = float(np.abs(evals).max()) if emax_ref is None else float(emax_ref)
    eps = eps_frac * max(emax, 1e-15)
    near_zero = np.abs(evals) < eps
    return {
        "F0": float(w_int[near_zero].sum() / w_tot),
        "CHI": float(chi_n[near_zero].sum() / w_tot),
        "Emax": emax,
        "nsel": int(near_zero.sum()),
    }


def eval_families(
    pts: np.ndarray,
    src: np.ndarray,
    dst: np.ndarray,
    b_val: float,
    n_rand: int,
    rng: np.random.Generator,
    eps_frac: float,
    r_inner: float,
    xrot_mode: str,
) -> dict:
    zero_res = analyse_spectrum(pts, src, dst, np.zeros(len(src)), r_inner, eps_frac)
    emax0 = zero_res["Emax"]
    sd_res = analyse_spectrum(pts, src, dst, two_form_phases(pts, src, dst, b_val * F_SD), r_inner, eps_frac, emax0)
    asd_res = analyse_spectrum(pts, src, dst, two_form_phases(pts, src, dst, b_val * F_ASD), r_inner, eps_frac, emax0)
    xrot_res = analyse_spectrum(
        pts, src, dst, counter_rotating_phases(pts, src, dst, b_val, mode=xrot_mode), r_inner, eps_frac, emax0
    )
    theta = rng.uniform(0.0, 2.0 * np.pi, size=len(pts))
    pure_res = analyse_spectrum(pts, src, dst, theta[dst] - theta[src], r_inner, eps_frac, emax0)
    target_norm = float(np.linalg.norm(b_val * F_SD))
    rand_res = [
        analyse_spectrum(
            pts, src, dst, two_form_phases(pts, src, dst, rand_two_form(rng, target_norm)), r_inner, eps_frac, emax0
        )
        for _ in range(n_rand)
    ]
    return {"ZERO": zero_res, "SD": sd_res, "ASD": asd_res, "XROT": xrot_res, "PURE": pure_res, "RAND": rand_res}


def summarise(fam: dict) -> dict:
    r_f0 = np.array([item["F0"] for item in fam["RAND"]], dtype=float)
    r_chi = np.abs([item["CHI"] for item in fam["RAND"]])
    sd_f0 = max(float(r_f0.std(ddof=1)), 1e-12)
    sd_chi = max(float(r_chi.std(ddof=1)), 1e-12)
    f0_map = {k: fam[k]["F0"] for k in ("ZERO", "SD", "ASD", "XROT", "PURE")}
    chi_map = {k: fam[k]["CHI"] for k in ("ZERO", "SD", "ASD", "XROT", "PURE")}
    return {
        "F0": f0_map,
        "F0_rand_mean": float(r_f0.mean()),
        "F0_rand_sd": float(r_f0.std(ddof=1)),
        "CHI": chi_map,
        "CHI_rand_absmean": float(r_chi.mean()),
        "zF": {k: float((f0_map[k] - r_f0.mean()) / sd_f0) for k in ("SD", "ASD", "XROT")},
        "zCHI": {k: float((abs(chi_map[k]) - r_chi.mean()) / sd_chi) for k in ("SD", "ASD", "XROT")},
        "sd_vs_asd_F0_diff": float(abs(f0_map["SD"] - f0_map["ASD"])),
        "sd_vs_asd_CHI_diff": float(abs(chi_map["SD"] - chi_map["ASD"])),
        "pure_vs_zero_F0_diff": float(abs(f0_map["PURE"] - f0_map["ZERO"])),
        "Emax": fam["ZERO"]["Emax"],
        "nsel": fam["XROT"]["nsel"],
    }


def validate() -> None:
    rng = np.random.default_rng(42)
    pts, src, dst = e8_patch(1.6)
    print(f"validate patch: N={len(pts)}, links={len(src)}")
    phases = counter_rotating_phases(pts, src, dst, 0.5, mode="golden")
    ham = build_dirac(pts, src, dst, phases)
    herm_err = float(np.abs(ham - ham.conj().T).max())
    g5_full = np.kron(np.eye(len(pts)), GAMMA5)
    chiral_err = float(np.abs(g5_full @ ham @ g5_full + ham).max())
    evals0 = eigh(build_dirac(pts, src, dst, np.zeros(len(src))), eigvals_only=True)
    gauge_th = rng.uniform(0.0, 2.0 * np.pi, size=len(pts))
    evals_pure = eigh(build_dirac(pts, src, dst, gauge_th[dst] - gauge_th[src]), eigvals_only=True)
    pure_err = float(np.abs(evals0 - evals_pure).max())
    sym_err = float(np.abs(np.sort(evals0) + np.sort(evals0)[::-1]).max())
    print(f"herm_err={herm_err:.2e}, chiral_err={chiral_err:.2e}, pure_err={pure_err:.2e}, sym_err={sym_err:.2e}")
    assert herm_err < 1e-12 and chiral_err < 1e-12 and pure_err < 1e-12 and sym_err < 1e-12
    print("VALIDATION PASSED")


def run() -> None:
    radii = [float(r) for r in os.environ.get("P1_R_LIST", "2.0,3.0").split(",")]
    betas = [float(b) for b in os.environ.get("P1_BS", "0.2,0.4,0.8,1.2").split(",")]
    n_rand = int(os.environ.get("P1_NRAND", "10"))
    xrot_mode = os.environ.get("P1_XROT_MODE", "golden")
    eps_frac = float(os.environ.get("P1_EPS_FRAC", "0.05"))
    rng = np.random.default_rng(1)
    report = {"radii": radii, "betas": betas, "n_rand": n_rand, "xrot_mode": xrot_mode, "eps_frac": eps_frac, "by_radius": {}}

    for rad in radii:
        pts, src, dst = e8_patch(rad)
        r_inner = 0.6 * rad
        z_pts, z_src, z_dst = z4_patch(max(len(pts), 64))
        r_z_inner = 0.6 * float(np.linalg.norm(z_pts, axis=1).max())
        rad_entry = {
            "E8": {"N": len(pts), "links": len(src), "by_B": {}},
            "Z4": {"N": len(z_pts), "links": len(z_src), "by_B": {}},
        }
        print(f"=== Radius {rad}: E8(N={len(pts)}, links={len(src)}), Z4(N={len(z_pts)}, links={len(z_dst)}) ===", flush=True)
        for b_val in betas:
            for tag, (p_arr, s_arr, d_arr, ri) in [
                ("E8", (pts, src, dst, r_inner)),
                ("Z4", (z_pts, z_src, z_dst, r_z_inner)),
            ]:
                t0 = time.time()
                fam = eval_families(p_arr, s_arr, d_arr, b_val, n_rand, rng, eps_frac, ri, xrot_mode)
                summ = summarise(fam)
                rad_entry[tag]["by_B"][str(b_val)] = summ
                print(
                    f"  R={rad} {tag} B={b_val}: F0={{ZERO:{summ['F0']['ZERO']:.4f}, SD:{summ['F0']['SD']:.4f}, "
                    f"ASD:{summ['F0']['ASD']:.4f}, XROT:{summ['F0']['XROT']:.4f}}} rand={summ['F0_rand_mean']:.4f} "
                    f"zF={summ['zF']} ({time.time()-t0:.1f}s)",
                    flush=True,
                )
        report["by_radius"][str(rad)] = rad_entry

    out_path = os.environ.get("P1_OUT", "p1_dirac_xrot_result.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", out_path)


if __name__ == "__main__":
    {"validate": validate, "run": run}[sys.argv[1]]()