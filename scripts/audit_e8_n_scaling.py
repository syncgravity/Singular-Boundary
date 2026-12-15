#!/usr/bin/env python3
"""E8-X-NSCALE-AUDIT: exact audit of N(R), N/R^4, shell increments and interior vs boundary site counts of the E8 -> H4+H4' model set.

DOMAIN.  The enumerated patch of the exact model set (sites (x,y) in R^4 x R^4, neighbour rule 'y + alpha_perp in the closed window W'),
as recorded by E8-X-GRAV-R2D: 10 blocks to |x|^2 <= 250.  Input files only (no enumeration is repeated here):
  research/evidence/PF_E8X_GRAV_R2D_STATE_2026_12_14.json    block table
  research/evidence/PF_E8X_GRAV_R2D_CLASSES_2026_12_14.jsonl class table: (|x|^2, |y|^2, Omega, degree) -> number of sites (n_sites)

PRE-REGISTERED DEFINITIONS (fixed before the first run of this script; amendments only as dated notes below).
 N(R)         = number of sites with |x| <= R, obtained exactly as the sum of n_sites over classes with x2 <= R^2 (a split class key is counted once).
 Completeness: E1 gate: sum over all classes = 1,109,761 = sum of block increments n_new, and N(sqrt(25)) = 12001.  Exhaustiveness beyond |x| = 5.09 is
                not proved by this audit; every number below inherits that limit.
 Interior / boundary: dW = sites with Omega < 1e-9 (the locus of window boundary, the failure-band class B0); W-interior = Omega >= 1e-9.
                Near-boundary = 0 < Omega <= 0.1 (band B1); deep = Omega > 0.1.  These are fixed here and are the R2D bands merged.
 Reported at every block bound R_k = sqrt(25 k), and at fine radii R = 1, 1.5, ..., 15.5 (R in steps of 0.5; last row R_max = max |x| in the table):
   N, N/R^4, shell increment dN, shell density dN/(R_k^4 - R_{k-1}^4), N_dW, N_int, N_near, N_deep and the fractions N_dW/N, N_near/N.
 Diagnostic fit (not a gate, no verdict depends on it): least squares of N(R)/R^4 on [1, 1/R] and on [1, 1/R, 1/R^2] over the ten block bounds, with the
   fitted constant a and the maximum relative residual; and the last-four-blocks 1.5% stability rule of R2D, restated.  A fitted 1/R term is a statement about
   this finite data only; no claim about the infinite patch follows.
 Verdicts (fixed): GATE_OK iff both E1 identities hold.  SHELL_JUMP is reported for every block with |dN/R^4-increment density - median density| > 5% of the median.
 The script writes research/evidence/PF_E8X_NSCALE_AUDIT_<date>.json and prints a table.  Runtime is well under a second.
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EV = os.path.join(ROOT, "research", "evidence")


def load(tag):
    st = json.load(open(os.path.join(EV, f"PF_E8X_GRAV_R2D_STATE_{tag}.json")))
    rows = [json.loads(l) for l in open(os.path.join(EV, f"PF_E8X_GRAV_R2D_CLASSES_{tag}.jsonl"))]
    K = {}
    for r in rows: K.setdefault((r["x2"], r["y2"], r["omega"], r["degree"]), r["n_sites"])
    a = np.array([[k[0], k[1], k[2], k[3], v] for k, v in K.items()])
    return st, a


def counts(a, R):
    m = a[:, 0] <= R * R + 1e-9; om = a[m, 2]; n = a[m, 4]
    tot = n.sum(); dw = n[om < 1e-9].sum(); near = n[(om >= 1e-9) & (om <= 0.1)].sum(); deep = n[om > 0.1].sum()
    return dict(N=int(tot), N_dW=int(dw), N_int=int(tot - dw), N_near=int(near), N_deep=int(deep),
                frac_dW=float(dw / tot) if tot else None, frac_near=float(near / tot) if tot else None)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="2026_12_14"); ap.add_argument("--out", default=None); A = ap.parse_args()
    st, a = load(A.tag); blocks = st["blocks"]
    tot = int(a[:, 4].sum()); inc = sum(b["n_new"] for b in blocks)
    e1 = dict(sum_classes=tot, sum_blocks=inc, identity_ok=bool(tot == inc), N_R5=counts(a, 5.0)["N"], N_R5_expected=None)
    # |x|^2 <= 5.09^2 gate from the state file (E1)
    e1["N_R509"] = counts(a, 5.09)["N"]; e1["N_R509_expected"] = 12001; e1["R509_ok"] = bool(e1["N_R509"] == 12001)
    gate = e1["identity_ok"] and e1["R509_ok"]
    rows = []; prevN = 0; prevR4 = 0.0
    for b in blocks:
        R = np.sqrt(b["x2_bound"]); c = counts(a, R); dN = c["N"] - prevN; dens = dN / (R ** 4 - prevR4)
        rows.append(dict(block=b["block"], R=R, **c, N_over_R4=c["N"] / R ** 4, dN=dN, shell_density=dens, state_N_over_R4=b["N_over_R4"],
                         match_state=bool(abs(c["N"] / R ** 4 - b["N_over_R4"]) < 5e-4 and c["N"] == b["N_cum"])))
        prevN, prevR4 = c["N"], R ** 4
    med = float(np.median([r["shell_density"] for r in rows]))
    for r in rows: r["shell_jump"] = bool(abs(r["shell_density"] - med) > 0.05 * med)
    fine = []
    for R in list(np.arange(1.0, 15.6, 0.5)) + [float(np.sqrt(a[:, 0].max()))]:
        c = counts(a, R); fine.append(dict(R=float(R), N_over_R4=c["N"] / R ** 4, **c))
    Rk = np.array([r["R"] for r in rows]); y = np.array([r["N_over_R4"] for r in rows]); fits = {}
    for name, cols in (("a+b/R", [Rk * 0 + 1, 1 / Rk]), ("a+b/R+c/R^2", [Rk * 0 + 1, 1 / Rk, 1 / Rk ** 2])):
        M = np.stack(cols, 1); co, *_ = np.linalg.lstsq(M, y, rcond=None); res = y - M @ co
        fits[name] = dict(coef=co.tolist(), max_rel_resid=float(np.max(np.abs(res) / y)))
    last4 = y[-4:]; stable = bool(np.all(np.abs(last4 - last4.mean()) <= 0.015 * last4.mean()))
    out = dict(schema="E8-X-NSCALE-AUDIT/1", tag=A.tag, gate_E1=e1, gate_ok=bool(gate), blocks=rows, median_shell_density=med, fine=fine,
               diagnostic_fits=fits, last4_stable_1p5pct=stable, last4_values=last4.tolist(),
               note="Counts inherit the R2D enumeration; exhaustiveness beyond |x|=5.09 is not independently proved.")
    path = A.out or os.path.join(EV, f"PF_E8X_NSCALE_AUDIT_{A.tag}.json"); open(path, "w").write(json.dumps(out, indent=1))
    print("gate_ok", gate, e1)
    print("blk    R      N     N/R^4     dN   dens   N_dW  N_near  N_deep  f_dW  f_near  jump  match")
    for r in rows:
        print(f"{r['block']:3d} {r['R']:6.3f} {r['N']:8d} {r['N_over_R4']:7.3f} {r['dN']:7d} {r['shell_density']:6.2f} {r['N_dW']:6d} {r['N_near']:7d} {r['N_deep']:7d} {r['frac_dW']:.4f} {r['frac_near']:.4f} {str(r['shell_jump']):5s} {r['match_state']}")
    for k, v in fits.items(): print("fit", k, [round(c, 3) for c in v["coef"]], "max rel resid", f"{v['max_rel_resid']:.4f}")
    print("last4 stable (1.5%):", stable, [round(v, 3) for v in last4]); print("wrote", path)
    return 0 if gate else 1


if __name__ == "__main__":
    sys.exit(main())
