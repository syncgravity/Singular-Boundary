# P3 — periodic rational approximants of the E8→H4 model set (2026-12-07)
Script `research/verification/p3_approximants/00_e8_periodic_approximants.py` (rule pre-registered in docstring); evidence `PF_P3_PERIODIC_APPROXIMANTS_K1_K2_2026_12_07.json`. Zero-field single-particle D0 only; no gauge field, phason dynamics, spectral action or RG claim.

Construction: physical embedding exact (φ); perpendicular embedding with φ' → ρ_k = −F_k/F_{k+1}. u(c)=c·M_int ∈ Z⁴ is exact-integer; vertex set {u: y(u)∈W} is finite and toroidal; links u→u+u(r) for the 240 roots with the target in W; D0 hopping (i/2)γ·n̂_r with periodic BC (k=0 sector only).

Results (dense eigh):
| | N | links | mean deg | n0 | nzero | k(1) | k(4) | lowest levels |
| E8 approx k=1 (ρ=−1) | 145 | 3,900 | 53.8 | 0.269 | 4 | 0.306 | 0.196 | 0.194, 0.248, 0.258, 0.382 |
| E8 approx k=2 (ρ=−1/2) | 1,465 | 47,052 | 64.2 | 0.155 | 4 | 0.224 | 0.116 | 0.018, 0.048, 0.077, 0.081 |
| Z⁴ torus L=4 / 5 / 6 | 256 / 625 / 1,296 | | 8 | 0.0625 / 0.0016 / 0.0124 | 64 / 4 / 64 | 0.219 / 0.173 / 0.177 | 0.067 / 0.009 / 0.018 | |
Validity: Hermitian and γ5 errors 0.0 for all. NOT validated: local-structure convergence — total-variation distance of the degree histogram to the open model-set bulk is 0.92 (k=1) and 0.86 (k=2) (limit 0.10); mean degree 53.8 / 64.2 vs open bulk 61.0. The approximants k≤2 are too coarse (ρ=−1, −1/2 vs φ'=−0.618) to represent the model set locally.
Pre-registered verdicts: near-zero band INCONCLUSIVE (n0 0.269→0.155, only two approximants, rule needs two largest ≥0.10 within 25%); k(t) convergence not assessable (2 points; k=3 has N≈10⁴, beyond dense). Zero modes: nzero=4 at both approximants (rule requires ≥3 for "persistent": not met).
Observation (not a rule item): the 4 exact zero modes exist on the closed periodic approximants (no boundary), so they are not a boundary artefact of the open ball at least for k=1,2. At k=1 they are non-uniform (per-vertex weight CV 1.07, overlap with constant spinors 1.69 of 4) and have γ5 = −1,−1,+1,+1 (net chirality 0). The Z⁴ torus with odd L also has 4 zero modes (constant spinors), L even has 64 (doublers).
N(k) grows ×10 per step (145→1,465), not φ⁴; k=3 needs sparse methods (KPM for k(t) validated in p2; zero-mode count needs shift-invert with >16 GB).

## Bridge to Papers 1–2 (read 2026-12-07)
Papers 1–2 define ζ(s)=N⁻¹Σ λ_k^(−s) on the graph Laplacian L=D−W (not a Dirac operator), Fibonacci-weighted hopping t_A/t_B=φ², 2D Penrose graphs from Z⁵ (interior vertices only, 35% radius, N=1,550–19,260), and R(s)=ζ_QC/ζ_Per against a periodic triangular lattice (R(−½)=0.833±0.002; four-factor split R=B·O·V·D with the degree factor D=0.801 dominant). The uniform-weight Laplacian ζ computed here: E8 k=1: ζ(−½)=7.28, ζ(−1)=53.8; k=2: 7.95, 64.2; Z⁴ torus: 2.78, 8.00. These are dominated by coordination (mean degree 54–64 vs 8) and have a different dimension, operator weights and comparator, so they are NOT comparable with R(s); a like-for-like comparison would need the Z⁵ Penrose (2D) construction of Paper 2 or a Fibonacci-weighted, degree-matched E8 comparator.
