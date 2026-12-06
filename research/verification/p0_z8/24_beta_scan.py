"""Bulk-transition scan of the SU(2) Wilson heatbath on the Z5 x Z5 product complex (script 14): <x> and its fluctuation versus beta, hot (Haar) and cold (identity) starts.
Purpose: a continuum or refinement test (SC-1) needs a confined weak-coupling window; a first-order bulk transition or a hot/cold split at finite beta would remove it. The complex has degree-20 vertices, so
a bulk transition at moderate beta is a real possibility and is checked before anything else.
Pre-registered reading: HYSTERESIS if |<x>_hot - <x>_cold| > 5 sigma after thermalisation at any beta; a TRANSITION REGION where the plaquette susceptibility chi = N_p var(x_mean)
has its maximum and the maximum grows with radius.  Weights: uniform, or fib (mean Sturmian weight of the four links, normalised to mean 1 within each kind).
Usage (repository root):  python3 research/verification/p0_z8/24_beta_scan.py RADIUS [THERM] [MEAS]     env: SCAN_BETAS (comma list), SCAN_MODES (uniform,fib)
"""
import sys, os, json, time, importlib.util, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("g14", str(HERE/"14_product_su2_wilson.py")); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
def weights(cx, mode):
    kind = cx["kind"]; c = np.ones(len(kind))
    if mode == "fib":
        w = cx["w"]; cp = np.array([w[[l for l, _ in p]].mean() for p in cx["plaq"]])
        for k in (0, 1): sel = kind == k; c[sel] = cp[sel]/cp[sel].mean()
    return c
def blockerr(x, nb=10):
    x = np.asarray(x); n = len(x)//nb*nb; b = x[:n].reshape(nb, -1).mean(1); return b.mean(), b.std(ddof=1)/np.sqrt(nb)
def run(radius, therm, meas):
    cx = g.build(radius); betas = [float(x) for x in os.environ.get("SCAN_BETAS", "0.5,1,1.5,2,2.5,3,3.5,4,5,6,8").split(",")]
    modes = os.environ.get("SCAN_MODES", "uniform,fib").split(","); out = []
    print(f"radius {radius}: {len(cx['plaq'])} plaquettes", flush=True)
    for mode in modes:
        base = weights(cx, mode)
        for b in betas:
            row = dict(mode=mode, beta=b)
            for start in ("hot", "cold"):
                G = g.Gauge(cx, b*base, 7)
                if start == "cold": G.U[:] = np.array([1, 0, 0, 0.0])
                for _ in range(therm): G.sweep()
                xs = []; 
                for _ in range(meas): G.sweep(); xs.append(G.plaq_q()[:, 0].mean())
                m, e = blockerr(xs); row[start] = dict(x=float(m), err=float(e), chi=float(len(cx["plaq"])*np.var(xs)))
            dx = row["hot"]["x"]-row["cold"]["x"]; sg = np.hypot(row["hot"]["err"], row["cold"]["err"]); row["hyst_sigma"] = float(dx/sg if sg > 0 else 0)
            out.append(row); print(f"  {mode:7s} beta {b:5.2f}  <x> hot {row['hot']['x']:.4f}+-{row['hot']['err']:.4f}  cold {row['cold']['x']:.4f}+-{row['cold']['err']:.4f}  hot-cold {row['hyst_sigma']:+.1f} sigma  chi hot {row['hot']['chi']:.2f} cold {row['cold']['chi']:.2f}", flush=True)
            json.dump(dict(radius=radius, therm=therm, meas=meas, rows=out), open(f"beta_scan_r{radius}.json", "w"), indent=1)
if __name__ == "__main__":
    run(float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 300, int(sys.argv[3]) if len(sys.argv) > 3 else 300)
