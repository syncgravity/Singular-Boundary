"""Vertex density per Z5 height (1..4) of the repository's Penrose vertex set, and the product-class densities in E8 units.
Run from the repository root. E8 units: lengths of the repository's Z5 plane are divided by sqrt(5/2), so 4D densities are multiplied by (5/2)^2."""
import sys, collections, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/verification"))
import verify_p0_coupled_spacetime_two_cells_2026_12_01 as m
for rad in (12.0, 18.0):
    d = m.i9.build_direct(rad + 4, m.gamma); S = d["labels"]
    inn = [k for k in S if np.linalg.norm(np.asarray(k) @ m.i9.PAR) < rad]
    h = collections.Counter(sum(k) for k in inn); area = np.pi * rad ** 2
    r = {x: h[x] / area for x in sorted(h)}
    print("radius", rad, "vertices per height", dict(sorted(h.items())), "density per height", {x: round(v, 4) for x, v in r.items()}, "total", round(len(inn) / area, 4))
    s = 6.25
    print("  E8-correlated classes (h, 2h mod 5) in E8 units:", {(a, (2 * a) % 5): round(r[a] * r[(2 * a) % 5] * s, 3) for a in (1, 2, 3, 4)})
