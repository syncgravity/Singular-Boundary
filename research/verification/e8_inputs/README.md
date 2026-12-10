# e8_inputs: builders for the arrays used by p1–p5 and rg_inflation_m2

Added 2026-12-10. Before this, the arrays below were generated in a scratch directory and the two builder scripts were not in the repository, so none of the p1–p5 or rg_inflation_m2 scripts could be re-run from a clean clone.

Run in an empty working directory (numpy, scipy, sympy):

    python3 /path/to/00_icosian_e8_lattice.py        # about 1 s: icosian_basis.npy, xi.npy
    python3 /path/to/01_model_set_voronoi_window.py  # about 2.5 min: roots8.npy, cand.npy, mask.npy
    sha256sum -c /path/to/SHA256SUMS.txt             # all five must match

The two scripts are copied unchanged from the scratch files `02_icosian_e8_lattice.py` and `03_model_set_voronoi_window.py` (renamed 00 and 01). Regeneration in a clean directory on 2026-12-10 reproduced all five files byte for byte (hashes in SHA256SUMS.txt). The p1–p5 and rg scripts then run from that directory.

Scope: these only build the E8 → H4 ⊕ H4' icosian lattice, the 240 roots and the Voronoi-cell window mask. They assert nothing about gauge theory or the continuum.
