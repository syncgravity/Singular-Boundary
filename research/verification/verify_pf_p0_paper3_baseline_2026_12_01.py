#!/usr/bin/env python3
"""P0 fidelity baseline: reproduce the Paper 3 coupled-Z5 observations from the author's own code.

Runs the unmodified originals in sources/originals/session-2026-12-01/ (SHA-256 checked) and compares
with the author's summary JSON. Checks only what is stated in the record
research/geometry/PF_P0_CONSTITUTIVE_FIDELITY_GATE_2026_12_01.md. Scalar spectral observations only:
no gauge theory, no mass gap. Needs numpy, scipy; about 1-2 minutes.
"""
import hashlib, importlib.util, json, os, pathlib, sys
import numpy as np
from scipy.linalg import eigvalsh

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "sources/originals/session-2026-12-01"
OUT = ROOT / "research/evidence/PF_P0_PAPER3_BASELINE_2026_12_01.json"

def check_hashes():
    got = {}
    for line in (SRC / "SHA256SUMS").read_text().split("\n"):
        if not line.strip():
            continue
        h, name = line.split()
        d = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        assert d == h, f"hash mismatch {name}"
        got[name] = d
    return got

def load(name, fname):
    """Import an original unchanged. Its import-time os.makedirs calls (outside the repository) are suppressed."""
    spec = importlib.util.spec_from_file_location(name, SRC / fname)
    mod = importlib.util.module_from_spec(spec)
    real = os.makedirs
    os.makedirs = lambda *a, **k: None
    try:
        spec.loader.exec_module(mod)
    finally:
        os.makedirs = real
    return mod

def ratios(c, tiling, tA, tB, factors=False):
    iv = c.select_interior_vertices(tiling)
    Lc, N, ne, nA, nB = c.build_coupled_z5_laplacian(tiling, iv, tA, tB)
    lc = np.sort(eigvalsh(Lc))
    tavg = (tA + tB) / 2
    Lp, _ = c.build_periodic_laplacian(N, tavg)
    lp = np.sort(eigvalsh(Lp))
    out = dict(N=int(N), edges=int(ne), tA=int(nA), tB=int(nB), mean_degree=2.0 * ne / N,
               half=float(c.compute_oneloop_ratio(lc, lp, -0.5)),
               one=float(c.compute_oneloop_ratio(lc, lp, -1.0)))
    if factors:
        # Paper section 7.4: R = H_eff * D_eff with the uniform-hopping Laplacian on the same graph
        Lu, _, _, _, _ = c.build_coupled_z5_laplacian(tiling, iv, tavg, tavg)
        lu = np.sort(eigvalsh(Lu))
        D = c.compute_oneloop_ratio(lu, lp, -0.5)
        H = c.compute_oneloop_ratio(lc, lu, -0.5)
        out.update(D_eff=float(D), H_eff=float(H))
        assert abs(D * H - out["half"]) < 1e-12
    return out

def main():
    hashes = check_hashes()
    c = load("c", "paper3_coupled_compute.py")
    p = load("p", "paper3_compute.py")
    ref = json.loads((SRC / "paper3_coupled_summary.json").read_text())
    tA = 1.0; tB = tA / c.PHI ** 2

    # reference file internal consistency
    h = np.array([ref["oneloop_ratio_s_half"][str(n)] for n in ref["sizes"]])
    o = np.array([ref["oneloop_ratio_s_one"][str(n)] for n in ref["sizes"]])
    assert abs(h.mean() - ref["mean_ratio_s_half"]) < 1e-12 and abs(h.std() - ref["std_ratio_s_half"]) < 1e-12
    assert abs(o.mean() - ref["mean_ratio_s_one"]) < 1e-12
    suppression = 1 - h.mean()
    assert abs(suppression - 0.167) < 0.002

    # O1: sizes recomputed here (7, 10, 12); 15-25 are the author's stored values, not recomputed here
    recomputed = {}
    for ng in (7, 10, 12):
        r = ratios(c, c.build_penrose_tiling(ng), tA, tB, factors=True)
        assert r["N"] == ref["N_int"][str(ng)]
        assert abs(r["half"] - ref["oneloop_ratio_s_half"][str(ng)]) < 1e-9
        assert abs(r["one"] - ref["oneloop_ratio_s_one"][str(ng)]) < 1e-9
        recomputed[ng] = r
    # Paper 2-series text: <d> = 3.9, D_eff = 0.801 at N_grid = 12 (stated), H_eff*D_eff exact
    assert abs(recomputed[12]["D_eff"] - 0.801) < 0.002, recomputed[12]["D_eff"]
    assert all(abs(r["mean_degree"] - 3.9) < 0.05 for r in recomputed.values())
    # stated B*O*V = 1.085 * 0.952 * 1.010 for H_eff (the three factors separately are not recomputed here)
    assert abs(recomputed[12]["H_eff"] - 1.085 * 0.952 * 1.010) < 0.001

    # O2: phason (T^2) sample, N_grid = 10, 12 offsets from the original script's sampling rule.
    # New measurement; the amplitude-0.3 disc is the script's rule, not all of T^2.
    t2 = []
    for i in range(12):
        g = p.make_gamma_from_perp(0.3 * np.array([np.cos(2 * np.pi * i * c.PHI), np.sin(2 * np.pi * i * c.PHI ** 2)]))
        t2.append(ratios(c, c.build_penrose_tiling(10, g), tA, tB))
    th = np.array([x["half"] for x in t2])
    assert abs(th.mean() - 0.8326) < 0.003 and th.std() < 0.002

    res = dict(
        scope="scalar spectral observations on the 2D coupled-Z5 graph only; not gauge theory",
        original_hashes_sha256=hashes,
        reference=dict(mean_half=ref["mean_ratio_s_half"], std_half=ref["std_ratio_s_half"],
                       mean_one=ref["mean_ratio_s_one"], suppression_half=float(suppression)),
        recomputed_sizes=recomputed,
        phason_sample=dict(N_grid=10, n=12, half_mean=float(th.mean()), half_std=float(th.std()),
                           half_min=float(th.min()), half_max=float(th.max()), samples=t2),
        versions=dict(python=sys.version.split()[0], numpy=np.__version__),
    )
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(f"PASS: N=7,10,12 reproduce the stored ratios to 1e-9; stored 8-size mean {h.mean():.5f} "
          f"(suppression {100*suppression:.2f}%); 12-phason sample {th.mean():.5f} +- {th.std():.5f}")

if __name__ == "__main__":
    main()
