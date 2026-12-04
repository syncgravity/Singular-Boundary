"""Scalar-Laplacian one-loop ratio on the Cartesian product of two coupled-Z5 graphs (author's code, unmodified).
Product Laplacian = L (x) 1 + 1 (x) L, so its spectrum is {lambda_i + lambda_j}; the comparator is the product of the two
finite triangular comparators (spectrum {mu_i + mu_j}). Ratio as the author defines it (m2 = 1e-4, zero modes removed).
Run from the repository root. Needs numpy, scipy."""
import sys, pathlib, json
import numpy as np
from scipy.linalg import eigvalsh
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/verification"))
import verify_pf_p0_paper3_baseline_2026_12_01 as v
c = v.load("c", "paper3_coupled_compute.py")
tA = 1.0; tB = tA / c.PHI ** 2; tavg = (tA + tB) / 2
res = {}
for ng in (7, 10):
    tiling = c.build_penrose_tiling(ng, c.GAMMA_GENERIC)
    iv = c.select_interior_vertices(tiling)
    Lc, N, ne, nA, nB = c.build_coupled_z5_laplacian(tiling, iv, tA, tB)
    lc = np.sort(eigvalsh(Lc))
    Lp, _ = c.build_periodic_laplacian(N, tavg); lp = np.sort(eigvalsh(Lp))
    Lu, _, _, _, _ = c.build_coupled_z5_laplacian(tiling, iv, tavg, tavg); lu = np.sort(eigvalsh(Lu))
    sums = lambda a: (a[:, None] + a[None, :]).ravel()
    out = dict(N_factor=int(N), N_product=int(N) ** 2)
    for s in (-0.5, -1.0):
        r1 = c.compute_oneloop_ratio(lc, lp, s)
        rp = c.compute_oneloop_ratio(sums(lc), sums(lp), s)
        D1 = c.compute_oneloop_ratio(lu, lp, s); Dp = c.compute_oneloop_ratio(sums(lu), sums(lp), s)
        out[f"s={s}"] = dict(factor_ratio=float(r1), product_ratio=float(rp),
                             factor_D_eff=float(D1), product_D_eff=float(Dp),
                             factor_H_eff=float(r1 / D1), product_H_eff=float(rp / Dp))
    res[f"N_grid={ng}"] = out
    print(f"N_grid {ng}: factor N={N}, product N={N**2}")
    for s in (-0.5, -1.0):
        o = out[f"s={s}"]
        print(f"  s={s}: factor ratio {o['factor_ratio']:.5f}  product ratio {o['product_ratio']:.5f}   D_eff {o['factor_D_eff']:.4f} -> {o['product_D_eff']:.4f}   H_eff {o['factor_H_eff']:.4f} -> {o['product_H_eff']:.4f}")
(ROOT / "research/evidence/PF_P0_Z8_PRODUCT_LAPLACIAN_ZETA_2026_12_02.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
